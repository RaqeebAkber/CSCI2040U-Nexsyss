"""
Account and profile helpers for Iteration 2.
Handles balances and transaction history for the logged-in user.
"""
from typing import Optional

from . import auth, store


def _get_user_record(username: str) -> dict:
    users = store.get_users()
    if username not in users:
        raise ValueError(f"User '{username}' was not found.")
    return users[username]


def _require_logged_in_user() -> str:
    username = auth.current_user()
    if not username or auth.current_role() != "user":
        raise ValueError("A regular user must be logged in.")
    return username


def get_current_user_profile() -> Optional[dict]:
    """Return the logged-in user's profile summary, or None."""
    username = auth.current_user()
    if not username or auth.current_role() != "user":
        return None

    from . import trading

    user = _get_user_record(username)
    history = list(user.get("transaction_history", []))
    portfolio = trading.get_portfolio_summary()
    return {
        "username": username,
        "balance": round(user.get("liquid_money", 0.0), 2),
        "cash_balance": portfolio["cash_balance"],
        "portfolio_value": portfolio["portfolio_value"],
        "total_account_value": portfolio["total_account_value"],
        "holdings_count": len(user.get("holdings", {})),
        "holdings": portfolio["holdings"],
        "transaction_count": len(history),
        "transaction_history": history,
    }


def get_current_user_dashboard_data() -> Optional[dict]:
    """Return profile and progress data together for the logged-in user."""
    profile = get_current_user_profile()
    if not profile:
        return None

    from . import performance

    progress = performance.get_user_progress_summary()
    return {
        **profile,
        "daily_profit_loss": progress["daily_profit_loss"],
        "total_profit_loss": progress["total_profit_loss"],
        "net_deposits": progress["net_deposits"],
    }


def get_balance() -> float:
    """Return the logged-in user's current balance."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    return round(user.get("liquid_money", 0.0), 2)


def get_transaction_history() -> list[dict]:
    """Return newest-first transaction history for the logged-in user."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    history = list(user.get("transaction_history", []))
    return list(reversed(history))


def _validate_amount(amount: float) -> float:
    try:
        value = float(amount)
    except (TypeError, ValueError) as exc:
        raise ValueError("Please enter a valid number.") from exc

    if value <= 0:
        raise ValueError("Amount must be greater than 0.")
    return round(value, 2)


def deposit_money(amount: float) -> float:
    """Deposit money into the logged-in user's account."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    value = _validate_amount(amount)
    new_balance = round(user.get("liquid_money", 0.0) + value, 2)
    user["liquid_money"] = new_balance
    user["net_deposits"] = round(user.get("net_deposits", 0.0) + value, 2)
    store.add_transaction(username, "deposit", value, new_balance)
    return new_balance


def withdraw_money(amount: float) -> float:
    """Withdraw money from the logged-in user's account."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    value = _validate_amount(amount)
    current_balance = round(user.get("liquid_money", 0.0), 2)
    if value > current_balance:
        raise ValueError("Insufficient balance for this withdrawal.")

    new_balance = round(current_balance - value, 2)
    user["liquid_money"] = new_balance
    user["net_deposits"] = round(user.get("net_deposits", 0.0) - value, 2)
    store.add_transaction(username, "withdraw", value, new_balance)
    return new_balance
