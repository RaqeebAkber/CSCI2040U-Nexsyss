import unittest
from unittest.mock import patch

from backend import admin_tools, auth, store


class AdminToolsTests(unittest.TestCase):
    def setUp(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

        store.add_admin("admin", "admin123")
        store.add_ticker("AAPL", "Apple Inc.", "stock")
        store.add_price("AAPL", "2026-03-20", 175.5)

    def tearDown(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

    def login_admin(self) -> None:
        auth.login_admin("admin", "admin123")

    def test_update_ticker_price_requires_admin_login(self) -> None:
        with self.assertRaisesRegex(ValueError, "admin must be logged in"):
            admin_tools.update_ticker_price("AAPL", "180")

    @patch("backend.admin_tools.datetime")
    def test_update_ticker_price_appends_new_price_entry(self, mock_datetime) -> None:
        self.login_admin()
        mock_datetime.now.return_value.isoformat.return_value = "2026-03-21 09:30:00"

        result = admin_tools.update_ticker_price("aapl", "180.456")

        history = store.get_prices()["AAPL"]
        self.assertEqual("AAPL", result["symbol"])
        self.assertEqual(175.5, result["previous_price"])
        self.assertEqual(180.46, result["updated_price"])
        self.assertEqual("2026-03-21 09:30:00", result["price_date"])
        self.assertEqual(2, len(history))
        self.assertEqual("2026-03-21 09:30:00", history[-1]["date"])
        self.assertEqual(180.46, history[-1]["close"])

    def test_update_ticker_price_accepts_custom_price_date(self) -> None:
        self.login_admin()

        result = admin_tools.update_ticker_price("AAPL", "182.25", "2026-03-22")

        self.assertEqual("2026-03-22", result["price_date"])
        self.assertEqual(182.25, store.get_prices()["AAPL"][-1]["close"])

    def test_update_ticker_price_rejects_unknown_ticker(self) -> None:
        self.login_admin()

        with self.assertRaisesRegex(ValueError, "was not found"):
            admin_tools.update_ticker_price("MSFT", "180")

    def test_update_ticker_price_rejects_invalid_price(self) -> None:
        self.login_admin()

        with self.assertRaisesRegex(ValueError, "valid number"):
            admin_tools.update_ticker_price("AAPL", "abc")

    def test_update_ticker_price_rejects_non_positive_price(self) -> None:
        self.login_admin()

        with self.assertRaisesRegex(ValueError, "greater than 0"):
            admin_tools.update_ticker_price("AAPL", "0")


if __name__ == "__main__":
    unittest.main()
