"""Check file conversion, encoding and preservation on failures."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as xml

from src.application import convert_file
from src.errors import ConfigError


class FileTests(unittest.TestCase):
    """Filesystem tests use isolated temporary directories only."""

    def test_bom_paths_and_new_directory(self):
        """BOM, Cyrillic paths and missing output directories work."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "вход с пробелами.cfg"
            output = Path(folder) / "новая папка" / "результат.xml"
            data = '\ufeff{ NAME = [[Привет]]; }'.encode("utf-8")
            source.write_bytes(data)
            convert_file(source, output)
            self.assertEqual(source.read_bytes(), data)
            value = xml.parse(output).findtext("dictionary/entry/string")
            self.assertEqual(value, "Привет")

    def test_source_crlf_preserved_in_string(self):
        """Reading bytes avoids silently normalizing multiline strings."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            source.write_bytes(b"[[first\r\nsecond]]")
            convert_file(source, output)
            self.assertEqual(xml.parse(output).findtext("string"),
                             "first\r\nsecond")

    def test_invalid_source_preserves_previous_result(self):
        """A syntax error does not truncate an existing XML output."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            source.write_text("{ A = ; }", encoding="utf-8")
            output.write_bytes(b"previous result")
            with self.assertRaises(ConfigError):
                convert_file(source, output)
            self.assertEqual(output.read_bytes(), b"previous result")

    def test_semantic_error_creates_no_output(self):
        """Unknown references cannot leave an incomplete output directory."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.cfg"
            output = Path(folder) / "new" / "out.xml"
            source.write_text("$UNKNOWN$", encoding="utf-8")
            with self.assertRaises(ConfigError):
                convert_file(source, output)
            self.assertFalse(output.parent.exists())

    def test_same_file_rejected(self):
        """The input cannot be overwritten with its translated XML."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.cfg"
            source.write_bytes(b"1")
            with self.assertRaises(ValueError):
                convert_file(source, source)
            self.assertEqual(source.read_bytes(), b"1")

    def test_hard_link_rejected(self):
        """A different name for the same input file is also protected."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            source.write_bytes(b"1")
            os.link(source, output)
            with self.assertRaises(ValueError):
                convert_file(source, output)
            self.assertEqual(source.read_bytes(), b"1")

    def test_invalid_utf8(self):
        """Non-UTF-8 bytes are reported rather than silently replaced."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            source.write_bytes(b"\xff\xfe")
            with self.assertRaises(UnicodeError):
                convert_file(source, output)
            self.assertFalse(output.exists())

    def test_output_is_directory(self):
        """A directory cannot be used as a result filename."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.cfg"
            source.write_bytes(b"1")
            with self.assertRaises(ValueError):
                convert_file(source, Path(folder))

    def test_failed_replace_preserves_result(self):
        """A failed final rename preserves old data and removes temp files."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            source.write_bytes(b"2")
            output.write_bytes(b"old")
            with patch.object(Path, "replace", side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    convert_file(source, output)
            self.assertEqual(output.read_bytes(), b"old")
            remaining = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(remaining, ["in.cfg", "out.xml"])

    def test_missing_input(self):
        """Missing input does not create a result file."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "in.cfg", Path(folder) / "out.xml"
            with self.assertRaises(FileNotFoundError):
                convert_file(source, output)
            self.assertFalse(output.exists())
