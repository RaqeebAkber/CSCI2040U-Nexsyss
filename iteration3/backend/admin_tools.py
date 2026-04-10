"""
Admin helpers for Iteration 2.
Handles simple in-memory admin operations for users and tickers.
"""
from datetime import datetime

from . import auth, store


def _require_admin() -> str:
    username = auth.current_user()
    if not username or auth.current_role() != "admin":
        raise ValueError("An admin must be logged in.")
    return username


def _validate_non_empty(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{field_name} cannot be empty.")
    return normalized


def _validate_initial_balance(value: float) -> float:
    if value in ("", None):
        return 0.0
    try:
        balance = round(float(value), 2)
    except (TypeError, ValueError) as exc:
        raise ValueError("Starting balance must be a valid number.") from exc
    if balance < 0:
        raise ValueError("Starting balance cannot be negative.")
    return balance


def _validate_positive_price(value: float, field_name: str) -> float:
    try:
        price = round(float(value), 2)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid number.") from exc
    if price <= 0:
        raise ValueError(f"{field_name} must be greater than 0.")
    return price


def add_user_account(username: str, password: str, initial_balance: float = 0.0) -> dict:
    """Create a new user account from the admin side."""
    _require_admin()
    normalized_username = _validate_non_empty(username, "Username")
    normalized_password = _validate_non_empty(password, "Password")
    balance = _validate_initial_balance(initial_balance)

    if normalized_username in store.get_admins():
        raise ValueError("That username is reserved by an admin account.")
    if not store.add_user(normalized_username, normalized_password, balance):
        raise ValueError("That username already exists.")

    return {
        "username": normalized_username,
        "starting_balance": balance,
    }


def remove_user_account(username: str) -> bool:
    """Remove a user from the in-memory store."""
    _require_admin()
    normalized_username = _validate_non_empty(username, "Username")
    if not store.remove_user(normalized_username):
        raise ValueError(f"User '{normalized_username}' was not found.")
    return True


def add_ticker_listing(symbol: str, name: str, ticker_type: str, initial_price: float) -> dict:
    """Create a ticker and seed its first price entry."""
    _require_admin()
    normalized_symbol = _validate_non_empty(symbol, "Ticker symbol").upper()
    normalized_name = _validate_non_empty(name, "Ticker name")
    normalized_type = _validate_non_empty(ticker_type, "Ticker type").lower()
    if normalized_type not in ("stock", "etf"):
        raise ValueError("Ticker type must be 'stock' or 'etf'.")
    if normalized_symbol in store.get_tickers():
        raise ValueError(f"Ticker '{normalized_symbol}' already exists.")

    price = _validate_positive_price(initial_price, "Initial price")

    store.add_ticker(normalized_symbol, normalized_name, normalized_type)
    store.add_price(
        normalized_symbol,
        datetime.now().isoformat(sep=" ", timespec="seconds"),
        price,
    )

    return {
        "symbol": normalized_symbol,
        "name": normalized_name,
        "type": normalized_type,
        "initial_price": price,
    }


def update_ticker_price(symbol: str, new_price: float, price_date: str = "") -> dict:
    """Add a new price point for an existing ticker from the admin side."""
    _require_admin()
    normalized_symbol = _validate_non_empty(symbol, "Ticker symbol").upper()
    if normalized_symbol not in store.get_tickers():
        raise ValueError(f"Ticker '{normalized_symbol}' was not found.")

    price = _validate_positive_price(new_price, "Updated price")
    normalized_date = price_date.strip() if price_date else ""
    if not normalized_date:
        normalized_date = datetime.now().isoformat(sep=" ", timespec="seconds")

    previous_history = store.get_prices().get(normalized_symbol, [])
    previous_price = previous_history[-1]["close"] if previous_history else None
    store.add_price(normalized_symbol, normalized_date, price)

    return {
        "symbol": normalized_symbol,
        "previous_price": previous_price,
        "updated_price": price,
        "price_date": normalized_date,
    }


def remove_ticker_listing(symbol: str) -> bool:
    """Remove a ticker and its price history."""
    _require_admin()
    normalized_symbol = _validate_non_empty(symbol, "Ticker symbol").upper()
    if not store.remove_ticker(normalized_symbol):
        raise ValueError(f"Ticker '{normalized_symbol}' was not found.")
    return True
