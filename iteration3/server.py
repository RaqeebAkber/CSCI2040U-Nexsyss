#!/usr/bin/env python3
"""
Run the simple market server from the Iteration2 folder:
  python server.py
"""
from backend import store
from backend.market_server import update_all_ticker_prices


def run_server() -> None:
    store.load_demo_data()
    print("\n  Trading Platform Server (Iteration 2)")
    print("  Updating ticker prices with a random 0% to 25% change.")

    updates = update_all_ticker_prices()
    if not updates:
        print("  No ticker prices were updated.")
        return

    for update in updates:
        print(
            f"  {update['symbol']:8}  "
            f"${update['old_price']:.2f} -> ${update['new_price']:.2f}  "
            f"({update['percent_change']:+.2f}%)"
        )


if __name__ == "__main__":
    run_server()
