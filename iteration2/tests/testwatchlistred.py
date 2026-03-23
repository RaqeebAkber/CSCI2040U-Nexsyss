"""
╔══════════════════════════════════════════════════════════════════╗
║           TDD — STEP 1: RED TEST (run BEFORE implementing)       ║
╠══════════════════════════════════════════════════════════════════╣
║  Feature:  Watchlist                                             ║
║                                                                  ║
║  Users can save tickers to a personal watchlist so they can      ║
║  monitor prices and daily % change without buying shares.        ║
║                                                                  ║
║  Planned module:  backend/watchlist.py  (DOES NOT EXIST YET)     ║
║                                                                  ║
║  Planned API:                                                    ║
║    add_to_watchlist(symbol)      -> dict                         ║
║    remove_from_watchlist(symbol) -> dict                         ║
║    get_watchlist()               -> list[dict]                   ║
║    clear_watchlist()             -> None                         ║
║                                                                  ║
║  Run to see RED:                                                 ║
║    python -m pytest tests/test_watchlist_red.py -v               ║
╚══════════════════════════════════════════════════════════════════╝
"""

import sys
import os
import unittest

# Allow imports from the project root (Iteration2/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import store, auth


class TestWatchlistRed(unittest.TestCase):
    """
    TDD Step 1 — Write ONE failing test that describes the core user story
    BEFORE writing any implementation code.

    User story:
        "As a logged-in user, I can add a ticker to my watchlist
         and retrieve it with its current price and daily change."

    This test MUST fail (RED) right now because backend/watchlist.py
    has not been written yet. The ImportError proves the feature
    does not exist.
    """

    def setUp(self):
        # Fresh in-memory store + log in as the demo user
        store._users.clear()
        store._admins.clear()
        store._tickers.clear()
        store._prices.clear()
        store.load_demo_data()
        auth.login_user("user", "pass123")

    def tearDown(self):
        auth.logout()

    # ──────────────────────────────────────────────────────────────
    # THE RED TEST
    # This single test pins down what "done" looks like for the
    # watchlist feature before a single line of production code
    # is written.
    # ──────────────────────────────────────────────────────────────

    def test_add_ticker_to_watchlist_and_retrieve_it(self):
        """
        RED — Core user story:
        Adding AAPL to the watchlist and calling get_watchlist()
        should return one entry that includes the symbol and its
        latest price.

        Expected to raise ImportError right now because
        backend/watchlist.py does not exist yet.
        """

        # ↓↓↓ This line will FAIL with ImportError — module not yet written ↓↓↓
        from backend import watchlist

        watchlist.add_to_watchlist("AAPL")
        result = watchlist.get_watchlist()

        # The watchlist must have exactly the one ticker we added
        self.assertEqual(len(result), 1)

        entry = result[0]

        # Must expose the symbol
        self.assertEqual(entry["symbol"], "AAPL")

        # Must expose a current price (not None, not zero)
        self.assertIn("latest_price", entry)
        self.assertIsNotNone(entry["latest_price"])
        self.assertGreater(entry["latest_price"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)