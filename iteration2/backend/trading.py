"""
Trading helpers for Iteration 2.
Handles buy, sell, and portfolio views using the latest stored prices.
"""
from . import auth, prices, store


def _require_logged_in_user() -> str:
    username = auth.current_user()
    if not username or auth.current_role() != "user":
        raise ValueError("A regular user must be logged in.")
    return username


def _get_user_record(username: str) -> dict:
    users = store.get_users()
    if username not in users:
        raise ValueError(f"User '{username}' was not found.")
    return users[username]


def _get_valid_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValueError("Ticker symbol is required.")
    if normalized not in store.get_tickers():
        raise ValueError(f"Ticker '{normalized}' was not found.")
    latest_price = prices.get_latest_price(normalized)
    if latest_price is None:
        raise ValueError(f"Ticker '{normalized}' has no price data.")
    return normalized


def _validate_shares(shares: int) -> int:
    try:
        quantity = int(shares)
    except (TypeError, ValueError) as exc:
        raise ValueError("Shares must be a whole number.") from exc
    if quantity <= 0:
        raise ValueError("Shares must be greater than 0.")
    return quantity


def buy_ticker(symbol: str, shares: int) -> dict:
    """Buy a quantity of shares using the latest stored price."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    normalized = _get_valid_symbol(symbol)
    quantity = _validate_shares(shares)
    price_per_share = prices.get_latest_price(normalized)
    total_cost = round(price_per_share * quantity, 2)
    current_balance = round(user.get("liquid_money", 0.0), 2)

    if total_cost > current_balance:
        raise ValueError("Insufficient funds for this purchase.")

    holdings = user.setdefault("holdings", {})
    current_holding = holdings.get(normalized, {"shares": 0, "average_cost": 0.0})
    total_owned = current_holding["shares"] + quantity
    total_basis = (current_holding["shares"] * current_holding["average_cost"]) + total_cost
    average_cost = round(total_basis / total_owned, 2)
    holdings[normalized] = {"shares": total_owned, "average_cost": average_cost}

    new_balance = round(current_balance - total_cost, 2)
    user["liquid_money"] = new_balance
    store.add_transaction(
        username,
        "buy",
        total_cost,
        new_balance,
        symbol=normalized,
        shares=quantity,
        price_per_share=price_per_share,
    )

    return {
        "symbol": normalized,
        "shares": quantity,
        "price_per_share": round(price_per_share, 2),
        "total_cost": total_cost,
        "balance_after": new_balance,
    }


def sell_ticker(symbol: str, shares: int) -> dict:
    """Sell a quantity of owned shares using the latest stored price."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    normalized = _get_valid_symbol(symbol)
    quantity = _validate_shares(shares)
    holdings = user.setdefault("holdings", {})
    current_holding = holdings.get(normalized)

    if not current_holding or current_holding["shares"] <= 0:
        raise ValueError(f"You do not own any shares of '{normalized}'.")
    if quantity > current_holding["shares"]:
        raise ValueError("You do not own enough shares for this sale.")

    price_per_share = prices.get_latest_price(normalized)
    total_proceeds = round(price_per_share * quantity, 2)
    remaining_shares = current_holding["shares"] - quantity
    if remaining_shares == 0:
        holdings.pop(normalized, None)
    else:
        holdings[normalized] = {
            "shares": remaining_shares,
            "average_cost": current_holding["average_cost"],
        }

    new_balance = round(user.get("liquid_money", 0.0) + total_proceeds, 2)
    user["liquid_money"] = new_balance
    store.add_transaction(
        username,
        "sell",
        total_proceeds,
        new_balance,
        symbol=normalized,
        shares=quantity,
        price_per_share=price_per_share,
    )

    return {
        "symbol": normalized,
        "shares": quantity,
        "price_per_share": round(price_per_share, 2),
        "total_proceeds": total_proceeds,
        "balance_after": new_balance,
    }


def get_portfolio_summary() -> dict:
    """Return a simple portfolio summary for the logged-in user."""
    username = _require_logged_in_user()
    user = _get_user_record(username)
    holdings = user.get("holdings", {})
    items = []
    total_market_value = 0.0

    for symbol in sorted(holdings):
        holding = holdings[symbol]
        latest_price = prices.get_latest_price(symbol)
        if latest_price is None:
            latest_price = 0.0
        shares = holding["shares"]
        average_cost = round(holding["average_cost"], 2)
        cost_basis = round(shares * average_cost, 2)
        market_value = round(shares * latest_price, 2)
        gain_loss = round(market_value - cost_basis, 2)
        total_market_value += market_value
        items.append({
            "symbol": symbol,
            "name": store.get_tickers().get(symbol, {}).get("name", symbol),            "shares": shares,
            "average_cost": average_cost,
            "latest_price": round(latest_price, 2),
            "cost_basis": cost_basis,
            "market_value": market_value,
            "gain_loss": gain_loss,
        })

    cash_balance = round(user.get("liquid_money", 0.0), 2)
    total_market_value = round(total_market_value, 2)
    return {
        "username": username,
        "cash_balance": cash_balance,
        "portfolio_value": total_market_value,
        "total_account_value": round(cash_balance + total_market_value, 2),
        "holdings": items,
    }
