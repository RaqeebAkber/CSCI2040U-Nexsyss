"""
Unit and integration tests for backend/watchlist.py — Nexsys Trading Platform.

Test categories
───────────────
  A. add_to_watchlist      – happy path, duplicates, bad symbols, not logged in
  B. remove_from_watchlist – happy path, not on list, bad symbols, not logged in
  C. get_watchlist         – empty, one entry, multiple, price/change fields
  D. clear_watchlist       – clears list, idempotent on empty, requires login
  E. isolation             – two users each have their own independent watchlist
"""

import unittest

from backend import store, auth, watchlist


class WatchlistTestBase(unittest.TestCase):
    """Resets the in-memory store and logs in as 'user' before every test."""

    def setUp(self):
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()
        store.load_demo_data()
        auth.login_user("user", "pass123")

    def tearDown(self):
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()


# ─────────────────────────────────────────────────────────────────────────────
# A.  add_to_watchlist
# ─────────────────────────────────────────────────────────────────────────────

class TestAddToWatchlist(WatchlistTestBase):

    def test_add_valid_ticker_returns_dict_with_symbol(self):
        """Adding a known ticker returns a result dict that includes the symbol."""
        result = watchlist.add_to_watchlist("AAPL")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["symbol"], "AAPL")

    def test_add_valid_ticker_appears_in_get_watchlist(self):
        """After adding, the ticker shows up in get_watchlist()."""
        watchlist.add_to_watchlist("AAPL")
        symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertIn("AAPL", symbols)

    def test_add_lowercase_symbol_is_normalised(self):
        """Lowercase input 'aapl' should be stored/returned as 'AAPL'."""
        watchlist.add_to_watchlist("aapl")
        symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertIn("AAPL", symbols)

    def test_add_duplicate_ticker_does_not_create_duplicate_entry(self):
        """Adding the same ticker twice should not create two watchlist entries."""
        watchlist.add_to_watchlist("AAPL")
        watchlist.add_to_watchlist("AAPL")
        symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertEqual(symbols.count("AAPL"), 1)

    def test_add_multiple_different_tickers(self):
        """Adding three different tickers gives a watchlist of length 3."""
        watchlist.add_to_watchlist("AAPL")
        watchlist.add_to_watchlist("GOOGL")
        watchlist.add_to_watchlist("SPY")
        self.assertEqual(len(watchlist.get_watchlist()), 3)

    def test_add_unknown_ticker_raises_value_error(self):
        """A symbol that does not exist in the exchange must raise ValueError."""
        with self.assertRaises(ValueError):
            watchlist.add_to_watchlist("FAKE")

    def test_add_empty_symbol_raises_value_error(self):
        """An empty string must raise ValueError."""
        with self.assertRaises(ValueError):
            watchlist.add_to_watchlist("")

    def test_add_requires_user_to_be_logged_in(self):
        """Calling add_to_watchlist while logged out must raise ValueError."""
        auth.logout()
        with self.assertRaises(ValueError):
            watchlist.add_to_watchlist("AAPL")

    def test_admin_cannot_use_watchlist(self):
        """An admin session must not be allowed to add to a watchlist."""
        auth.logout()
        auth.login_admin("admin", "admin123")
        with self.assertRaises(ValueError):
            watchlist.add_to_watchlist("AAPL")


# ─────────────────────────────────────────────────────────────────────────────
# B.  remove_from_watchlist
# ─────────────────────────────────────────────────────────────────────────────

class TestRemoveFromWatchlist(WatchlistTestBase):

    def test_remove_existing_entry_returns_dict_with_symbol(self):
        """remove_from_watchlist returns a dict confirming which symbol was removed."""
        watchlist.add_to_watchlist("AAPL")
        result = watchlist.remove_from_watchlist("AAPL")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["symbol"], "AAPL")

    def test_remove_existing_entry_no_longer_in_list(self):
        """After removal the ticker must not appear in get_watchlist()."""
        watchlist.add_to_watchlist("AAPL")
        watchlist.add_to_watchlist("GOOGL")
        watchlist.remove_from_watchlist("AAPL")
        symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertNotIn("AAPL", symbols)
        self.assertIn("GOOGL", symbols)

    def test_remove_lowercase_symbol_is_normalised(self):
        """Lowercase 'aapl' should remove the 'AAPL' entry."""
        watchlist.add_to_watchlist("AAPL")
        watchlist.remove_from_watchlist("aapl")
        self.assertEqual(len(watchlist.get_watchlist()), 0)

    def test_remove_ticker_not_on_watchlist_raises_value_error(self):
        """Removing a ticker that was never added must raise ValueError."""
        with self.assertRaises(ValueError):
            watchlist.remove_from_watchlist("AAPL")

    def test_remove_empty_symbol_raises_value_error(self):
        """An empty string must raise ValueError."""
        with self.assertRaises(ValueError):
            watchlist.remove_from_watchlist("")

    def test_remove_requires_user_to_be_logged_in(self):
        """Calling remove_from_watchlist while logged out must raise ValueError."""
        auth.logout()
        with self.assertRaises(ValueError):
            watchlist.remove_from_watchlist("AAPL")


# ─────────────────────────────────────────────────────────────────────────────
# C.  get_watchlist — data shape and content
# ─────────────────────────────────────────────────────────────────────────────

class TestGetWatchlist(WatchlistTestBase):

    def test_empty_watchlist_returns_empty_list(self):
        """A fresh user with nothing added must get an empty list."""
        result = watchlist.get_watchlist()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)

    def test_entry_contains_required_fields(self):
        """Every entry must contain symbol, name, latest_price, and change_percent."""
        watchlist.add_to_watchlist("AAPL")
        entry = watchlist.get_watchlist()[0]
        self.assertIn("symbol",         entry)
        self.assertIn("name",           entry)
        self.assertIn("latest_price",   entry)
        self.assertIn("change_percent", entry)

    def test_entry_symbol_is_correct(self):
        """The symbol field in the returned entry must match what was added."""
        watchlist.add_to_watchlist("GOOGL")
        entry = watchlist.get_watchlist()[0]
        self.assertEqual(entry["symbol"], "GOOGL")

    def test_entry_name_is_non_empty_string(self):
        """The name field must be a non-empty string."""
        watchlist.add_to_watchlist("AAPL")
        entry = watchlist.get_watchlist()[0]
        self.assertIsInstance(entry["name"], str)
        self.assertGreater(len(entry["name"]), 0)

    def test_entry_latest_price_is_positive_float(self):
        """latest_price must be a positive number (the demo has price data)."""
        watchlist.add_to_watchlist("AAPL")
        entry = watchlist.get_watchlist()[0]
        self.assertIsNotNone(entry["latest_price"])
        self.assertGreater(entry["latest_price"], 0)

    def test_entry_change_percent_is_float_or_none(self):
        """change_percent is a float when two price points exist, else None."""
        watchlist.add_to_watchlist("AAPL")
        entry = watchlist.get_watchlist()[0]
        if entry["change_percent"] is not None:
            self.assertIsInstance(entry["change_percent"], float)

    def test_multiple_entries_returned_in_alphabetical_order(self):
        """get_watchlist() should return entries sorted alphabetically by symbol."""
        watchlist.add_to_watchlist("SPY")
        watchlist.add_to_watchlist("AAPL")
        watchlist.add_to_watchlist("GOOGL")
        symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertEqual(symbols, sorted(symbols))

    def test_get_watchlist_requires_user_to_be_logged_in(self):
        """Calling get_watchlist while logged out must raise ValueError."""
        auth.logout()
        with self.assertRaises(ValueError):
            watchlist.get_watchlist()


# ─────────────────────────────────────────────────────────────────────────────
# D.  clear_watchlist
# ─────────────────────────────────────────────────────────────────────────────

class TestClearWatchlist(WatchlistTestBase):

    def test_clear_removes_all_entries(self):
        """After clear_watchlist(), get_watchlist() must return an empty list."""
        watchlist.add_to_watchlist("AAPL")
        watchlist.add_to_watchlist("GOOGL")
        watchlist.clear_watchlist()
        self.assertEqual(len(watchlist.get_watchlist()), 0)

    def test_clear_on_empty_watchlist_does_not_raise(self):
        """Calling clear_watchlist() on an already-empty list must not raise."""
        try:
            watchlist.clear_watchlist()
        except Exception as exc:
            self.fail(f"clear_watchlist() raised unexpectedly: {exc}")

    def test_clear_returns_none(self):
        """clear_watchlist() should return None."""
        result = watchlist.clear_watchlist()
        self.assertIsNone(result)

    def test_clear_requires_user_to_be_logged_in(self):
        """Calling clear_watchlist while logged out must raise ValueError."""
        auth.logout()
        with self.assertRaises(ValueError):
            watchlist.clear_watchlist()


# ─────────────────────────────────────────────────────────────────────────────
# E.  Isolation — two users have independent watchlists
# ─────────────────────────────────────────────────────────────────────────────

class TestWatchlistIsolation(WatchlistTestBase):

    def test_two_users_have_separate_watchlists(self):
        """
        'user' adds AAPL; 'bob' adds GOOGL.
        Each user's watchlist must only contain their own entry.
        """
        watchlist.add_to_watchlist("AAPL")
        auth.logout()

        auth.login_user("bob", "pass456")
        watchlist.add_to_watchlist("GOOGL")
        bob_symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertIn("GOOGL", bob_symbols)
        self.assertNotIn("AAPL", bob_symbols)
        auth.logout()

        auth.login_user("user", "pass123")
        user_symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertIn("AAPL", user_symbols)
        self.assertNotIn("GOOGL", user_symbols)

    def test_clear_only_affects_logged_in_user(self):
        """
        'user' adds AAPL and clears their list.
        'bob' adds GOOGL separately — bob's list must be unaffected.
        """
        watchlist.add_to_watchlist("AAPL")
        auth.logout()

        auth.login_user("bob", "pass456")
        watchlist.add_to_watchlist("GOOGL")
        auth.logout()

        auth.login_user("user", "pass123")
        watchlist.clear_watchlist()
        self.assertEqual(len(watchlist.get_watchlist()), 0)
        auth.logout()

        auth.login_user("bob", "pass456")
        bob_symbols = [e["symbol"] for e in watchlist.get_watchlist()]
        self.assertIn("GOOGL", bob_symbols)


if __name__ == "__main__":
    unittest.main(verbosity=2)