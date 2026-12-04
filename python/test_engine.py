import unittest
from browser_engine import BrowserEngine, HOME, InvariantError


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.b = BrowserEngine()

    def test_visit_back_forward(self):
        self.b.visit("a"); self.b.visit("b")
        self.b.back()
        self.assertEqual(self.b.tabs[0].current, "a")
        self.b.forward()
        self.assertEqual(self.b.tabs[0].current, "b")

    def test_visit_after_back_replaces_forward_history(self):
        for p in ("a", "b", "c"):
            self.b.visit(p)
        self.b.back(); self.b.back()
        self.b.visit("d")
        self.assertEqual(self.b.tabs[0].history, [HOME, "a", "d"])
        self.assertFalse(self.b.forward())

    def test_back_and_forward_at_limits(self):
        self.assertFalse(self.b.back())
        self.assertFalse(self.b.forward())

    def test_independent_tab_histories(self):
        self.b.visit("a")
        self.b.new_tab("x"); self.b.visit("y")
        self.b.switch_tab(0)
        self.assertEqual(self.b.tabs[0].history, [HOME, "a"])
        self.assertEqual(self.b.tabs[1].history, [HOME, "x", "y"])

    def test_cycle_wraps_around(self):
        self.b.new_tab()
        self.b.cycle_tab()
        self.assertEqual(self.b.active, 0)

    def test_invalid_switch_rejected(self):
        self.assertFalse(self.b.switch_tab(5))
        self.assertFalse(self.b.switch_tab(-1))

    def test_every_action_is_logged(self):
        n = len(self.b.log)
        self.b.visit("a"); self.b.back(); self.b.new_tab()
        self.assertEqual(len(self.b.log), n + 3)

    def test_new_tab_with_url_logs_once(self):
        n = len(self.b.log)

        self.assertTrue(self.b.new_tab("e.com"))

        self.assertEqual(len(self.b.log), n + 1)
        self.assertEqual(self.b.log[-1]["action"], "new_tab")
        self.assertEqual(self.b.tabs[self.b.active].history, [HOME, "e.com"])

    def test_invalid_new_tab_does_not_change_state(self):
        old_tabs = self.b.tabs.copy()
        old_active = self.b.active
        old_log_count = len(self.b.log)

        self.assertFalse(self.b.new_tab("x" * 21))

        self.assertEqual(self.b.tabs, old_tabs)
        self.assertEqual(self.b.active, old_active)
        self.assertEqual(len(self.b.log), old_log_count + 1)
        self.assertFalse(self.b.log[-1]["ok"])
    
    def test_page_name_validation(self):
        self.assertTrue(self.b.visit("a" * 20))
        self.assertFalse(self.b.visit("b" * 21))
        self.assertFalse(self.b.visit(""))
        self.assertFalse(self.b.visit("a" * 20))

    def test_close_active_tab(self):
        self.b.new_tab()
        self.b.new_tab()

        self.assertTrue(self.b.close_tab(2))
        self.assertEqual(len(self.b.tabs), 2)
        self.assertEqual(self.b.active, 1)

        self.assertTrue(self.b.close_tab(1))
        self.assertEqual(len(self.b.tabs), 1)
        self.assertEqual(self.b.active, 0)

    def test_close_tab_before_active(self):
        self.b.new_tab()
        self.b.new_tab()

        self.b.switch_tab(2)
        active_tab = self.b.tabs[self.b.active]

        self.assertTrue(self.b.close_tab(0))

        self.assertEqual(len(self.b.tabs), 2)
        self.assertEqual(self.b.active, 1)
        self.assertIs(self.b.tabs[self.b.active], active_tab)

    def test_close_tab_after_active(self):
        self.b.new_tab()
        self.b.new_tab()

        self.b.switch_tab(0)
        active_tab = self.b.tabs[self.b.active]

        self.assertTrue(self.b.close_tab(2))

        self.assertEqual(len(self.b.tabs), 2)
        self.assertEqual(self.b.active, 0)
        self.assertIs(self.b.tabs[self.b.active], active_tab)

    def test_close_last_tab(self):
        self.assertTrue(self.b.close_tab(0))

        self.assertEqual(len(self.b.tabs), 0)
        self.assertEqual(self.b.active, -1)
        self.assertEqual(self.b.state(), "No tabs open.")

        self.assertFalse(self.b.back())
        self.assertFalse(self.b.forward())
        self.assertFalse(self.b.switch_tab(0))
        self.assertFalse(self.b.close_tab(0))

        self.assertTrue(self.b.new_tab())
        self.assertEqual(len(self.b.tabs), 1)
        self.assertEqual(self.b.active, 0)
        self.assertEqual(self.b.tabs[0].current, HOME)

    def test_previous_and_next_tab(self):
        self.b.new_tab()
        self.b.new_tab()

        self.assertTrue(self.b.cycle_tab(1))
        self.assertEqual(self.b.active, 0)

        self.assertTrue(self.b.cycle_tab(-1))
        self.assertEqual(self.b.active, 2)

        self.assertTrue(self.b.close_tab(2))
        self.assertTrue(self.b.close_tab(1))

        self.assertFalse(self.b.cycle_tab(1))
    
    def test_invariants_detect_corruption(self):
        self.b.tabs[0].pos = 99
        with self.assertRaises(InvariantError):
            self.b.check_invariants()


if __name__ == "__main__":
    unittest.main()
