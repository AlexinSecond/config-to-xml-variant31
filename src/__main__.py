"""Translate a configuration file to XML using command-line paths."""

import sys

from .cli import parse_args

SUCCESS = 0
RUNTIME_ERROR = 1


def main(argv=None):
    """Report success or a concise error without a Python traceback."""
    args = parse_args(argv)
    try:
        from .application import convert_file

        convert_file(args.input, args.output)
        print(f"XML saved: {args.output.resolve()}")
    except ModuleNotFoundError as error:
        print(f"Missing dependency: {error.name}. Run setup.bat or setup.sh.",
              file=sys.stderr)
        return RUNTIME_ERROR
    except RecursionError:
        print("Error: configuration nesting is too deep", file=sys.stderr)
        return RUNTIME_ERROR
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return RUNTIME_ERROR
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
