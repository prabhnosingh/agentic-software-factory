from __future__ import annotations


_FIXED_PRICES: dict[str, float] = {
    "AAPL": 100.0,
    "TSLA": 200.0,
    "GOOGL": 150.0,
}


def get_share_price(symbol: str) -> float:
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Unknown share symbol")
    try:
        return _FIXED_PRICES[symbol]
    except KeyError as exc:
        raise ValueError("Unknown share symbol") from exc
