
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
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Odix. If not, see <https://www.gnu.org/licenses/>.

"""EPUB publisher."""

import html
import re
import unicodedata
import uuid
import zipfile

from datetime import datetime, timezone
from pathlib import Path
from typing import ClassVar
from xml.etree import ElementTree as ET

from odix.scriptorium.compiler import Compiler
from odix.scriptorium.language import Language

from ...ordinatio import Chapter, Principium
from .bibliography.formatter import HtmlBibliographyFormatter
from .bibliography.parser import BibTeXParser
from .publisher import Publisher


class EpubPublisher(Publisher):
    """Publishes a book as an EPUB 3 publication."""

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

    _XHTML_NAMESPACE = "http://www.w3.org/1999/xhtml"
    _EPUB_NAMESPACE = "http://www.idpf.org/2007/ops"
    _DC_NAMESPACE = "http://purl.org/dc/elements/1.1/"
    _OPF_NAMESPACE = "http://www.idpf.org/2007/opf"
    _DCTERMS_NAMESPACE = "http://purl.org/dc/terms/"
    _CONTAINER_NAMESPACE = "urn:oasis:names:tc:opendocument:xmlns:container"

    def _render_principium(self, principium: Principium) -> str:
        """Compiles a Principium into an EPUB XHTML fragment."""

        tabula = self._parse_principium(principium)

        return Compiler(Language.EPUB).compile(tabula.ast)

    def _slugify(self, text: str) -> str:
        """Converts a title into an XHTML-friendly identifier."""

        text = unicodedata.normalize("NFKD", text)
        text = text.encode("ascii", "ignore").decode("ascii")
        text = text.lower()
        text = re.sub(r"[^a-z0-9]+", "-", text)
        text = text.strip("-")

        return text or "chapter"

    def _get_chapter_ids(self) -> list[str]:
        """Generates unique identifiers for all book chapters."""

        identifiers = []
        used_identifiers = set()

        for chapter in self._book.chapters:
            base_id = self._slugify(chapter.title)
            chapter_id = base_id
            suffix = 2

            while chapter_id in used_identifiers:
                chapter_id = f"{base_id}-{suffix}"
                suffix += 1

            identifiers.append(chapter_id)
            used_identifiers.add(chapter_id)

        return identifiers

    def _render_xhtml(
        self,
        title: str,
        content: str,
        language: str,
        stylesheet: str = "../styles/stylesheet.css",
    ) -> str:
        """Wraps content in an XHTML document."""

        escaped_title = html.escape(title)

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="{self._XHTML_NAMESPACE}" lang="{html.escape(language, quote=True)}">
<head>
    <title>{escaped_title}</title>
    <link rel="stylesheet" type="text/css" href="{stylesheet}"/>
</head>
<body>
{content}
</body>
</html>
"""

    def _render_chapter(
        self,
        chapter: Chapter,
        chapter_id: str,
    ) -> str:
        """Renders a chapter and its Principia."""

        title = html.escape(chapter.title)

        principia = [
            self._render_principium(principium)
            for principium in chapter.principia
        ]

        content = "\n".join(principia)

        return (
            f'<section id="{chapter_id}">\n'
            f"    <h1>{title}</h1>\n"
            f"{content}\n"
            f"</section>"
        )

    def _render_titlepage(self, language: str) -> str:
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

        return self._render_xhtml(
            title=metadata.title,
            content="\n".join(elements),
            language=language,
        )

    def _render_table_of_contents(self) -> str:
        """Renders the visual table of contents."""

        chapters = self._book.chapters
        chapter_ids = self._get_chapter_ids()

        entries = []

        for chapter, chapter_id in zip(chapters, chapter_ids):
            title = html.escape(chapter.title)

            entries.append(
                f'<li><a href="chapter-{chapter_id}.xhtml">'
                f"{title}</a></li>"
            )

        return (
            '<nav id="table-of-contents">\n'
            "    <h1>Índice</h1>\n"
            "    <ol>\n"
            + "\n".join(entries)
            + "\n    </ol>\n"
            "</nav>"
        )

    def _render_navigation(self, language: str) -> str:
        """Renders the mandatory EPUB navigation document."""

        chapters = self._book.chapters
        chapter_ids = self._get_chapter_ids()

        entries = []

        for chapter, chapter_id in zip(chapters, chapter_ids):
            title = html.escape(chapter.title)

            entries.append(
                f'<li><a href="text/chapter-{chapter_id}.xhtml">'
                f"{title}</a></li>"
            )

        content = (
            '<nav epub:type="toc" id="toc">\n'
            "    <h1>Índice</h1>\n"
            "    <ol>\n"
            + "\n".join(entries)
            + "\n    </ol>\n"
            "</nav>"
        )

        return self._render_xhtml(
            title="Navigation",
            content=content,
            language=language,
            stylesheet="styles/stylesheet.css",
        ).replace(
            f'xmlns="{self._XHTML_NAMESPACE}"',
            f'xmlns="{self._XHTML_NAMESPACE}" '
            f'xmlns:epub="{self._EPUB_NAMESPACE}"',
        )

    def _render_bibliography(self) -> str:
        """Renders the book bibliography."""

        bibliography = self._book.bibliography

        if bibliography is None:
            return ""

        entries = BibTeXParser().parse_file(bibliography.file)

        if not entries:
            return ""

        formatter = HtmlBibliographyFormatter()

        rendered_entries = [
            formatter.format(entry)
            for entry in entries
        ]

        content = (
            '<section id="bibliography" class="bibliography">\n'
            "    <h1>Bibliografía</h1>\n"
            "    <ol>\n"
            + "\n".join(rendered_entries)
            + "\n    </ol>\n"
            "</section>"
        )

        return self._render_xhtml(
            title="Bibliografía",
            content=content,
            language=self._get_language(),
        )

    def _render_stylesheet(self) -> str:
        """Renders the EPUB stylesheet."""

        document = self._typus.document

        font = self._FONTS.get(
            document.font.lower(),
            "serif",
        )

        line_spacing = document.line_spacing

        return f"""
:root {{
    font-family: {font};
    line-height: {line_spacing};
}}

body {{
    margin: 0;
    padding: 0;
}}

h1, h2, h3 {{
    line-height: 1.2;
    page-break-after: avoid;
}}

p {{
    orphans: 2;
    widows: 2;
}}

pre {{
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    padding: 0.8em;
    border-left: 3px solid #6b9f75;
    background-color: #e8f3e8;
}}

pre code {{
    font-family: monospace;
}}

img {{
    max-width: 100%;
    height: auto;
}}

table {{
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
}}

th, td {{
    padding: 0.5em;
    border: 1px solid #cbd8e2;
    text-align: left;
}}

th {{
    font-weight: bold;
}}

#title-page {{
    text-align: center;
    margin-top: 20%;
}}

#table-of-contents {{
    margin-top: 2em;
}}

.bibliography li {{
    margin-bottom: 1em;
}}

.bibliography a {{
    overflow-wrap: anywhere;
}}
"""

    def _get_language(self) -> str:
        """Returns the EPUB language identifier."""

        language = self._typus.document.language.lower()

        return self._LANGUAGES.get(language, language)
    
    def _render_package(
        self,
        identifier: str,
        documents: dict[str, str],
    ) -> str:
        """Renders the EPUB package document."""

        # Register namespaces to let ElementTree manage declarations.
        ET.register_namespace("", self._OPF_NAMESPACE)
        ET.register_namespace("dc", self._DC_NAMESPACE)
        ET.register_namespace("dcterms", self._DCTERMS_NAMESPACE)

        metadata = self._book.metadata
        language = self._get_language()

        opf = ET.Element(
            f"{{{self._OPF_NAMESPACE}}}package",
            {
                "version": "3.0",
                "unique-identifier": "book-id",
                "{http://www.w3.org/XML/1998/namespace}lang": language,
            },
        )

        metadata_element = ET.SubElement(
            opf,
            f"{{{self._OPF_NAMESPACE}}}metadata",
        )

        ET.SubElement(
            metadata_element,
            f"{{{self._DC_NAMESPACE}}}identifier",
            {"id": "book-id"},
        ).text = identifier

        ET.SubElement(
            metadata_element,
            f"{{{self._DC_NAMESPACE}}}title",
        ).text = metadata.title

        ET.SubElement(
            metadata_element,
            f"{{{self._DC_NAMESPACE}}}language",
        ).text = language

        if metadata.author:
            ET.SubElement(
                metadata_element,
                f"{{{self._DC_NAMESPACE}}}creator",
            ).text = metadata.author

        if metadata.date:
            ET.SubElement(
                metadata_element,
                f"{{{self._DC_NAMESPACE}}}date",
            ).text = metadata.date

        modified = datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        ).replace("+00:00", "Z")

        ET.SubElement(
            metadata_element,
            f"{{{self._DCTERMS_NAMESPACE}}}modified",
        ).text = modified

        manifest = ET.SubElement(
            opf,
            f"{{{self._OPF_NAMESPACE}}}manifest",
        )

        # Navigation document.
        ET.SubElement(
            manifest,
            f"{{{self._OPF_NAMESPACE}}}item",
            {
                "id": "nav",
                "href": "nav.xhtml",
                "media-type": "application/xhtml+xml",
                "properties": "nav",
            },
        )

        # Stylesheet.
        ET.SubElement(
            manifest,
            f"{{{self._OPF_NAMESPACE}}}item",
            {
                "id": "stylesheet",
                "href": "styles/stylesheet.css",
                "media-type": "text/css",
            },
        )

        # Title page.
        ET.SubElement(
            manifest,
            f"{{{self._OPF_NAMESPACE}}}item",
            {
                "id": "titlepage",
                "href": "text/titlepage.xhtml",
                "media-type": "application/xhtml+xml",
            },
        )

        # Visual table of contents.
        has_visual_toc = (
            "EPUB/text/toc.xhtml" in documents
        )

        if has_visual_toc:
            ET.SubElement(
                manifest,
                f"{{{self._OPF_NAMESPACE}}}item",
                {
                    "id": "toc",
                    "href": "text/toc.xhtml",
                    "media-type": "application/xhtml+xml",
                },
            )

        # Chapters.
        chapter_ids = self._get_chapter_ids()

        for chapter_id in chapter_ids:
            ET.SubElement(
                manifest,
                f"{{{self._OPF_NAMESPACE}}}item",
                {
                    "id": chapter_id,
                    "href": f"text/chapter-{chapter_id}.xhtml",
                    "media-type": "application/xhtml+xml",
                },
            )

        # Bibliography, only if its XHTML document exists.
        has_bibliography = (
            "EPUB/text/bibliography.xhtml" in documents
        )

        if has_bibliography:
            ET.SubElement(
                manifest,
                f"{{{self._OPF_NAMESPACE}}}item",
                {
                    "id": "bibliography",
                    "href": "text/bibliography.xhtml",
                    "media-type": "application/xhtml+xml",
                },
            )

        # Reading order.
        spine = ET.SubElement(
            opf,
            f"{{{self._OPF_NAMESPACE}}}spine",
        )

        ET.SubElement(
            spine,
            f"{{{self._OPF_NAMESPACE}}}itemref",
            {"idref": "titlepage"},
        )

        if has_visual_toc:
            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": "toc"},
            )

        for chapter_id in chapter_ids:
            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": chapter_id},
            )

        if has_bibliography:
            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": "bibliography"},
            )

        return ET.tostring(
            opf,
            encoding="unicode",
            xml_declaration=True,
        )


    def _render_container(self) -> str:
        """Renders the EPUB container descriptor."""

        root = ET.Element(
            f"{{{self._CONTAINER_NAMESPACE}}}container",
            {"version": "1.0"},
        )

        rootfiles = ET.SubElement(
            root,
            f"{{{self._CONTAINER_NAMESPACE}}}rootfiles",
        )

        ET.SubElement(
            rootfiles,
            f"{{{self._CONTAINER_NAMESPACE}}}rootfile",
            {
                "full-path": "EPUB/package.opf",
                "media-type": "application/oebps-package+xml",
            },
        )

        return ET.tostring(
            root,
            encoding="unicode",
            xml_declaration=True,
        )

    def _render_documents(self) -> dict[str, str]:
        """Renders all XHTML documents."""

        language = self._get_language()

        documents = {
            "EPUB/text/titlepage.xhtml": self._render_titlepage(language),
            "EPUB/nav.xhtml": self._render_navigation(language),
        }

        if self._typus.document.chapters_table_of_contents:
            documents["EPUB/text/toc.xhtml"] = self._render_xhtml(
                title="Índice",
                content=self._render_table_of_contents(),
                language=language,
            )

        chapter_ids = self._get_chapter_ids()

        for chapter, chapter_id in zip(
            self._book.chapters,
            chapter_ids,
        ):
            documents[
                f"EPUB/text/chapter-{chapter_id}.xhtml"
            ] = self._render_xhtml(
                title=chapter.title,
                content=self._render_chapter(chapter, chapter_id),
                language=language,
            )

        bibliography = self._render_bibliography()

        if bibliography:
            documents["EPUB/text/bibliography.xhtml"] = bibliography

        return documents

    
    def _render_epub(self) -> dict[str, str]:
        """Renders all textual EPUB resources."""

        identifier = str(uuid.uuid4())

        documents = self._render_documents()

        documents["EPUB/styles/stylesheet.css"] = (
            self._render_stylesheet()
        )

        documents["EPUB/package.opf"] = self._render_package(
            identifier,
            documents,
        )

        documents["META-INF/container.xml"] = (
            self._render_container()
        )

        return documents


    def publish(self, path: str | Path) -> None:
        """Publishes the book as an EPUB file."""

        path = Path(path)

        documents = self._render_epub()

        with zipfile.ZipFile(
            path,
            mode="w",
        ) as epub:

            # The mimetype file must be the first ZIP entry
            # and must not be compressed.
            epub.writestr(
                "mimetype",
                "application/epub+zip",
                compress_type=zipfile.ZIP_STORED,
            )

            for filename, content in documents.items():
                epub.writestr(
                    filename,
                    content.encode("utf-8"),
                    compress_type=zipfile.ZIP_DEFLATED,
                )
