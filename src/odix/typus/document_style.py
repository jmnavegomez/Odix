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

from .margins import Margins

_DEFAULT_COLORS = {
    "primary": "#24527A",
    "secondary": "#4F81A1",
    "text": "#263B4A",
    "code_background": "#E8F3E8",
    "code_border": "#6B9F75",
    "code_text": "#263B2B",
    "inline_code_background": "#F4F6F8",
    "table_header_background": "#DCEAF5",
    "table_header_text": "#263B4A",
    "table_alternate_background": "#EDF4FA",
    "table_border": "#CBD8E2",
    "quote_background": "#F4F6F8",
    "quote_border": "#4F81A1",
    "math_background": "#F4F6F8",
    "math_border": "#CBD8E2",
    "info_background": "#EAF3F8",
    "info_border": "#4F81A1",
    "warning_background": "#FFF4D6",
    "warning_border": "#D6A23A",
    "error_background": "#FBEAEA",
    "error_border": "#C65D5D",
}


class DocumentStyle:
    """Defines the global style of an Odix document."""

    def __init__(
        self,
        document_class: str,
        page_size: str,
        orientation: str,
        margins: Margins,
        font: str,
        font_size: str,
        line_spacing: float,
        twoside: bool,
        chapters_start_on_odd_page: bool,
        table_of_contents: bool,
        page_numbering: bool,
        page_numbering_position: str,
        language: str,
        packages: list[str],
        colors: dict[str, str] | None = None,
    ) -> None:
        self._document_class = document_class
        self._page_size = page_size
        self._orientation = orientation
        self._margins = margins
        self._font = font
        self._font_size = font_size
        self._line_spacing = line_spacing
        self._twoside = twoside
        self._chapters_start_on_odd_page = chapters_start_on_odd_page
        self._table_of_contents = table_of_contents
        self._page_numbering = page_numbering
        self._page_numbering_position = page_numbering_position
        self._language = language
        self._packages = list(packages)
        self._colors = {
            **_DEFAULT_COLORS,
            **(colors or {}),
        }

    @property
    def document_class(self) -> str:
        """Returns the LaTeX document class."""
        return self._document_class

    @property
    def page_size(self) -> str:
        """Returns the page size."""
        return self._page_size

    @property
    def orientation(self) -> str:
        """Returns the page orientation."""
        return self._orientation

    @property
    def margins(self) -> Margins:
        """Returns the document margins."""
        return self._margins

    @property
    def font(self) -> str:
        """Returns the line spacing."""
        return self._font

    @property
    def font_size(self) -> str:
        """Returns the document font size."""
        return self._font_size

    @property
    def line_spacing(self) -> float:
        """Returns the line spacing."""
        return self._line_spacing

    @property
    def twoside(self) -> bool:
        """Returns whether the document uses two-sided layout."""
        return self._twoside

    @property
    def chapters_start_on_odd_page(self) -> bool:
        """Returns whether chapters start on odd pages."""
        return self._chapters_start_on_odd_page

    @property
    def chapters_table_of_contents(self) -> bool:
        """Returns whether the document has table of contents."""
        return self._table_of_contents

    @property
    def page_numbering(self) -> bool:
        """Returns whether pages are numbered."""
        return self._page_numbering

    @property
    def page_numbering_position(self) -> str:
        """Returns the page numbering position."""
        return self._page_numbering_position

    @property
    def language(self) -> str:
        """Returns the page numbering position."""
        return self._language

    @property
    def packages(self) -> list[str]:
        """Returns the required LaTeX packages."""
        return self._packages

    @property
    def colors(self) -> dict[str, str]:
        """Returns the document color palette."""
        return self._colors.copy()
