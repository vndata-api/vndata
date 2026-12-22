"""Kiểm thử SDK với máy chủ giả (httpx.MockTransport). Chạy: python -m unittest discover -s tests"""

import json
import sys
import unittest
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vndata import Client, Market, VndataError  # noqa: E402
from vndata.market import _start_from_length  # noqa: E402

BARS = {
    "data": [
        {"time": "2026-11-27T00:00:00Z", "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10.0},
        {"time": "2026-11-28T00:00:00Z", "open": 1.5, "high": 2.5, "low": 1.0, "close": 2.0, "volume": 20.0},
        {"time": "2026-11-29T00:00:00Z", "open": 2.0, "high": 3.0, "low": 1.5, "close": 2.5, "volume": 30.0},
    ],
    "provenance": {"source": "binance", "rule": "market.crypto.*", "route": "market.crypto.ohlcv", "fetched_at": "2026-12-02T00:00:00Z"},
}


def make_client(handler):
    return Client("http://test", api_key="vnd_test_secret", transport=httpx.MockTransport(handler))


class SdkTest(unittest.TestCase):
    def test_ohlcv_dataframe_and_provenance(self):
        seen = {}

        def handler(req: httpx.Request):
            seen["url"] = str(req.url)
            seen["auth"] = req.headers["authorization"]
            return httpx.Response(200, json=BARS)

        df = Market(client=make_client(handler)).crypto("btcusdt").ohlcv(start="2026-11", end="2026-12-01")
        self.assertEqual(seen["auth"], "Bearer vnd_test_secret")
        self.assertIn("/v1/market/crypto/BTCUSDT/ohlcv", seen["url"])
        self.assertIn("start=2026-11-01", seen["url"])
        self.assertEqual(list(df.columns), ["time", "open", "high", "low", "close", "volume"])
        self.assertEqual(df.attrs["source"], "binance")
        self.assertEqual(str(df["time"].dt.tz), "UTC")

    def test_explicit_source_and_count_back(self):
        def handler(req):
            self.assertEqual(req.url.params["source"], "ssi")
            return httpx.Response(200, json=BARS)

        df = Market("ssi", client=make_client(handler)).equity("FPT").ohlcv(length=2)
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].tolist(), [2.0, 2.5])

    def test_paid_plan_data(self):
        seen = []

        def handler(req):
            seen.append(req.url)
            if req.url.path.endswith("/ohlcv"):
                return httpx.Response(200, json=BARS)
            return httpx.Response(200, json={"data": [{"time": "2026-12-22T13:30:00.000Z", "title": "CPI"}], "has_more": True})

        c = make_client(handler)
        Market(client=c).world("comex:gc1!").ohlcv(length="1Y", interval="1W")
        self.assertEqual(seen[-1].path, "/v1/market/global/COMEX:GC1!/ohlcv")
        df = c.calendar(country="US,VN", importance=2)
        self.assertEqual(dict(seen[-1].params), {"country": "US,VN", "importance": "2"})
        self.assertEqual(str(df["time"].dt.tz), "UTC")
        self.assertTrue(df.attrs["has_more"])
        c.quotes("NASDAQ:AAPL", "FX:EURUSD")
        self.assertEqual(seen[-1].params["symbols"], "NASDAQ:AAPL,FX:EURUSD")
        self.assertEqual(c.options("SPX", limit=1)["data"][0]["title"], "CPI")
        self.assertEqual(seen[-1].path, "/v1/global/options/spx/chain")
        c.macro("us_dgs10")
        self.assertEqual(dict(seen[-1].params), {"series": "us_dgs10"})

    def test_errors_carry_code_and_hint(self):
        def handler(req):
            return httpx.Response(400, json={"error": {"code": "VNDATA_INPUT_SOURCE", "message": "chưa có quy tắc", "hint": "Truyền ?source="}})

        with self.assertRaises(VndataError) as cm:
            Market(client=make_client(handler)).equity("FPT").ohlcv()
        self.assertEqual(cm.exception.code, "VNDATA_INPUT_SOURCE")
        self.assertEqual(cm.exception.status, 400)
        self.assertIn("Cách sửa", str(cm.exception))

    def test_backtest_body(self):
        def handler(req):
            body = json.loads(req.content)
            self.assertEqual(body["strategy"], {"type": "rsi", "period": 14})
            self.assertEqual(body["asset"], "crypto")
            return httpx.Response(200, json={"strategy": "RSI", "bars": 3, "result": {"metrics": {}}, "provenance": BARS["provenance"]})

        r = Market(client=make_client(handler)).crypto("BTCUSDT").backtest({"type": "rsi", "period": 14})
        self.assertEqual(r["strategy"], "RSI")

    def test_length_conversion(self):
        self.assertEqual(_start_from_length("10d", "1D", "2026-12-01"), "2026-11-21")
        self.assertEqual(_start_from_length("3M", "1D", "2026-12-01"), "2026-09-01")
        self.assertEqual(_start_from_length("1Y", "1D", "2026-12-01"), "2025-12-01")
        self.assertEqual(_start_from_length("1M", "1D", "2026-03-31"), "2026-02-28")
        self.assertEqual(_start_from_length("2W", "1D", "2026-12-01"), "2026-11-17")
        with self.assertRaises(VndataError):
            _start_from_length("abc", "1D", None)

    def test_missing_key(self):
        import os

        old = os.environ.pop("VNDATA_API_KEY", None)
        try:
            with self.assertRaises(VndataError):
                Client("http://test")
        finally:
            if old:
                os.environ["VNDATA_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()
