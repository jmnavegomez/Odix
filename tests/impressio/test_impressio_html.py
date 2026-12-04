# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

"""HTML publishing integration tests."""

from html.parser import HTMLParser
from pathlib import Path

import pytest

from odix import Typus
from odix.impressio import Impressio
from odix.impressio.publishers.html import HtmlPublisher
from odix.ordinatio import Ordinatio
from odix.scriptorium.language import Language


class DocumentParser(HTMLParser):
    """Extracts relevant HTML elements for testing."""

    def __init__(self):
        super().__init__()

        self.ids = []
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)

        attributes = dict(attrs)

        if "id" in attributes:
            self.ids.append(attributes["id"])

        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])


def _make_book(path, title="Odix"):
    """Creates a minimal book using a YAML configuration."""

    principia = {
        "01_introduccion.md": "Contenido del primer capítulo.",
        "02_introduccion.md": "Contenido del segundo capítulo.",
        "03_ab.md": "Contenido del tercer capítulo.",
    }

    for filename, content in principia.items():
        (path / filename).write_text(content, encoding="utf-8")

    book_file = path / "book.yml"

    book_file.write_text(
        f"""\
metadata:
  title: "{title}"
  subtitle: "Guía de usuario"
  author: "José Manuel Naveiro"
  date: "2026"
  edition: "1ª edición"

chapters:
  - title: Introducción
    principia:
      - 01_introduccion.md

  - title: Introduccion
    principia:
      - 02_introduccion.md

  - title: "A & B"
    principia:
      - 03_ab.md
""",
        encoding="utf-8",
    )

    return Ordinatio.from_file(book_file)


def _make_typus():
    """Creates a minimal Typus configuration."""
    test_dir = Path(__file__).parent
    return Typus.from_file(test_dir / "typus.yml")


@pytest.fixture
def book(tmp_path):
    """Loads a test book through Ordinatio."""

    return _make_book(tmp_path)


@pytest.fixture
def typus():
    return _make_typus()


@pytest.fixture
def html_file(tmp_path):
    return tmp_path / "book.html"


def _publish(book, typus, path):
    """Publishes a book using the HTML language."""

    impressio = Impressio(
        book=book,
        typus=typus,
        language=Language.HTML,
    )

    impressio.publish(path)


def _parse_document(path):
    """Parses a generated HTML document."""

    parser = DocumentParser()
    parser.feed(path.read_text(encoding="utf-8"))

    return parser


def test_impressio_publishes_html(book, typus, html_file):
    """Checks that Impressio generates an HTML document."""

    _publish(book, typus, html_file)

    assert html_file.exists()

    content = html_file.read_text(encoding="utf-8")

    assert content.startswith("<!DOCTYPE html>")
    assert '<html lang="es">' in content
    assert "<title>Odix</title>" in content
    assert "</html>" in content


def test_html_contains_book_metadata(book, typus, html_file):
    """Checks that book metadata is included in the title page."""

    _publish(book, typus, html_file)

    content = html_file.read_text(encoding="utf-8")

    assert '<header id="title-page">' in content
    assert "<h1>Odix</h1>" in content
    assert "Guía de usuario" in content
    assert "José Manuel Naveiro" in content
    assert "1ª edición" in content
    assert "2026" in content


def test_html_contains_chapters(book, typus, html_file):
    """Checks that all book chapters are rendered."""

    _publish(book, typus, html_file)

    content = html_file.read_text(encoding="utf-8")

    assert '<main id="book-content">' in content

    assert "<h1>Introducción</h1>" in content
    assert "<h1>Introduccion</h1>" in content
    assert "<h1>A &amp; B</h1>" in content

    assert "Contenido del primer capítulo." in content
    assert "Contenido del segundo capítulo." in content
    assert "Contenido del tercer capítulo." in content


def test_html_generates_unique_chapter_ids(book, typus, html_file):
    """Checks that chapter identifiers are unique."""

    _publish(book, typus, html_file)

    parser = _parse_document(html_file)

    assert "introduccion" in parser.ids
    assert "introduccion-2" in parser.ids
    assert "a-b" in parser.ids

    assert len(parser.ids) == len(set(parser.ids))


def test_html_table_of_contents_links_to_chapters(
    book,
    typus,
    html_file,
):
    """Checks that the table of contents links to every chapter."""

    _publish(book, typus, html_file)

    parser = _parse_document(html_file)

    assert "table-of-contents" in parser.ids

    assert "#introduccion" in parser.links
    assert "#introduccion-2" in parser.links
    assert "#a-b" in parser.links


def test_html_contains_embedded_stylesheet(book, typus, html_file):
    """Checks that CSS is embedded in the HTML document."""

    _publish(book, typus, html_file)

    parser = _parse_document(html_file)

    assert "style" in parser.tags
    assert "link" not in parser.tags


def test_html_does_not_contain_javascript(book, typus, html_file):
    """Checks that the generated document does not use JavaScript."""

    _publish(book, typus, html_file)

    parser = _parse_document(html_file)

    assert "script" not in parser.tags


def test_html_escapes_book_metadata(tmp_path, typus, html_file):
    """Checks that metadata is escaped before being rendered."""

    book = _make_book(tmp_path, title="Odix & Python")

    _publish(book, typus, html_file)

    content = html_file.read_text(encoding="utf-8")

    assert "<title>Odix &amp; Python</title>" in content


def test_html_publisher_renders_bibliography(tmp_path):
    """Checks that the HTML publisher renders the book bibliography."""

    # Arrange
    chapters_dir = tmp_path / "chapters"
    bibliography_dir = tmp_path / "bibliography"

    chapters_dir.mkdir()
    bibliography_dir.mkdir()

    principium_file = chapters_dir / "introduction.md"
    principium_file.write_text(
        "# Introduction\n\n" "This is a test chapter.",
        encoding="utf-8",
    )

    bibliography_file = bibliography_dir / "references.bib"
    bibliography_file.write_text(
        """
        @book{python,
            author = {Guido van Rossum},
            title = {The Python Language},
            publisher = {Python Software Foundation},
            year = {2025}
        }
        """,
        encoding="utf-8",
    )

    book_file = tmp_path / "book.yml"
    book_file.write_text(
        """
        metadata:
          title: Test Book
          author: Test Author

        bibliography:
          file: bibliography/references.bib

        chapters:
          - title: Introduction
            principia:
              - chapters/introduction.md
        """,
        encoding="utf-8",
    )

    book = Ordinatio.from_file(book_file)
    typus = _make_typus()

    publisher = HtmlPublisher(book, typus)

    # Act
    document = publisher._render_document()

    # Assert
    assert '<section id="bibliography" class="bibliography">' in document
    assert "<h2>Bibliografía</h2>" in document
    assert '<li id="ref-python">' in document
    assert "Guido van Rossum" in document
    assert "The Python Language" in document
    assert "Python Software Foundation" in document

    assert document.index("</main>") < document.index('<section id="bibliography"')
