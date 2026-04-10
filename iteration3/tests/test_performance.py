import unittest

from backend import auth, performance, store


class PerformanceTests(unittest.TestCase):
    def setUp(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

        store.add_user("alice", "secret", initial_balance=100.0)
        store.add_user("bob", "secret", initial_balance=200.0)

        store.add_ticker("AAPL", "Apple Inc.", "stock")
        store.add_ticker("SPY", "SPDR S&P 500 ETF", "etf")
        store.add_price("AAPL", "2026-03-17", 50.0)
        store.add_price("AAPL", "2026-03-18", 60.0)
        store.add_price("SPY", "2026-03-18", 500.0)

    def tearDown(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

    def test_get_user_progress_summary_uses_current_logged_in_user(self) -> None:
        alice = store.get_users()["alice"]
        alice["liquid_money"] = 50.0
        alice["holdings"] = {"AAPL": {"shares": 2, "average_cost": 50.0}}

        auth.login_user("alice", "secret")
        summary = performance.get_user_progress_summary()

        self.assertEqual("alice", summary["username"])
        self.assertEqual(50.0, summary["cash_balance"])
        self.assertEqual(120.0, summary["current_holdings_value"])
        self.assertEqual(100.0, summary["previous_holdings_value"])
        self.assertEqual(170.0, summary["total_account_value"])
        self.assertEqual(20.0, summary["daily_profit_loss"])
        self.assertEqual(70.0, summary["total_profit_loss"])

    def test_get_user_progress_summary_defaults_daily_profit_to_zero_without_previous_price(self) -> None:
        bob = store.get_users()["bob"]
        bob["liquid_money"] = 0.0
        bob["holdings"] = {"SPY": {"shares": 1, "average_cost": 450.0}}

        summary = performance.get_user_progress_summary("bob")

        self.assertEqual(0.0, summary["previous_holdings_value"])
        self.assertEqual(0.0, summary["daily_profit_loss"])
        self.assertEqual(300.0, summary["total_profit_loss"])

    def test_get_top_users_by_daily_profit_returns_highest_first(self) -> None:
        alice = store.get_users()["alice"]
        bob = store.get_users()["bob"]
        alice["liquid_money"] = 50.0
        alice["holdings"] = {"AAPL": {"shares": 2, "average_cost": 50.0}}
        bob["liquid_money"] = 100.0
        bob["holdings"] = {"AAPL": {"shares": 1, "average_cost": 55.0}}

        rows = performance.get_top_users_by_daily_profit()

        self.assertEqual("alice", rows[0]["username"])
        self.assertEqual(20.0, rows[0]["daily_profit_loss"])
        self.assertEqual("bob", rows[1]["username"])
        self.assertEqual(10.0, rows[1]["daily_profit_loss"])

    def test_get_top_users_by_lifetime_profit_returns_highest_first(self) -> None:
        alice = store.get_users()["alice"]
        bob = store.get_users()["bob"]
        alice["liquid_money"] = 50.0
        alice["holdings"] = {"AAPL": {"shares": 2, "average_cost": 50.0}}
        bob["liquid_money"] = 400.0

        rows = performance.get_top_users_by_lifetime_profit()

        self.assertEqual("bob", rows[0]["username"])
        self.assertEqual(200.0, rows[0]["total_profit_loss"])
        self.assertEqual("alice", rows[1]["username"])


if __name__ == "__main__":
    unittest.main()
