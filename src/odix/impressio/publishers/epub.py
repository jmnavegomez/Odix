# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro

# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.

"""EPUB publisher."""

import html
import mimetypes
import re
import unicodedata
import uuid
import zipfile
from datetime import UTC, datetime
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

    def __init__(self, book, typus) -> None:
        super().__init__(book, typus)

        # Maps resolved source paths to EPUB resource paths.
        self._image_paths: dict[Path, str] = {}

        # Maps EPUB resource paths to (binary content, MIME type).
        self._image_assets: dict[str, tuple[bytes, str]] = {}

    def _register_image(self, source: str) -> str:
        """Copies an image into the EPUB resource collection."""

        image_path = Path(source)

        if not image_path.is_absolute():
            image_path = self._book.root / image_path

        image_path = image_path.resolve()

        if image_path in self._image_paths:
            return self._image_paths[image_path]

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Image not found: '{source}' " f"(resolved to '{image_path}')."
            )

        mime_type, _ = mimetypes.guess_type(image_path.name)

        if mime_type is None or not mime_type.startswith("image/"):
            raise ValueError(f"Unsupported image format: '{image_path.name}'.")

        resource_name = (
            f"EPUB/images/image-{len(self._image_assets) + 1:03d}"
            f"{image_path.suffix.lower()}"
        )

        self._image_paths[image_path] = resource_name
        self._image_assets[resource_name] = (
            image_path.read_bytes(),
            mime_type,
        )

        return resource_name

    def _render_image_references(self, content: str) -> str:
        """Replaces original image paths with EPUB-relative paths."""

        pattern = re.compile(
            r'(?P<opening><img\b[^>]*?\bsrc=")' r'(?P<source>[^"]+)' r'(?P<closing>")',
            re.IGNORECASE,
        )

        def replace_image(match: re.Match) -> str:
            source = html.unescape(match.group("source"))

            # External resources are left unchanged.
            if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", source, re.IGNORECASE):
                return match.group(0)

            resource_path = self._register_image(source)
            relative_path = resource_path.removeprefix("EPUB/")

            return (
                match.group("opening")
                + html.escape("../" + relative_path, quote=True)
                + match.group("closing")
            )

        return pattern.sub(replace_image, content)

    def _render_principium(self, principium: Principium) -> str:
        """Compiles a Principium into an EPUB XHTML fragment."""

        tabula = self._parse_principium(principium)

        content = Compiler(Language.EPUB).compile(tabula.ast)

        return self._render_image_references(content)

    def _slugify(self, text: str) -> str:
        """Converts a title into an XHTML-friendly identifier."""

        text = unicodedata.normalize("NFKD", text)
        text = text.encode("ascii", "ignore").decode("ascii")
        text = text.lower()
        text = re.sub(r"[^a-z0-9]+", "-", text)
        text = text.strip("-")

        return text or "chapter"

    def _get_section_entries(self) -> list[tuple[str, Chapter, str]]:
        """Returns all editorial sections with unique identifiers."""

        sections = [
            ("frontmatter", self._book.frontmatter),
            ("chapter", self._book.chapters),
            ("appendix", self._book.appendices),
            ("backmatter", self._book.backmatter),
        ]

        entries = []
        used_identifiers = set()

        for section, chapters in sections:
            for chapter in chapters:
                base_id = self._slugify(chapter.title)
                identifier = base_id
                suffix = 2

                while identifier in used_identifiers:
                    identifier = f"{base_id}-{suffix}"
                    suffix += 1

                used_identifiers.add(identifier)

                document_id = f"{section}-{identifier}"

                entries.append((section, chapter, document_id))

        return entries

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

    def _render_cover(self, language: str) -> str:
        """Renders the optional book cover."""

        cover = self._book.cover

        if cover is None:
            return ""

        resource_path = self._register_image(str(cover))
        relative_path = resource_path.removeprefix("EPUB/")

        content = (
            '<div id="cover-page">\n'
            f'    <img src="../{html.escape(relative_path, quote=True)}" '
            'alt="Portada del libro"/>\n'
            "</div>"
        )

        return self._render_xhtml(
            title="Portada",
            content=content,
            language=language,
        )

    def _render_chapter(
        self,
        chapter: Chapter,
        chapter_id: str,
    ) -> str:
        """Renders a chapter and its Principia."""

        title = html.escape(chapter.title)

        principia = [
            self._render_principium(principium) for principium in chapter.principia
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

    def _render_table_of_contents(
        self,
        has_bibliography: bool = False,
    ) -> str:
        """Renders the visual table of contents."""

        entries = []

        for _, chapter, document_id in self._get_section_entries():
            title = html.escape(chapter.title)

            entries.append(
                f'<li><a href="{document_id}.xhtml">{title}</a></li>'
            )

        if has_bibliography:
            entries.append(
                '<li><a href="bibliography.xhtml">Bibliografía</a></li>'
            )

        return (
            '<nav id="table-of-contents">\n'
            "    <h1>Índice</h1>\n"
            "    <ol>\n" + "\n".join(entries) + "\n    </ol>\n"
            "</nav>"
        )

    def _render_navigation(
        self,
        language: str,
        has_bibliography: bool = False,
    ) -> str:
        """Renders the mandatory EPUB navigation document."""

        entries = []

        for _, chapter, document_id in self._get_section_entries():
            title = html.escape(chapter.title)

            entries.append(
                f'<li><a href="text/{document_id}.xhtml">{title}</a></li>'
            )

        if has_bibliography:
            entries.append(
                '<li><a href="text/bibliography.xhtml">Bibliografía</a></li>'
            )

        content = (
            '<nav epub:type="toc" id="toc">\n'
            "    <h1>Índice</h1>\n"
            "    <ol>\n" + "\n".join(entries) + "\n    </ol>\n"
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

        rendered_entries = [formatter.format(entry) for entry in entries]

        content = (
            '<section id="bibliography" class="bibliography">\n'
            "    <h1>Bibliografía</h1>\n"
            "    <ol>\n" + "\n".join(rendered_entries) + "\n    </ol>\n"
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
        colors = document.colors

        font = self._FONTS.get(
            document.font.lower(),
            "serif",
        )

        font_size = document.font_size
        line_spacing = document.line_spacing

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
    margin: 0;
    padding: 0;
}}

h1, h2, h3 {{
    color: var(--odix-primary);
    line-height: 1.2;
    page-break-after: avoid;
}}

h4, h5, h6 {{
    color: var(--odix-secondary);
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
    margin: 1em 0;
    border-left: 3px solid var(--odix-code-border);
    background-color: var(--odix-code-background);
}}

pre code {{
    font-family: monospace;
    font-size: 0.9em;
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
}}

blockquote,
aside {{
    margin: 1em 0;
    padding: 0.8em 1em;
    border-left: 3px solid var(--odix-quote-border);
    background-color: var(--odix-quote-background);
}}

.admonition {{
    margin: 1em 0;
    padding: 0.8em 1em;
    border-left: 3px solid;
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
    margin: 1em 0;
    padding: 0.8em 1em;
    text-align: center;
    font-family: monospace;
    background-color: var(--odix-math-background);
    border-left: 3px solid var(--odix-math-border);
    overflow-wrap: anywhere;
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
    border: 1px solid var(--odix-table-border);
    text-align: left;
}}

thead {{
    background-color: var(--odix-table-header);
    color: var(--odix-table-header-text);
}}

tr:nth-child(even) {{
    background-color: var(--odix-table-alternate);
}}

tr:nth-child(odd) {{
    background-color: #ffffff;
}}

th {{
    font-weight: bold;
}}

#title-page {{
    text-align: center;
    margin-top: 20%;
}}

#title-page h1 {{
    color: var(--odix-primary);
}}

#table-of-contents {{
    margin-top: 2em;
}}

#cover-page {{
    margin: 0;
    padding: 0;
    text-align: center;
}}

#cover-page img {{
    display: block;
    max-width: 100%;
    max-height: 100vh;
    width: auto;
    height: auto;
    margin: 0 auto;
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

    def _render_image_manifest(self, manifest: ET.Element) -> None:
        """Adds image resources to the EPUB manifest."""

        cover_resource = None

        if self._book.cover is not None:
            cover_resource = self._image_paths.get(self._book.cover.resolve())

        for index, (resource_path, (_, mime_type)) in enumerate(
            self._image_assets.items(),
            start=1,
        ):
            attributes = {
                "id": f"image-{index}",
                "href": resource_path.removeprefix("EPUB/"),
                "media-type": mime_type,
            }

            if resource_path == cover_resource:
                attributes["properties"] = "cover-image"

            ET.SubElement(
                manifest,
                f"{{{self._OPF_NAMESPACE}}}item",
                attributes,
            )

    def _render_package(
        self,
        identifier: str,
        documents: dict[str, str | bytes],
    ) -> str:
        """Renders the EPUB package document."""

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

        modified = (
            datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
        )

        ET.SubElement(
            metadata_element,
            f"{{{self._DCTERMS_NAMESPACE}}}modified",
        ).text = modified

        manifest = ET.SubElement(
            opf,
            f"{{{self._OPF_NAMESPACE}}}manifest",
        )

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

        ET.SubElement(
            manifest,
            f"{{{self._OPF_NAMESPACE}}}item",
            {
                "id": "stylesheet",
                "href": "styles/stylesheet.css",
                "media-type": "text/css",
            },
        )

        ET.SubElement(
            manifest,
            f"{{{self._OPF_NAMESPACE}}}item",
            {
                "id": "titlepage",
                "href": "text/titlepage.xhtml",
                "media-type": "application/xhtml+xml",
            },
        )

        has_visual_toc = "EPUB/text/toc.xhtml" in documents
        has_cover = "EPUB/text/cover.xhtml" in documents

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

        section_entries = self._get_section_entries()

        for _, _, document_id in section_entries:
            ET.SubElement(
                manifest,
                f"{{{self._OPF_NAMESPACE}}}item",
                {
                    "id": document_id,
                    "href": f"text/{document_id}.xhtml",
                    "media-type": "application/xhtml+xml",
                },
            )

        has_bibliography = "EPUB/text/bibliography.xhtml" in documents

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

        self._render_image_manifest(manifest)

        spine = ET.SubElement(
            opf,
            f"{{{self._OPF_NAMESPACE}}}spine",
        )

        if has_cover:
            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": "cover"},
            )

        ET.SubElement(
            spine,
            f"{{{self._OPF_NAMESPACE}}}itemref",
            {"idref": "titlepage"},
        )

        # Frontmatter.
        for section, _, document_id in section_entries:
            if section != "frontmatter":
                continue

            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": document_id},
            )

        # Visual table of contents.
        if has_visual_toc:
            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": "toc"},
            )

        # Mainmatter, appendices and backmatter.
        for section, _, document_id in section_entries:
            if section == "frontmatter":
                continue

            ET.SubElement(
                spine,
                f"{{{self._OPF_NAMESPACE}}}itemref",
                {"idref": document_id},
            )

        # Bibliography.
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

    def _render_documents(self) -> dict[str, str | bytes]:
        """Renders all XHTML documents."""

        language = self._get_language()

        documents: dict[str, str | bytes] = {}

        cover = self._render_cover(language)

        if cover:
            documents["EPUB/text/cover.xhtml"] = cover

        documents["EPUB/text/titlepage.xhtml"] = self._render_titlepage(language)

        # Render all editorial sections.
        for _, chapter, document_id in self._get_section_entries():
            documents[f"EPUB/text/{document_id}.xhtml"] = self._render_xhtml(
                title=chapter.title,
                content=self._render_chapter(chapter, document_id),
                language=language,
            )

        # Render bibliography.
        bibliography = self._render_bibliography()
        has_bibliography = bool(bibliography)

        if has_bibliography:
            documents["EPUB/text/bibliography.xhtml"] = bibliography

        # Render navigation.
        documents["EPUB/nav.xhtml"] = self._render_navigation(
            language,
            has_bibliography,
        )

        # Render visual table of contents.
        if self._typus.document.chapters_table_of_contents:
            documents["EPUB/text/toc.xhtml"] = self._render_xhtml(
                title="Índice",
                content=self._render_table_of_contents(has_bibliography),
                language=language,
            )

        return documents

    def _render_epub(self) -> dict[str, str | bytes]:
        """Renders all textual and binary EPUB resources."""

        # Reset resource collections for every publication.
        self._image_paths = {}
        self._image_assets = {}

        identifier = str(uuid.uuid4())

        documents = self._render_documents()

        # Add binary image resources to the EPUB.
        for resource_path, (content, _) in self._image_assets.items():
            documents[resource_path] = content

        documents["EPUB/styles/stylesheet.css"] = self._render_stylesheet()

        documents["EPUB/package.opf"] = self._render_package(
            identifier,
            documents,
        )

        documents["META-INF/container.xml"] = self._render_container()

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

                if isinstance(content, bytes):
                    # Image resources are stored without compression.
                    compress_type = zipfile.ZIP_STORED
                else:
                    content = content.encode("utf-8")
                    compress_type = zipfile.ZIP_DEFLATED

                epub.writestr(
                    filename,
                    content,
                    compress_type=compress_type,
                )
