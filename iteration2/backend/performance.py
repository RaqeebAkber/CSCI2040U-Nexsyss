"""
Simple profit and leaderboard helpers for Iteration 2.
Keeps the formulas easy to explain for the GUI.
"""
from typing import Optional

from . import auth, prices, store


def _get_user_record(username: str) -> dict:
    users = store.get_users()
    if username not in users:
        raise ValueError(f"User '{username}' was not found.")
    return users[username]


def _resolve_username(username: Optional[str] = None) -> str:
    if username is not None:
        return username

    current_username = auth.current_user()
    if not current_username or auth.current_role() != "user":
        raise ValueError("A regular user must be logged in.")
    return current_username


def _get_net_deposits(user: dict) -> float:
    if "net_deposits" in user:
        return round(user["net_deposits"], 2)

    net_total = 0.0
    for entry in user.get("transaction_history", []):
        if entry.get("type") == "deposit":
            net_total += entry.get("amount", 0.0)
        elif entry.get("type") == "withdraw":
            net_total -= entry.get("amount", 0.0)
    return round(net_total, 2)


def _get_holdings_value(holdings: dict, use_previous_prices: bool = False) -> float:
    total_value = 0.0
    for symbol, item in holdings.items():
        if use_previous_prices:
            price = prices.get_previous_price(symbol)
            if price is None:
                continue
        else:
            price = prices.get_latest_price(symbol)
            if price is None:
                continue
        total_value += item.get("shares", 0) * price
    return round(total_value, 2)


def _get_daily_profit_loss(holdings: dict) -> float:
    total_change = 0.0
    for symbol, item in holdings.items():
        latest_price = prices.get_latest_price(symbol)
        previous_price = prices.get_previous_price(symbol)
        if latest_price is None or previous_price is None:
            continue
        total_change += item.get("shares", 0) * (latest_price - previous_price)
    return round(total_change, 2)


def get_user_progress_summary(username: Optional[str] = None) -> dict:
    """Return simple daily and lifetime profit/loss values for a user."""
    resolved_username = _resolve_username(username)
    user = _get_user_record(resolved_username)
    cash_balance = round(user.get("liquid_money", 0.0), 2)
    holdings = user.get("holdings", {})
    current_holdings_value = _get_holdings_value(holdings)
    previous_holdings_value = _get_holdings_value(holdings, use_previous_prices=True)
    total_account_value = round(cash_balance + current_holdings_value, 2)
    net_deposits = _get_net_deposits(user)

    daily_profit_loss = _get_daily_profit_loss(holdings)
    total_profit_loss = round(total_account_value - net_deposits, 2)

    return {
        "username": resolved_username,
        "cash_balance": cash_balance,
        "current_holdings_value": current_holdings_value,
        "previous_holdings_value": previous_holdings_value,
        "total_account_value": total_account_value,
        "net_deposits": net_deposits,
        "daily_profit_loss": daily_profit_loss,
        "total_profit_loss": total_profit_loss,
    }


def get_top_users_by_daily_profit(limit: int = 10) -> list[dict]:
    """Return the top users sorted by daily profit/loss."""
    results = []
    for username in store.get_users():
        summary = get_user_progress_summary(username)
        results.append({
            "username": username,
            "daily_profit_loss": summary["daily_profit_loss"],
            "total_profit_loss": summary["total_profit_loss"],
            "total_account_value": summary["total_account_value"],
        })

    results.sort(key=lambda item: (-item["daily_profit_loss"], item["username"].lower()))
    return results[:limit]


def get_top_users_by_lifetime_profit(limit: int = 10) -> list[dict]:
    """Return the top users sorted by total lifetime profit/loss."""
    results = []
    for username in store.get_users():
        summary = get_user_progress_summary(username)
        results.append({
            "username": username,
            "daily_profit_loss": summary["daily_profit_loss"],
            "total_profit_loss": summary["total_profit_loss"],
            "total_account_value": summary["total_account_value"],
        })

    results.sort(key=lambda item: (-item["total_profit_loss"], item["username"].lower()))
    return results[:limit]
