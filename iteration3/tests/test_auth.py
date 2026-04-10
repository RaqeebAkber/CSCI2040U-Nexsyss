import unittest

from backend import auth, store


class AuthTests(unittest.TestCase):
    def setUp(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

    def tearDown(self) -> None:
        auth.logout()
        store.get_users().clear()
        store.get_admins().clear()
        store.get_tickers().clear()
        store.get_prices().clear()

    def test_login_user_success_sets_session(self) -> None:
        store.add_user("alice", "secret", initial_balance=20.0)

        result = auth.login_user("alice", "secret")

        self.assertTrue(result)
        self.assertTrue(auth.is_logged_in())
        self.assertEqual("alice", auth.current_user())
        self.assertEqual("user", auth.current_role())

    def test_login_user_failure_returns_false(self) -> None:
        store.add_user("alice", "secret", initial_balance=20.0)

        result = auth.login_user("alice", "wrong")

        self.assertFalse(result)
        self.assertFalse(auth.is_logged_in())
        self.assertIsNone(auth.current_user())
        self.assertIsNone(auth.current_role())

    def test_login_admin_success_sets_session(self) -> None:
        store.add_admin("root", "adminpass")

        result = auth.login_admin("root", "adminpass")

        self.assertTrue(result)
        self.assertTrue(auth.is_logged_in())
        self.assertEqual("root", auth.current_user())
        self.assertEqual("admin", auth.current_role())

    def test_login_admin_failure_returns_false(self) -> None:
        store.add_admin("root", "adminpass")

        result = auth.login_admin("root", "wrong")

        self.assertFalse(result)
        self.assertFalse(auth.is_logged_in())
        self.assertIsNone(auth.current_user())
        self.assertIsNone(auth.current_role())

    def test_register_user_strips_input_and_creates_account(self) -> None:
        result = auth.register_user("  new_user  ", "  pass123  ", initial_balance=25.5)

        self.assertTrue(result)
        self.assertIn("new_user", store.get_users())
        self.assertEqual("pass123", store.get_users()["new_user"]["password"])
        self.assertEqual(25.5, store.get_users()["new_user"]["liquid_money"])
        self.assertEqual(1, len(store.get_users()["new_user"]["transaction_history"]))

    def test_register_user_rejects_empty_username(self) -> None:
        with self.assertRaisesRegex(ValueError, "Username cannot be empty"):
            auth.register_user("   ", "pass123")

    def test_register_user_rejects_reserved_admin_username(self) -> None:
        store.add_admin("admin_name", "adminpass")

        with self.assertRaisesRegex(ValueError, "reserved by an admin account"):
            auth.register_user("admin_name", "pass123")

    def test_register_user_rejects_duplicate_username(self) -> None:
        store.add_user("alice", "secret")

        with self.assertRaisesRegex(ValueError, "already exists"):
            auth.register_user("alice", "newpass")

    def test_logout_clears_current_session(self) -> None:
        store.add_user("alice", "secret")
        auth.login_user("alice", "secret")

        auth.logout()

        self.assertFalse(auth.is_logged_in())
        self.assertIsNone(auth.current_user())
        self.assertIsNone(auth.current_role())

    def test_session_helpers_return_empty_values_when_logged_out(self) -> None:
        self.assertFalse(auth.is_logged_in())
        self.assertIsNone(auth.current_user())
        self.assertIsNone(auth.current_role())


if __name__ == "__main__":
    unittest.main()
