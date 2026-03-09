"""
Authentication: user and admin login.
Simple check against the store (no passwords hashed in this demo).
"""
from typing import Optional, Literal
from . import store

# Who is logged in: ("user"|"admin", username) or None
_current: Optional[tuple] = None


def login_user(username: str, password: str) -> bool:
    """Try to log in as a regular user. Returns True if success."""
    global _current
    users = store.get_users()
    if username not in users or users[username]["password"] != password:
        return False
    _current = ("user", username)
    return True


def login_admin(username: str, password: str) -> bool:
    """Try to log in as admin. Returns True if success."""
    global _current
    admins = store.get_admins()
    if username not in admins or admins[username]["password"] != password:
        return False
    _current = ("admin", username)
    return True


def logout() -> None:
    global _current
    _current = None


def is_logged_in() -> bool:
    return _current is not None


def current_user() -> Optional[str]:
    """Logged-in username, or None."""
    return _current[1] if _current else None


def current_role() -> Optional[Literal["user", "admin"]]:
    """'user' or 'admin', or None if not logged in."""
    return _current[0] if _current else None
