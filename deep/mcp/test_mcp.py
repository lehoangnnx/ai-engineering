import json
import unittest
from demo import NS, call, examples, exchange, match, request
from server import dispatch


class WireTests(unittest.TestCase):
    def test_process(self):
        replies = exchange(examples())
        self.assertIn("tools", replies[1]["result"]["capabilities"])
        self.assertEqual(len(replies[2]["result"]["tools"]), 1)
        self.assertEqual(replies[3]["result"]["structuredContent"]["state"], "sent")
        self.assertEqual(replies[4]["result"]["structuredContent"], {"status": "not_found"})
        self.assertIs(replies[5]["result"]["isError"], True)
        self.assertEqual(replies[6]["error"]["code"], -32602)
        self.assertEqual(replies[7]["error"]["code"], -32022)
        self.assertEqual(replies[7]["error"]["data"]["supported"], ["2026-07-28"])

    def test_missing_and_foreign_same_body(self):
        q = call(1, order_id="ORD-8")
        del q["params"]["_meta"][NS + "clientInfo"]
        self.assertEqual(dispatch(q), dispatch(call(1, order_id="ORD-90")))
        q["params"]["_meta"][NS + "clientInfo"] = {"name": "may", "version": "1"}
        self.assertEqual(dispatch(q), dispatch(call(1, order_id="ORD-90")))

    def test_schema_and_error_boundaries(self):
        for args in ({}, {"order_id": True}, {"order_id": "ORD-7 "}, {"order_id": "ORD-"},
                     {"order_id": "ORD-7", "tenant": "may"}):
            self.assertTrue(dispatch(call(2, **args))["result"]["isError"])
        self.assertEqual(dispatch(request(3, "tools/call", name="pay"))["error"]["code"], -32602)
        self.assertEqual(dispatch(request(3, "pay"))["error"]["code"], -32601)
        self.assertEqual(dispatch(request(3, "tools/call", name="lookup_order",
                                          arguments=[]))["error"]["code"], -32602)

    def test_each_request_independent(self):
        first = request("1", "server/discover")
        good = call(1, order_id="ORD-7")
        bad = call(2, order_id="ORD-7")
        del bad["params"]["_meta"]
        replies = exchange([first, good, bad])
        self.assertIn("result", replies["1"])
        self.assertEqual(replies[2]["error"]["code"], -32602)
        r = replies[1]["result"]
        self.assertEqual(json.loads(r["content"][0]["text"]), r["structuredContent"])

    def test_routing(self):
        q = [call(1, order_id="ORD-7"), call(2, order_id="ORD-8")]
        a, b = map(dispatch, q)
        self.assertEqual(match(q, [b, a])[1], a)
        for bad in ([a, a], [a], [dict(a, id=True), b], [a, dict(b, error={})],
                    [dict(a, result={"resultType": "unknown"}), b]):
            with self.assertRaises(ValueError):
                match(q, bad)
        with self.assertRaises(ValueError):
            match([q[0], q[0]], [a, b])

    def test_notification(self):
        note = {"jsonrpc": "2.0", "method": "notifications/cancelled",
                "params": {"requestId": 99}}
        self.assertEqual(exchange([note, request(2, "tools/list")]).keys(), {2})
        self.assertEqual(dispatch(request(2, "ping"))["error"]["code"], -32601)
