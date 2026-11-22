"""Exercise the public command-line program in separate Python processes."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

PROJECT = Path(__file__).resolve().parents[1]
PROCESS_TIMEOUT = 30


def execute(arguments, python_options=()):
    """Capture a real CLI invocation with deterministic text encoding."""
    return subprocess.run(
        [sys.executable, *python_options, "-m", "src", *arguments],
        cwd=PROJECT, env=dict(os.environ, PYTHONIOENCODING="utf-8"),
        capture_output=True, text=True, encoding="utf-8",
        timeout=PROCESS_TIMEOUT, check=False,
    )


class CliTests(unittest.TestCase):
    """CLI codes, diagnostics and saved files form the user contract."""

    def test_help(self):
        """Help lists both required paths and succeeds without input."""
        result = execute(["--help"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("--input", result.stdout)
        self.assertIn("--output", result.stdout)

    def test_required_options(self):
        """A missing argument is an argparse usage error."""
        for arguments in [[], ["--input", "in.cfg"], ["--output", "out.xml"]]:
            result = execute(arguments)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)

    def test_unknown_option(self):
        """Options from earlier assignments are not silently accepted."""
        result = execute(["-i", "in.cfg", "-o", "out.xml", "--ascii"])
        self.assertEqual(result.returncode, 2)

    def test_short_options_success(self):
        """Short aliases create a parseable output file at a spaced path."""
        with tempfile.TemporaryDirectory(prefix="cli space ") as folder:
            output = Path(folder) / "result.xml"
            result = execute(["-i", "examples/minimal.cfg", "-o", str(output)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(xml.parse(output).getroot().tag, "config")
            self.assertIn("XML saved:", result.stdout)

    def test_syntax_error_exit_code(self):
        """A malformed source reports its location without a traceback."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "bad.cfg", Path(folder) / "out.xml"
            source.write_text("{\n A = ;\n}", encoding="utf-8")
            result = execute(["--input", str(source), "--output", str(output)])
            self.assertEqual(result.returncode, 1)
            self.assertIn("Line 2, column", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(output.exists())

    def test_missing_file_exit_code(self):
        """File access failures have a nonzero result and short message."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "none.cfg", Path(folder) / "out.xml"
            result = execute(["-i", str(source), "-o", str(output)])
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)

    def test_missing_dependency_message(self):
        """Disabled site packages produce setup instructions, not a crash."""
        result = execute(["-i", "examples/minimal.cfg", "-o", "unused.xml"],
                         python_options=["-S"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing dependency: lark", result.stderr)
        self.assertIn("setup.bat", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
