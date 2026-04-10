"""
Simple market server logic for Iteration 2.
Each run updates every ticker price by a random 0% to 25%.
"""
from datetime import datetime
import random

from . import prices, store, tickers


def update_all_ticker_prices() -> list[dict]:
    """Apply a random price change to each ticker and return the updates."""
    updates = []
    timestamp = datetime.now().isoformat(sep=" ", timespec="seconds")

    for ticker in tickers.list_tickers():
        symbol = ticker["symbol"]
        latest_price = prices.get_latest_price(symbol)
        if latest_price is None:
            continue

        direction = random.choice((-1, 1))
        percent_change = round(random.uniform(0, 25), 2)
        multiplier = 1 + (direction * (percent_change / 100))
        new_price = round(max(latest_price * multiplier, 0.0), 2)

        store.add_price(symbol, timestamp, new_price)
        updates.append({
            "symbol": symbol,
            "old_price": round(latest_price, 2),
            "new_price": new_price,
            "percent_change": percent_change * direction,
            "timestamp": timestamp,
        })

    return updates
