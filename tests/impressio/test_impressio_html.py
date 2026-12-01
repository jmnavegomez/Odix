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
from types import SimpleNamespace

import pytest

from odix.impressio import Impressio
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


def _make_typus(table_of_contents=True):
    """Creates a minimal Typus configuration."""

    margins = SimpleNamespace(
        top="2cm",
        bottom="1.5cm",
        left="1.5cm",
        right="1.5cm",
    )

    document = SimpleNamespace(
        font="helvetica",
        font_size="11pt",
        line_spacing=1.25,
        margins=margins,
        language="spanish",
        chapters_table_of_contents=table_of_contents,
    )

    return SimpleNamespace(document=document)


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


def test_html_table_of_contents_can_be_disabled(
    book,
    html_file,
):
    """Checks that the table of contents can be disabled."""

    typus = _make_typus(table_of_contents=False)

    _publish(book, typus, html_file)

    parser = _parse_document(html_file)

    assert "table-of-contents" not in parser.ids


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
