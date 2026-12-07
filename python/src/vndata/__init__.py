"""SDK Python cho vndata-api.

Dùng nhanh::

    from vndata import Market
    df = Market().crypto("BTCUSDT").ohlcv(start="2026-01-01", interval="1D")
    df.attrs["source"]        # nguồn đã trả dữ liệu

Địa chỉ máy chủ và API key lấy từ biến môi trường ``VNDATA_URL`` (mặc định
http://127.0.0.1:8080) và ``VNDATA_API_KEY``, hoặc truyền vào ``Client(...)``.
"""

from .client import Client, VndataError
from .market import Market

__all__ = ["Client", "Market", "VndataError"]
__version__ = "0.1.0"
