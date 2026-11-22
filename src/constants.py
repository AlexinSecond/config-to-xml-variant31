"""Substitute previously declared constants before XML serialization."""

from .errors import ConfigError
from .model import Binding, Value


def resolve_value(value, constants):
    """Recursively resolve references while preserving literal values."""
    if value.kind == "reference":
        if value.data not in constants:
            raise ConfigError(f"Unknown or not yet declared: {value.data}",
                              value.line, value.column)
        return constants[value.data]
    if value.kind == "array":
        items = tuple(resolve_value(item, constants) for item in value.data)
        return Value("array", items, value.line, value.column)
    if value.kind == "dictionary":
        entries = tuple(
            Binding(entry.name, resolve_value(entry.value, constants),
                    entry.line, entry.column)
            for entry in value.data
        )
        return Value("dictionary", entries, value.line, value.column)
    return value


def resolve(document):
    """Evaluate declarations in source order, then resolve the root."""
    constants = {}
    for declaration in document.declarations:
        if declaration.name in constants:
            raise ConfigError(f"Duplicate constant: {declaration.name}",
                              declaration.line, declaration.column)
        constants[declaration.name] = resolve_value(declaration.value,
                                                     constants)
    return resolve_value(document.root, constants)
