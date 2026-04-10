"""
Simple data store for the demo.
Uses in-memory dicts so we can add/remove features without a database.
All amounts and prices are in one currency (USD).
"""
from datetime import datetime
from typing import Dict, List, Optional

# In-memory storage (easy to replace with files or a real DB later)
_users: Dict[str, dict] = {}
_admins: Dict[str, dict] = {}
_tickers: Dict[str, dict] = {}   # symbol -> { name, type: "stock"|"etf", ... }
_prices: Dict[str, List[dict]] = {}  # symbol -> [ { date, close }, ... ]


def get_users() -> Dict[str, dict]:
    return _users


def get_admins() -> Dict[str, dict]:
    return _admins


def get_tickers() -> Dict[str, dict]:
    return _tickers


def get_prices() -> Dict[str, List[dict]]:
    return _prices


def add_transaction(
    username: str,
    transaction_type: str,
    amount: float,
    balance_after: float,
    timestamp: Optional[str] = None,
    symbol: Optional[str] = None,
    shares: Optional[int] = None,
    price_per_share: Optional[float] = None,
) -> None:
    """Append a transaction entry for a user."""
    users = get_users()
    if username not in users:
        return
    entry = {
        "type": transaction_type,
        "amount": round(amount, 2),
        "balance_after": round(balance_after, 2),
        "timestamp": timestamp or datetime.now().isoformat(timespec="seconds"),
    }
    if symbol is not None:
        entry["symbol"] = symbol
    if shares is not None:
        entry["shares"] = shares
    if price_per_share is not None:
        entry["price_per_share"] = round(price_per_share, 2)
    users[username].setdefault("transaction_history", [])
    users[username]["transaction_history"].append(entry)


def add_user(username: str, password: str, initial_balance: float = 0.0) -> bool:
    """Register a new user. Returns False if username already exists."""
    if username in _users:
        return False
    starting_balance = round(max(initial_balance, 0.0), 2)
    _users[username] = {
        "password": password,
        "liquid_money": starting_balance,
        "net_deposits": starting_balance,
        "holdings": {},
        "transaction_history": [],
    }
    if starting_balance > 0:
        add_transaction(username, "deposit", starting_balance, starting_balance)
    return True


def remove_user(username: str) -> bool:
    """Remove a user from the in-memory store."""
    if username not in _users:
        return False
    _users.pop(username)
    return True


def add_admin(username: str, password: str) -> bool:
    """Register a new admin."""
    if username in _admins:
        return False
    _admins[username] = {"password": password}
    return True


def add_ticker(symbol: str, name: str, ticker_type: str = "stock") -> None:
    """Add or overwrite a ticker (stock or etf)."""
    _tickers[symbol] = {"name": name, "type": ticker_type}


def remove_ticker(symbol: str) -> bool:
    """Remove a ticker and its price history from the store."""
    if symbol not in _tickers:
        return False
    _tickers.pop(symbol)
    _prices.pop(symbol, None)
    return True


def add_price(symbol: str, date: str, close: float) -> None:
    """Add a daily closing price for a symbol. One currency (USD)."""
    if symbol not in _prices:
        _prices[symbol] = []
    # Keep one entry per date (update if same date)
    for i, row in enumerate(_prices[symbol]):
        if row["date"] == date:
            _prices[symbol][i] = {"date": date, "close": close}
            return
    _prices[symbol].append({"date": date, "close": close})
    _prices[symbol].sort(key=lambda x: x["date"])


def load_demo_data() -> None:
    """Load some sample data so the demo works out of the box."""
    add_user("user", "pass123", initial_balance=1000.00)
    add_user("bob", "pass456", initial_balance=500.00)
    add_admin("admin", "admin123")

    add_ticker("AAPL", "Apple Inc.", "stock")
    add_ticker("GOOGL", "Alphabet Inc.", "stock")
    add_ticker("SPY", "SPDR S&P 500 ETF", "etf")

    add_price("AAPL", "2025-03-01", 175.50)
    add_price("AAPL", "2025-03-02", 176.20)
    add_price("GOOGL", "2025-03-01", 142.30)
    add_price("GOOGL", "2025-03-02", 143.10)
    add_price("SPY", "2025-03-01", 520.00)
    add_price("SPY", "2025-03-02", 521.50)
