/**
 * SDK TypeScript/JavaScript cho vndata-api. Không phụ thuộc thư viện ngoài (dùng `fetch`).
 * Kiểu dữ liệu sinh tự động từ `/v1/openapi.json` (`npm run gen`).
 *
 *   const vn = new Vndata({ baseUrl: "http://127.0.0.1:8080", apiKey: "vnd_..." });
 *   const { data, provenance } = await vn.ohlcv({ asset: "crypto", symbol: "BTCUSDT", interval: "1D" });
 */
import type { components } from "./schema";

type S = components["schemas"];
export type Bar = S["Bar"];
export type Provenance = S["Provenance"];
export type OhlcvResponse = S["OhlcvResponse"];
export type BacktestRequest = S["BacktestReq"];
export type BacktestResponse = S["BacktestResponse"];
export type StrategySpec = S["StrategySpec"];
export type SourcesResponse = S["SourcesResponse"];
export type Me = S["MeResponse"];
export type ApiKeyInfo = S["ApiKeyInfo"];
export type CreatedKey = S["CreatedKey"];
export type ErrorCode = S["ErrorCode"];
export type Interval = S["Interval"];
export type AssetType = S["AssetType"];

/** Lỗi từ vndata-api: mã ổn định `VNDATA_*` và gợi ý cách sửa. */
export class VndataError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public hint = "",
    public source?: string,
  ) {
    super(hint ? `${code}: ${message}\nCách sửa: ${hint}` : `${code}: ${message}`);
    this.name = "VndataError";
  }
}

export interface VndataOptions {
  /** Mặc định `http://127.0.0.1:8080` (hoặc biến môi trường VNDATA_URL trên Node). */
  baseUrl?: string;
  /** API key `vnd_...` (hoặc VNDATA_API_KEY trên Node). */
  apiKey?: string;
  /** Thay `fetch` (kiểm thử, môi trường đặc biệt). */
  fetch?: typeof fetch;
  timeoutMs?: number;
}

export interface OhlcvParams {
  asset?: AssetType | string;
  symbol: string;
  interval?: Interval | string;
  /** `YYYY-MM-DD` hoặc RFC 3339; mặc định 30 ngày trước `end`. */
  start?: string;
  end?: string;
  /** Ép dùng một nguồn (không dự phòng). */
  source?: string;
}

/** Trả về của các đường dẫn `/v1/global/*` (gói trả phí). */
export interface GlobalPage<T> {
  data: T[];
  has_more?: boolean;
}
/** Mã `SÀN:MÃ`. */
export interface GlobalSymbol {
  symbol: string;
  group: "commodity" | "us_stock" | "index" | "forex" | "polymarket" | "memecoin" | "macro" | "bond";
  name: string | null;
  category: string | null;
  exchange: string | null;
  market_hours: string | null;
  active: boolean;
}
export interface GlobalQuote {
  symbol: string;
  price: number | null;
  change_pct: number | null;
  volume: number | null;
  updated_at: string | null;
}
export interface DataPoint {
  time: string;
  value: number | null;
  detail?: unknown;
}
export interface CalendarEvent {
  time: string;
  country: string | null;
  currency: string | null;
  title: string | null;
  indicator: string | null;
  importance: number | null;
  period: string | null;
  actual: number | null;
  forecast: number | null;
  previous: number | null;
  unit: string | null;
  scale: string | null;
}
export interface RangeParams {
  start?: string;
  end?: string;
  limit?: number;
}

// Đọc biến môi trường trên Node mà không phụ thuộc kiểu của Node (SDK chạy được cả trên trình duyệt).
const env = (k: string): string | undefined =>
  (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.[k];

export class Vndata {
  readonly baseUrl: string;
  private readonly apiKey: string;
  private readonly f: typeof fetch;
  private readonly timeoutMs: number;

  constructor(opts: VndataOptions = {}) {
    this.baseUrl = (opts.baseUrl ?? env("VNDATA_URL") ?? "http://127.0.0.1:8080").replace(/\/+$/, "");
    const key = opts.apiKey ?? env("VNDATA_API_KEY");
    if (!key) throw new VndataError(0, "VNDATA_UNAUTHORIZED", "thiếu API key", "Truyền apiKey hoặc đặt biến môi trường VNDATA_API_KEY.");
    this.apiKey = key;
    this.f = opts.fetch ?? globalThis.fetch.bind(globalThis);
    this.timeoutMs = opts.timeoutMs ?? 60_000;
  }

  /** Gọi một endpoint bất kỳ của vndata-api. */
  async request<T>(method: string, path: string, body?: unknown, query?: Record<string, string | undefined>): Promise<T> {
    const url = new URL(this.baseUrl + path);
    for (const [k, v] of Object.entries(query ?? {})) if (v !== undefined && v !== "") url.searchParams.set(k, v);
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), this.timeoutMs);
    let res: Response;
    try {
      res = await this.f(url.toString(), {
        method,
        headers: { Authorization: `Bearer ${this.apiKey}`, ...(body !== undefined ? { "Content-Type": "application/json" } : {}) },
        body: body !== undefined ? JSON.stringify(body) : undefined,
        signal: ctrl.signal,
      });
    } catch (e) {
      throw new VndataError(0, "VNDATA_CONNECTION", `không kết nối được ${this.baseUrl}: ${String(e)}`, "Kiểm tra vndata-api đang chạy và baseUrl đúng.");
    } finally {
      clearTimeout(timer);
    }
    if (res.status === 204) return undefined as T;
    const text = await res.text();
    const data = text ? JSON.parse(text) : undefined;
    if (!res.ok) {
      const e = data?.error ?? {};
      throw new VndataError(res.status, e.code ?? `HTTP_${res.status}`, e.message ?? res.statusText, e.hint ?? "", e.source);
    }
    return data as T;
  }

  me(): Promise<Me> {
    return this.request("GET", "/v1/me");
  }

  sources(): Promise<SourcesResponse> {
    return this.request("GET", "/v1/sources");
  }

  /** Nến OHLCV kèm truy vết nguồn. */
  ohlcv(p: OhlcvParams): Promise<OhlcvResponse> {
    const asset = p.asset ?? "stock";
    return this.request("GET", `/v1/market/${encodeURIComponent(asset)}/${encodeURIComponent(p.symbol.toUpperCase())}/ohlcv`, undefined, {
      interval: p.interval ?? "1D",
      start: p.start,
      end: p.end,
      source: p.source,
    });
  }

  /** Backtest. Cổ phiếu Việt Nam theo luật sàn; Crypto và mã `SÀN:MÃ` có luật riêng. Ví dụ `{ symbol: "BTCUSDT", asset: "crypto", strategy: { type: "macd" } }`. */
  backtest(req: Omit<BacktestRequest, "asset"> & { asset?: string }): Promise<BacktestResponse> {
    return this.request("POST", "/v1/backtest", { asset: "stock", ...req });
  }

  // ---------- dữ liệu của gói trả phí ----------
  // Cần khoá API dữ liệu (vdk_…) đã lưu ở trang quản lý → Nguồn dữ liệu. Nến: ohlcv({ asset: "global", symbol: "NASDAQ:AAPL" }).

  private global<T>(path: string, query: Record<string, string | number | undefined> = {}): Promise<T> {
    const q = Object.fromEntries(Object.entries(query).map(([k, v]) => [k, v === undefined ? undefined : String(v)]));
    return this.request("GET", `/v1/global/${path}`, undefined, q);
  }

  /** Tìm mã `SÀN:MÃ`: Hàng hoá, CP Mỹ, Chỉ số, Forex, Polymarket, Memecoins, Vĩ mô, Trái phiếu. */
  symbols(p: { search?: string; group?: GlobalSymbol["group"]; limit?: number; offset?: number } = {}): Promise<GlobalPage<GlobalSymbol>> {
    return this.global("symbols", p);
  }

  /** Giá mới nhất, tối đa 200 mã mỗi lần. Polymarket: giá là xác suất 0–100 (%). */
  quotes(symbols: string[]): Promise<GlobalPage<GlobalQuote> & { missing: string[] }> {
    return this.global("quotes", { symbols: symbols.join(",") });
  }

  macroSeries(): Promise<GlobalPage<{ key: string; first: string; last: string }>> {
    return this.global("macro/series");
  }

  /** Một chuỗi vĩ mô, ví dụ `us_dgs10`. Bỏ `start` thì lấy các điểm mới nhất. */
  macro(series: string, p: RangeParams = {}): Promise<GlobalPage<DataPoint>> {
    return this.global("macro", { series, ...p });
  }

  /** Lịch kinh tế, mặc định từ bây giờ. `importance`: 0 thấp, 1 vừa, 2 cao. */
  calendar(p: RangeParams & { country?: string; importance?: number } = {}): Promise<GlobalPage<CalendarEvent>> {
    return this.global("calendar", { ...p });
  }

  /** Các tài sản có dữ liệu Options (gói Cao cấp). */
  optionsList(): Promise<GlobalPage<{ underlying: string; kind: string; first: string; last: string }>> {
    return this.global("options");
  }

  /** Options của một tài sản, ví dụ `spx`, `gld`, `btc` (gói Cao cấp). */
  options(underlying: string, kind: "chain" | "gex" | "flow" | "iv" = "chain", p: RangeParams = {}): Promise<GlobalPage<DataPoint>> {
    return this.global(`options/${encodeURIComponent(underlying.toLowerCase())}/${kind}`, { ...p });
  }

  /** Gói và hạn mức API dữ liệu còn lại. Không tốn lượt gọi. */
  dataUsage(): Promise<{ plan: string; used_today: number; left_today: number; left_this_minute: number }> {
    return this.global("usage");
  }

  listKeys(): Promise<ApiKeyInfo[]> {
    return this.request("GET", "/v1/keys");
  }

  createKey(name: string, opts: { scopes?: ("read" | "admin")[]; expiresInDays?: number } = {}): Promise<CreatedKey> {
    return this.request("POST", "/v1/keys", { name, scopes: opts.scopes ?? ["read"], expires_in_days: opts.expiresInDays });
  }

  revokeKey(id: number): Promise<void> {
    return this.request("DELETE", `/v1/keys/${id}`);
  }

  /** Gọi một công cụ MCP qua HTTP (hữu ích cho agent "code mode"). */
  async mcpTool(name: string, args: Record<string, unknown> = {}): Promise<{ text: string; structured?: unknown; isError: boolean }> {
    const r = await this.request<{ result?: { content: { text: string }[]; structuredContent?: unknown; isError: boolean }; error?: { code: number; message: string } }>(
      "POST",
      "/mcp",
      { jsonrpc: "2.0", id: Date.now(), method: "tools/call", params: { name, arguments: args } },
    );
    if (r.error) throw new VndataError(400, `MCP_${r.error.code}`, r.error.message);
    return { text: r.result?.content?.[0]?.text ?? "", structured: r.result?.structuredContent, isError: r.result?.isError ?? false };
  }
}

export default Vndata;
