"""Immutable syntax nodes keep values, order and source locations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Value:
    """A literal, container or reference with its original position."""

    kind: str
    data: object
    line: int
    column: int


@dataclass(frozen=True)
class Binding:
    """A dictionary entry or a constant declaration."""

    name: str
    value: Value
    line: int
    column: int


@dataclass(frozen=True)
class Document:
    """Constant declarations followed by exactly one root value."""

    declarations: tuple
    root: Value
