# vndata — SDK Python cho vndata-api

Truy xuất dữ liệu chứng khoán Việt Nam từ máy chủ **vndata-api** (self-hosted) bằng vài dòng Python ngắn gọn.

```bash
pip install vndata[pandas]          # khi đã phát hành lên PyPI
pip install "vndata[pandas] @ https://github.com/vndata-api/vndata/archive/refs/heads/main.zip#subdirectory=python"   # từ GitHub (không cần cài Git)
```

```python
import os
os.environ["VNDATA_URL"] = "http://127.0.0.1:8080"     # máy chủ vndata-api của bạn
os.environ["VNDATA_API_KEY"] = "vnd_..."               # tạo ở trang quản lý → Người dùng & API key

from vndata import Market

m = Market()                                  # máy chủ tự chọn nguồn theo quy tắc (có dự phòng)
df = m.crypto("BTCUSDT").ohlcv(length="3M")   # 3 tháng gần nhất, khung 1D
df = m.equity("FPT").ohlcv(start="2026-10-01", end="2026-10-30", interval="1D")
df = Market("ssi").index("VNINDEX").ohlcv(length=100)   # ép nguồn ssi, 100 nến gần nhất

df.attrs["source"]          # nguồn đã trả dữ liệu
df.attrs["source_skipped"]  # nguồn bị bỏ qua và lý do

r = m.crypto("BTCUSDT").backtest({"type": "rsi", "period": 14, "oversold": 30, "overbought": 70})
r["result"]["metrics"]["total_return_pct"]
```

**Dữ liệu của gói trả phí** (Hàng hoá, CP Mỹ, Chỉ số, Forex, Polymarket, Memecoins, Vĩ mô, Trái phiếu, lịch kinh tế). Tạo khoá API dữ liệu (`vdk_…`) ở
[trang tài khoản](https://vndatahub.com/tai-khoan), dán một lần vào trang quản lý → **Nguồn dữ liệu**, rồi:

```python
from vndata import Client, Market

m.world("NASDAQ:AAPL").ohlcv(length="1Y")          # Apple
m.world("COMEX:GC1!").ohlcv(length="3M", interval="4H")   # vàng
c = Client()
c.symbols("euro", group="forex")                   # tìm mã
c.quotes("FX:EURUSD", "SP:SPX")                    # giá mới nhất
c.macro("us_dgs10", start="2020-01-01")            # lợi suất trái phiếu Mỹ 10 năm
c.calendar(country="US,VN", importance=2)          # lịch kinh tế
c.data_usage()                                     # hạn mức còn lại
```

- Cột trả về: `time` (UTC), `open`, `high`, `low`, `close`, `volume`. Giá cổ phiếu tính bằng VND.
- `interval`: `1m 5m 15m 30m 1H 4H 1D 1W 1M` (m = phút, M = tháng).
- `length`: số nến (`100`, `"100b"`) hoặc khoảng thời gian (`"10d"`, `"2W"`, `"3M"`, `"1Y"`).
- Chiến lược backtest: `buy_and_hold`, `sma_cross`, `ema_cross`, `rsi`, `breakout`, `macd`, `bollinger`,
  `supertrend`, `stochastic`, `adx_trend`, `ema_rsi`, `macd_rsi`, `combo`.
- Lỗi ném `VndataError` với `code` ổn định (`VNDATA_*`) và `hint` hướng dẫn cách sửa.
- Không cài pandas: `ohlcv()` trả danh sách dict.

Kiểm thử: `python -m unittest discover -s tests`

Giấy phép: MIT.
