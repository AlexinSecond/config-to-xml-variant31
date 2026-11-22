"""Check compile-time substitution for every supported value kind."""

import unittest

from src.constants import resolve
from src.errors import ConfigError
from src.parser import parse


class ConstantsTests(unittest.TestCase):
    """Each translation has its own immutable resolved values."""

    def test_numeric_constant(self):
        """A reference may be the entire root value."""
        value = resolve(parse("LIMIT: -1.5e2\n$LIMIT$"))
        self.assertEqual((value.kind, value.data), ("number", "-1.5e2"))

    def test_string_constant(self):
        """String constants preserve Unicode and literal delimiters."""
        value = resolve(parse("NAME: [[Сервер || $OTHER$]]\n$NAME$"))
        self.assertEqual(value.data, "Сервер || $OTHER$")

    def test_array_constant(self):
        """Array constants may be reused in nested arrays."""
        root = resolve(parse("LIST: (1, [[x]])\n($LIST$, ($LIST$))"))
        self.assertEqual(root.data[0].kind, "array")
        self.assertEqual(root.data[1].data[0].data[1].data, "x")

    def test_dictionary_constant(self):
        """A declared dictionary can be substituted into another dictionary."""
        root = resolve(parse("CFG: { X = 1; }\n{ COPY = $CFG$; }"))
        self.assertEqual(root.data[0].value.data[0].name, "X")
        self.assertEqual(root.data[0].value.data[0].value.data, "1")

    def test_reference_to_earlier_constant(self):
        """Declarations can refer to preceding declarations."""
        root = resolve(parse("A: 7\nB: $A$\nC: ($B$)\n$C$"))
        self.assertEqual(root.data[0].data, "7")

    def test_references_in_nested_structures(self):
        """References are substituted in dictionary and array contents."""
        root = resolve(parse("N: 9\n{ A = ($N$, { B = $N$; }); }"))
        array = root.data[0].value
        self.assertEqual(array.data[0].data, "9")
        self.assertEqual(array.data[1].data[0].value.data, "9")

    def test_unknown_reference_location(self):
        """An unknown reference identifies the use site."""
        with self.assertRaises(ConfigError) as caught:
            resolve(parse("{\n A = $MISSING$;\n}"))
        self.assertEqual(caught.exception.line, 2)
        self.assertEqual(caught.exception.column, 6)

    def test_forward_reference(self):
        """A declaration cannot depend on a later declaration."""
        with self.assertRaises(ConfigError):
            resolve(parse("A: $B$\nB: 1\n$A$"))

    def test_self_reference(self):
        """Self references cannot create an infinite expansion."""
        with self.assertRaises(ConfigError):
            resolve(parse("A: $A$\n$A$"))

    def test_mutual_reference(self):
        """A mutual reference is rejected at its first unknown name."""
        with self.assertRaises(ConfigError):
            resolve(parse("A: $B$\nB: $A$\n$A$"))

    def test_duplicate_declaration(self):
        """Constant redefinition is an error even when values are equal."""
        with self.assertRaises(ConfigError) as caught:
            resolve(parse("A: 1\nA: 1\n$A$"))
        self.assertEqual(caught.exception.line, 2)
        self.assertIn("Duplicate constant", str(caught.exception))

    def test_unused_declaration_is_checked(self):
        """An unused declaration is still part of semantic validation."""
        with self.assertRaises(ConfigError):
            resolve(parse("UNUSED: $MISSING$\n1"))

    def test_no_constant_leak_between_files(self):
        """A later translation cannot see constants from an earlier one."""
        resolve(parse("A: 1\n$A$"))
        with self.assertRaises(ConfigError):
            resolve(parse("$A$"))
