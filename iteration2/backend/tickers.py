"""
Tickers: search, list, and get info for stocks and ETFs.
All prices in one currency (USD).
"""
from typing import List, Optional
from . import store


def list_tickers() -> List[dict]:
    """Return all tickers as a list of { symbol, name, type }."""
    result = []
    for symbol, data in store.get_tickers().items():
        result.append({
            "symbol": symbol,
            "name": data["name"],
            "type": data.get("type", "stock"),
        })
    return result


def search_tickers(query: str) -> List[dict]:
    """Search by symbol or name (case-insensitive)."""
    query = query.strip().lower()
    if not query:
        return list_tickers()
    result = []
    for symbol, data in store.get_tickers().items():
        if query in symbol.lower() or query in data["name"].lower():
            result.append({
                "symbol": symbol,
                "name": data["name"],
                "type": data.get("type", "stock"),
            })
    return result


def get_ticker_info(symbol: str) -> Optional[dict]:
    """
    Get full info for one ticker: name, type, latest price, and simple performance.
    Returns None if symbol not found.
    """
    tickers = store.get_tickers()
    prices = store.get_prices()
    if symbol not in tickers:
        return None
    info = {
        "symbol": symbol,
        "name": tickers[symbol]["name"],
        "type": tickers[symbol].get("type", "stock"),
        "currency": "USD",
        "latest_price": None,
        "previous_price": None,
        "change_percent": None,
    }
    if symbol in prices and prices[symbol]:
        history = prices[symbol]
        info["latest_price"] = history[-1]["close"]
        if len(history) >= 2:
            info["previous_price"] = history[-2]["close"]
            pct = ((info["latest_price"] - info["previous_price"]) / info["previous_price"]) * 100
            info["change_percent"] = round(pct, 2)
    return info
