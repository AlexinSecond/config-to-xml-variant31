"""Readable language errors with a source line and column."""


class ConfigError(ValueError):
    """Report a syntax or semantic problem without a Python traceback."""

    def __init__(self, message, line, column):
        """Store the source position and a human-readable description."""
        self.line = line
        self.column = column
        super().__init__(f"Line {line}, column {column}: {message}")
