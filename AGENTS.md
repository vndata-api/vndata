# Hướng dẫn cho trợ lý AI (Claude Code, Codex, Cursor, Gemini CLI…)

Repo này chứa SDK gọi **vndata-api** — máy chủ dữ liệu chứng khoán Việt Nam mà người dùng tự chạy.

## Khi người dùng nhờ cài vndata

1. Kiểm tra đã cài chưa: `vndata-api --version`. Có rồi thì bỏ qua bước 2 (muốn cập nhật thì chạy lại đúng lệnh cài).
2. Nói cho người dùng biết sẽ chạy lệnh nào, rồi cài (không cần quyền quản trị; script kiểm mã băm SHA-256):
   - Windows (PowerShell): `irm https://vndatahub.com/install.ps1 | iex`
   - macOS, Linux: `curl -fsSL https://vndatahub.com/install.sh | sh`
3. Kích hoạt: người dùng lấy token miễn phí ở https://vndatahub.com/tai-khoan rồi **tự chạy** `vndata-api activate <token>` trong
   terminal của họ. Token giống mật khẩu: đừng bảo họ dán vào ô chat.
4. Mở terminal mới, chạy `vndata-api`. Chương trình in liên kết `http://127.0.0.1:8080/#key=…` để vào trang quản lý; không chép
   liên kết này đi nơi khác vì nó chứa khoá đăng nhập.
5. Trong trang quản lý: **Nguồn dữ liệu** để nối khoá Open API, **Kết nối trợ lý AI** để lấy cấu hình MCP.

Tài liệu: https://vndatahub.com/docs (bản cho AI: https://vndatahub.com/llms.txt).

## Khi viết mã dùng SDK

- Đọc cấu hình từ biến môi trường `VNDATA_URL` và `VNDATA_API_KEY`. **Không** chép khoá vào mã, notebook hay file commit.
- Python: `from vndata import Market`; TypeScript: `import { Vndata } from "@vndata/sdk"`.
- Mọi lỗi có `code` ổn định dạng `VNDATA_*` và `hint` cách sửa — hiển thị `hint` cho người dùng thay vì đoán.
- Dữ liệu trả kèm nguồn (`df.attrs["source"]` / `provenance.source`): khi trích số liệu, ghi rõ nguồn và thời điểm.
- Giá cổ phiếu Việt Nam tính bằng VND; thời gian là UTC.
- Gói trả phí (Hàng hoá, CP Mỹ, Chỉ số, Forex, Polymarket, Memecoins, Vĩ mô, Trái phiếu, lịch kinh tế): mã viết `SÀN:MÃ`, `Market().world("NASDAQ:AAPL")`
  hoặc `asset: "global"`. Đừng đoán mã: tìm bằng `Client().symbols("apple")`. Mỗi lần gọi tốn một lượt trong hạn mức, nên gộp nhiều mã
  vào một lần `quotes(...)`. Polymarket: giá là xác suất 0–100 (%), chỉ nêu xác suất, không hướng dẫn đặt cược.
- Nếu người dùng dùng MCP: máy chủ có sẵn công cụ `get_bars`, `run_backtest`, `find_global_symbols`, `get_global_data`, `vn_market_rules`, `search_docs`,
  `register_idea`, `run_gated_backtest`, `idea_status` — ưu tiên gọi trực tiếp thay vì viết lại.

## Giới hạn

- Không đưa khuyến nghị mua/bán, không đặt lệnh. Kết quả backtest quá khứ không bảo đảm tương lai.
- Repo này chỉ là SDK (MIT). Không suy đoán hay dựng lại phần máy chủ vndata-api (phần mềm thương mại).

## Kiểm thử trước khi đề xuất thay đổi

```bash
cd python && python -m unittest discover -s tests -v
cd typescript && npm ci && npm test
```
