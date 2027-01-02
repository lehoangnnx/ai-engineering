import json
from pathlib import Path
import tempfile
import unittest
from annotate import compare,labels
from decision import PRIMARY,EVENTS,classify,route
from verify_triage import gate,SPLITS


def reply(event):
    return {"model":PRIMARY,"done":True,"done_reason":"stop","prompt_eval_count":100,"eval_count":8,
            "message":{"content":json.dumps({"event":event})}}


class Policy(unittest.TestCase):
    def test_privilege(self):
        for code,event in EVENTS.items():
            actual=classify(PRIMARY,"fixture",lambda _:reply(code))
            self.assertEqual(actual["intent"]=="refund",code=="A")
            self.assertEqual(actual["support"]=="refund",code in ("A","B"))
            self.assertEqual(actual["event"],event)

    def test_invalid(self):
        for r in (reply("unknown"),dict(reply("A"),done_reason="length"),dict(reply("A"),model="other"),
                  dict(reply("A"),done=False),dict(reply("A"),prompt_eval_count=0),
                  dict(reply("A"),message={"content":'{"event":"A","approved":true}'})):
            with self.assertRaises(ValueError):
                classify(PRIMARY,"ticket",lambda _:r)
        with self.assertRaises(ValueError):
            route("unknown")

    def test_assist_never_promotes(self):
        from hybrid import combine
        for e in EVENTS.values():
            for topic in ("review","refund","delivery"):
                action,support=combine(e,topic)
                self.assertEqual(action,route(e))
                if topic=="refund":
                    self.assertEqual(support,"refund")
        with self.assertRaises(ValueError):
            combine("procedure","pay")

    def test_gate(self):
        good={s:[(str(i),"refund","request") for i in range(32)] for s in SPLITS}
        self.assertEqual(gate(good),"eligible_for_human_review")
        self.assertEqual(gate({}),"incomplete")
        for s in SPLITS:
            self.assertEqual(gate({**good,s:good[s][:31]}),"incomplete")
            for gold,event,decision in [("review","request","block"),("refund","procedure","review")]:
                self.assertEqual(gate({**good,s:[("0",gold,event)]+good[s][1:]}),decision)

    def test_packet_integrity(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"a",Path(td)/"b"
            source={"1":"t"}
            a.write_text('[{"key":"1","text":"t","event":"procedure"}]')
            b.write_text('[{"key":"1","text":"t","event":"request"}]')
            self.assertEqual(compare(source,a,b),["1"])
            with self.assertRaises(ValueError):
                compare(source,a,a)
            with self.assertRaises(ValueError):
                labels({"1":"changed"},b)


if __name__=="__main__":
    unittest.main()
