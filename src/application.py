"""Translate files after complete syntax and semantic validation."""

import tempfile
from pathlib import Path

from .constants import resolve
from .parser import parse
from .xml_writer import to_xml


def translate(text):
    """Translate source text through grammar, constants and XML stages."""
    return to_xml(resolve(parse(text)))


def check_paths(source, destination):
    """Protect the source, including aliases and existing hard links."""
    same_path = source.resolve() == destination.resolve()
    if source.exists() and destination.exists():
        same_path = same_path or source.samefile(destination)
    if same_path:
        raise ValueError("Input and output must be different files")
    if destination.is_dir():
        raise ValueError("Output path is a directory, not a file")


def save_xml(data, destination):
    """Replace the result only after its temporary file is fully written."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=".config-", suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(data)
        temporary.replace(destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def convert_file(source, destination):
    """Read UTF-8 or UTF-8 BOM input, then save the completed XML."""
    source, destination = Path(source), Path(destination)
    check_paths(source, destination)
    text = source.read_bytes().decode("utf-8-sig")
    data = translate(text)
    save_xml(data, destination)
