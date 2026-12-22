# vndata — lấy dữ liệu chứng khoán Việt Nam chỉ bằng vài dòng lệnh

> Dành cho cả người mới: không cần biết lập trình trước. Làm theo từng bước bên dưới, khoảng 15 phút là bạn
> tự lấy được bảng giá đầu tiên trên máy tính của mình.

---

## 1. Đây là gì?

Hãy tưởng tượng:

- **vndata-api** là một **kho dữ liệu chứng khoán** chạy ngay trên máy tính của bạn. Kho này tự lấy giá cổ phiếu,
  chỉ số, tiền số… từ những nơi bạn cho phép (ví dụ tài khoản ở công ty chứng khoán của bạn), rồi sắp xếp gọn gàng.
- **Repo này (vndata)** là **chiếc điều khiển từ xa** cho kho đó. Bạn viết một dòng lệnh như
  *"cho tôi giá FPT 3 tháng gần nhất"* — chiếc điều khiển sẽ hỏi kho và mang kết quả về thành một bảng.

```
 Chương trình của bạn  ──hỏi──▶  vndata (repo này)  ──▶  vndata-api trên máy bạn  ──▶  nguồn dữ liệu
 (hoặc trợ lý AI)       ◀─bảng──                     ◀──                         ◀──  (công ty chứng khoán…)
```

Repo này **miễn phí và mở cho mọi người** (giấy phép MIT): ai cũng được xem, dùng, sửa.
Phần "kho" vndata-api là phần mềm riêng, có **gói Miễn phí** và các [gói trả phí](https://vndatahub.com/bang-gia), tải tại **[vndatahub.com](https://vndatahub.com)**.

## 2. Bạn cần chuẩn bị gì?

| Cần có | Để làm gì | Lấy ở đâu |
|---|---|---|
| Một máy tính (Windows, macOS hoặc Linux) | Chạy mọi thứ | Máy bạn đang dùng |
| **vndata-api** đang chạy | "Kho dữ liệu" | Cài bằng một dòng lệnh, xem ngay bên dưới |
| **Python** | Ngôn ngữ để viết vài dòng lệnh | Tải miễn phí tại [python.org/downloads](https://www.python.org/downloads/) — khi cài trên Windows, **nhớ tick ô "Add Python to PATH"** |
| **API key** | "Chìa khoá" để chiếc điều khiển được phép hỏi kho | Mở trang quản lý vndata-api → **Người dùng & API key** → **Tạo key** (chọn quyền *chỉ đọc*) |

**Cài vndata-api:** mở cửa sổ gõ lệnh (xem Bước 1 bên dưới), dán một dòng rồi bấm Enter.

Windows (PowerShell):

```powershell
irm https://vndatahub.com/install.ps1 | iex
```

macOS, Linux:

```bash
curl -fsSL https://vndatahub.com/install.sh | sh
```

Lệnh hỏi **token kích hoạt**: lấy ở [trang tài khoản](https://vndatahub.com/tai-khoan). Cài xong, mở cửa sổ mới, gõ
`vndata-api` rồi mở liên kết hiện ra để vào trang quản lý.
Muốn nhờ trợ lý AI cài giúp? Đưa cho nó link repo này: các bước nằm trong [`AGENTS.md`](AGENTS.md).

> 🔑 **API key giống mật khẩu.** Không gửi cho người khác, không dán vào nhóm chat hay ô chat của AI.

## 3. Chạy thử lần đầu — 5 bước

### Bước 1. Mở cửa sổ gõ lệnh (terminal)

- **Windows:** bấm phím ⊞ Windows, gõ `PowerShell`, bấm Enter.
- **macOS:** mở **Terminal** (tìm bằng Spotlight: ⌘ + Space, gõ `Terminal`).

Một cửa sổ chữ hiện ra — đây là nơi bạn gõ lệnh. Gõ xong mỗi dòng thì bấm **Enter**.

### Bước 2. Cài vndata

Chép dòng sau, dán vào cửa sổ vừa mở, bấm Enter:

```bash
pip install "vndata[pandas] @ https://github.com/vndata-api/vndata/archive/refs/heads/main.zip#subdirectory=python"
```

Đợi đến khi thấy dòng `Successfully installed ...` là xong.
(Nếu báo `pip` không tồn tại, cài lại Python và nhớ tick **"Add Python to PATH"**.)

### Bước 3. Cho vndata biết kho ở đâu và chìa khoá là gì

**Windows (PowerShell)** — thay `vnd_...` bằng API key của bạn:

```powershell
$env:VNDATA_URL = "http://127.0.0.1:8080"
$env:VNDATA_API_KEY = "vnd_..."
```

**macOS / Linux:**

```bash
export VNDATA_URL="http://127.0.0.1:8080"
export VNDATA_API_KEY="vnd_..."
```

`http://127.0.0.1:8080` nghĩa là "kho nằm ngay trên máy này". Hai dòng trên chỉ có tác dụng trong cửa sổ đang mở —
mở cửa sổ mới thì gõ lại.

### Bước 4. Viết chương trình đầu tiên

Mở **Notepad** (hoặc bất kỳ trình soạn thảo nào), dán đoạn sau và lưu thành file **`thu.py`**:

```python
from vndata import Market

# Lấy giá Bitcoin theo ngày trong 3 tháng gần nhất
bang = Market().crypto("BTCUSDT").ohlcv(length="3M")

print(bang.tail())                       # in 5 dòng cuối của bảng
print("Lấy từ nguồn:", bang.attrs["source"])
```

> Dòng bắt đầu bằng `#` là **ghi chú** cho người đọc — máy tính bỏ qua.

### Bước 5. Chạy

Trong cửa sổ terminal, đi tới thư mục chứa file rồi chạy (ví dụ file nằm ở thư mục Tải về):

```bash
cd Downloads
python thu.py
```

Bạn sẽ thấy một bảng giống thế này (số liệu dưới đây chỉ để minh hoạ) — **chúc mừng, bạn vừa tự lấy dữ liệu thị trường!**

```
                       time     open     high      low    close    volume
85 2026-12-03 00:00:00+00:00  97210.5  98850.0  96400.1  98120.3  21345.6
86 2026-12-04 00:00:00+00:00  98120.3  99500.0  97800.0  99010.8  19876.2
...
Lấy từ nguồn: binance
```

## 4. Đọc bảng kết quả thế nào?

Mỗi dòng là **một phiên** (ở đây là một ngày), gọi là một **"cây nến"**:

| Cột | Nghĩa |
|---|---|
| `time` | Phiên của ngày nào (giờ quốc tế UTC) |
| `open` | Giá **mở cửa** — giá đầu phiên |
| `high` | Giá **cao nhất** trong phiên |
| `low` | Giá **thấp nhất** trong phiên |
| `close` | Giá **đóng cửa** — giá cuối phiên |
| `volume` | **Khối lượng** — đã mua bán bao nhiêu |

Giá cổ phiếu Việt Nam tính bằng **đồng (VND)**.

## 5. Thử thêm

**Đổi sang cổ phiếu Việt Nam** (cần nối khoá Open API của công ty chứng khoán bạn dùng trong trang quản lý →
**Nguồn dữ liệu**):

```python
bang = Market().equity("FPT").ohlcv(length="3M")        # cổ phiếu FPT
bang = Market().index("VNINDEX").ohlcv(length=100)       # chỉ số VN-Index, 100 phiên gần nhất
```

**Hàng hoá, CP Mỹ, Chỉ số, Forex, Polymarket, Memecoins, Vĩ mô, Trái phiếu, lịch kinh tế** (cần gói trả phí: tạo khoá API dữ liệu ở
[trang tài khoản](https://vndatahub.com/tai-khoan), dán vào trang quản lý → **Nguồn dữ liệu**):

```python
bang = Market().world("NASDAQ:AAPL").ohlcv(length="1Y")   # Apple
bang = Market().world("COMEX:GC1!").ohlcv(length="3M")    # vàng
```

**Đổi khoảng thời gian:**

| Viết | Nghĩa |
|---|---|
| `length="10d"` | 10 ngày gần nhất |
| `length="2W"` | 2 tuần |
| `length="3M"` | 3 tháng |
| `length="1Y"` | 1 năm |
| `length=100` | 100 phiên gần nhất |
| `interval="1H"` | Mỗi cây nến là 1 giờ (mặc định `1D` = 1 ngày) |

**"Chơi lại quá khứ" (backtest)** — thử xem một cách mua bán nếu áp dụng trong quá khứ thì lời hay lỗ:

```python
kq = Market().crypto("BTCUSDT").backtest({"type": "sma_cross", "fast": 20, "slow": 50})
print("Lời/lỗ:", kq["result"]["metrics"]["total_return_pct"], "%")
```

Ở đây cách mua bán là *"mua khi đường giá trung bình 20 phiên cắt lên trên đường 50 phiên, bán khi cắt xuống"*.
Các cách có sẵn: `buy_and_hold`, `sma_cross`, `ema_cross`, `rsi`, `breakout`, `macd`, `bollinger`,
`supertrend`, `stochastic`, `adx_trend`, `ema_rsi`, `macd_rsi`, `combo`.

> ⚠️ Kết quả trong quá khứ **không bảo đảm** tương lai. vndata là công cụ học và nghiên cứu,
> **không** khuyên bạn mua hay bán mã nào.

## 6. Dùng cùng trợ lý AI (Claude, ChatGPT, Cursor…)

Bạn có thể nhờ trợ lý AI viết chương trình giúp. Mở trợ lý AI trong thư mục có repo này và nói, ví dụ:

> *"Đọc AGENTS.md, rồi viết chương trình vẽ biểu đồ giá FPT 6 tháng gần nhất bằng vndata."*

File [`AGENTS.md`](AGENTS.md) đã ghi sẵn hướng dẫn để trợ lý AI dùng vndata đúng cách và an toàn.

## 7. Khi gặp lỗi

| Thông báo | Nghĩa là | Cách sửa |
|---|---|---|
| `VNDATA_CONNECTION` — không kết nối được | Kho vndata-api chưa chạy, hoặc sai địa chỉ | Mở vndata-api; kiểm tra `VNDATA_URL` (Bước 3) |
| `VNDATA_UNAUTHORIZED` — thiếu / sai API key | Chưa đặt chìa khoá, hoặc key sai / đã thu hồi | Làm lại Bước 3 với key đúng; tạo key mới nếu cần |
| `VNDATA_INPUT_SOURCE` | Kho chưa có nguồn cho loại dữ liệu này | Vào trang quản lý → **Nguồn dữ liệu** để nối khoá Open API |
| `VNDATA_LICENSE_INVALID` | Giấy phép vndata-api hết hạn hoặc chưa có | Xem trang tài khoản ở [vndatahub.com](https://vndatahub.com) |
| `No module named vndata` | Chưa cài vndata (hoặc cài vào Python khác) | Làm lại Bước 2 |
| Chữ tiếng Việt hiện thành ký tự lạ, hoặc lỗi `UnicodeEncodeError` | Cửa sổ lệnh Windows chưa dùng bảng mã UTF-8 | Gõ `$env:PYTHONUTF8 = "1"` rồi chạy lại |

Mỗi lỗi của vndata đều kèm **gợi ý cách sửa** (dòng `hint`) — đọc dòng đó trước tiên nhé.

## 8. Từ điển nhỏ

| Từ | Giải thích dễ hiểu |
|---|---|
| **SDK** | Bộ công cụ có sẵn giúp viết chương trình nhanh hơn — ở đây là "chiếc điều khiển" |
| **API** | Cách hai chương trình nói chuyện với nhau theo quy tắc đã thống nhất |
| **API key** | Chìa khoá chứng minh bạn được phép hỏi kho dữ liệu |
| **Terminal** | Cửa sổ để gõ lệnh cho máy tính |
| **Python** | Một ngôn ngữ lập trình dễ học, rất phổ biến |
| **pip** | Công cụ cài thêm thư viện cho Python |
| **Repo** | "Kho mã nguồn" trên GitHub — như thư mục chứa toàn bộ dự án |
| **Mã nguồn mở (MIT)** | Ai cũng được xem, dùng, sửa và chia sẻ lại miễn phí |

## 9. Câu hỏi thường gặp

**vndata có miễn phí không?** Repo này (chiếc điều khiển) miễn phí và mở mã nguồn. Kho vndata-api có gói Miễn phí: chứng khoán Việt Nam qua khoá SSI, TCBS của bạn,
Crypto, REST API và SDK, dùng trên một thiết bị cùng lúc. [Gói trả phí](https://vndatahub.com/bang-gia) thêm biểu đồ, backtest, trợ lý AI và dữ liệu thế giới.

**Dữ liệu lấy từ đâu?** Từ các nguồn chính thức mà chính bạn kết nối (ví dụ Open API của công ty chứng khoán bạn
có tài khoản). Chìa khoá SSI, TCBS và dữ liệu tải từ đó nằm trên máy bạn.
Dữ liệu của gói trả phí do máy chủ vndata cung cấp.

**Có dùng được ngôn ngữ khác ngoài Python không?** Có — thư mục [`typescript/`](typescript) dành cho JavaScript /
TypeScript (dùng trên trang web, Node.js…).

---

## Dành cho lập trình viên

| Thư mục | Nội dung |
|---|---|
| [`python/`](python) | SDK Python `vndata` — DataFrame pandas, backtest, lỗi có mã ổn định `VNDATA_*` |
| [`typescript/`](typescript) | SDK TypeScript `@vndata/sdk` — không phụ thuộc thư viện ngoài, Node ≥ 18 / Deno / Bun / trình duyệt |
| [`AGENTS.md`](AGENTS.md) | Hướng dẫn cho trợ lý AI |

Chạy test trước khi gửi Pull Request:

```bash
cd python && python -m unittest discover -s tests -v
cd typescript && npm ci && npm test
```

Báo lỗi / góp ý: mở [issue](https://github.com/vndata-api/vndata/issues). Không gửi API key, file giấy phép
hay dữ liệu thật trong issue.

Sắp có: phát hành lên PyPI / npm, Agent Skill, công cụ dòng lệnh, ví dụ mẫu.

## Giấy phép

Mã trong repo này dùng giấy phép [MIT](LICENSE). Phần mềm vndata-api (kho dữ liệu) là sản phẩm riêng,
không nằm trong repo này.
