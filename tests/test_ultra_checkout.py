"""Offline regression tests; no real billing or Android interaction."""
import io
import unittest
from contextlib import redirect_stdout
from ultra_checkout import ULTRA, run, parse_scan, approval_digest, LAUNCHED, CHANGED

def offer(micros=199990000, token="PRIVATE", currency="USD"):
    return {"product": ULTRA, "id": "monthly", "token": token,
            "phases": [{"micros": micros, "formatted": "$199.99", "currency": currency, "period": "P1M"}]}

class Bridge:
    def __init__(self, rows, code=0):
        self.rows, self.code, self.launched = rows, code, []
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def query(self, products):
        assert products == [ULTRA]
        return self.rows
    def launch(self, message):
        self.launched.append(message)
        return {"code": self.code}

def invoke(bridge, **kwargs):
    with redirect_stdout(io.StringIO()) as out:
        code = run("emulator-5554", "tester@example.com", bridge_factory=lambda *_: bridge, **kwargs)
    return code, out.getvalue()

class UltraCheckoutTests(unittest.TestCase):
    def test_scan_and_approval(self):
        bridge = Bridge([offer()])
        code, output = invoke(bridge)
        self.assertEqual(code, 0)
        self.assertNotIn("PRIVATE", output)
        self.assertEqual(bridge.launched, [])
        rows = parse_scan(output)
        self.assertIsNotNone(rows)
        code, output = invoke(bridge, approved=approval_digest(rows))
        self.assertEqual(code, 0)
        self.assertIn(LAUNCHED, output)
        self.assertEqual(bridge.launched[0]["expectedProducts"], [ULTRA])

    def test_price_change_refuses_checkout(self):
        _, output = invoke(Bridge([offer()]))
        bridge = Bridge([offer(299990000)])
        code, output = invoke(bridge, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 2)
        self.assertIn(CHANGED, output)
        self.assertEqual(bridge.launched, [])

    def test_invalid_and_ambiguous_price(self):
        for rows in ([], [offer(0)], [offer(), offer()], [offer(currency="")]):
            bridge = Bridge(rows)
            self.assertEqual(invoke(bridge)[0], 1)
            self.assertEqual(bridge.launched, [])

    def test_failed_launch_not_reported_success(self):
        _, output = invoke(Bridge([offer()]))
        bridge = Bridge([offer()], code=6)
        code, output = invoke(bridge, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 1)
        self.assertNotIn(LAUNCHED, output)
