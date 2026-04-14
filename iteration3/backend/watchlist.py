"""
Watchlist feature for Nexsys — Iteration 3.
Each user has their own independent watchlist stored in their user record.
All amounts/prices are in USD.
"""
from typing import List

try:
    from backend import auth, store
    from backend.tickers import get_ticker_info
except ModuleNotFoundError:
    from . import auth, store  # type: ignore
    from .tickers import get_ticker_info  # type: ignore


def _require_logged_in_user() -> str:
    username = auth.current_user()
    if not username or auth.current_role() != "user":
        raise ValueError("A regular user must be logged in.")
    return username


def _get_user_watchlist(username: str) -> list:
    """Return (and lazily create) the watchlist list for a user."""
    users = store.get_users()
    if username not in users:
        raise ValueError(f"User '{username}' was not found.")
    users[username].setdefault("watchlist", [])
    return users[username]["watchlist"]


def add_to_watchlist(symbol: str) -> dict:
    """Add a ticker to the logged-in user's watchlist. Duplicates are ignored."""
    username = _require_logged_in_user()
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValueError("Ticker symbol is required.")
    if normalized not in store.get_tickers():
        raise ValueError(f"Ticker '{normalized}' was not found.")

    wl = _get_user_watchlist(username)
    if normalized not in wl:
        wl.append(normalized)

    return {"symbol": normalized}


def remove_from_watchlist(symbol: str) -> dict:
    """Remove a ticker from the logged-in user's watchlist."""
    username = _require_logged_in_user()
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValueError("Ticker symbol is required.")

    wl = _get_user_watchlist(username)
    if normalized not in wl:
        raise ValueError(f"'{normalized}' is not on your watchlist.")

    wl.remove(normalized)
    return {"symbol": normalized}


def get_watchlist() -> List[dict]:
    """Return the logged-in user's watchlist with live price data, sorted by symbol."""
    username = _require_logged_in_user()
    wl = _get_user_watchlist(username)

    entries = []
    for symbol in sorted(wl):
        info = get_ticker_info(symbol)
        if info is None:
            continue
        entries.append({
            "symbol": symbol,
            "name": info["name"],
            "latest_price": info["latest_price"],
            "change_percent": info["change_percent"],
        })
    return entries


def clear_watchlist() -> None:
    """Clear all entries from the logged-in user's watchlist."""
    username = _require_logged_in_user()
    wl = _get_user_watchlist(username)
    wl.clear()
    return None