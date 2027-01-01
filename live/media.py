"""Bài 19. Mặc định kiểm tra cách chấm. Dùng --live để tải model và chạy OCR, ASR."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import traceback
import unicodedata
import wave

CODE = "D018"
LINE = "Mã đơn " + CODE
SPEECH = "Tôi cần đổi gói. Mã đơn đê không một tám."
MODEL = "Systran/faster-whisper-tiny"
REVISION = "d90ca5fe260221311c53c58e660288d3deb8d356"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DIGITS = "không một hai ba bốn năm sáu bảy tám chín".split()


def normalize(s):
    return " ".join(unicodedata.normalize("NFC", s.lower()).split())


def rate(reference, observed):
    """Khoảng cách Levenshtein trên chuỗi ký tự hoặc danh sách tiếng."""
    previous = list(range(len(observed) + 1))
    for i, a in enumerate(reference, 1):
        row = [i]
        for j, b in enumerate(observed, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (a != b)))
        previous = row
    n = len(reference)
    return {"edits": previous[-1], "units": n, "rate": round(previous[-1] / n, 5) if n else None}


def extract(text, speech):
    # Chỉ một mã ở cuối câu. Giữ nguyên chữ O nếu OCR nhầm với số 0.
    tokens = normalize(text).rstrip(".!?").split()
    if speech and len(tokens) >= 4 and tokens[-4] in ("đê", "d"):
        if all(t in DIGITS for t in tokens[-3:]):
            return "D" + "".join(str(DIGITS.index(t)) for t in tokens[-3:])
    if tokens and re.fullmatch(r"d[a-z0-9]{3}", tokens[-1]):
        return tokens[-1].upper()
    return None


def score(case, reference, observed, *, speech=False):
    a, b = normalize(reference), normalize(observed)
    code = extract(observed, speech)
    scores = {"cer": rate(a, b), "code_exact": code == CODE}
    if speech:
        scores["wer"] = rate(a.split(), b.split())
    return {"id": case, "reference": reference, "observed": observed, "metric": scores,
            "code_reference": CODE, "code_observed": code}


def check_scores():
    assert rate("D018", "DO18") == {"edits": 1, "units": 4, "rate": 0.25}
    assert rate("", "à")["rate"] is None
    assert normalize(" ma\u0301 ") == "má" != normalize("mà")
    assert score("clear", LINE, LINE)["metric"]["code_exact"]
    assert not score("wrong", LINE, "Mã đơn DO18")["metric"]["code_exact"]
    cut = score("cut", LINE[:-1], LINE[:-1])
    assert cut["metric"]["cer"]["rate"] == 0 and cut["code_observed"] is None
    assert extract(SPEECH, True) == CODE
    assert extract("đê chín tám bảy", True) == "D987"
    assert score("silent", SPEECH, "", speech=True)["metric"]["wer"]["rate"] == 1


def command(*args, data=None):
    result = subprocess.run(args, input=data, capture_output=True, check=True, timeout=30)
    return result.stdout.decode("utf-8").strip()


def package(name):
    return command("dpkg-query", "-W", "-f=${Version}", name)


def ocr():
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(FONT, 56)
    image = Image.new("L", (540, 130), "white")
    draw = ImageDraw.Draw(image)
    draw.text((24, 24), LINE, font=font, fill="black")
    end = 24 + round(draw.textlength(LINE[:-1], font=font))
    cut = image.crop((0, 0, end, image.height))
    for case, reference, page in [("ocr-full", LINE, image), ("ocr-cut", LINE[:-1], cut)]:
        png = BytesIO()
        page.save(png, format="PNG")
        text = command("tesseract", "stdin", "stdout", "-l", "vie", "--psm", "7",
                       data=png.getvalue())
        yield score(case, reference, text)


def synthesize(tmp):
    wav = str(Path(tmp) / "speech.wav")
    command("espeak-ng", "-v", "vi", "-s", "140", "-w", wav, "--stdin", data=SPEECH.encode())
    with wave.open(wav, "rb") as audio:
        hz = audio.getframerate()
        source = {"hz": hz, "channels": audio.getnchannels(),
                  "seconds": round(audio.getnframes() / hz, 3)}
    return wav, source


def load_model(tmp):
    # Các biến của Hub phải được đặt trước lần import đầu tiên.
    os.environ.update(HF_HOME=tmp, HF_ENDPOINT="https://huggingface.co",
                      HF_HUB_DISABLE_IMPLICIT_TOKEN="1", HF_HUB_DISABLE_TELEMETRY="1",
                      HF_HUB_DISABLE_PROGRESS_BARS="1", HF_HUB_DISABLE_XET="1",
                      HF_HUB_VERBOSITY="error", HF_HUB_DOWNLOAD_TIMEOUT="60")
    from huggingface_hub import hf_hub_download
    from faster_whisper import WhisperModel

    folder = str(Path(tmp) / "model")
    for name in ("config.json", "tokenizer.json", "vocabulary.txt", "model.bin"):
        hf_hub_download(MODEL, name, revision=REVISION, local_dir=folder, token=False)
    return WhisperModel(folder, device="cpu", compute_type="int8", cpu_threads=2,
                        local_files_only=True)


def asr(tmp):
    wav, source = synthesize(tmp)
    model = load_model(tmp)
    segments, _ = model.transcribe(wav, language="vi", beam_size=5, temperature=0.0)
    text = "".join(s.text for s in segments).strip()
    return {**score("asr-vi", SPEECH, text, speech=True), "audio": source}


def diagnostic(stage, error):
    # Chỉ ghi vị trí mã nguồn, không ghi nội dung ngoại lệ, đường dẫn hay giá trị biến.
    frames = []
    for frame, line in traceback.walk_tb(error.__traceback__):
        code = frame.f_code
        frames.append(f"{Path(code.co_filename).name}:{line} {code.co_name}")
    return json.dumps({"stage": stage, "error": type(error).__name__, "frames": frames},
                      ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Tải model công khai và chạy trên CPU")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Bỏ -O để giữ kiểm tra hàm chấm.")
    check_scores()
    if not args.live:
        print("Kiểm tra hàm chấm đạt. Chưa chạy model. Xem live/media.md để dùng --live.")
        return
    stage = "ocr"
    try:
        versions = {k: package(k) for k in ("tesseract-ocr", "tesseract-ocr-vie", "fonts-dejavu-core")}
        versions["Pillow"] = version("Pillow")
        for result in ocr():
            print(json.dumps({**result, "version": versions}, ensure_ascii=False), flush=True)
        stage = "asr"
        versions = {k: version(k) for k in ("faster-whisper", "ctranslate2", "huggingface-hub",
                                            "av", "tokenizers")}
        versions.update({"espeak-ng": package("espeak-ng"), "model": MODEL, "revision": REVISION})
        with tempfile.TemporaryDirectory(prefix="media-") as tmp:
            print(json.dumps({**asr(tmp), "version": versions}, ensure_ascii=False), flush=True)
    except Exception as error:
        raise SystemExit(diagnostic(stage, error)) from None


if __name__ == "__main__":
    main()
