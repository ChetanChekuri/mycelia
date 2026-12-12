"""Exercise the line editor and terminal stream without a live research run."""

import io
import os
import unittest
from unittest.mock import Mock, patch

from mycelia import ui


class KeyboardTests(unittest.TestCase):
    def setUp(self):
        self.console = Mock(buffer="", cursor=0)
        self.keyboard = ui.Keyboard(self.console)

    def type_keys(self, text):
        self.keyboard._feed(text)
        with patch.object(self.keyboard, "_read"):
            return self.keyboard.poll()

    def test_cursor_and_delete(self):
        self.assertEqual(self.type_keys("ac\x1b[Db\x1b[C!\x1b[H\x1b[3~\x1b[F?\n"), "bc!?")
        self.assertEqual((self.console.buffer, self.console.cursor), ("", 0))
        self.assertEqual(self.type_keys("one two three\x17\x7f\x01\x06\x15\x05\x02\x0b\n"), "ne tw")

    def test_history_preserves_draft_and_insertion_point(self):
        self.assertEqual(self.type_keys("prior\r"), "prior")
        self.type_keys("ac\x1b[D\x1b[A")
        self.assertEqual(self.console.buffer, "prior")
        self.assertEqual(self.type_keys("\x1b[Bb\n"), "abc")

    def test_tab_completes_only_command(self):
        self.assertEqual(self.type_keys("/foc\talpha\t\n"), "/focus alpha")
        self.assertEqual(self.type_keys("/re\t\n"), "/re")
        self.assertEqual(self.type_keys("/bad\t\n"), "/bad")

    def test_split_escape_and_page_actions(self):
        self.type_keys("draft\x1b[")
        self.type_keys("5~\x1b[6~\x1bOP\x1bOQ\x1bOR\x1bOS\x1b[15~")
        self.assertEqual([call.args[0] for call in self.console.navigate.call_args_list],
                         ["up", "down", "activity", "workers", "findings", "questions"])
        self.assertEqual(self.console.buffer, "draft")
        self.type_keys("\x1b")
        self.assertEqual(self.type_keys("!\n"), "draft!")
        self.console.navigate.assert_called_with("escape")

    def test_paste_cannot_execute_commands(self):
        self.assertIsNone(self.type_keys("\x1b[20"))
        self.assertIsNone(self.type_keys("0~note\n/quit\x04\x1b[5~\tnow\x1b[20"))
        self.assertEqual(self.type_keys("1~\r"), "note /quit now")
        self.console.navigate.assert_not_called()

    def test_buffered_commands_and_interrupts(self):
        self.assertEqual(self.type_keys("a\nb\n\x03\x04"), "a")
        self.assertEqual(self.keyboard.poll(), "b")
        self.assertEqual(self.keyboard.poll(), "\x03")
        self.assertEqual(self.keyboard.poll(), "/quit")

    def test_dashboard_menu_intercepts_navigation_and_accepts_enter(self):
        def accept(key):
            if key == "enter":
                self.console.buffer = "/review"
                return False
            return True

        with patch.object(type(self.console), "menu_key", create=True, side_effect=accept) as menu:
            self.assertEqual(self.type_keys("/re\x1b[B\x1b[A\t\x1b\n"), "/review")
            self.assertEqual([call.args[0] for call in menu.call_args_list],
                             ["next", "prev", "tab", "escape", "enter"])
            self.console.navigate.assert_not_called()
            menu.side_effect = lambda key: key == "enter"
            self.assertIsNone(self.type_keys("/foc\t\r"))
            self.assertEqual(self.console.buffer, "/focus ")
            self.assertEqual(self.keyboard.history, ["/review"])

    def test_dashboard_help_shortcut_excludes_pasted_text(self):
        with patch.object(type(self.console), "menu_key", create=True, return_value=False):
            self.assertEqual(self.type_keys("?"), "/help")
            self.assertEqual(self.type_keys("why?\n"), "why?")
            self.assertIsNone(self.type_keys("\x1b[200~?text\x1b[201~"))
            self.assertEqual(self.type_keys("\n"), "?text")
        self.assertEqual(self.type_keys("?\n"), "?")

    def test_windows_extended_keys_split_across_polls(self):
        pending = list("ac\xe0")
        crt = Mock(kbhit=lambda: bool(pending), getwch=lambda: pending.pop(0))
        with patch.object(ui, "WINDOWS", True), patch.object(ui, "msvcrt", crt, create=True):
            self.assertIsNone(self.keyboard.poll())
            pending.extend("Kb\x00<\r")
            self.assertEqual(self.keyboard.poll(), "abc")
        self.console.navigate.assert_called_with("workers")

    @unittest.skipIf(ui.WINDOWS, "POSIX terminal")
    def test_real_terminal_split_utf8_and_restore(self):
        import pty
        import termios

        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        with os.fdopen(slave, "r", encoding="utf-8") as stdin, \
                patch.object(ui.sys, "stdin", stdin), patch.object(ui.sys, "stdout", io.StringIO()):
            old = termios.tcgetattr(slave)
            with ui.Keyboard(self.console) as keyboard:
                os.write(master, b"foo \xc3")
                keyboard.poll()
                self.assertEqual(self.console.buffer, "foo ")
                os.write(master, b"\xa9\n/status\n")
                self.assertEqual(keyboard.poll(), "foo é")
                self.assertEqual(keyboard.poll(), "/status")
                keyboard._feed("\x1b")
                with patch.object(ui.time, "monotonic", return_value=keyboard._deadline + 1):
                    self.assertIsNone(keyboard.poll())
                self.console.navigate.assert_called_with("escape")
                os.write(master, b"\x03")
                self.assertEqual(keyboard.poll(), "\x03")
            # PENDIN is a kernel-set transient flag on BSD/macOS (retype pending
            # input); it is not part of the settings the code restores.
            pendin = getattr(termios, "PENDIN", 0)
            restored = termios.tcgetattr(slave)
            old[3] &= ~pendin
            restored[3] &= ~pendin
            self.assertEqual(restored, old)
