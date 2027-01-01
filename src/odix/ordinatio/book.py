# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro

# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

"""Book and publication metadata."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from .chapter import Chapter


class Metadata:
    """Metadata of an Odix publication."""

    def __init__(
        self,
        title: str,
        author: str | None = None,
        subtitle: str | None = None,
        date: str | None = None,
        edition: str | None = None,
    ) -> None:
        self._title = title
        self._author = author
        self._subtitle = subtitle
        self._date = date
        self._edition = edition

    @property
    def title(self) -> str:
        """Returns the book title."""
        return self._title

    @property
    def author(self) -> str | None:
        """Returns the book author."""
        return self._author

    @property
    def subtitle(self) -> str | None:
        """Returns the book subtitle."""
        return self._subtitle

    @property
    def date(self) -> str | None:
        """Returns the publication date."""
        return self._date

    @property
    def edition(self) -> str | None:
        """Returns the book edition."""
        return self._edition


class Bibliography:
    """Bibliography configuration of an Odix publication."""

    def __init__(
        self,
        file: str,
        style: str = "plain",
    ) -> None:
        self._file = file
        self._style = style

    @property
    def file(self) -> str:
        """Returns the bibliography file."""
        return self._file

    @property
    def style(self) -> str:
        """Returns the bibliography style."""
        return self._style


class Book:
    """A book of an Odix publication."""

    def __init__(
        self,
        metadata: Metadata,
        chapters: Iterable[Chapter],
        bibliography: Bibliography | None = None,
        root: str | Path | None = None,
        cover: str | Path | None = None,
        frontmatter: Iterable[Chapter] = (),
        appendices: Iterable[Chapter] = (),
        backmatter: Iterable[Chapter] = (),
    ) -> None:
        self._metadata = metadata
        self._frontmatter = list(frontmatter)
        self._chapters = list(chapters)
        self._appendices = list(appendices)
        self._backmatter = list(backmatter)
        self._bibliography = bibliography
        self._root = Path(root).resolve() if root is not None else Path.cwd()
        self._cover = Path(cover) if cover is not None else None

    @property
    def metadata(self) -> Metadata:
        """Returns the book metadata."""
        return self._metadata

    @property
    def title(self) -> str:
        """Returns the book title."""
        return self._metadata.title

    @property
    def frontmatter(self) -> list[Chapter]:
        """Returns the preliminary sections."""
        return self._frontmatter

    @property
    def chapters(self) -> list[Chapter]:
        """Returns the main chapters."""
        return self._chapters

    @property
    def appendices(self) -> list[Chapter]:
        """Returns the book appendices."""
        return self._appendices

    @property
    def backmatter(self) -> list[Chapter]:
        """Returns the final sections."""
        return self._backmatter

    @property
    def bibliography(self) -> Bibliography | None:
        """Returns the book bibliography."""
        return self._bibliography

    @property
    def root(self) -> Path:
        """Returns the root directory of the book."""
        return self._root

    @property
    def cover(self) -> Path | None:
        """Returns the book cover image."""
        return self._cover