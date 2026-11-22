"""Check the XML result by independently reading its structure and data."""

import unittest
from xml.etree import ElementTree as xml

from src.application import translate
from src.errors import ConfigError


class XmlTests(unittest.TestCase):
    """Translation preserves types, order, values and string contents."""

    def test_number_and_string_stay_distinct(self):
        """A numeric string does not become a number."""
        root = xml.fromstring(translate("(12, [[12]])"))
        items = root.findall("array/item")
        self.assertEqual(items[0][0].tag, "number")
        self.assertEqual(items[1][0].tag, "string")
        self.assertEqual(items[0][0].text, items[1][0].text)

    def test_exact_numbers(self):
        """Large integers, decimals and exponents avoid float rounding."""
        for number in ["123456789012345678901", "-0.000001", "1.e+20"]:
            root = xml.fromstring(translate(number))
            self.assertEqual(root.findtext("number"), number)

    def test_xml_escaping(self):
        """XML metacharacters survive an XML decode without injection."""
        value = '<node attr="x">& текст</node>'
        data = translate("[[" + value + "]]")
        root = xml.fromstring(data)
        self.assertEqual(root.findtext("string"), value)
        self.assertIsNone(root.find(".//node"))

    def test_whitespace_strings(self):
        """Pretty printing and XML newline rules do not alter string data."""
        for value in [" ", "\t\n\r", " a\r\nb ", "\n\n"]:
            with self.subTest(value=value):
                data = translate("{ A = [[" + value + "]]; }")
                root = xml.fromstring(data)
                self.assertEqual(root.findtext("dictionary/entry/string"),
                                 value)

    def test_empty_values(self):
        """Empty strings, arrays and dictionaries keep distinct tags."""
        root = xml.fromstring(translate("([[]], (), {})"))
        items = root.findall("array/item")
        self.assertEqual([item[0].tag for item in items],
                         ["string", "array", "dictionary"])
        self.assertEqual(items[0].findtext("string"), "")

    def test_dictionary_order(self):
        """Keys are not sorted or lost during serialization."""
        root = xml.fromstring(translate("{ Z = 1; A = 2; M = 3; }"))
        self.assertEqual([item.get("name") for item in root[0]],
                         ["Z", "A", "M"])

    def test_nested_containers(self):
        """Multiple dictionary and array levels remain nested in XML."""
        root = xml.fromstring(translate("{ A = (({ B = [[x]]; })); }"))
        path = "dictionary/entry/array/item/array/item/dictionary/entry/string"
        self.assertEqual(root.findtext(path), "x")

    def test_resolved_constants_only(self):
        """Declarations vanish; their values occupy each reference site."""
        root = xml.fromstring(translate("N: 7\n{ A = $N$; B = ($N$); }"))
        self.assertEqual([node.text for node in root.iter("number")],
                         ["7", "7"])
        self.assertIsNone(root.find(".//reference"))
        self.assertIsNone(root.find(".//declaration"))

    def test_invalid_xml_character(self):
        """Invalid XML control characters produce a useful language error."""
        for character in ["\x00", "\x01", "\ufffe", "\uffff"]:
            with self.subTest(character=character):
                with self.assertRaises(ConfigError) as caught:
                    translate("[[" + character + "]]")
                self.assertIn("XML 1.0", str(caught.exception))

    def test_unicode_and_declaration(self):
        """The file declares UTF-8 and preserves non-ASCII text."""
        data = translate("[[Настройки сервера 🖥]]")
        self.assertTrue(data.startswith(b"<?xml"))
        self.assertIn(b"encoding='utf-8'", data)
        self.assertEqual(xml.fromstring(data).findtext("string"),
                         "Настройки сервера 🖥")
