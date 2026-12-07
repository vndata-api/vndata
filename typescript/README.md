# @vndata/sdk — SDK TypeScript/JavaScript cho vndata-api

Không phụ thuộc thư viện ngoài (dùng `fetch`), chạy trên Node ≥ 18, Deno, Bun và trình duyệt. Kiểu dữ liệu sinh tự động từ đặc tả OpenAPI của máy chủ.

```ts
import { Vndata, VndataError } from "@vndata/sdk";

const vn = new Vndata({ baseUrl: "http://127.0.0.1:8080", apiKey: "vnd_..." }); // hoặc VNDATA_URL / VNDATA_API_KEY

const { data, provenance } = await vn.ohlcv({ asset: "crypto", symbol: "BTCUSDT", interval: "1D", start: "2026-01-01" });
console.log(provenance.source, data.at(-1)?.close);

const bt = await vn.backtest({ asset: "crypto", symbol: "BTCUSDT", strategy: { type: "macd", fast: 12, slow: 26, signal: 9 } });
console.log(bt.result.metrics.total_return_pct);

// Gọi công cụ MCP qua HTTP — tiện cho agent "code mode".
const rules = await vn.mcpTool("vn_market_rules", { exchange: "HOSE", reference_price: 43500 });

try {
  await vn.ohlcv({ symbol: "FPT" });
} catch (e) {
  if (e instanceof VndataError) console.log(e.code, e.hint); // mã ổn định VNDATA_* + cách sửa
}
```

Phát triển:

```bash
npm install
npm run gen     # sinh lại src/schema.d.ts từ máy chủ đang chạy (VNDATA_URL)
npm test
```

Giấy phép: MIT.
