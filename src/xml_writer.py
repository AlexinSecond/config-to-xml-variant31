"""Serialize resolved values to typed XML without losing their order."""

from xml.etree import ElementTree as xml

from .errors import ConfigError

XML_WHITESPACE = "\t\n\r"
XML_CHAR_RANGES = ((0x20, 0xD7FF), (0xE000, 0xFFFD), (0x10000, 0x10FFFF))


def check_xml_string(value):
    """Reject characters that cannot be represented in XML 1.0."""
    for character in value.data:
        if character in XML_WHITESPACE:
            continue
        code = ord(character)
        if not any(start <= code <= end for start, end in XML_CHAR_RANGES):
            message = f"Character U+{code:04X} is not allowed in XML 1.0"
            raise ConfigError(message, value.line, value.column)


def to_element(value):
    """Map a typed value to an element, recursively processing containers."""
    element = xml.Element(value.kind)
    if value.kind == "string":
        check_xml_string(value)
        element.text = value.data
    elif value.kind == "number":
        element.text = value.data
    elif value.kind == "array":
        for child in value.data:
            xml.SubElement(element, "item").append(to_element(child))
    elif value.kind == "dictionary":
        for entry in value.data:
            field = xml.SubElement(element, "entry", {"name": entry.name})
            field.append(to_element(entry.value))
    else:
        raise ConfigError(f"Unresolved value: {value.kind}",
                          value.line, value.column)
    return element


def to_xml(value):
    """Produce UTF-8 XML with a declaration and preserved string CRs."""
    root = xml.Element("config")
    root.append(to_element(value))
    xml.indent(root, space="  ")
    result = xml.tostring(root, encoding="utf-8", xml_declaration=True)
    return result.replace(b"\r", b"&#13;") + b"\n"
