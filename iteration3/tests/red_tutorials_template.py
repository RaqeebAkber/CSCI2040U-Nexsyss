"""
TDD template: Platform tutorials (in-app help / walkthroughs).

Purpose
-------
- Describes how the product could expose short tutorials that explain other
  features (login, exchange, admin tools, etc.).
- This file is intentionally NOT named test_*.py so it is skipped by:
    python -m unittest discover -s tests -t .
  That keeps the main suite green while this feature is still in the RED phase.

How to show RED vs GREEN
------------------------
- GREEN (current shipped tests):  ./scripts/run_tests.sh
- RED (this feature only):        ./scripts/run_platform_tutorials_tests.sh
  or:
    python3 -m unittest tests.red_tutorials_template -v

When you implement the feature
------------------------------
1. Add backend logic, e.g. backend/tutorials.py (or your chosen layout).
2. Move/rename this file to tests/test_platform_tutorials.py so discover picks it up.
3. Adjust imports and assertions to match your real API.
4. Remove or retire ./scripts/run_platform_tutorials_tests.sh if everything is one suite.

Expected API (sketch — change as you design)
--------------------------------------------
- list_tutorials() -> list of dicts with id, title, feature_key, summary, ...
- get_tutorial(tutorial_id: str) -> dict with steps / body
- mark_tutorial_seen(username: str, tutorial_id: str) -> None  (optional)
"""

import unittest

# RED: this import fails until you add backend/tutorials.py
from backend import tutorials


class PlatformTutorialsTemplateTests(unittest.TestCase):
    """Replace or extend these once tutorials exists."""

    def test_list_tutorials_returns_non_empty_catalog(self) -> None:
        rows = tutorials.list_tutorials()
        self.assertIsInstance(rows, list)
        self.assertGreater(len(rows), 0, "Catalog should list at least one tutorial.")

    def test_get_tutorial_returns_steps_for_known_id(self) -> None:
        catalog = tutorials.list_tutorials()
        self.assertGreater(len(catalog), 0)
        first_id = catalog[0]["id"]
        detail = tutorials.get_tutorial(first_id)
        self.assertIn("title", detail)
        self.assertIn("steps", detail)
        self.assertIsInstance(detail["steps"], list)
        self.assertGreater(len(detail["steps"]), 0)

    def test_get_tutorial_unknown_id_raises(self) -> None:
        with self.assertRaises(LookupError):
            tutorials.get_tutorial("nonexistent-tutorial-id")


if __name__ == "__main__":
    unittest.main()
