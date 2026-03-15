"""
Unit tests for backend/auth.py
Tests every method: login_user, login_admin, logout,
is_logged_in, current_user, current_role.
Uses unittest.mock to patch the store so no real data is needed.
"""

import unittest
from unittest.mock import patch

# Patch the store before importing auth so the module-level import is mocked
MOCK_USERS = {
    "alice": {"password": "secret"},
    "bob":   {"password": "hunter2"},
}
MOCK_ADMINS = {
    "admin": {"password": "adminpass"},
}


class TestAuthLoginUser(unittest.TestCase):
    """Tests for auth.login_user()"""

    def setUp(self):
        # Reset auth state before every test
        import backend.auth as auth
        auth._current = None
        self.auth = auth

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_correct_credentials_returns_true(self, _):
        self.assertTrue(self.auth.login_user("alice", "secret"))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_sets_current_user(self, _):
        self.auth.login_user("alice", "secret")
        self.assertEqual(self.auth.current_user(), "alice")

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_sets_role_to_user(self, _):
        self.auth.login_user("alice", "secret")
        self.assertEqual(self.auth.current_role(), "user")

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_wrong_password_returns_false(self, _):
        self.assertFalse(self.auth.login_user("alice", "wrongpass"))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_wrong_password_does_not_set_session(self, _):
        self.auth.login_user("alice", "wrongpass")
        self.assertIsNone(self.auth.current_user())

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_unknown_username_returns_false(self, _):
        self.assertFalse(self.auth.login_user("nobody", "secret"))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_empty_username_returns_false(self, _):
        self.assertFalse(self.auth.login_user("", "secret"))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_empty_password_returns_false(self, _):
        self.assertFalse(self.auth.login_user("alice", ""))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_user_case_sensitive_username(self, _):
        # "Alice" != "alice"
        self.assertFalse(self.auth.login_user("Alice", "secret"))

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_login_second_user_overwrites_session(self, _):
        self.auth.login_user("alice", "secret")
        self.auth.login_user("bob", "hunter2")
        self.assertEqual(self.auth.current_user(), "bob")


class TestAuthLoginAdmin(unittest.TestCase):
    """Tests for auth.login_admin()"""

    def setUp(self):
        import backend.auth as auth
        auth._current = None
        self.auth = auth

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_login_admin_correct_credentials_returns_true(self, _):
        self.assertTrue(self.auth.login_admin("admin", "adminpass"))

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_login_admin_sets_role_to_admin(self, _):
        self.auth.login_admin("admin", "adminpass")
        self.assertEqual(self.auth.current_role(), "admin")

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_login_admin_sets_current_user(self, _):
        self.auth.login_admin("admin", "adminpass")
        self.assertEqual(self.auth.current_user(), "admin")

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_login_admin_wrong_password_returns_false(self, _):
        self.assertFalse(self.auth.login_admin("admin", "bad"))

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_login_admin_unknown_username_returns_false(self, _):
        self.assertFalse(self.auth.login_admin("ghost", "adminpass"))


class TestAuthLogout(unittest.TestCase):
    """Tests for auth.logout()"""

    def setUp(self):
        import backend.auth as auth
        auth._current = None
        self.auth = auth

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_logout_clears_current_user(self, _):
        self.auth.login_user("alice", "secret")
        self.auth.logout()
        self.assertIsNone(self.auth.current_user())

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_logout_clears_current_role(self, _):
        self.auth.login_user("alice", "secret")
        self.auth.logout()
        self.assertIsNone(self.auth.current_role())

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_logout_makes_is_logged_in_false(self, _):
        self.auth.login_user("alice", "secret")
        self.auth.logout()
        self.assertFalse(self.auth.is_logged_in())

    def test_logout_when_not_logged_in_does_not_raise(self):
        # Should be safe to call with no active session
        try:
            self.auth.logout()
        except Exception as e:
            self.fail(f"logout() raised unexpectedly: {e}")


class TestAuthIsLoggedIn(unittest.TestCase):
    """Tests for auth.is_logged_in()"""

    def setUp(self):
        import backend.auth as auth
        auth._current = None
        self.auth = auth

    def test_is_logged_in_false_when_no_session(self):
        self.assertFalse(self.auth.is_logged_in())

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_is_logged_in_true_after_login(self, _):
        self.auth.login_user("alice", "secret")
        self.assertTrue(self.auth.is_logged_in())


class TestAuthCurrentUserAndRole(unittest.TestCase):
    """Tests for auth.current_user() and auth.current_role()"""

    def setUp(self):
        import backend.auth as auth
        auth._current = None
        self.auth = auth

    def test_current_user_none_when_not_logged_in(self):
        self.assertIsNone(self.auth.current_user())

    def test_current_role_none_when_not_logged_in(self):
        self.assertIsNone(self.auth.current_role())

    @patch("backend.auth.store.get_users", return_value=MOCK_USERS)
    def test_current_user_returns_username_after_login(self, _):
        self.auth.login_user("bob", "hunter2")
        self.assertEqual(self.auth.current_user(), "bob")

    @patch("backend.auth.store.get_admins", return_value=MOCK_ADMINS)
    def test_current_role_is_admin_after_admin_login(self, _):
        self.auth.login_admin("admin", "adminpass")
        self.assertEqual(self.auth.current_role(), "admin")


if __name__ == "__main__":
    unittest.main()