# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.
#
# Odix is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Odix. If not, see <https://www.gnu.org/licenses/>.

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...parser import Parser

from ....lexer.token_type import TokenType
from ....nodes.link import Link
from ....nodes.text import Text
from ....parser.exceptions import ParserError
from ..inline.sequence import parse_literal_until


def parse_inline_link(parser: Parser) -> Link:
    """Parses an inline link.

    Expected syntax::

        ``target·text``

    Args:
        parser: Parser instance.

    Returns:
        Parsed link node.

    Raises:
        ParserError: If the link syntax is invalid.
    """

    initial_token = parser._expect_type(TokenType.BACKTICK)

    expression = parse_literal_until(
        parser,
        initial_token,
        2,
    )

    target, separator, text = expression.partition("·")

    if not separator:
        raise ParserError(
            message="Invalid inline link. Missing '·' separator.",
            token=initial_token,
            expected_token_type=TokenType.MIDDLE_DOT,
        )

    if not target.strip():
        raise ParserError(
            message="Invalid inline link. Target cannot be empty.",
            token=initial_token,
        )

    if not text.strip():
        raise ParserError(
            message="Invalid inline link. Link text cannot be empty.",
            token=initial_token,
        )

    inline_link = Link(target=target.strip())
    inline_link.add_child(Text(text))

    return inline_link
