"""Client HTTP cho vndata-api."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx

DEFAULT_URL = "http://127.0.0.1:8080"


class VndataError(Exception):
    """Lỗi từ vndata-api, mang mã ổn định ``VNDATA_*`` và gợi ý cách sửa."""

    def __init__(self, status: int, code: str, message: str, hint: str = "", source: Optional[str] = None):
        self.status = status
        self.code = code
        self.message = message
        self.hint = hint
        self.source = source
        text = f"{code}: {message}"
        if hint:
            text += f"\nCách sửa: {hint}"
        super().__init__(text)


class Client:
    """Kết nối tới một máy chủ vndata-api.

    >>> c = Client("http://127.0.0.1:8080", api_key="vnd_...")
    >>> c.ohlcv("crypto", "BTCUSDT", interval="1D", start="2026-01-01")
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 60.0,
        transport: Optional[httpx.BaseTransport] = None,
    ):
        self.base_url = (base_url or os.environ.get("VNDATA_URL") or DEFAULT_URL).rstrip("/")
        self.api_key = api_key or os.environ.get("VNDATA_API_KEY")
        if not self.api_key:
            raise VndataError(0, "VNDATA_UNAUTHORIZED", "thiếu API key", "Truyền api_key=... hoặc đặt biến môi trường VNDATA_API_KEY.")
        self._http = httpx.Client(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}", "User-Agent": "vndata-python/0.1.0"},
            timeout=timeout,
            transport=transport,
        )

    # ---------- HTTP ----------

    def _request(self, method: str, path: str, **kw: Any) -> Any:
        try:
            r = self._http.request(method, path, **kw)
        except httpx.HTTPError as e:
            raise VndataError(0, "VNDATA_CONNECTION", f"không kết nối được {self.base_url}: {e}", "Kiểm tra vndata-api đang chạy và VNDATA_URL đúng.") from e
        if r.status_code == 204:
            return None
        try:
            data = r.json()
        except ValueError:
            data = None
        if r.status_code >= 400:
            err = (data or {}).get("error") or {}
            raise VndataError(
                r.status_code,
                err.get("code", f"HTTP_{r.status_code}"),
                err.get("message", r.text[:200]),
                err.get("hint", ""),
                err.get("source"),
            )
        return data

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    # ---------- API ----------

    def me(self) -> Dict[str, Any]:
        return self._request("GET", "/v1/me")

    def sources(self) -> Dict[str, Any]:
        """Nguồn dữ liệu, tuyến hỗ trợ, trạng thái khoá, quy tắc chọn nguồn."""
        return self._request("GET", "/v1/sources")

    def ohlcv_raw(
        self,
        asset: str,
        symbol: str,
        interval: str = "1D",
        start: Optional[str] = None,
        end: Optional[str] = None,
        source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Nến dạng JSON gốc: ``{"data": [...], "provenance": {...}}``."""
        params = {"interval": interval}
        if start:
            params["start"] = str(start)
        if end:
            params["end"] = str(end)
        if source:
            params["source"] = source
        return self._request("GET", f"/v1/market/{asset}/{symbol}/ohlcv", params=params)

    def ohlcv(self, asset: str, symbol: str, interval: str = "1D", start: Optional[str] = None, end: Optional[str] = None, source: Optional[str] = None):
        """Nến dạng ``pandas.DataFrame`` (nếu có pandas) hoặc danh sách dict.

        DataFrame có cột ``time, open, high, low, close, volume`` (time theo UTC) và
        ``df.attrs``: ``source``, ``source_rule``, ``source_skipped``, ``provenance``.
        """
        return to_frame(self.ohlcv_raw(asset, symbol, interval, start, end, source))

    def backtest(
        self,
        symbol: str,
        strategy: Dict[str, Any],
        asset: str = "stock",
        start: Optional[str] = None,
        end: Optional[str] = None,
        source: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Backtest theo luật sàn VN. ``strategy`` ví dụ ``{"type": "rsi", "period": 14}``."""
        body: Dict[str, Any] = {"asset": asset, "symbol": symbol, "strategy": strategy}
        for k, v in (("start", start), ("end", end), ("source", source), ("config", config)):
            if v is not None:
                body[k] = v
        return self._request("POST", "/v1/backtest", json=body)

    def create_key(self, name: str, scopes: Optional[List[str]] = None, expires_in_days: Optional[int] = None) -> Dict[str, Any]:
        body: Dict[str, Any] = {"name": name, "scopes": scopes or ["read"]}
        if expires_in_days:
            body["expires_in_days"] = expires_in_days
        return self._request("POST", "/v1/keys", json=body)


def to_frame(resp: Dict[str, Any]):
    rows = resp.get("data", [])
    prov = resp.get("provenance", {})
    try:
        import pandas as pd
    except ImportError:  # không có pandas: trả danh sách dict
        return rows
    df = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close", "volume"])
    if len(df):
        df["time"] = pd.to_datetime(df["time"], utc=True)
    df.attrs["source"] = prov.get("source")
    df.attrs["source_rule"] = prov.get("rule")
    df.attrs["source_skipped"] = prov.get("skipped", [])
    df.attrs["provenance"] = prov
    return df
