# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

"""HTML publisher."""

import html
import re
import unicodedata
from pathlib import Path
from typing import ClassVar

from odix.scriptorium.compiler import Compiler
from odix.scriptorium.language import Language

from ...ordinatio import Chapter, Principium
from .bibliography.formatter import HtmlBibliographyFormatter
from .bibliography.parser import BibTeXParser
from .publisher import Publisher


class HtmlPublisher(Publisher):
    """Publishes a book as a standalone HTML document."""

    _FONTS: ClassVar[dict[str, str]] = {
        "computer-modern": '"Computer Modern", "Latin Modern", serif',
        "palatino": '"Palatino Linotype", "Book Antiqua", Palatino, serif',
        "helvetica": "Arial, Helvetica, sans-serif",
        "times": '"Times New Roman", Times, serif',
    }

    _LANGUAGES: ClassVar[dict[str, str]] = {
        "spanish": "es",
        "english": "en",
        "french": "fr",
        "german": "de",
        "italian": "it",
        "portuguese": "pt",
    }

    def _render_principium(self, principium: Principium) -> str:
        """Compiles a Principium into an HTML fragment."""

        tabula = self._parse_principium(principium)

        return Compiler(Language.HTML).compile(tabula.ast)

    def _slugify(self, text: str) -> str:
        """Converts a title into an HTML-friendly identifier."""

        text = unicodedata.normalize("NFKD", text)
        text = text.encode("ascii", "ignore").decode("ascii")
        text = text.lower()
        text = re.sub(r"[^a-z0-9]+", "-", text)
        text = text.strip("-")

        return text or "chapter"

    def _get_all_chapters(self) -> list[Chapter]:
        """Returns all book chapters in publication order."""

        return [
            *self._book.frontmatter,
            *self._book.chapters,
            *self._book.appendices,
            *self._book.backmatter,
        ]

    def _get_chapter_ids(self) -> list[str]:
        """Generates unique identifiers for all book chapters."""

        identifiers = []
        used_identifiers = set()

        for chapter in self._get_all_chapters():
            base_id = self._slugify(chapter.title)
            chapter_id = base_id
            suffix = 2

            while chapter_id in used_identifiers:
                chapter_id = f"{base_id}-{suffix}"
                suffix += 1

            identifiers.append(chapter_id)
            used_identifiers.add(chapter_id)

        return identifiers

    def _render_chapter(
        self,
        chapter: Chapter,
        chapter_id: str,
        part: str = "chapters",
    ) -> str:
        """Renders a chapter and its Principia."""

        title = html.escape(chapter.title)

        principia = [
            self._render_principium(principium)
            for principium in chapter.principia
        ]

        content = "\n".join(principia)

        return (
            f'<section id="{chapter_id}" data-part="{part}">\n'
            f"    <h1>{title}</h1>\n"
            f"{content}\n"
            f"</section>"
        )

    def _render_titlepage(self) -> str:
        """Renders the book title page."""

        metadata = self._book.metadata

        title = html.escape(metadata.title)
        subtitle = html.escape(metadata.subtitle or "")
        author = html.escape(metadata.author or "")
        edition = html.escape(metadata.edition or "")
        date = html.escape(metadata.date or "")

        elements = [
            '<header id="title-page">',
            f"    <h1>{title}</h1>",
        ]

        if subtitle:
            elements.append(f"    <p>{subtitle}</p>")

        if author:
            elements.append(f"    <p>{author}</p>")

        if edition:
            elements.append(f"    <p>{edition}</p>")

        if date:
            elements.append(f"    <p>{date}</p>")

        elements.append("</header>")

        return "\n".join(elements)

    def _render_table_of_contents(self) -> str:
        """Renders the book table of contents."""

        chapters = self._get_all_chapters()
        chapter_ids = self._get_chapter_ids()

        entries = []

        for chapter, chapter_id in zip(chapters, chapter_ids):
            title = html.escape(chapter.title)

            entries.append(
                f'        <li><a href="#{chapter_id}">{title}</a></li>'
            )

        return (
            '<nav id="table-of-contents">\n'
            "    <h2>Índice</h2>\n"
            "    <ul>\n" + "\n".join(entries) + "\n    </ul>\n"
            "</nav>"
        )

    def _render_cover(self) -> str:
        """Renders the optional book cover."""

        cover = self._book.cover

        if cover is None:
            return ""

        source = html.escape(
            cover.relative_to(self._book.root).as_posix(),
            quote=True,
        )

        return (
            '<figure id="cover-page">\n'
            f'    <img src="{source}" alt="Portada del libro">\n'
            "</figure>"
        )

    def _render_body(self) -> str:
        """Renders all book sections."""

        collections = [
            ("frontmatter", self._book.frontmatter),
            ("chapters", self._book.chapters),
            ("appendices", self._book.appendices),
            ("backmatter", self._book.backmatter),
        ]

        chapter_ids = iter(self._get_chapter_ids())
        rendered_chapters = []

        for part, chapters in collections:
            for chapter in chapters:
                rendered_chapters.append(
                    self._render_chapter(
                        chapter,
                        next(chapter_ids),
                        part,
                    )
                )

        return (
            '<main id="book-content">\n'
            + "\n".join(rendered_chapters)
            + "\n</main>"
        )

    def _render_stylesheet(self) -> str:
        """Renders the document CSS."""

        document = self._typus.document
        colors = document.colors

        font = self._FONTS.get(
            document.font.lower(),
            "serif",
        )

        font_size = document.font_size
        line_spacing = document.line_spacing
        margins = document.margins

        return f"""
        :root {{
            --odix-primary: {colors["primary"]};
            --odix-secondary: {colors["secondary"]};
            --odix-text: {colors["text"]};

            --odix-code-background: {colors["code_background"]};
            --odix-code-border: {colors["code_border"]};
            --odix-code-text: {colors["code_text"]};
            --odix-inline-code-background: {colors["inline_code_background"]};

            --odix-table-header: {colors["table_header_background"]};
            --odix-table-header-text: {colors["table_header_text"]};
            --odix-table-alternate: {colors["table_alternate_background"]};
            --odix-table-border: {colors["table_border"]};

            --odix-quote-background: {colors["quote_background"]};
            --odix-quote-border: {colors["quote_border"]};

            --odix-math-background: {colors["math_background"]};
            --odix-math-border: {colors["math_border"]};

            --odix-info-background: {colors["info_background"]};
            --odix-info-border: {colors["info_border"]};

            --odix-warning-background: {colors["warning_background"]};
            --odix-warning-border: {colors["warning_border"]};

            --odix-error-background: {colors["error_background"]};
            --odix-error-border: {colors["error_border"]};

            font-family: {font};
            font-size: {font_size};
            line-height: {line_spacing};
            color: var(--odix-text);
        }}

        body {{
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
        }}

        h1, h2, h3 {{
            color: var(--odix-primary);
        }}

        h4, h5, h6 {{
            color: var(--odix-secondary);
        }}

        pre {{
            background-color: var(--odix-code-background);
            border-left: 4px solid var(--odix-code-border);
            border-radius: 4px;
            padding: 1rem;
            margin: 1.5rem 0;
            overflow-x: auto;
        }}

        pre code {{
            font-family: monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: var(--odix-code-text);
            background: none;
            padding: 0;
        }}

        p code,
        li code {{
            font-family: monospace;
            font-size: 0.9em;
            background-color: var(--odix-inline-code-background);
            padding: 0.1em 0.3em;
            border-radius: 3px;
        }}

        blockquote,
        aside {{
            margin: 1.5rem 0;
            padding: 0.8rem 1rem;
            background-color: var(--odix-quote-background);
            border-left: 4px solid var(--odix-quote-border);
            border-radius: 3px;
        }}

        .admonition {{
            margin: 1.5rem 0;
            padding: 0.8rem 1rem;
            border-left: 4px solid;
            border-radius: 3px;
        }}

        .admonition-info {{
            background-color: var(--odix-info-background);
            border-color: var(--odix-info-border);
        }}

        .admonition-warning {{
            background-color: var(--odix-warning-background);
            border-color: var(--odix-warning-border);
        }}

        .admonition-error {{
            background-color: var(--odix-error-background);
            border-color: var(--odix-error-border);
        }}

        .admonition > :first-child {{
            margin-top: 0;
        }}

        .admonition > :last-child {{
            margin-bottom: 0;
        }}

        .math-block {{
            margin: 1.5rem 0;
            padding: 0.8rem 1rem;
            text-align: center;
            font-family: monospace;
            background-color: var(--odix-math-background);
            border-left: 3px solid var(--odix-math-border);
            border-radius: 3px;
            overflow-wrap: anywhere;
        }}

        #title-page {{
            text-align: center;
            margin: 4rem 0;
            padding: 4rem 0;
        }}

        #title-page h1 {{
            color: var(--odix-primary);
        }}

        #table-of-contents {{
            margin: 3rem 0;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--odix-table-border);
        }}

        #table-of-contents ul {{
            list-style: none;
            padding-left: 0;
        }}

        #table-of-contents li {{
            margin: 0.5rem 0;
        }}

        #book-content > section {{
            margin-top: 3rem;
        }}

        #cover-page {{
            margin: 0 0 3rem 0;
            text-align: center;
        }}

        #cover-page img {{
            display: block;
            max-width: 100%;
            max-height: 90vh;
            width: auto;
            margin: 0 auto;
        }}

        img {{
            max-width: 100%;
            height: auto;
        }}

        table {{
            border-collapse: collapse;
            max-width: 100%;
            width: 100%;
            margin: 1.5rem 0;
            font-size: 0.95em;
        }}

        th,
        td {{
            padding: 0.65rem 0.85rem;
            border: 1px solid var(--odix-table-border);
            text-align: left;
        }}

        thead {{
            background-color: var(--odix-table-header);
            color: var(--odix-table-header-text);
        }}

        tbody tr:nth-child(even) {{
            background-color: var(--odix-table-alternate);
        }}

        tbody tr:nth-child(odd) {{
            background-color: #ffffff;
        }}

        th {{
            font-weight: bold;
        }}

        tbody tr:hover {{
            background-color: var(--odix-table-header);
        }}

        .bibliography {{
            margin-top: 3rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--odix-table-border);
        }}

        .bibliography h2 {{
            margin-bottom: 1.5rem;
        }}

        .bibliography ol {{
            padding-left: 2rem;
        }}

        .bibliography li {{
            margin-bottom: 1rem;
            padding-left: 0.5rem;
        }}

        .bibliography a {{
            overflow-wrap: anywhere;
        }}

        @media print {{
            body {{
                max-width: none;
                padding: 0;
            }}

            @page {{
                margin: {margins.top} {margins.right}
                        {margins.bottom} {margins.left};
            }}

            #book-content > section {{
                break-before: page;
            }}

            #title-page {{
                break-after: page;
            }}

            #table-of-contents {{
                break-after: page;
            }}

            #cover-page {{
                break-after: page;
            }}
        }}
        """

    def _render_bibliography(self) -> str:
        """Renders the book bibliography."""

        bibliography = self._book.bibliography

        if bibliography is None:
            return ""

        entries = BibTeXParser().parse_file(bibliography.file)

        if not entries:
            return ""

        formatter = HtmlBibliographyFormatter()

        rendered_entries = [formatter.format(entry) for entry in entries]

        content = "\n".join(f"        {entry}" for entry in rendered_entries)

        return (
            '<section id="bibliography" class="bibliography">\n'
            "    <h2>Bibliografía</h2>\n"
            "    <ol>\n"
            f"{content}\n"
            "    </ol>\n"
            "</section>"
        )

    def _render_document(self) -> str:
        """Renders the complete HTML document."""

        metadata = self._book.metadata
        document = self._typus.document

        title = html.escape(metadata.title)

        language = self._LANGUAGES.get(
            document.language.lower(),
            document.language,
        )

        titlepage = self._render_titlepage()

        table_of_contents = ""

        if document.chapters_table_of_contents:
            table_of_contents = self._render_table_of_contents()

        body = self._render_body()
        bibliography = self._render_bibliography()
        stylesheet = self._render_stylesheet()
        cover = self._render_cover()

        return f"""<!DOCTYPE html>
<html lang="{html.escape(language)}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
{stylesheet}
    </style>
</head>
<body>
{cover}
{titlepage}
{table_of_contents}
{body}
{bibliography}
</body>
</html>
"""

    def publish(self, path: str | Path) -> None:
        """Publishes the book as an HTML file."""

        document = self._render_document()

        Path(path).write_text(
            document,
            encoding="utf-8",
        )
