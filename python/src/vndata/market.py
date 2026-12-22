"""Lớp ``Market``: lấy nến giá, chạy backtest theo kiểu chuỗi lệnh ngắn gọn.

    Market("ssi").equity("FPT").ohlcv(start="2026-10-01", end="2026-10-30", interval="1D")
    Market().crypto("BTCUSDT").ohlcv(length="3M")
    Market().index("VNINDEX").ohlcv(length=100)        # 100 nến gần nhất
    Market().world("NASDAQ:AAPL").ohlcv(length="1Y")   # gói trả phí
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Optional, Union

from .client import Client, VndataError

# Số ngày lịch xấp xỉ cho mỗi nến khi đổi "length=100" (số nến) thành khoảng thời gian.
_DAYS_PER_BAR = {"1m": 1 / 160, "5m": 5 / 160, "15m": 15 / 160, "30m": 30 / 160, "1H": 60 / 160, "4H": 240 / 160, "1D": 1.45, "1W": 7, "1M": 31}
_UNITS = {"d": 1, "w": 7, "m": 31, "y": 366}  # chữ thường; "M" (tháng) được xử lý riêng


def _iso(d: Union[str, date, datetime, None]) -> Optional[str]:
    if d is None:
        return None
    if isinstance(d, datetime):
        return d.astimezone(timezone.utc).isoformat() if d.tzinfo else d.date().isoformat()
    if isinstance(d, date):
        return d.isoformat()
    s = str(d).strip()
    if re.fullmatch(r"\d{4}", s):
        return f"{s}-01-01"
    if re.fullmatch(r"\d{4}-\d{2}", s):
        return f"{s}-01"
    return s


def _start_from_length(length: Union[int, str], interval: str, end: Optional[str]) -> str:
    """``length``: số nến (100 hoặc "100b") hoặc khoảng thời gian ("3M", "1Y", "10d", "2W")."""
    end_dt = datetime.fromisoformat(end[:10]) if end else datetime.now(timezone.utc).replace(tzinfo=None)
    s = str(length).strip()
    m = re.fullmatch(r"(\d+)\s*(b?)", s)
    if m:
        days = int(m.group(1)) * _DAYS_PER_BAR.get(interval, 1.45) + 7
        return (end_dt - timedelta(days=days)).date().isoformat()
    m = re.fullmatch(r"(\d+)\s*([dDwWmMyY])", s)
    if not m:
        raise VndataError(0, "VNDATA_INPUT_PARAM", f"length không hợp lệ: {length}", 'Dùng số nến (100, "100b") hoặc khoảng thời gian ("3M", "1Y", "10d", "2W").')
    n, unit = int(m.group(1)), m.group(2)
    if unit in ("M", "y", "Y"):
        # Trừ theo tháng/năm lịch: 2026-12-01 − 3M = 2026-09-01.
        months = n * (12 if unit in ("y", "Y") else 1)
        total = end_dt.year * 12 + (end_dt.month - 1) - months
        y, mo = divmod(total, 12)
        last_day = (date(y + (mo + 1) // 12, (mo + 1) % 12 + 1, 1) - timedelta(days=1)).day
        return date(y, mo + 1, min(end_dt.day, last_day)).isoformat()
    days = n * _UNITS[unit.lower()]
    return (end_dt - timedelta(days=days)).date().isoformat()


class _Instrument:
    def __init__(self, market: "Market", asset: str, symbol: str):
        self._m = market
        self.asset = asset
        self.symbol = symbol.upper()

    def ohlcv(
        self,
        start: Union[str, date, datetime, None] = None,
        end: Union[str, date, datetime, None] = None,
        interval: str = "1D",
        length: Union[int, str, None] = None,
        count_back: Optional[int] = None,
        source: Optional[str] = None,
    ):
        """Nến OHLCV. Tham số: ``start``, ``end``, ``interval``, ``length``, ``count_back``.
        Mặc định 30 ngày gần nhất."""
        end_s = _iso(end)
        start_s = _iso(start)
        if start_s is None and length is not None:
            start_s = _start_from_length(length, interval, end_s)
        df = self._m.client.ohlcv(self.asset, self.symbol, interval, start_s, end_s, source or self._m.source)
        if count_back:
            df = df.tail(count_back) if hasattr(df, "tail") else df[-count_back:]
        if isinstance(length, int) or (isinstance(length, str) and re.fullmatch(r"\d+\s*b?", length.strip())):
            n = int(re.match(r"\d+", str(length)).group())
            df = df.tail(n) if hasattr(df, "tail") else df[-n:]
        return df

    # Tên gọi khác của ``ohlcv``.
    history = ohlcv

    def backtest(self, strategy: dict, start=None, end=None, config: Optional[dict] = None, source: Optional[str] = None) -> dict:
        """Backtest, ví dụ ``.backtest({"type": "macd"})``."""
        return self._m.client.backtest(self.symbol, strategy, self.asset, _iso(start), _iso(end), source or self._m.source, config)

    def __repr__(self) -> str:
        return f"<{self.asset} {self.symbol}>"


class Market:
    """Truy xuất dữ liệu thị trường.

    ``source``: ép dùng một nguồn cho mọi lời gọi (vd ``Market("ssi")``);
    bỏ trống để máy chủ chọn theo quy tắc nguồn (có dự phòng).
    """

    def __init__(self, source: Optional[str] = None, client: Optional[Client] = None, **client_kw):
        self.source = source
        self.client = client or Client(**client_kw)

    def equity(self, symbol: str) -> _Instrument:
        return _Instrument(self, "stock", symbol)

    stock = equity

    def etf(self, symbol: str) -> _Instrument:
        return _Instrument(self, "etf", symbol)

    def index(self, symbol: str) -> _Instrument:
        return _Instrument(self, "index", symbol)

    def futures(self, symbol: str) -> _Instrument:
        return _Instrument(self, "futures", symbol)

    def warrant(self, symbol: str) -> _Instrument:
        return _Instrument(self, "warrant", symbol)

    def crypto(self, symbol: str) -> _Instrument:
        return _Instrument(self, "crypto", symbol)

    def world(self, symbol: str) -> _Instrument:
        """Mã của gói trả phí, viết ``SÀN:MÃ``: Hàng hoá, CP Mỹ, Chỉ số, Forex, Polymarket, Memecoins,
        Vĩ mô, Trái phiếu. Ví dụ ``world("NASDAQ:AAPL")``, ``world("COMEX:GC1!")`` (vàng).
        Tìm mã: ``Client().symbols("apple")``. Polymarket: giá là xác suất 0–100 (%)."""
        return _Instrument(self, "global", symbol)
