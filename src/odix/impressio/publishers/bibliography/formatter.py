# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

from datetime import date
from html import escape
from urllib.parse import urlsplit

from .entry import BibliographyEntry


class HtmlBibliographyFormatter:
    """Formats bibliography entries as HTML."""

    def format(
        self,
        entry: BibliographyEntry,
    ) -> str:
        """Formats a bibliography entry."""

        formatter = {
            "book": self._format_book,
            "article": self._format_article,
            "inproceedings": self._format_inproceedings,
            "online": self._format_online,
            "manual": self._format_manual,
        }.get(entry.entry_type)

        if formatter is None:
            raise ValueError(
                f"Unsupported bibliography entry type " f"'{entry.entry_type}'."
            )

        content = formatter(entry.fields)
        key = escape(entry.key, quote=True)

        return f'<li id="ref-{key}">{content}</li>'

    def _format_book(self, fields: dict[str, str]) -> str:
        """Formats a book entry."""

        parts = [
            self._author(fields),
            self._title(fields),
            self._field(fields, "publisher"),
            self._field(fields, "address"),
            self._field(fields, "year"),
        ]

        return self._join(parts)

    def _format_article(self, fields: dict[str, str]) -> str:
        """Formats an article entry."""

        parts = [
            self._author(fields),
            self._title(fields),
            self._italic(fields.get("journal")),
            self._labelled(fields, "volume", "vol."),
            self._labelled(fields, "number", "no."),
            self._labelled(fields, "pages", "pp."),
            self._field(fields, "year"),
        ]

        content = self._join(parts)

        doi = fields.get("doi")

        if doi:
            doi_url = f"https://doi.org/{doi}"
            content += (
                f' DOI: <a href="{escape(doi_url, quote=True)}">' f"{escape(doi)}</a>."
            )

        return content

    def _format_inproceedings(self, fields: dict[str, str]) -> str:
        """Formats an inproceedings entry."""

        parts = [
            self._author(fields),
            self._title(fields),
            self._prefixed_italic(fields, "booktitle", "In"),
            self._labelled(fields, "pages", "pp."),
            self._field(fields, "address"),
            self._field(fields, "year"),
        ]

        return self._join(parts)

    def _format_online(self, fields: dict[str, str]) -> str:
        """Formats an online entry."""

        parts = [
            self._author(fields),
            self._title(fields),
            "[Online]",
        ]

        content = self._join(parts)

        url = fields.get("url")

        if url:
            link = self._safe_link(url)

            if link:
                content += f" Available: {link}."
            else:
                content += f" Available: {escape(url)}."

        urldate = fields.get("urldate")

        if urldate:
            content += f" [Accessed: {escape(urldate)}]."

        return content

    def _format_manual(self, fields: dict[str, str]) -> str:
        """Formats a manual bibliography entry."""

        parts = [
            self._author(fields),
            self._title(fields),
            self._field(fields, "organization"),
            self._field(fields, "year"),
        ]

        content = self._join(parts)

        url = fields.get("url")

        if url:
            link = self._safe_link(url)

            if link:
                content += f" Disponible en: {link}."
            else:
                content += f" Disponible en: {escape(url)}."

        urldate = fields.get("urldate")

        if urldate:
            content += f" Consultado el {self._format_date(urldate)}."

        return content

    @staticmethod
    def _author(fields: dict[str, str]) -> str:
        """Formats the author field."""

        return escape(fields.get("author", ""))

    @staticmethod
    def _title(fields: dict[str, str]) -> str:
        """Formats the title field."""

        title = fields.get("title")

        if not title:
            return ""

        return f"<em>{escape(title)}</em>"

    @staticmethod
    def _italic(value: str | None) -> str:
        """Formats an italic field."""

        if not value:
            return ""

        return f"<em>{escape(value)}</em>"

    @staticmethod
    def _field(fields: dict[str, str], name: str) -> str:
        """Returns an escaped field."""

        return escape(fields.get(name, ""))

    @staticmethod
    def _labelled(
        fields: dict[str, str],
        name: str,
        label: str,
    ) -> str:
        """Formats a labelled field."""

        value = fields.get(name)

        if not value:
            return ""

        return f"{label} {escape(value)}"

    def _prefixed_italic(
        self,
        fields: dict[str, str],
        name: str,
        prefix: str,
    ) -> str:
        """Formats an italic field with a prefix."""

        value = fields.get(name)

        if not value:
            return ""

        return f"{prefix} <em>{escape(value)}</em>"

    @staticmethod
    def _join(parts: list[str]) -> str:
        """Joins non-empty bibliography fields."""

        return ". ".join(part for part in parts if part) + "."

    @staticmethod
    def _safe_link(url: str) -> str | None:
        """Returns a link only for HTTP or HTTPS URLs."""

        parsed = urlsplit(url)

        if parsed.scheme.lower() not in ("http", "https"):
            return None

        if not parsed.netloc:
            return None

        escaped_url = escape(url, quote=True)

        return f'<a href="{escaped_url}">{escape(url)}</a>'

    @staticmethod
    def _format_date(value: str) -> str:
        """Formats an ISO date in Spanish."""

        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            return escape(value)

        months = (
            "enero",
            "febrero",
            "marzo",
            "abril",
            "mayo",
            "junio",
            "julio",
            "agosto",
            "septiembre",
            "octubre",
            "noviembre",
            "diciembre",
        )

        return f"{parsed.day} de " f"{months[parsed.month - 1]} de " f"{parsed.year}"
