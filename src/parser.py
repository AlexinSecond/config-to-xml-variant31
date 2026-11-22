"""Use a real Lark LALR parser to construct the syntax tree."""

from functools import lru_cache
from pathlib import Path

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, VisitError

from .errors import ConfigError
from .model import Binding, Document, Value

STRING_BORDER = 2
TOKEN_LABELS = {
    "NAME": "uppercase name", "NUMBER": "number", "STRING": "[[string]]",
    "LPAR": "(", "RPAR": ")", "LBRACE": "{", "RBRACE": "}",
    "SEMICOLON": ";", "COMMA": ",", "EQUAL": "=", "COLON": ":",
    "DOLLAR": "$", "$END": "end of file",
}


@v_args(meta=True)
class BuildTree(Transformer):
    """Convert Lark branches to immutable application nodes."""

    def start(self, meta, children):
        """Separate declarations from the single root value."""
        return Document(tuple(children[:-1]), children[-1])

    def number(self, meta, children):
        """Preserve numeric spelling exactly, without float rounding."""
        return Value("number", str(children[0]), meta.line, meta.column)

    def string(self, meta, children):
        """Remove only the opening and closing double brackets."""
        text = str(children[0])[STRING_BORDER:-STRING_BORDER]
        return Value("string", text, meta.line, meta.column)

    def reference(self, meta, children):
        """Keep a named reference for the semantic analysis stage."""
        return Value("reference", str(children[0]), meta.line, meta.column)

    def array(self, meta, children):
        """Preserve array order, including empty and mixed arrays."""
        return Value("array", tuple(children), meta.line, meta.column)

    def entry(self, meta, children):
        """Keep the key and position of a dictionary field."""
        return Binding(str(children[0]), children[1], meta.line, meta.column)

    def declaration(self, meta, children):
        """Keep the name and value of a constant declaration."""
        return Binding(str(children[0]), children[1], meta.line, meta.column)

    def dictionary(self, meta, children):
        """Reject duplicate keys instead of silently replacing a value."""
        names = set()
        for entry in children:
            if entry.name in names:
                raise ConfigError(f"Duplicate key: {entry.name}",
                                  entry.line, entry.column)
            names.add(entry.name)
        return Value("dictionary", tuple(children), meta.line, meta.column)


@lru_cache(maxsize=1)
def language_parser():
    """Compile the external grammar once for repeated translations."""
    grammar = Path(__file__).with_name("grammar.lark")
    return Lark(grammar.read_text(encoding="utf-8"), parser="lalr",
                propagate_positions=True, maybe_placeholders=False)


def syntax_error(error, text):
    """Turn Lark diagnostics into a short location and expected tokens."""
    expected = getattr(error, "expected", getattr(error, "allowed", set()))
    interactive = getattr(error, "interactive_parser", None)
    if interactive is not None:
        expected = interactive.accepts()
    labels = sorted(TOKEN_LABELS.get(item, item) for item in expected)
    detail = "Syntax error"
    if labels:
        detail += "; expected " + ", ".join(labels)
    token = getattr(error, "token", None)
    if getattr(token, "type", None) == "$END":
        line = text.count("\n") + 1
        column = len(text.rsplit("\n", 1)[-1]) + 1
        return ConfigError(detail, line, column)
    return ConfigError(detail, error.line, error.column)


def parse(text):
    """Parse the entire source, rejecting malformed or extra input."""
    try:
        tree = language_parser().parse(text)
        return BuildTree().transform(tree)
    except UnexpectedInput as error:
        raise syntax_error(error, text) from None
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise
