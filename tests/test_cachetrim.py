import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cachetrim.adb import AdbError, format_size, parse_df, parse_size
from cachetrim.cli import main

DF_BEFORE = (
    "Filesystem      Size  Used Avail Use% Mounted on\n"
    "/dev/block/dm-1 460G  270G  190G  59% /data\n"
)
DF_AFTER = (
    "Filesystem      Size  Used Avail Use% Mounted on\n"
    "/dev/block/dm-1 460G  258G  202G  57% /data\n"
)


class FakeRunner:
    """Stands in for subprocess.run and records every adb command."""

    def __init__(self):
        self.commands = []
        self.df_calls = 0

    def __call__(self, command, capture_output=True, text=True, timeout=None):
        self.commands.append(command)
        args = command[1:]
        if args[:1] == ["-s"]:
            args = args[2:]
        if args == ["get-state"]:
            output = "device\n"
        elif args[-1] == "ro.product.manufacturer":
            output = "samsung\n"
        elif args[-1] == "ro.product.model":
            output = "SM-S9280\n"
        elif args[:3] == ["shell", "df", "-h"]:
            self.df_calls += 1
            output = DF_BEFORE if self.df_calls == 1 else DF_AFTER
        elif args[:3] == ["shell", "pm", "trim-caches"]:
            output = ""
        else:  # pragma: no cover - guards against unexpected commands
            raise AssertionError(f"Unexpected command: {command}")
        return SimpleNamespace(returncode=0, stdout=output, stderr="")

    def trimmed(self):
        return any("trim-caches" in command for command in self.commands)


class ParseTests(unittest.TestCase):
    def test_parse_df(self):
        info = parse_df(DF_BEFORE)
        self.assertEqual(info.size, "460G")
        self.assertEqual(info.available, "190G")
        self.assertEqual(info.mount, "/data")

    def test_parse_df_rejects_garbage(self):
        with self.assertRaises(AdbError):
            parse_df("")

    def test_parse_and_format_size(self):
        self.assertEqual(parse_size("1G"), 1024**3)
        self.assertEqual(parse_size("3.5M"), int(3.5 * 1024**2))
        self.assertEqual(format_size(12 * 1024**3), "12.0 GB")
        with self.assertRaises(ValueError):
            parse_size("lots")


class CliTests(unittest.TestCase):
    def run_cli(self, argv, answer="y"):
        runner = FakeRunner()
        lines = []
        # Point --adb at this test file so find_adb accepts it; the fake
        # runner intercepts every command, so it is never executed.
        code = main(
            ["--adb", os.path.abspath(__file__)] + argv,
            runner=runner,
            input_fn=lambda prompt: answer,
            out=lines.append,
        )
        return code, runner, lines

    def test_dry_run_never_trims(self):
        code, runner, lines = self.run_cli(["--dry-run"])
        self.assertEqual(code, 0)
        self.assertFalse(runner.trimmed())
        self.assertTrue(any("Dry run" in line for line in lines))

    def test_declining_confirmation_never_trims(self):
        code, runner, _ = self.run_cli([], answer="n")
        self.assertEqual(code, 0)
        self.assertFalse(runner.trimmed())

    def test_yes_trims_and_reports_freed_space(self):
        code, runner, lines = self.run_cli(["--yes"])
        self.assertEqual(code, 0)
        self.assertTrue(runner.trimmed())
        self.assertTrue(any("12.0 GB" in line for line in lines))

    def test_traditional_chinese_interface(self):
        code, runner, lines = self.run_cli(["--yes", "--lang", "zh-TW"])
        self.assertEqual(code, 0)
        self.assertTrue(any("已連上" in line for line in lines))

    def test_serial_is_passed_through(self):
        code, runner, _ = self.run_cli(["--yes", "--serial", "R5CX123"])
        self.assertEqual(code, 0)
        self.assertTrue(all("-s" in command for command in runner.commands))


if __name__ == "__main__":
    unittest.main()
