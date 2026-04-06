"""
Unit tests for backend/account.py
Tests every method: get_current_user_profile, get_balance,
get_transaction_history, deposit_money, withdraw_money.
Uses unittest.mock to patch auth and store.
"""

import unittest
from unittest.mock import patch, MagicMock


def _make_user(balance=500.0, holdings=None, history=None):
    """Helper: build a minimal user record dict."""
    return {
        "password": "x",
        "liquid_money": balance,
        "holdings": holdings or {},
        "transaction_history": list(history or []),
    }


class TestGetCurrentUserProfile(unittest.TestCase):
    """Tests for account.get_current_user_profile()"""

    def setUp(self):
        import backend.account as account
        self.account = account

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={
        "alice": _make_user(balance=250.0, holdings={"AAPL": {"shares": 1, "average_cost": 100.0}}, history=[{"type": "deposit"}])
    })
    def test_returns_profile_dict_for_logged_in_user(self, _s, _u, _r):
        profile = self.account.get_current_user_profile()
        self.assertIsNotNone(profile)
        self.assertEqual(profile["username"], "alice")
        self.assertEqual(profile["balance"], 250.0)
        self.assertEqual(profile["holdings_count"], 1)
        self.assertEqual(profile["transaction_count"], 1)

    @patch("backend.account.auth.current_role", return_value=None)
    @patch("backend.account.auth.current_user", return_value=None)
    def test_returns_none_when_not_logged_in(self, _u, _r):
        self.assertIsNone(self.account.get_current_user_profile())

    @patch("backend.account.auth.current_role", return_value="admin")
    @patch("backend.account.auth.current_user", return_value="admin")
    def test_returns_none_for_admin_role(self, _u, _r):
        self.assertIsNone(self.account.get_current_user_profile())

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={
        "alice": _make_user(balance=0.0)
    })
    def test_transaction_history_is_list(self, _s, _u, _r):
        profile = self.account.get_current_user_profile()
        self.assertIsInstance(profile["transaction_history"], list)


class TestGetBalance(unittest.TestCase):
    """Tests for account.get_balance()"""

    def setUp(self):
        import backend.account as account
        self.account = account

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={"alice": _make_user(balance=123.45)})
    def test_returns_correct_balance(self, _s, _u, _r):
        self.assertEqual(self.account.get_balance(), 123.45)

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={"alice": _make_user(balance=0.0)})
    def test_returns_zero_balance(self, _s, _u, _r):
        self.assertEqual(self.account.get_balance(), 0.0)

    @patch("backend.account.auth.current_role", return_value=None)
    @patch("backend.account.auth.current_user", return_value=None)
    def test_raises_when_not_logged_in(self, _u, _r):
        with self.assertRaises(ValueError):
            self.account.get_balance()

    @patch("backend.account.auth.current_role", return_value="admin")
    @patch("backend.account.auth.current_user", return_value="admin")
    def test_raises_for_admin_role(self, _u, _r):
        with self.assertRaises(ValueError):
            self.account.get_balance()


class TestGetTransactionHistory(unittest.TestCase):
    """Tests for account.get_transaction_history()"""

    def setUp(self):
        import backend.account as account
        self.account = account

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={
        "alice": _make_user(history=[
            {"type": "deposit", "amount": 100.0},
            {"type": "buy",     "amount": 50.0},
        ])
    })
    def test_returns_history_in_reverse_order(self, _s, _u, _r):
        history = self.account.get_transaction_history()
        self.assertEqual(history[0]["type"], "buy")
        self.assertEqual(history[1]["type"], "deposit")

    @patch("backend.account.auth.current_role", return_value="user")
    @patch("backend.account.auth.current_user", return_value="alice")
    @patch("backend.account.store.get_users", return_value={"alice": _make_user()})
    def test_returns_empty_list_when_no_history(self, _s, _u, _r):
        self.assertEqual(self.account.get_transaction_history(), [])

    @patch("backend.account.auth.current_role", return_value=None)
    @patch("backend.account.auth.current_user", return_value=None)
    def test_raises_when_not_logged_in(self, _u, _r):
        with self.assertRaises(ValueError):
            self.account.get_transaction_history()


class TestDepositMoney(unittest.TestCase):
    """Tests for account.deposit_money()"""

    def setUp(self):
        import backend.account as account
        self.account = account

    def _patch_user(self, balance=200.0):
        user_record = _make_user(balance=balance)
        users = {"alice": user_record}
        return (
            patch("backend.account.auth.current_role", return_value="user"),
            patch("backend.account.auth.current_user", return_value="alice"),
            patch("backend.account.store.get_users", return_value=users),
            patch("backend.account.store.add_transaction"),
            user_record,
        )

    def test_deposit_increases_balance(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=200.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            new_bal = self.account.deposit_money(50.0)
        self.assertEqual(new_bal, 250.0)

    def test_deposit_returns_correct_new_balance(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=100.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            result = self.account.deposit_money(25.50)
        self.assertEqual(result, 125.50)

    def test_deposit_zero_raises_value_error(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user()
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.deposit_money(0)

    def test_deposit_negative_raises_value_error(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user()
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.deposit_money(-10)

    def test_deposit_non_numeric_raises_value_error(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user()
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.deposit_money("abc")

    @patch("backend.account.auth.current_role", return_value=None)
    @patch("backend.account.auth.current_user", return_value=None)
    def test_deposit_raises_when_not_logged_in(self, _u, _r):
        with self.assertRaises(ValueError):
            self.account.deposit_money(100)


class TestWithdrawMoney(unittest.TestCase):
    """Tests for account.withdraw_money()"""

    def setUp(self):
        import backend.account as account
        self.account = account

    def test_withdraw_decreases_balance(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=300.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            new_bal = self.account.withdraw_money(100.0)
        self.assertEqual(new_bal, 200.0)

    def test_withdraw_exact_balance_succeeds(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=50.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            new_bal = self.account.withdraw_money(50.0)
        self.assertEqual(new_bal, 0.0)

    def test_withdraw_more_than_balance_raises(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=50.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.withdraw_money(100.0)

    def test_withdraw_zero_raises(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=100.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.withdraw_money(0)

    def test_withdraw_negative_raises(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=100.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.withdraw_money(-5)

    def test_withdraw_non_numeric_raises(self):
        p_role = patch("backend.account.auth.current_role", return_value="user")
        p_user = patch("backend.account.auth.current_user", return_value="alice")
        user_rec = _make_user(balance=100.0)
        p_store = patch("backend.account.store.get_users", return_value={"alice": user_rec})
        p_tx    = patch("backend.account.store.add_transaction")
        with p_role, p_user, p_store, p_tx:
            with self.assertRaises(ValueError):
                self.account.withdraw_money("lots")

    @patch("backend.account.auth.current_role", return_value=None)
    @patch("backend.account.auth.current_user", return_value=None)
    def test_withdraw_raises_when_not_logged_in(self, _u, _r):
        with self.assertRaises(ValueError):
            self.account.withdraw_money(10)


if __name__ == "__main__":
    unittest.main()