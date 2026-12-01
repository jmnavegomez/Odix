from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...parser import Parser

from ....nodes.text import Text


def parse_symbol_as_text(parser: Parser) -> Text:
    """Parses a special symbol as plain text.

    Args:
        parser: Parser instance.

    Returns:
        A text node containing the symbol.
    """

    token = parser._advance()

    return Text(token.value)
