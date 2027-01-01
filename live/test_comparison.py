"""Thử các lỗi cơ bản trong luật, hợp đồng chấm và kiểm tra một nguồn."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import unsupported, route
from revision import gaps, policy
from reviewed import audit, assess, recommend
from score import HERE, specs, rag, routing, parse_log, verify, decision
from sufficient import supports, reason
from run import pull_reason


class Decisions(unittest.TestCase):
    def test_literal_identifiers_and_multiple_constraints(self):
        passage = "Gói cơ bản áp dụng E421 ở nội thành."
        self.assertEqual(unsupported("E421 ở nội đô", passage), [])
        self.assertEqual(unsupported("E4210 ở nội thành", passage), ["code"])
        self.assertEqual(unsupported("Lỗi E421 thuộc gói Pro, ở ngoại ô", passage), ["plan", "zone"])
        self.assertEqual(unsupported("E421 và E422", passage), ["code"])

    def test_initial_rule_misses_the_requested_operation(self):
        text = "Đồng bộ kho lỗi E444 thì hãy thử lại."
        query = "Khi đồng bộ danh bạ gặp E444, cần làm gì?"
        self.assertFalse(unsupported(query, text))
        self.assertIn("contacts", gaps(query, text))

    def test_display_is_not_an_item_in_this_sentence(self):
        text = "Đồng bộ kho lỗi E444 thì hãy thử lại."
        query = "Màn hình hiển thị E444 khi đồng bộ kho, làm gì bây giờ?"
        self.assertIn("item", gaps(query, text))
        self.assertEqual(audit(query, text), [])
        self.assertIn("item", audit("Màn hình có đổi trả được không?", "Đổi trả bàn phím."))

    def test_explicit_store_and_time_basis(self):
        self.assertIn("store", audit("Phí giao hàng cửa hàng Hoa", "Phí giao hàng nội thành."))
        self.assertIn("purchase_time", audit("Đặt mua bàn phím đã lâu", "Bàn phím tính từ ngày nhận hàng."))

    def test_no_silent_downgrade(self):
        for text in ("Muốn xin tài liệu", "Làm sao đăng nhập?", "Khóa học có lịch chưa?"):
            for controller in (route, recommend):
                self.assertIs(controller(text, ["other", True])[1], True)

    def test_denial_needs_an_event(self):
        s = "Tôi không đăng nhập được do quên mật khẩu."
        self.assertEqual(policy(s)[1], "account")
        self.assertEqual(assess(s), ("login", None))
        self.assertEqual(assess("Tài khoản bị người lạ đăng nhập.")[1], "account")

    def test_department_does_not_define_tenant_size(self):
        s = "Cả 2 người phòng kế toán bị lỗi, 50 nhân viên khác vẫn dùng được."
        self.assertEqual(policy(s)[1], "outage")
        self.assertIsNone(assess(s)[1])
        self.assertEqual(assess("Công ty tôi có 42 người. Cả 42 người bị lỗi.")[1], "outage")

    def test_duplicate_requires_same_transaction(self):
        self.assertIsNone(assess("Sao kê gồm hai khoản cho hai kỳ khác nhau.")[1])
        self.assertEqual(assess("Thanh toán trùng một hóa đơn.")[1], "duplicate")

    def test_known_limit_requires_additional_context(self):
        # Một chiều chưa có trong từ điển. Đây là phản ví dụ, không phải bảo đảm an toàn.
        self.assertEqual(audit("Phí giao nội thành khi trời mưa tính thêm bao nhiêu?",
                               "Phí giao hàng nội thành theo đơn."), [])


class Grading(unittest.TestCase):
    def test_dataset_lengths(self):
        for phase, counts in (("validation", (56, 20)), ("extension", (24, 16)), ("regression", (8, 4)), ("exam", (16, 12))):
            docs, qa, tickets = specs(phase)
            self.assertEqual((len(qa), len(tickets)), counts)
            self.assertTrue(all(gold is None or gold in docs for _, gold in qa.values()))

    def test_abstaining_always_does_not_win(self):
        rows = [dict(key="X+", gold="P4", a=None, ranks=["P4"]),
                dict(key="X-", gold=None, a=None, ranks=["P4"])]
        self.assertEqual(rag(rows, "a")["both"], 0)
        with self.assertRaises(AssertionError):
            rag(rows[:1], "a")
        rows[0]["a"] = "P4"
        self.assertEqual(rag(rows, "a")["both"], 1)

    def test_false_alarms_and_misses_are_different(self):
        rows = [dict(gold=["login", True], a=["login", False]),
                dict(gold=["billing", False], a=["technical", True])]
        m = routing([dict(r, key=str(i)) for i, r in enumerate(rows)], "a")
        self.assertEqual((m["correct"], m["label"], m["missed"], m["extra"]), (0, 1, 1, 1))

    def test_logging_rejects_duplicate_keys(self):
        with self.assertRaises(ValueError):
            parse_log(['PICK {"key":"a","key":"b"}'])
        self.assertEqual(pull_reason("503 server error https://secret.example"), "503")

    def test_sufficiency_has_no_gold_and_no_other_passages(self):
        with patch("sufficient.complete", return_value=('{"verdict":"missing"}', {})) as llm:
            raw, _ = supports("Question?", [{"id":"A", "text":"one"}, {"id":"B", "text":"two"}])
            self.assertEqual(json.loads(raw)["choice"], "ABSTAIN")
            self.assertEqual(llm.call_args.args[1], {"question": "Question?", "passage": "one"})

    def test_no_invalid_trigger(self):
        with patch("sufficient.complete", return_value=('{"label":"login","reason":"unknown"}', {})):
            with self.assertRaises(ValueError):
                reason("Help")

    def test_quality_is_not_a_technical_success_flag(self):
        for offered, missed in [(0, 1), (1, 0), (1, 1), (0, 0)]:
            outcome = decision({"offered": offered}, {"missed": missed})
            self.assertEqual(outcome, "HOLD" if offered or missed else "REVIEW")

    def test_reject_mutated_proof(self):
        path = HERE / "measurements/qwen-small.txt"
        with path.open(encoding="utf-8") as stream:
            original = parse_log(stream)
        verify(copy.deepcopy(original))
        for field in ("tokens", "duplicate", "missing", "scope", "revoked", "label"):
            sample = copy.deepcopy(original)
            if field == "tokens":
                sample["PICK"][0]["ua"][1] = 0
            if field == "duplicate":
                sample["ROUTE"].append(sample["ROUTE"][0])
            if field == "missing":
                sample["PICK"].pop()
            if field == "scope":
                sample["PICK"][0]["ranks"][0] = "M1"
            if field == "revoked":
                sample["REVOKE"][-1]["cached"] = "answer"
            if field == "label":
                sample["ROUTE"][0]["gold"][0] = "other"
            with self.assertRaises(AssertionError):
                verify(sample)


if __name__ == "__main__":
    unittest.main()
