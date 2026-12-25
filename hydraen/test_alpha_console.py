import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from unittest.mock import patch
from alpha_console import main, safe_terminal


class ConsoleTests(unittest.TestCase):
    def test_explicit_demo_no_live_adapter(self):
        output = StringIO()
        with patch("builtins.input", return_value="test"), patch("alpha_console.LocalOllama") as live, redirect_stdout(output):
            self.assertEqual(main(["--demo"]), 0)
        live.assert_not_called()
        self.assertIn("SYNTHETIC DEMO", output.getvalue())
        self.assertIn("execution disabled", output.getvalue())

    def test_unconfigured_local_provider_refused_before_prompt(self):
        with patch("builtins.input") as ask, patch("alpha_console.LocalOllama") as live, redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit):
                main(["--model", "fixture:latest"])
        ask.assert_not_called()
        live.assert_not_called()

    def test_terminal_control_is_not_executed(self):
        self.assertNotIn("\x1b", safe_terminal("\x1b[2J"))
        self.assertEqual(safe_terminal("hello\nworld"), "hello\nworld")
