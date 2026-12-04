# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

from pathlib import Path

from .entry import BibliographyEntry


class BibTeXParser:
    """Parses a BibTeX bibliography file."""

    def parse_file(
        self,
        path: str | Path,
    ) -> list[BibliographyEntry]:
        """Parses a BibTeX file."""

        path = Path(path)
        content = path.read_text(encoding="utf-8")

        return self.parse(content)

    def parse(
        self,
        content: str,
    ) -> list[BibliographyEntry]:
        """Parses BibTeX content."""

        self._content = content
        self._position = 0

        entries = []
        keys = set()

        while self._skip_whitespace():
            self._expect("@")

            entry_type = self._read_identifier().lower()

            self._skip_whitespace()

            opening = self._current()

            if opening not in ("{", "("):
                raise self._error("Expected '{' or '(' after entry type.")

            closing = "}" if opening == "{" else ")"
            self._position += 1

            if entry_type == "comment":
                self._skip_block(opening, closing)
                continue

            if entry_type in ("string", "preamble"):
                raise self._error(f"Unsupported BibTeX directive '@{entry_type}'.")

            entry = self._parse_entry(entry_type, closing)

            if entry.key in keys:
                raise self._error(f"Duplicate bibliography key '{entry.key}'.")

            keys.add(entry.key)
            entries.append(entry)

        return entries

    def _parse_entry(
        self,
        entry_type: str,
        closing: str,
    ) -> BibliographyEntry:
        """Parses a bibliography entry."""

        self._skip_whitespace()

        key = self._read_until((",", closing)).strip()

        if not key:
            raise self._error("Missing bibliography entry key.")

        fields = {}

        if self._current() == closing:
            self._position += 1

            return BibliographyEntry(
                key=key,
                entry_type=entry_type,
                fields=fields,
            )

        self._expect(",")

        while True:
            self._skip_whitespace()

            if self._current() == closing:
                self._position += 1
                break

            field = self._read_identifier().lower()

            if not field:
                raise self._error("Expected a bibliography field.")

            self._skip_whitespace()
            self._expect("=")
            self._skip_whitespace()

            value = self._read_value(closing)

            if field in fields:
                raise self._error(f"Duplicate field '{field}' in entry '{key}'.")

            fields[field] = value.strip()

            self._skip_whitespace()

            if self._current() == closing:
                self._position += 1
                break

            self._expect(",")

        return BibliographyEntry(
            key=key,
            entry_type=entry_type,
            fields=fields,
        )

    def _read_value(self, closing: str) -> str:
        """Reads a braced, quoted or numeric field value."""

        current = self._current()

        if current == "{":
            return self._read_braced_value()

        if current == '"':
            return self._read_quoted_value()

        value = self._read_until((",", closing)).strip()

        if not value:
            raise self._error("Empty bibliography field value.")

        if "#" in value:
            raise self._error("BibTeX value concatenation is not supported yet.")

        return value

    def _read_braced_value(self) -> str:
        """Reads a value enclosed in braces."""

        self._expect("{")

        depth = 1
        characters = []

        while self._position < len(self._content):
            character = self._content[self._position]
            self._position += 1

            if character == "\\":
                characters.append(character)

                if self._position < len(self._content):
                    characters.append(self._content[self._position])
                    self._position += 1

                continue

            if character == "{":
                depth += 1

                if depth > 1:
                    characters.append(character)

            elif character == "}":
                depth -= 1

                if depth == 0:
                    return "".join(characters)

                characters.append(character)

            else:
                characters.append(character)

        raise self._error("Unclosed braced field value.")

    def _read_quoted_value(self) -> str:
        """Reads a value enclosed in double quotes."""

        self._expect('"')

        characters = []
        depth = 0

        while self._position < len(self._content):
            character = self._content[self._position]
            self._position += 1

            if character == "\\":
                characters.append(character)

                if self._position < len(self._content):
                    characters.append(self._content[self._position])
                    self._position += 1

                continue

            if character == "{":
                depth += 1

            elif character == "}" and depth > 0:
                depth -= 1

            elif character == '"' and depth == 0:
                return "".join(characters)

            characters.append(character)

        raise self._error("Unclosed quoted field value.")

    def _read_identifier(self) -> str:
        """Reads an identifier."""

        start = self._position

        while self._position < len(self._content):
            character = self._content[self._position]

            if not (character.isalnum() or character in "_:-"):
                break

            self._position += 1

        return self._content[start : self._position]

    def _read_until(self, delimiters: tuple[str, ...]) -> str:
        """Reads content until one of the specified delimiters."""

        start = self._position

        while self._position < len(self._content):
            if self._content[self._position] in delimiters:
                break

            self._position += 1

        return self._content[start : self._position]

    def _skip_whitespace(self) -> bool:
        """Skips whitespace and line comments."""

        while self._position < len(self._content):
            character = self._content[self._position]

            if character.isspace():
                self._position += 1

            elif character == "%":
                newline = self._content.find("\n", self._position)

                if newline == -1:
                    self._position = len(self._content)
                else:
                    self._position = newline + 1

            else:
                break

        return self._position < len(self._content)

    def _skip_block(
        self,
        opening: str,
        closing: str,
    ) -> None:
        """Skips a balanced BibTeX comment block."""

        depth = 1

        while self._position < len(self._content):
            character = self._content[self._position]
            self._position += 1

            if character == opening:
                depth += 1

            elif character == closing:
                depth -= 1

                if depth == 0:
                    return

        raise self._error("Unclosed BibTeX comment.")

    def _current(self) -> str:
        """Returns the current character."""

        if self._position >= len(self._content):
            return ""

        return self._content[self._position]

    def _expect(self, character: str) -> None:
        """Consumes an expected character."""

        if self._current() != character:
            raise self._error(f"Expected '{character}'.")

        self._position += 1

    def _error(self, message: str) -> ValueError:
        """Creates a parser error with its position."""

        return ValueError(f"{message} Position: {self._position}.")
