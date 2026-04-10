"""
Daily closing prices. One currency (USD).
Used by ticker info and (later) trading.
"""
from typing import List, Optional
from . import store


def get_price_history(symbol: str) -> List[dict]:
    """Get all daily closing prices for a symbol, sorted by date."""
    prices = store.get_prices()
    if symbol not in prices:
        return []
    return list(prices[symbol])


def get_latest_price(symbol: str) -> Optional[float]:
    """Get the most recent closing price for a symbol, or None."""
    history = get_price_history(symbol)
    if not history:
        return None
    return history[-1]["close"]


def get_previous_price(symbol: str) -> Optional[float]:
    """Get the previous closing price for a symbol, or None."""
    history = get_price_history(symbol)
    if len(history) < 2:
        return None
    return history[-2]["close"]
