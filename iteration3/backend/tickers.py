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


def list_exchange_rows() -> List[dict]:
    """Return ticker rows with price data for the exchange screen."""
    rows = []
    for item in list_tickers():
        info = get_ticker_info(item["symbol"])
        rows.append({
            "symbol": item["symbol"],
            "name": item["name"],
            "type": item["type"],
            "latest_price": info["latest_price"] if info else None,
            "daily_change_percent": info["change_percent"] if info else None,
        })
    return rows
