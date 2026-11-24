"""Command-line input and output paths."""

import argparse
from pathlib import Path


def parse_args(argv=None):
    """Require explicit file paths; leave file errors to the application."""
    parser = argparse.ArgumentParser(description="Variant 31: config to XML")
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="UTF-8 source configuration")
    parser.add_argument("-o", "--output", required=True, type=Path,
                        help="destination XML file")
    return parser.parse_args(argv)
