from pathlib import Path

from odix.impressio import Impressio
from odix.ordinatio import Ordinatio
from odix.typus import Typus


def test_impressio():
    root = Path(__file__).parents[3]

    volume = root / "Odix" / "examples" / "Volumen_01"

    book = Ordinatio.from_file(volume / "book.yml")

    volume = root / "Odix" / "examples" / "Volumen_01"

    typus_file = volume / "typus.yml"

    typus = Typus.from_file(typus_file)

    impressio = Impressio(
        book=book,
        typus=typus,
    )

    assert impressio.book is book
    assert impressio.typus is typus

    assert book.title == "Odix"
    assert len(book.chapters) == 4

    assert sum(len(chapter.principia) for chapter in book.chapters) == 9


from pathlib import Path
from zipfile import ZipFile, is_zipfile

from odix.impressio import Impressio
from odix.impressio.publishers.epub import EpubPublisher
from odix.ordinatio import Ordinatio
from odix.scriptorium import Language
from odix.typus import Typus


def test_impressio_epub():
    root = Path(__file__).parents[3]

    volume = root / "Odix" / "examples" / "Volumen_01"

    book = Ordinatio.from_file(volume / "book.yml")

    typus = Typus.from_file(volume / "typus.yml")

    impressio = Impressio(
        book=book,
        typus=typus,
        language=Language.EPUB,
    )

    assert impressio.book is book
    assert impressio.typus is typus
    assert impressio.language == Language.EPUB

    assert book.title == "Odix"
    assert len(book.chapters) == 4

    assert sum(len(chapter.principia) for chapter in book.chapters) == 9

    publisher = impressio._get_publisher()

    assert isinstance(publisher, EpubPublisher)


def test_impressio_publish_epub(tmp_path):
    root = Path(__file__).parents[3]

    volume = root / "Odix" / "examples" / "Volumen_01"

    book = Ordinatio.from_file(volume / "book.yml")

    typus = Typus.from_file(volume / "typus.yml")

    impressio = Impressio(
        book=book,
        typus=typus,
        language=Language.EPUB,
    )

    output = tmp_path / "book.epub"

    impressio.publish(output)

    assert output.exists()
    assert output.is_file()
    assert is_zipfile(output)

    with ZipFile(output, "r") as epub:
        files = epub.namelist()

        assert files[0] == "mimetype"
        assert "META-INF/container.xml" in files
        assert "EPUB/package.opf" in files
        assert "EPUB/nav.xhtml" in files
        assert "EPUB/styles/stylesheet.css" in files
