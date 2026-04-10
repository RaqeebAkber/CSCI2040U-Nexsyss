"""
Watchlist backend for the trading platform.
Stores per-user watchlists in memory alongside the rest of the store.
"""
from typing import Dict, List, Optional
from backend import auth, store, tickers as tickers_module

# Per-user watchlists: { username: [symbol, ...] }
_watchlists: Dict[str, List[str]] = {}


def _current_username() -> Optional[str]:
    return auth.current_user() if auth.is_logged_in() else None


def get_watchlist() -> List[dict]:
    """Return watchlist entries with current price data for the logged-in user."""
    username = _current_username()
    if not username:
        return []

    symbols = _watchlists.get(username, [])
    results = []
    exchange_rows = {r["symbol"]: r for r in tickers_module.list_exchange_rows()}

    for symbol in symbols:
        row = exchange_rows.get(symbol)
        if row:
            results.append({
                "symbol": symbol,
                "name": row["name"],
                "latest_price": row["latest_price"],
                "change_percent": row["daily_change_percent"],
            })
        else:
            # Ticker was removed from exchange — still show it with N/A
            results.append({
                "symbol": symbol,
                "name": "(removed)",
                "latest_price": None,
                "change_percent": None,
            })
    return results


def add_to_watchlist(symbol: str) -> None:
    """Add a ticker symbol to the current user's watchlist."""
    username = _current_username()
    if not username:
        raise ValueError("You must be logged in to use the watchlist.")

    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("No ticker symbol provided.")

    # Validate it exists on the exchange
    known = {r["symbol"] for r in tickers_module.list_exchange_rows()}
    if symbol not in known:
        raise ValueError(f"Ticker '{symbol}' not found on the exchange.")

    watchlist = _watchlists.setdefault(username, [])
    if symbol in watchlist:
        raise ValueError(f"'{symbol}' is already in your watchlist.")

    watchlist.append(symbol)


def remove_from_watchlist(symbol: str) -> None:
    """Remove a ticker symbol from the current user's watchlist."""
    username = _current_username()
    if not username:
        raise ValueError("You must be logged in to use the watchlist.")

    symbol = symbol.strip().upper()
    watchlist = _watchlists.get(username, [])
    if symbol not in watchlist:
        raise ValueError(f"'{symbol}' is not in your watchlist.")

    watchlist.remove(symbol)


def clear_watchlist() -> None:
    """Remove all tickers from the current user's watchlist."""
    username = _current_username()
    if username:
        _watchlists[username] = []
