from base64 import b64decode
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_STORED, ZipFile

import pytest

from odix.impressio.publishers.epub import EpubPublisher
from odix.ordinatio.loader import Loader
from odix.typus import Typus

OPF = "http://www.idpf.org/2007/opf"
DC = "http://purl.org/dc/elements/1.1/"
CONTAINER = "urn:oasis:names:tc:opendocument:xmlns:container"


def _write_typus(path: Path, table_of_contents: bool = True):
    """Creates a Typus configuration file."""

    path.write_text(
        f"""
document:
  class: book

  page:
    size: a5paper
    orientation: portrait

  margins:
    top: 2cm
    bottom: 1.5cm
    left: 1.5cm
    right: 1.5cm

  typography:
    font_size: 11pt
    line_spacing: 1.0
    font: helvetica

  layout:
    twoside: true
    chapters_start_on_odd_page: true
    table_of_contents: {str(table_of_contents).lower()}

  numbering:
    pages: true
    position: bottom

  language: spanish

  packages:
    - inputenc
    - fontenc
""",
        encoding="utf-8",
    )


@pytest.fixture
def book(tmp_path):
    """Creates a minimal book for EPUB tests."""

    chapter_1 = tmp_path / "chapter1.md"
    chapter_2 = tmp_path / "chapter2.md"

    chapter_1.write_text(
        "# Introduction\n\n"
        "This is the first chapter.\n\n"
        "A paragraph with ·italic text·.\n",
        encoding="utf-8",
    )

    chapter_2.write_text(
        "# Configuration\n\n" "This is the second chapter.\n",
        encoding="utf-8",
    )

    ordinatio = tmp_path / "ordinatio.yml"

    ordinatio.write_text(
        """
metadata:
  title: "Odix"
  subtitle: "Guía de usuario"
  author: "José Manuel Naveiro"
  date: "2026"
  edition: "1ª edición"

chapters:
  - title: First Steps
    principia:
      - chapter1.md

  - title: Book Configuration
    principia:
      - chapter2.md
""",
        encoding="utf-8",
    )

    return Loader.load(ordinatio)


@pytest.fixture
def book_with_bibliography(book, tmp_path):
    """Creates a book with a configured bibliography."""

    bibliography = tmp_path / "references.bib"

    bibliography.write_text(
        """
@book{knuth1984,
    author = {Donald Knuth},
    title = {The TeXbook},
    publisher = {Addison-Wesley},
    year = {1984}
}
""",
        encoding="utf-8",
    )

    ordinatio = tmp_path / "ordinatio_bib.yml"

    ordinatio.write_text(
        """
metadata:
  title: "Odix"
  subtitle: "Guía de usuario"
  author: "José Manuel Naveiro"
  date: "2026"
  edition: "1ª edición"

bibliography:
  file: "references.bib"
  style: "plain"

chapters:
  - title: First Steps
    principia:
      - chapter1.md

  - title: Book Configuration
    principia:
      - chapter2.md
""",
        encoding="utf-8",
    )

    return Loader.load(ordinatio)


@pytest.fixture
def typus(tmp_path):
    """Creates a Typus configuration for EPUB tests."""

    typus_file = tmp_path / "typus.yml"

    _write_typus(typus_file)

    return Typus.from_file(typus_file)


@pytest.fixture
def typus_without_toc(tmp_path):
    """Creates a Typus configuration without a visual TOC."""

    typus_file = tmp_path / "typus_without_toc.yml"

    _write_typus(
        typus_file,
        table_of_contents=False,
    )

    return Typus.from_file(typus_file)


@pytest.fixture
def publisher(book, typus):
    """Creates an EPUB publisher."""

    return EpubPublisher(book, typus)


def test_publish_creates_epub_file(publisher, tmp_path):
    """Publishing creates an EPUB file."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    assert output.exists()
    assert output.is_file()


def test_epub_is_valid_zip(publisher, tmp_path):
    """The EPUB is a valid ZIP archive."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        assert epub.testzip() is None


def test_mimetype_is_first_entry(publisher, tmp_path):
    """The mimetype file is the first ZIP entry and is uncompressed."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        entries = epub.infolist()

        assert entries[0].filename == "mimetype"
        assert entries[0].compress_type == ZIP_STORED
        assert epub.read("mimetype") == b"application/epub+zip"


def test_epub_contains_required_files(publisher, tmp_path):
    """The EPUB contains its required package files."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        names = epub.namelist()

    assert "mimetype" in names
    assert "META-INF/container.xml" in names
    assert "EPUB/package.opf" in names
    assert "EPUB/nav.xhtml" in names
    assert "EPUB/styles/stylesheet.css" in names
    assert "EPUB/text/titlepage.xhtml" in names


def test_container_points_to_package(publisher, tmp_path):
    """The container descriptor references package.opf."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("META-INF/container.xml"))

    rootfile = root.find(f".//{{{CONTAINER}}}rootfile")

    assert rootfile is not None
    assert rootfile.attrib["full-path"] == "EPUB/package.opf"


def test_package_contains_required_metadata(publisher, tmp_path):
    """The package contains the book metadata."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("EPUB/package.opf"))

    title = root.find(f".//{{{DC}}}title")
    creator = root.find(f".//{{{DC}}}creator")
    language = root.find(f".//{{{DC}}}language")
    identifier = root.find(f".//{{{DC}}}identifier")

    assert title is not None
    assert title.text == "Odix"

    assert creator is not None
    assert creator.text == "José Manuel Naveiro"

    assert language is not None
    assert language.text == "es"

    assert identifier is not None
    assert identifier.text


def test_package_contains_modified_date(publisher, tmp_path):
    """The package contains its modification timestamp."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("EPUB/package.opf"))

    modified = root.find(".//{http://purl.org/dc/terms/}modified")

    assert modified is not None
    assert modified.text.endswith("Z")


def test_package_contains_navigation_item(publisher, tmp_path):
    """The navigation document is declared in the manifest."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("EPUB/package.opf"))

    nav = root.find(f".//{{{OPF}}}item[@id='nav']")

    assert nav is not None
    assert nav.attrib["properties"] == "nav"


def test_package_contains_chapters(publisher, tmp_path):
    """All chapters are declared in the manifest and spine."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("EPUB/package.opf"))

        names = epub.namelist()

    chapter_ids = [
        "first-steps",
        "book-configuration",
    ]

    for chapter_id in chapter_ids:
        assert f"EPUB/text/chapter-{chapter_id}.xhtml" in names

        item = root.find(f".//{{{OPF}}}item[@id='{chapter_id}']")

        assert item is not None

        itemref = root.find(f".//{{{OPF}}}itemref[@idref='{chapter_id}']")

        assert itemref is not None


def test_chapter_contains_compiled_content(publisher, tmp_path):
    """Chapter XHTML contains its compiled content."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        content = epub.read("EPUB/text/chapter-first-steps.xhtml").decode("utf-8")

    assert "<h1>First Steps</h1>" in content
    assert "This is the first chapter." in content
    assert "italic text" in content


def test_navigation_contains_chapter_links(publisher, tmp_path):
    """The navigation document links to all chapters."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        content = epub.read("EPUB/nav.xhtml").decode("utf-8")

    assert "chapter-first-steps.xhtml" in content
    assert "chapter-book-configuration.xhtml" in content


def test_visual_toc_is_generated(publisher, tmp_path):
    """The visual table of contents is generated when enabled."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        names = epub.namelist()

    assert "EPUB/text/toc.xhtml" in names


def test_stylesheet_uses_typus_font(publisher, tmp_path):
    """The stylesheet uses the font configured in Typus."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        stylesheet = epub.read("EPUB/styles/stylesheet.css").decode("utf-8")

    assert "Arial, Helvetica, sans-serif" in stylesheet


def test_stylesheet_uses_typus_line_spacing(publisher, tmp_path):
    """The stylesheet uses the configured line spacing."""

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        stylesheet = epub.read("EPUB/styles/stylesheet.css").decode("utf-8")

    assert "line-height: 1.0" in stylesheet


def test_bibliography_is_generated(
    book_with_bibliography,
    typus,
    tmp_path,
):
    """The bibliography is included in the EPUB."""

    publisher = EpubPublisher(
        book_with_bibliography,
        typus,
    )

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        content = epub.read("EPUB/text/bibliography.xhtml").decode("utf-8")

    assert "The TeXbook" in content
    assert "Donald Knuth" in content
    assert 'id="ref-knuth1984"' in content


def test_bibliography_is_declared_in_package(
    book_with_bibliography,
    typus,
    tmp_path,
):
    """The bibliography is declared in the manifest and spine."""

    publisher = EpubPublisher(
        book_with_bibliography,
        typus,
    )

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        root = ET.fromstring(epub.read("EPUB/package.opf"))

    item = root.find(f".//{{{OPF}}}item[@id='bibliography']")

    itemref = root.find(f".//{{{OPF}}}itemref[@idref='bibliography']")

    assert item is not None
    assert itemref is not None


def test_visual_toc_is_not_generated_when_disabled(
    book,
    typus_without_toc,
    tmp_path,
):
    """The visual TOC is omitted when disabled."""

    publisher = EpubPublisher(
        book,
        typus_without_toc,
    )

    output = tmp_path / "book.epub"

    publisher.publish(output)

    with ZipFile(output) as epub:
        names = epub.namelist()
        root = ET.fromstring(epub.read("EPUB/package.opf"))

    assert "EPUB/nav.xhtml" in names
    assert "EPUB/text/toc.xhtml" not in names

    toc_item = root.find(f".//{{{OPF}}}item[@id='toc']")

    toc_itemref = root.find(f".//{{{OPF}}}itemref[@idref='toc']")

    assert toc_item is None
    assert toc_itemref is None


def test_publish_includes_images(
    tmp_path: Path,
    typus: Typus,
) -> None:
    """Tests that local images are included in the EPUB package."""

    # Create the book directory structure.
    image_dir = tmp_path / "img"
    image_dir.mkdir()

    chapter_dir = tmp_path / "capitulo01"
    chapter_dir.mkdir()

    # A valid 1x1 transparent PNG image.
    image_content = b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
        "/x8AAwMCAO+/pWQAAAAASUVORK5CYII="
    )

    image_path = image_dir / "test.png"
    image_path.write_bytes(image_content)

    # Create a chapter containing a figure.
    chapter_content = """\
::figure
img/test.png
Test image
test-image
::
"""

    (chapter_dir / "chapter.md").write_text(
        chapter_content,
        encoding="utf-8",
    )

    # Create the book configuration.
    book_configuration = """\
metadata:
  title: Image test
  author: Odix

chapters:
  - title: Chapter
    principia:
      - capitulo01/chapter.md
"""

    book_file = tmp_path / "book.yml"
    book_file.write_text(
        book_configuration,
        encoding="utf-8",
    )

    # Load the book and publish the EPUB.
    book = Loader.load(book_file)
    publisher = EpubPublisher(book, typus)

    epub_path = tmp_path / "image_test.epub"
    publisher.publish(epub_path)

    assert epub_path.is_file()

    # Check the image resource inside the EPUB.
    image_resource = "EPUB/images/image-001.png"

    with ZipFile(epub_path, "r") as epub:
        filenames = epub.namelist()

        assert image_resource in filenames

        # Check that the image is stored without compression.
        image_info = epub.getinfo(image_resource)

        assert image_info.compress_type == ZIP_STORED

        # Check that the original image bytes are preserved.
        assert epub.read(image_resource) == image_content

        # Check the XHTML image reference.
        chapter_xhtml = epub.read("EPUB/text/chapter-chapter.xhtml").decode("utf-8")

        assert '<img src="../images/image-001.png">' in chapter_xhtml

        # Check the image registration in the OPF manifest.
        package = ET.fromstring(epub.read("EPUB/package.opf"))

        namespace = {
            "opf": "http://www.idpf.org/2007/opf",
        }

        image_items = package.findall(
            ".//opf:manifest/opf:item",
            namespace,
        )

        image_item = next(
            (
                item
                for item in image_items
                if item.get("href") == "images/image-001.png"
            ),
            None,
        )

        assert image_item is not None
        assert image_item.get("media-type") == "image/png"
