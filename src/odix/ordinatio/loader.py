# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro

# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

"""Loads an Odix book from a YAML configuration file."""

from __future__ import annotations

from pathlib import Path

import yaml

from .book import Bibliography, Book, Metadata
from .chapter import Chapter
from .principium import Principium


class Loader:
    """Loads an Odix book from a YAML file."""
    @classmethod
    def _load_chapters(
        cls,
        data: list[dict],
        root: Path,
    ) -> list[Chapter]:
        """Loads a collection of chapters."""

        chapters = []

        for chapter_data in data:
            if "title" not in chapter_data:
                raise ValueError(
                    "The chapter configuration is missing 'title'."
                )

            if "principia" not in chapter_data:
                raise ValueError(
                    "The chapter configuration is missing 'principia'."
                )

            principia = []

            for principium_path in chapter_data["principia"]:
                source = (root / principium_path).resolve()

                if not source.is_file():
                    raise FileNotFoundError(source)

                principia.append(Principium(source))

            chapters.append(
                Chapter(
                    title=chapter_data["title"],
                    principia=principia,
                )
            )

        return chapters

    @classmethod
    def load(cls, path: str | Path) -> Book:
        """Loads a book from a YAML file."""

        path = Path(path).resolve()

        data = yaml.safe_load(path.read_text(encoding="utf-8"))

        if data is None:
            raise ValueError("The YAML file is empty.")

        if "metadata" not in data:
            raise ValueError("The book configuration is missing 'metadata'.")

        metadata_data = data["metadata"]

        if "title" not in metadata_data:
            raise ValueError("The metadata configuration is missing 'title'.")

        if "chapters" not in data:
            raise ValueError("The book configuration is missing 'chapters'.")

        metadata = Metadata(
            title=metadata_data["title"],
            author=metadata_data.get("author"),
            subtitle=metadata_data.get("subtitle"),
            date=metadata_data.get("date"),
            edition=metadata_data.get("edition"),
        )

        cover = None

        if "cover" in data:
            cover = (path.parent / data["cover"]).resolve()

            if not cover.is_file():
                raise FileNotFoundError(cover)

        bibliography = None

        if "bibliography" in data:
            bibliography_data = data["bibliography"]

            if "file" not in bibliography_data:
                raise ValueError("The bibliography configuration is missing 'file'.")

            bibliography_file = (path.parent / bibliography_data["file"]).resolve()

            bibliography = Bibliography(
                file=str(bibliography_file),
                style=bibliography_data.get("style", "plain"),
            )

        frontmatter = cls._load_chapters(
            data.get("frontmatter", []),
            path.parent,
        )

        chapters = cls._load_chapters(
            data["chapters"],
            path.parent,
        )

        appendices = cls._load_chapters(
            data.get("appendices", []),
            path.parent,
        )

        backmatter = cls._load_chapters(
            data.get("backmatter", []),
            path.parent,
        )

        return Book(
            metadata=metadata,
            bibliography=bibliography,
            chapters=chapters,
            root=path.parent,
            cover=cover,
            frontmatter=frontmatter,
            appendices=appendices,
            backmatter=backmatter,
        )
