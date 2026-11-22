"""Exercise every syntax construct and malformed source forms."""

import unittest

from src.errors import ConfigError
from src.parser import parse


class ParserTests(unittest.TestCase):
    """Grammar behavior is checked through the public parser interface."""

    def test_number_forms(self):
        """Integers, decimals and exponent forms preserve their spelling."""
        cases = ["0", "42", "-12", "3.5", "2.", ".75", "-.5",
                 "1e3", "-2.5E-2", "1.e+2", "0007", "12345678901234567890"]
        for source in cases:
            with self.subTest(source=source):
                value = parse(source).root
                self.assertEqual((value.kind, value.data), ("number", source))

    def test_invalid_numbers(self):
        """A number must match the assignment's complete syntax."""
        for source in ["+1", ".", "--1", "1e", "1e+", "NaN", "0x10"]:
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_strings(self):
        """Strings preserve Unicode, whitespace and punctuation."""
        for value in ["", "Привет", " a & <b> ", "line1\nline2", "\t\r\n"]:
            with self.subTest(value=value):
                self.assertEqual(parse("[[" + value + "]]").root.data, value)

    def test_comment_markers_inside_strings(self):
        """Comment markers and references inside strings are literal text."""
        value = "|| not a comment; $NAME$ { X = (1); }"
        self.assertEqual(parse("[[" + value + "]]").root.data, value)

    def test_comments_between_tokens(self):
        """Comments may appear at line ends or between grammar tokens."""
        source = "|| heading\n{ A || key\n = (1, || item\n 2); } || end"
        array = parse(source).root.data[0].value
        self.assertEqual([item.data for item in array.data], ["1", "2"])

    def test_empty_containers(self):
        """Empty arrays and dictionaries are valid and distinct."""
        self.assertEqual(parse("()").root.kind, "array")
        self.assertEqual(parse("{}").root.kind, "dictionary")
        self.assertEqual(parse("()").root.data, ())
        self.assertEqual(parse("{}").root.data, ())

    def test_mixed_nested_array(self):
        """Arrays can contain every value kind and further containers."""
        value = parse("(1, [[two]], (3), { A = 4; })").root
        self.assertEqual([item.kind for item in value.data],
                         ["number", "string", "array", "dictionary"])

    def test_nested_dictionary(self):
        """Dictionary values may themselves be dictionaries or arrays."""
        root = parse("{ A = { B = (1, [[x]]); }; }").root
        nested = root.data[0].value
        self.assertEqual(nested.kind, "dictionary")
        self.assertEqual(nested.data[0].value.kind, "array")

    def test_uppercase_names(self):
        """Names consist only of uppercase Latin letters."""
        for name in ["lower", "Ab", "A1", "A_B", "АБ", ""]:
            with self.subTest(name=name), self.assertRaises(ConfigError):
                parse("{" + name + " = 1; }")

    def test_duplicate_keys(self):
        """A duplicate key reports the second occurrence's position."""
        with self.assertRaises(ConfigError) as caught:
            parse("{\n A = 1;\n A = 2;\n}")
        self.assertEqual(caught.exception.line, 3)
        self.assertEqual(caught.exception.column, 2)
        self.assertIn("Duplicate key", str(caught.exception))

    def test_missing_punctuation(self):
        """Commas, equals signs, closing brackets and semicolons matter."""
        cases = ["(1 2)", "(1,)", "(1", "{ A 1; }", "{ A = 1 }",
                 "{ A = 1;", "[[open", "$NAME", "{ A: 1; }"]
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_single_root_required(self):
        """Empty input, declarations alone and extra roots are rejected."""
        for source in ["", "|| only comment", "A: 1", "1 2", "{} {}"]:
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_declarations_and_reference_syntax(self):
        """The syntax tree retains declarations and reference positions."""
        document = parse("A: 2\nB: (1, $A$)\n{ C = $B$; }")
        self.assertEqual([item.name for item in document.declarations],
                         ["A", "B"])
        reference = document.root.data[0].value
        self.assertEqual((reference.kind, reference.data), ("reference", "B"))

    def test_error_location(self):
        """Unexpected characters point to their actual source line."""
        with self.assertRaises(ConfigError) as caught:
            parse("{\n A = @;\n}")
        self.assertEqual(caught.exception.line, 2)
        self.assertEqual(caught.exception.column, 6)

    def test_eof_location(self):
        """An unclosed container reports the real end of the file."""
        with self.assertRaises(ConfigError) as caught:
            parse("{\n A = 1;\n")
        self.assertEqual(caught.exception.line, 3)
        self.assertEqual(caught.exception.column, 1)

    def test_missing_semicolon_message(self):
        """The diagnostic identifies the missing delimiter precisely."""
        with self.assertRaises(ConfigError) as caught:
            parse("{ A = 8080\n}")
        self.assertIn("expected ;", str(caught.exception))
