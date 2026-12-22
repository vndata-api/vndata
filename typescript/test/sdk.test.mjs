// Kiểm thử SDK với fetch giả. Chạy: npm test
import test from "node:test";
import assert from "node:assert/strict";
import { Vndata, VndataError } from "../dist/index.js";

const BARS = {
  data: [{ time: "2026-11-27T00:00:00Z", open: 1, high: 2, low: 0.5, close: 1.5, volume: 10 }],
  provenance: { source: "binance", rule: "market.crypto.*", route: "market.crypto.ohlcv", fetched_at: "2026-12-02T00:00:00Z" },
};

function fakeFetch(handler) {
  const calls = [];
  const f = async (url, init) => {
    calls.push({ url, init });
    const { status, body } = handler(url, init);
    return new Response(body === undefined ? null : JSON.stringify(body), { status });
  };
  return { f, calls };
}

test("ohlcv gửi đúng URL, header và trả provenance", async () => {
  const { f, calls } = fakeFetch(() => ({ status: 200, body: BARS }));
  const vn = new Vndata({ baseUrl: "http://x/", apiKey: "vnd_a_b", fetch: f });
  const r = await vn.ohlcv({ asset: "crypto", symbol: "btcusdt", start: "2026-11-01" });
  assert.equal(r.provenance.source, "binance");
  assert.match(calls[0].url, /^http:\/\/x\/v1\/market\/crypto\/BTCUSDT\/ohlcv\?interval=1D&start=2026-11-01$/);
  assert.equal(calls[0].init.headers.Authorization, "Bearer vnd_a_b");
});

test("lỗi mang mã và gợi ý", async () => {
  const { f } = fakeFetch(() => ({ status: 400, body: { error: { code: "VNDATA_INPUT_SOURCE", message: "chưa có quy tắc", hint: "Truyền ?source=" } } }));
  const vn = new Vndata({ apiKey: "k", fetch: f });
  await assert.rejects(vn.ohlcv({ symbol: "FPT" }), (e) => e instanceof VndataError && e.code === "VNDATA_INPUT_SOURCE" && e.status === 400 && e.message.includes("Cách sửa"));
});

test("backtest mặc định asset=stock và giữ chiến lược", async () => {
  const { f, calls } = fakeFetch(() => ({ status: 200, body: { strategy: "RSI", bars: 1, result: {}, provenance: BARS.provenance } }));
  const vn = new Vndata({ apiKey: "k", fetch: f });
  await vn.backtest({ symbol: "FPT", strategy: { type: "rsi", period: 14 } });
  const body = JSON.parse(calls[0].init.body);
  assert.equal(body.asset, "stock");
  assert.deepEqual(body.strategy, { type: "rsi", period: 14 });
});

test("mcpTool gói JSON-RPC và đọc kết quả", async () => {
  const { f, calls } = fakeFetch(() => ({ status: 200, body: { jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text: "trần 46500" }], isError: false } } }));
  const vn = new Vndata({ apiKey: "k", fetch: f });
  const r = await vn.mcpTool("vn_market_rules", { exchange: "HOSE", reference_price: 43500 });
  assert.equal(r.text, "trần 46500");
  assert.equal(JSON.parse(calls[0].init.body).method, "tools/call");
});

test("dữ liệu gói trả phí gọi đúng đường dẫn", async () => {
  const { f, calls } = fakeFetch(() => ({ status: 200, body: { data: [], missing: [] } }));
  const vn = new Vndata({ baseUrl: "http://x", apiKey: "k", fetch: f });
  await vn.ohlcv({ asset: "global", symbol: "comex:gc1!" });
  assert.match(calls[0].url, /\/v1\/market\/global\/COMEX%3AGC1!\/ohlcv/);
  await vn.quotes(["NASDAQ:AAPL", "FX:EURUSD"]);
  assert.equal(new URL(calls[1].url).searchParams.get("symbols"), "NASDAQ:AAPL,FX:EURUSD");
  await vn.calendar({ country: "US", importance: 0 });
  assert.equal(new URL(calls[2].url).search, "?country=US&importance=0");
  await vn.options("SPX", "gex", { limit: 5 });
  assert.equal(calls[3].url, "http://x/v1/global/options/spx/gex?limit=5");
});

test("thiếu API key báo lỗi ngay", () => {
  const old = process.env.VNDATA_API_KEY;
  delete process.env.VNDATA_API_KEY;
  try {
    assert.throws(() => new Vndata({}), VndataError);
  } finally {
    if (old) process.env.VNDATA_API_KEY = old;
  }
});
