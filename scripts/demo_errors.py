"""Run intentionally invalid inputs and verify the CLI error codes."""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_ERROR = 1
USAGE_ERROR = 2
PROCESS_TIMEOUT = 30


def demonstrate(arguments, expected):
    """Show one command and require its documented failure code."""
    print("\nArguments: " + " ".join(arguments), flush=True)
    result = subprocess.run([sys.executable, "-m", "src", *arguments],
                            cwd=ROOT, timeout=PROCESS_TIMEOUT, check=False)
    if result.returncode != expected:
        message = f"Expected exit code {expected}, got {result.returncode}"
        raise SystemExit(message)


def main():
    """Check syntax, name, reference, declaration and CLI failures."""
    cases = ("missing_semicolon", "unknown_constant", "invalid_name",
             "duplicate_constant")
    with tempfile.TemporaryDirectory() as folder:
        output = str(Path(folder) / "never-created.xml")
        for name in cases:
            source = f"examples/errors/{name}.cfg"
            demonstrate(["-i", source, "-o", output], RUNTIME_ERROR)
        demonstrate(["--input", "examples/server.cfg"], USAGE_ERROR)
    print("All expected errors were handled.")


if __name__ == "__main__":
    main()
