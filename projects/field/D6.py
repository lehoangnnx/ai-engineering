"""Full-duplex WebRTC on one machine, using synthetic speech. Python 3.12."""
import asyncio
import audioop
from unittest.mock import patch
import logging
import re
import subprocess
import tempfile
import time
import wave

from aiortc import AudioStreamTrack, RTCConfiguration, RTCPeerConnection
from aiortc import RTCRtpSender
import numpy as np
from media import load_model, rate, MODEL, REVISION

RATE = 8000
N = 160


def speak(text,voice="en-us",speed=145):
    wav = subprocess.check_output(["espeak-ng","-v",voice,"-s",str(speed),"--stdout",text],timeout=20)
    # Use a file header to obtain the sample rate (stdout WAV length is not seekable).
    from io import BytesIO
    with wave.open(BytesIO(wav)) as f:
        assert f.getsampwidth()==2 and f.getnchannels()==1
        raw = f.readframes(RATE*20)
        pcm,_ = audioop.ratecv(raw,2,1,f.getframerate(),RATE,None)
    return pcm


class Speaker(AudioStreamTrack):
    def __init__(self):
        super().__init__()
        self.samples = b""
        self.count = 0
        self.epoch = 0
        self.rejected = 0

    def play(self,epoch,pcm):
        if epoch!=self.epoch:
            self.rejected += 1
            return
        self.samples += pcm

    def interrupt(self):
        discarded = len(self.samples)/2/RATE
        self.samples = b""
        self.epoch += 1
        return discarded

    async def recv(self):
        frame = await super().recv()
        assert frame.sample_rate == RATE and frame.samples == N
        chunk,self.samples = self.samples[:N*2], self.samples[N*2:]
        frame.planes[0].update(chunk.ljust(frame.planes[0].buffer_size,b"\0"))
        self.count += 1
        return frame


async def collect(track,buf):
    while True:
        frame = await track.recv()
        assert frame.sample_rate==RATE
        samples = frame.to_ndarray().tobytes()
        if len(frame.layout.channels)==2:
            samples = audioop.tomono(samples,2,.5,.5)
        buf.extend(samples)


def decode(model,pcm,path):
    data,_ = audioop.ratecv(pcm,2,1,RATE,16000,None)
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,16000,0,"NONE","NONE"))
        f.writeframes(data)
    audio = np.frombuffer(data,dtype="<i2").astype("float32")/32768
    segments,_ = model.transcribe(audio,language="en",beam_size=5,temperature=0.0)
    return " ".join(s.text.strip() for s in segments)


async def session(model,out,voice,speed,tag):
    conf = RTCConfiguration(iceServers=[])
    caller, agent = RTCPeerConnection(conf), RTCPeerConnection(conf)
    tx,rx = Speaker(),Speaker()
    incoming, outgoing, tasks = bytearray(), bytearray(), []
    caller.addTrack(tx)
    agent.addTrack(rx)
    caller.on("track",lambda track: tasks.append(asyncio.create_task(collect(track,outgoing))))
    agent.on("track",lambda track: tasks.append(asyncio.create_task(collect(track,incoming))))
    pcmu = [c for c in RTCRtpSender.getCapabilities("audio").codecs if c.mimeType.lower()=="audio/pcmu"]
    assert pcmu
    for pc in (caller, agent):
        pc.getTransceivers()[0].setCodecPreferences(pcmu)
    try:
        await caller.setLocalDescription(await caller.createOffer())
        await agent.setRemoteDescription(caller.localDescription)
        await agent.setLocalDescription(await agent.createAnswer())
        await caller.setRemoteDescription(agent.localDescription)
        print("RTC negotiated",len(tasks),"tracks")
        until = time.monotonic()+12
        while min(len(incoming),len(outgoing)) < 3200:
            if time.monotonic()>until:
                for pc in (caller,agent):
                    print("RTC state",pc.connectionState,pc.iceConnectionState,pc.signalingState)
                    for stat in (await pc.getStats()).values():
                        print(stat.type,getattr(stat,"packetsSent",0),getattr(stat,"packetsReceived",0))
                raise RuntimeError(("Missing PCM",tx.count,rx.count,len(incoming),len(outgoing)))
            for task in tasks:
                if task.done():
                    task.result()
            await asyncio.sleep(.02)
        # Simulate an interruption during the assistant's opening statement.
        greeting = speak("Welcome to customer support. I will explain our entire return policy now.")
        rx.play(0,greeting)
        await asyncio.sleep(.38)
        query = speak("Please check the status of my order. Where is my order?")
        offset = len(incoming)
        tx.play(0,query)
        print("RTC connected, waiting for incoming speech")
        while audioop.rms(bytes(incoming[offset:]),2)<100:
            await asyncio.sleep(.01)
        removed = rx.interrupt()
        rx.play(0,greeting[:N*2])  # delayed chunk from cancelled generation
        assert removed>0 and rx.rejected==1
        while tx.samples:
            await asyncio.sleep(.01)
        await asyncio.sleep(.4)
        pcm = bytes(incoming[offset:])
        t0 = time.monotonic()
        transcript = await asyncio.to_thread(decode,model,pcm,out/f"D6{tag}-input.wav")
        asr_ms = round((time.monotonic()-t0)*1000)
        intent = bool(re.search(r"\border\b",transcript,re.I))
        answer = "Please tell me your order number." if intent else "Could you repeat the request?"
        response = await asyncio.to_thread(speak,answer,voice,speed)
        mark = len(outgoing)
        rx.play(1,response)
        print("ASR",transcript,"RESPONSE",answer)
        while audioop.rms(bytes(outgoing[mark:]),2)<100:
            await asyncio.sleep(.01)
        latency = round((time.monotonic()-t0)*1000)
        while rx.samples:
            await asyncio.sleep(.02)
        await asyncio.sleep(.4)
        reply = await asyncio.to_thread(decode,model,bytes(outgoing[mark:]),out/f"D6{tag}-reply.wav")
        assert transcript and reply and len(tasks)==2
        for task in tasks:
            if task.done():
                task.result()
        stats = await caller.getStats()
        packets = [s.packetsReceived for s in stats.values() if s.type=="inbound-rtp"]
        assert packets and min(packets)>0
        words = lambda line: re.findall(r"[a-z]+",line.lower())
        return dict(codec="PCMU",voice=voice,speed=speed,
                    reply_wer=rate(words(answer),words(reply)),transcript=transcript,decision=answer,reply_asr=reply,order_intent=intent,
                    reply_ok=bool(re.search(r"\bnumber\b",reply,re.I)),received_packets=packets,
                    asr_ms=asr_ms,after_capture_to_audio_ms=latency,
                    cancelled_seconds=round(removed,3),stale_chunks_rejected=rx.rejected)
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
        await caller.close()
        await agent.close()


def run(out):
    with tempfile.TemporaryDirectory() as tmp:
        print("Preparing Whisper")
        model = load_model(tmp)
        print("Whisper ready")
        # Limit candidate discovery to the local machine. Frames still go over UDP/DTLS-SRTP.
        logging.basicConfig(level=logging.WARNING)
        logging.getLogger("aiortc.rtcdtlstransport").setLevel(logging.DEBUG)
        with patch("aioice.ice.get_host_addresses",return_value=["127.0.0.1"]):
            async def compare():
                calls = []
                for voice,speed,tag in [("en-us",145,""),("en-us",120,"-slow"),("en-gb",145,"-gb")]:
                    call = await asyncio.wait_for(session(model,out,voice,speed,tag),55)
                    assert call["received_packets"] and call["cancelled_seconds"]>0
                    calls.append(call)
                baseline,slow,gb = calls
                return dict(**baseline, slow=slow, gb=gb, model=MODEL, revision=REVISION)
            report = asyncio.run(compare())

        # Re-score the same received audio. Never feed the expected words to the decoder.
        from faster_whisper import WhisperModel
        from huggingface_hub import hf_hub_download
        from pathlib import Path
        import os
        repo = "Systran/faster-whisper-small.en"
        rev = os.getenv("D6_ASR_REVISION","d1d751a5f8271d482d14ca55d9e2deeebbae577f")
        for name in ("config.json","tokenizer.json","vocabulary.txt","model.bin"):
            downloaded = Path(hf_hub_download(repo,name,revision=rev,token=False))
            rev = downloaded.parent.name
        judge = WhisperModel(str(downloaded.parent), device="cpu", compute_type="int8",
                             cpu_threads=2, local_files_only=True)
        audit = []
        for tag,call in zip(("", "-slow", "-gb"),(report,report["slow"],report["gb"])):
            with wave.open(str(out/f"D6{tag}-reply.wav")) as f:
                assert f.getframerate()==16000 and f.getnchannels()==1
                samples = np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").astype("float32")/32768
            segments,_ = judge.transcribe(samples,language="en",beam_size=5,temperature=0.)
            text = " ".join(segment.text.strip() for segment in segments)
            ref = re.findall(r"[a-z]+",call["decision"].lower())
            observed = re.findall(r"[a-z]+",text.lower())
            audit.append(dict(tag=tag,reply_asr=text,reply_wer=rate(ref,observed),
                              number_present="number" in observed))
        return dict(**report,rescore=dict(model=repo,revision=rev,results=audit))
