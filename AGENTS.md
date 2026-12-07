# Hướng dẫn cho trợ lý AI (Claude Code, Codex, Cursor, Gemini CLI…)

Repo này chứa SDK gọi **vndata-api** — máy chủ dữ liệu chứng khoán Việt Nam mà người dùng tự chạy.

## Khi viết mã dùng SDK

- Đọc cấu hình từ biến môi trường `VNDATA_URL` và `VNDATA_API_KEY`. **Không** chép khoá vào mã, notebook hay file commit.
- Python: `from vndata import Market`; TypeScript: `import { Vndata } from "@vndata/sdk"`.
- Mọi lỗi có `code` ổn định dạng `VNDATA_*` và `hint` cách sửa — hiển thị `hint` cho người dùng thay vì đoán.
- Dữ liệu trả kèm nguồn (`df.attrs["source"]` / `provenance.source`): khi trích số liệu, ghi rõ nguồn và thời điểm.
- Giá cổ phiếu tính bằng VND; thời gian là UTC.
- Nếu người dùng dùng MCP: máy chủ có sẵn công cụ `get_bars`, `run_backtest`, `vn_market_rules`, `search_docs`,
  `register_idea`, `run_gated_backtest`, `idea_status` — ưu tiên gọi trực tiếp thay vì viết lại.

## Giới hạn

- Không đưa khuyến nghị mua/bán, không đặt lệnh. Kết quả backtest quá khứ không bảo đảm tương lai.
- Repo này chỉ là SDK (MIT). Không suy đoán hay dựng lại phần máy chủ vndata-api (phần mềm thương mại).

## Kiểm thử trước khi đề xuất thay đổi

```bash
cd python && python -m unittest discover -s tests -v
cd typescript && npm ci && npm test
```
