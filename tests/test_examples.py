"""Validate the two assignment examples as different domain configurations."""

import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

from src.application import translate
from src.errors import ConfigError


def read_example(name):
    """Translate an example and independently parse its XML result."""
    source = Path("examples", name + ".cfg").read_text(encoding="utf-8-sig")
    return xml.fromstring(translate(source)).find("dictionary")


class ExampleTests(unittest.TestCase):
    """Check the meaning of the examples, not only successful parsing."""

    def test_server_configuration(self):
        """Server settings include resolved ports, routes and log text."""
        root = read_example("server")
        network = root.find("entry[@name='NETWORK']/dictionary")
        self.assertEqual(network.findtext("entry[@name='PORT']/number"),
                         "8080")
        self.assertEqual(root.findtext("entry[@name='MAXCLIENTS']/number"),
                         "100")
        routes = root.findall("entry[@name='ROUTES']/array/item")
        self.assertEqual(len(routes), 2)
        path = "entry[@name='LOGGING']/dictionary/entry[@name='FORMAT']/string"
        self.assertEqual(root.findtext(path), "time || message & status")

    def test_course_configuration(self):
        """Course settings include numeric weights and a nested score scale."""
        root = read_example("course")
        self.assertEqual(root.findtext("entry[@name='GROUP']/string"),
                         "ИКБО-66-25")
        path = "entry[@name='SCALE']/dictionary/entry[@name='PASS']/number"
        self.assertEqual(root.findtext(path), "60")
        tasks = root.findall("entry[@name='TASKS']/array/item/dictionary")
        weights = [item.findtext("entry[@name='WEIGHT']/number")
                   for item in tasks]
        self.assertEqual(weights, [".4", ".6"])
        self.assertEqual(len(root.find("entry[@name='EXTRA']/array")), 0)

    def test_error_examples(self):
        """Each distributed error example is rejected as documented."""
        for path in Path("examples/errors").glob("*.cfg"):
            with self.subTest(path=path), self.assertRaises(ConfigError):
                translate(path.read_text(encoding="utf-8"))
