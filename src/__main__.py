"""Second development step: parse and resolve constants."""

import sys

from .cli import parse_args
from .constants import resolve
from .errors import ConfigError
from .parser import parse

SUCCESS = 0
RUNTIME_ERROR = 1


def main(argv=None):
    """Check syntax and constants; XML output is added in the next step."""
    args = parse_args(argv)
    try:
        document = parse(args.input.read_text(encoding="utf-8-sig"))
        root = resolve(document)
        print(f"Constants resolved: {root.kind}")
    except (ConfigError, OSError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return RUNTIME_ERROR
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
