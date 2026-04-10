import unittest
from unittest.mock import patch

from backend import account, auth, store


class AccountTests(unittest.TestCase):
    def setUp(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()
        store.add_user("alice", "secret", initial_balance=100.0)

    def tearDown(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

    def login_user(self) -> None:
        auth.login_user("alice", "secret")

    def test_get_current_user_profile_returns_none_when_logged_out(self) -> None:
        self.assertIsNone(account.get_current_user_profile())

    def test_get_current_user_profile_returns_none_for_admin(self) -> None:
        store.add_admin("root", "adminpass")
        auth.login_admin("root", "adminpass")

        self.assertIsNone(account.get_current_user_profile())

    @patch("backend.trading.get_portfolio_summary")
    def test_get_current_user_profile_returns_profile_summary(self, mock_portfolio) -> None:
        self.login_user()
        user = store.get_users()["alice"]
        user["holdings"] = {"AAPL": {"shares": 2, "average_cost": 50.0}}
        user["transaction_history"].append(
            {
                "type": "buy",
                "amount": 100.0,
                "balance_after": 0.0,
                "timestamp": "2026-03-16T12:00:00",
                "symbol": "AAPL",
                "shares": 2,
                "price_per_share": 50.0,
            }
        )
        mock_portfolio.return_value = {
            "cash_balance": 100.0,
            "portfolio_value": 120.0,
            "total_account_value": 220.0,
            "holdings": [
                {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "shares": 2,
                    "average_cost": 50.0,
                    "latest_price": 60.0,
                    "cost_basis": 100.0,
                    "market_value": 120.0,
                    "gain_loss": 20.0,
                }
            ],
        }

        profile = account.get_current_user_profile()

        self.assertEqual("alice", profile["username"])
        self.assertEqual(100.0, profile["balance"])
        self.assertEqual(100.0, profile["cash_balance"])
        self.assertEqual(120.0, profile["portfolio_value"])
        self.assertEqual(220.0, profile["total_account_value"])
        self.assertEqual(1, profile["holdings_count"])
        self.assertEqual(2, profile["transaction_count"])
        self.assertEqual("AAPL", profile["holdings"][0]["symbol"])
        mock_portfolio.assert_called_once_with()

    def test_get_balance_returns_current_balance(self) -> None:
        self.login_user()

        balance = account.get_balance()

        self.assertEqual(100.0, balance)

    def test_get_balance_requires_regular_user(self) -> None:
        with self.assertRaisesRegex(ValueError, "regular user must be logged in"):
            account.get_balance()

    def test_get_transaction_history_returns_newest_first(self) -> None:
        self.login_user()
        user = store.get_users()["alice"]
        user["transaction_history"] = [
            {
                "type": "deposit",
                "amount": 100.0,
                "balance_after": 100.0,
                "timestamp": "2026-03-16T09:00:00",
            },
            {
                "type": "withdraw",
                "amount": 25.0,
                "balance_after": 75.0,
                "timestamp": "2026-03-16T10:00:00",
            },
        ]

        history = account.get_transaction_history()

        self.assertEqual("withdraw", history[0]["type"])
        self.assertEqual("deposit", history[1]["type"])

    @patch("backend.store.add_transaction")
    def test_deposit_money_updates_balance_and_records_transaction(self, mock_add_transaction) -> None:
        self.login_user()

        new_balance = account.deposit_money("10.555")

        self.assertEqual(110.55, new_balance)
        self.assertEqual(110.55, store.get_users()["alice"]["liquid_money"])
        self.assertEqual(110.55, store.get_users()["alice"]["net_deposits"])
        mock_add_transaction.assert_called_once_with("alice", "deposit", 10.55, 110.55)

    def test_deposit_money_rejects_invalid_amount(self) -> None:
        self.login_user()

        with self.assertRaisesRegex(ValueError, "valid number"):
            account.deposit_money("abc")

    @patch("backend.store.add_transaction")
    def test_withdraw_money_updates_balance_and_records_transaction(self, mock_add_transaction) -> None:
        self.login_user()

        new_balance = account.withdraw_money("30")

        self.assertEqual(70.0, new_balance)
        self.assertEqual(70.0, store.get_users()["alice"]["liquid_money"])
        self.assertEqual(70.0, store.get_users()["alice"]["net_deposits"])
        mock_add_transaction.assert_called_once_with("alice", "withdraw", 30.0, 70.0)

    def test_withdraw_money_rejects_insufficient_balance(self) -> None:
        self.login_user()

        with self.assertRaisesRegex(ValueError, "Insufficient balance"):
            account.withdraw_money("500")


if __name__ == "__main__":
    unittest.main()
