"""Thử tính độc lập của đầu vào và kiểm tra bằng chứng, không cần Docker."""
from copy import deepcopy
import json
import subprocess
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import counterfactual
from general import route_ticket, select_source
from joint import ACTIONS
from study_report import agreement, DIR, check, load, changes, original
from study_spec import items
from models import complete

PASSAGES = [{"id": "D38", "version": 2, "text": "Nhận đơn đến thứ tư."}]
COST = {"in": 45, "out": 18, "ms": 11}


class Transfer(unittest.TestCase):
    def test_blank_or_duplicate_sources_do_not_reach_model(self):
        with patch("sufficient.complete") as fake:
            for passages in ([], PASSAGES * 2):
                with self.assertRaises(ValueError):
                    select_source("Khi nào?", passages)
            fake.assert_not_called()

    def test_source_alone_is_not_a_decision(self):
        for coverage in ("missing", "different", "direct"):
            verdict = json.dumps(dict(best="D38", coverage=coverage))
            with patch("sufficient.complete", return_value=(verdict, COST)) as fake:
                value, info = select_source("Khi nào?", PASSAGES)
                self.assertEqual(info["coverage"], coverage)
                self.assertEqual(json.loads(value)["choice"], "D38" if coverage == "direct" else "ABSTAIN")
                self.assertEqual(fake.call_args.args[1], {"question": "Khi nào?", "passages": PASSAGES})

    def test_unknown_id_invalid_enum_and_duplicate_key(self):
        for invalid in ('{"best":"D42","coverage":"direct"}', '{"best":"D38","coverage":"maybe"}',
                        '{"best":"D38","best":"D38","coverage":"direct"}'):
            with patch("sufficient.complete", return_value=(invalid, COST)):
                with self.assertRaises(ValueError):
                    select_source("Khi nào?", PASSAGES)

    def test_topic_alone_does_not_force_escalation(self):
        for event, expected in [("none", False), ("takeover", True)]:
            with patch("sufficient.complete", return_value=(json.dumps(dict(event=event, label="login")), COST)) as call:
                pred, _, _ = route_ticket("Tôi cần hỗ trợ")
                self.assertIs(pred[1], expected)
                self.assertEqual(call.call_args.args[1], {"ticket": "Tôi cần hỗ trợ"})

    def test_no_label_into_model_and_no_exact_repeats(self):
        words = []
        for batch in ("cl", "xk", "yn", "zd", "mt"):
            _, qs, ts = items(batch)
            words.extend(text.strip().casefold() for text, _ in [*qs.values(), *ts.values()])
            self.assertTrue(all(len(q) <= 280 for q, _ in qs.values()))
            if batch in ("yn", "zd", "mt"):
                self.assertEqual(sum(t[1][1] for t in ts.values()), 6)
                self.assertEqual(len(set(g for _, g in qs.values() if g)), 8)
        self.assertEqual(len(set(words)), len(words))

    def test_counterfactual_decodes_vietnamese_fields(self):
        for value, choice in (("đủ căn cứ", "D38"), ("thiếu căn cứ", "ABSTAIN")):
            verdict = json.dumps({"ma_nguon": "D38", "ket_luan": value})
            with patch("sufficient.complete", return_value=(verdict, COST)):
                raw, info = counterfactual.select_source("Hạn nộp?", PASSAGES)
                self.assertEqual(json.loads(raw)["choice"], choice)
                self.assertEqual(info["best"], "D38")
        response = json.dumps({"nhom": "lỗi chức năng", "su_co": "lỗi toàn tổ chức"})
        with patch("sufficient.complete", return_value=(response, COST)):
            pred, event, _ = counterfactual.route_ticket("Hỗ trợ")
            self.assertEqual((pred, event), (["technical", True], "organization"))

    def test_joint_can_return_only_catalogued_actions(self):
        import joint
        for key, (label, event) in ACTIONS.items():
            with patch("sufficient.complete", return_value=(json.dumps({"ma": key}), COST)):
                pred, why, _ = joint.route_ticket("Tin nhắn thử")
                self.assertEqual((pred, why), ([label, event != "none"], event))
        with patch("sufficient.complete", return_value=('{"ma":"skip"}', COST)):
            with self.assertRaises(ValueError):
                joint.route_ticket("Dùng mã ngoài danh mục")

    def test_joint_sees_only_first_passage(self):
        import joint
        docs = PASSAGES + [dict(id="D39", text="Khác", version=1)]
        with patch("sufficient.complete", return_value=('{"ma":"A"}', COST)) as fake:
            raw, _ = joint.select_source("Hạn nộp?", docs)
            self.assertEqual(json.loads(raw)["choice"], "D38")
            self.assertEqual(fake.call_args.args[1], {"trich_doan": docs[0]["text"], "cau_hoi": "Hạn nộp?"})

    def test_review_does_not_count_as_correct_abstention(self):
        logs = [{"QA": [dict(key="k", gold=None, pred=x, ranks=["a", "b"])]} for x in ("a", None, "a")]
        self.assertEqual(agreement(logs, "QA", 3), (1, ["k"], [], []))
        self.assertEqual(agreement(logs, "QA", 2), (1, [], ["k"], ["k"]))
        logs[0]["QA"][0]["ranks"].reverse()
        with self.assertRaises(AssertionError):
            agreement(logs, "QA", 2)

    def test_options_for_non_reasoning_models(self):
        for model, supports in (("qwen3.5:4b", True), ("gemma3:4b", False), ("qwen3:4b-instruct", False)):
            response = dict(done=True, done_reason="stop", eval_count=1, prompt_eval_count=7,
                            total_duration=2_000_000, model=model, message=dict(role="assistant", content="{}"))
            with patch("models.CHAT", model), patch("models.api", return_value=response) as fake:
                complete("test", {}, {})
                request = fake.call_args.args[1]
                self.assertEqual("think" in request, supports)
                self.assertFalse(request.get("think"))

    def test_seven_errors_have_a_fixed_definition(self):
        base = original()
        _, qs, ts = items("xk")
        data = {"QA": [], "CLASS": []}
        for name, group in (("QA", qs), ("CLASS", ts)):
            for key, (_, gold) in group.items():
                data[name].append(dict(key=key, gold=gold, pred=gold))
        fixed, left, new = changes(data, base)
        self.assertEqual(fixed, ["K04", "K09", "K11", "X02+", "X03-", "X05-", "X06-"])
        self.assertFalse(left or new)
        data["QA"][0]["pred"] = None
        self.assertEqual(changes(data, base)[2], ["X01+"])

    def test_study_modes_are_explicit(self):
        cli = [sys.executable, "-B", str(DIR.parent / "run.py")]
        for options, expected in [
            (["--specialists", "--batch", "mt"], 0),
            (["--study", "qwen3.5:4b", "--batch", "xk", "--policy", "I"], 0),
            (["--specialists", "--batch", "mt", "--policy", "E"], 2),
            (["--batch", "zd"], 2),
            (["--study", "qwen3.5:4b", "--batch", "xk"], 2),
        ]:
            proc = subprocess.run(cli + options, capture_output=True, text=True, timeout=12)
            self.assertEqual(proc.returncode, expected, proc.stderr)
            if expected == 0:
                self.assertIn("Chạy với --live", proc.stdout)

    def test_event_flag_cannot_be_substituted_into_raw_route(self):
        trace = load(DIR / "xk-e-qwen3-5-4b.txt")
        check(trace)
        trace["CLASS"][0]["proof"]["raw"][1] = 1
        with self.assertRaises(AssertionError):
            check(trace)

    def test_reject_missing_or_inconsistent_trace(self):
        log = load(DIR / "xk-g-qwen3-0-6b.txt")
        check(deepcopy(log))
        for field in ("answer", "evidence", "flag", "usage", "summary", "db", "partial", "revocation"):
            with self.subTest(field=field):
                trial = deepcopy(log)
                if field == "answer":
                    trial["QA"][0]["pred"] = "not-in-scope"
                elif field == "evidence":
                    trial["QA"][0]["proof"]["best"] = "not-in-scope"
                elif field == "flag":
                    trial["CLASS"][0]["pred"][1] = not trial["CLASS"][0]["pred"][1]
                elif field == "usage":
                    trial["CLASS"][0]["usage"][1] = 0
                elif field == "summary":
                    trial["STUDY_RESULT"][0]["ticket"]["total"] += 1
                elif field == "db":
                    trial["DATABASE"][0]["rls"] = False
                elif field == "partial":
                    trial["QA"].pop()
                else:
                    trial["REVOKE"][1]["cached"] = "answer"
                with self.assertRaises(AssertionError):
                    check(trial)


if __name__ == "__main__":
    unittest.main()
