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

from collections.abc import Callable
from html import escape

from .language import Language
from .syntax import SYNTAX


class Writer:
    """Writes markup using a target language."""

    def __init__(
        self,
        language: Language,
    ) -> None:
        """Initializes the writer.

        Args:
            language: Output language.
        """

        self._language = language

        self._command_resolvers: dict[
            str,
            Callable[..., str],
        ] = {
            "Section": self._resolve_section,
        }

    def command(
        self,
        command: str,
        content: str = "",
        **kwargs,
    ) -> str:
        """Formats a markup command.

        Args:
            command: Semantic command name.
            content: Command content.
            **kwargs: Optional command arguments.

        Returns:
            Formatted output.

        Raises:
            ValueError: If the command is unsupported.
        """

        resolver = self._command_resolvers.get(command)

        if resolver is not None:
            command = resolver(**kwargs)

        try:
            syntax = SYNTAX[command][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command '{command}' "
                f"for language '{self._language.value}'."
            ) from error

        return syntax.opening + content + syntax.closing

    @staticmethod
    def _resolve_section(
        *,
        level: int,
    ) -> str:
        """Resolves a section command.

        Args:
            level: Section level.

        Returns:
            Concrete section command.

        Raises:
            ValueError: If the section level is invalid.
        """

        if not 1 <= level <= 6:
            raise ValueError(f"Invalid section level ({level}).")

        return f"Section{level}"

    def command_table(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a table command."""

        try:
            syntax = SYNTAX["Table"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Table' "
                f"for language '{self._language.value}'."
            ) from error

        opening = syntax.opening
        closing = syntax.closing

        if self._language in (Language.HTML, Language.EPUB):
            caption = kwargs.get("caption", "")
            label = kwargs.get("label", "")

            if caption:
                caption = f"<caption>{caption}</caption>"

            if label:
                label = f' id = "ref-{escape(label, quote=True)}"'

            opening = opening.replace("{label}", label)
            closing = closing.replace("{caption}", caption)

        else:
            structure = kwargs.get("structure")

            if structure is not None:
                opening = opening.replace(
                    "{{structure}}",
                    structure,
                )

            closing = closing.replace(
                "{caption}",
                kwargs.get("caption", ""),
            ).replace(
                "{label}",
                kwargs.get("label", ""),
            )

        return opening + content + closing

    def command_mathblock(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a math block command."""

        try:
            syntax = SYNTAX["MathBlock"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'MathBlock' "
                f"for language '{self._language.value}'."
            ) from error

        label = kwargs.get("label", "")

        if self._language == Language.LATEX:
            label_markup = label

        elif self._language in (Language.HTML, Language.EPUB):
            label_markup = f' id="ref-{escape(label, quote=True)}"' if label else ""

        else:
            label_markup = ""

        opening = syntax.opening.replace("{label}", label_markup)
        closing = syntax.closing.replace("{label}", label_markup)

        return opening + content + closing

    def command_figure(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a figure command.

        Args:
            content: content of the figure.

        Returns:
            Concrete figure command.
        """

        try:
            syntax = SYNTAX["Figure"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Figure' "
                f"for language '{self._language.value}'."
            ) from error

        opening = syntax.opening

        if self._language in (Language.HTML, Language.EPUB):
            label = kwargs.get("label", "")

            if label:
                label = f' id = "ref-{escape(label, quote=True)}"'

            opening = opening.replace("{label}", label)

        return opening + content + syntax.closing

    def command_link(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a hyperlink command."""

        try:
            syntax = SYNTAX["Link"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Link' " f"for language '{self._language.value}'."
            ) from error

        target = kwargs.get("target", "")

        if self._language in (Language.HTML, Language.EPUB):
            target = escape(target, quote=True)

        opening = syntax.opening.replace(
            "{target}",
            target,
        )

        return opening + content + syntax.closing

    def command_reference(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a bibliography reference."""

        try:
            syntax = SYNTAX["Reference"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Reference' "
                f"for language '{self._language.value}'."
            ) from error

        key = kwargs.get("key", "")

        if self._language in (Language.HTML, Language.EPUB):
            key = escape(key, quote=True)

        opening = syntax.opening.replace("{key}", key)

        return opening + content + syntax.closing

    def command_citation(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves a bibliography citation."""

        try:
            syntax = SYNTAX["Citation"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Citation' "
                f"for language '{self._language.value}'."
            ) from error

        key = kwargs.get("key", "")

        if self._language in (Language.HTML, Language.EPUB):
            key = escape(key, quote=True)

        opening = syntax.opening.replace("{key}", key)

        return opening + content + syntax.closing

    def command_crossreference(
        self,
        content: str = "reference",
        **kwargs,
    ) -> str:
        """Resolves a cross-reference command."""

        try:
            syntax = SYNTAX["CrossReference"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'CrossReference' "
                f"for language '{self._language.value}'."
            ) from error

        target = kwargs.get("target", "")

        if self._language in (Language.HTML, Language.EPUB):
            target = escape(target, quote=True)

        opening = syntax.opening.replace(
            "{target}",
            target,
        )

        return opening + content + syntax.closing

    def command_admonition(
        self,
        content: str = "",
        **kwargs,
    ) -> str:
        """Resolves an admonition command."""

        try:
            syntax = SYNTAX["Admonition"][self._language]

        except KeyError as error:
            raise ValueError(
                f"Unsupported command 'Admonition' "
                f"for language '{self._language.value}'."
            ) from error

        key = kwargs.get("key", "")

        opening = syntax.opening.replace(
            "{key}",
            key,
        )

        return opening + content + syntax.closing
