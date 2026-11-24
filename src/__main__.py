"""First development step: validate syntax with Lark."""

import sys

from .cli import parse_args
from .errors import ConfigError
from .parser import parse

SUCCESS = 0
RUNTIME_ERROR = 1


def main(argv=None):
    """Check input syntax; XML output is introduced in a later step."""
    args = parse_args(argv)
    try:
        document = parse(args.input.read_text(encoding="utf-8-sig"))
        print(f"Syntax OK: {document.root.kind}")
    except (ConfigError, OSError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return RUNTIME_ERROR
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
