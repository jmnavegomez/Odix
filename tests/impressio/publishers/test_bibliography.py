# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

"""Bibliography parser and formatter tests."""

from html.parser import HTMLParser

import pytest

from odix.impressio.publishers.bibliography.entry import BibliographyEntry
from odix.impressio.publishers.bibliography.formatter import (
    HtmlBibliographyFormatter,
)
from odix.impressio.publishers.bibliography.parser import BibTeXParser

BIBTEX_CONTENT = """\
@book{smith2022,
    author    = {Smith, John},
    title     = {Introduction to Computational Engineering},
    publisher = {Academic Press},
    year      = {2022},
    address   = {London}
}

@article{garcia2023,
    author  = {Garcia, Maria and Brown, David},
    title   = {Numerical Methods for Engineering Simulation},
    journal = {Journal of Computational Engineering},
    year    = {2023},
    volume  = {15},
    number  = {2},
    pages   = {145--162},
    doi     = {10.1234/example.2023.001}
}

@inproceedings{miller2024,
    author    = {Miller, Robert},
    title     = {A Finite Element Approach to Mechanical Systems},
    booktitle = {Proceedings of the International Conference on Computational Mechanics},
    year      = {2024},
    pages     = {210--218},
    address   = {Berlin}
}

@online{wilson2025,
    author  = {Wilson, Emily},
    title   = {Scientific Computing with Python},
    year    = {2025},
    url     = {https://example.com/scientific-computing},
    urldate = {2026-08-14}
}
"""


@pytest.fixture
def parser():
    """Returns a BibTeX parser."""

    return BibTeXParser()


@pytest.fixture
def formatter():
    """Returns an HTML bibliography formatter."""

    return HtmlBibliographyFormatter()


@pytest.fixture
def entries(parser):
    """Parses the example bibliography."""

    return parser.parse(BIBTEX_CONTENT)


@pytest.fixture
def bib_file(tmp_path):
    """Creates a temporary BibTeX file."""

    path = tmp_path / "references.bib"
    path.write_text(BIBTEX_CONTENT, encoding="utf-8")

    return path


class BibliographyHTMLParser(HTMLParser):
    """Extracts bibliography entries from HTML."""

    def __init__(self):
        super().__init__()

        self.entries = {}
        self._current_id = None
        self._current_content = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)

        if tag == "li" and "id" in attributes:
            self._current_id = attributes["id"]
            self._current_content = []

    def handle_data(self, data):
        if self._current_id is not None:
            self._current_content.append(data)

    def handle_endtag(self, tag):
        if tag == "li" and self._current_id is not None:
            self.entries[self._current_id] = "".join(self._current_content)
            self._current_id = None


# ---------------------------------------------------------------------
# BibliographyEntry
# ---------------------------------------------------------------------


def test_bibliography_entry():
    """Checks bibliography entry data."""

    entry = BibliographyEntry(
        key="smith2022",
        entry_type="book",
        fields={
            "author": "Smith, John",
            "title": "Introduction to Computational Engineering",
            "year": "2022",
        },
    )

    assert entry.key == "smith2022"
    assert entry.entry_type == "book"
    assert entry.fields["author"] == "Smith, John"
    assert entry.fields["year"] == "2022"


# ---------------------------------------------------------------------
# BibTeXParser
# ---------------------------------------------------------------------


def test_parser_reads_all_entry_types(entries):
    """Checks that all supported entry types are parsed."""

    assert len(entries) == 4

    assert [entry.entry_type for entry in entries] == [
        "book",
        "article",
        "inproceedings",
        "online",
    ]


def test_parser_reads_entry_keys(entries):
    """Checks that bibliography keys are preserved."""

    assert [entry.key for entry in entries] == [
        "smith2022",
        "garcia2023",
        "miller2024",
        "wilson2025",
    ]


def test_parser_reads_book_fields(entries):
    """Checks the fields of a book entry."""

    entry = entries[0]

    assert entry.fields == {
        "author": "Smith, John",
        "title": "Introduction to Computational Engineering",
        "publisher": "Academic Press",
        "year": "2022",
        "address": "London",
    }


def test_parser_reads_article_fields(entries):
    """Checks the fields of an article entry."""

    entry = entries[1]

    assert entry.fields["author"] == "Garcia, Maria and Brown, David"
    assert entry.fields["journal"] == "Journal of Computational Engineering"
    assert entry.fields["volume"] == "15"
    assert entry.fields["number"] == "2"
    assert entry.fields["pages"] == "145--162"
    assert entry.fields["doi"] == "10.1234/example.2023.001"


def test_parser_reads_inproceedings_fields(entries):
    """Checks the fields of an inproceedings entry."""

    entry = entries[2]

    assert entry.fields["booktitle"] == (
        "Proceedings of the International Conference " "on Computational Mechanics"
    )
    assert entry.fields["pages"] == "210--218"
    assert entry.fields["address"] == "Berlin"


def test_parser_reads_online_fields(entries):
    """Checks the fields of an online entry."""

    entry = entries[3]

    assert entry.fields["url"] == ("https://example.com/scientific-computing")
    assert entry.fields["urldate"] == "2026-08-14"


def test_parser_reads_file(parser, bib_file):
    """Checks that a BibTeX file can be parsed."""

    entries = parser.parse_file(bib_file)

    assert len(entries) == 4
    assert entries[0].key == "smith2022"


def test_parser_reads_braced_values_with_nested_braces(parser):
    """Checks nested braces in field values."""

    content = r"""
    @book{nested,
        title = {An {Important} Technical Book},
        year = {2026}
    }
    """

    entries = parser.parse(content)

    assert entries[0].fields["title"] == "An {Important} Technical Book"


def test_parser_reads_quoted_values(parser):
    """Checks values enclosed in double quotes."""

    content = """
    @article{quoted,
        title = "A quoted title",
        journal = "Engineering Journal",
        year = 2026
    }
    """

    entries = parser.parse(content)

    assert entries[0].fields["title"] == "A quoted title"
    assert entries[0].fields["journal"] == "Engineering Journal"
    assert entries[0].fields["year"] == "2026"


def test_parser_ignores_comments(parser):
    """Checks that comments are ignored."""

    content = """
    % Bibliography comment

    @comment{This is a comment}

    @book{valid,
        title = {Valid book},
        year = {2026}
    }
    """

    entries = parser.parse(content)

    assert len(entries) == 1
    assert entries[0].key == "valid"


def test_parser_accepts_parenthesized_entries(parser):
    """Checks BibTeX entries enclosed in parentheses."""

    content = """
    @book(valid,
        title = {Valid book},
        year = {2026}
    )
    """

    entries = parser.parse(content)

    assert entries[0].key == "valid"
    assert entries[0].fields["title"] == "Valid book"


def test_parser_normalizes_entry_type_and_field_names(parser):
    """Checks case normalization of entry types and fields."""

    content = """
    @BOOK{valid,
        TITLE = {A Book},
        YEAR = {2026}
    }
    """

    entries = parser.parse(content)

    assert entries[0].entry_type == "book"
    assert "title" in entries[0].fields
    assert "year" in entries[0].fields


def test_parser_rejects_duplicate_keys(parser):
    """Checks that duplicate bibliography keys raise an error."""

    content = """
    @book{duplicate, title = {First}}
    @book{duplicate, title = {Second}}
    """

    with pytest.raises(ValueError, match="Duplicate bibliography key"):
        parser.parse(content)


def test_parser_rejects_duplicate_fields(parser):
    """Checks that duplicate fields raise an error."""

    content = """
    @book{invalid,
        title = {First title},
        title = {Second title}
    }
    """

    with pytest.raises(ValueError, match="Duplicate field"):
        parser.parse(content)


def test_parser_rejects_unsupported_directives(parser):
    """Checks that unsupported BibTeX directives raise an error."""

    content = """
    @string{publisher = "Academic Press"}
    """

    with pytest.raises(ValueError, match="Unsupported BibTeX directive"):
        parser.parse(content)


# ---------------------------------------------------------------------
# HtmlBibliographyFormatter
# ---------------------------------------------------------------------


def test_formatter_generates_list_items(entries, formatter):
    """Checks that entries are formatted as HTML list items."""

    for entry in entries:
        result = formatter.format(entry)

        assert result.startswith(f'<li id="ref-{entry.key}">')
        assert result.endswith("</li>")


def test_formatter_formats_book(entries, formatter):
    """Checks the HTML representation of a book."""

    result = formatter.format(entries[0])

    assert "<em>Introduction to Computational Engineering</em>" in result
    assert "Smith, John" in result
    assert "Academic Press" in result
    assert "London" in result
    assert "2022" in result


def test_formatter_formats_article(entries, formatter):
    """Checks the HTML representation of an article."""

    result = formatter.format(entries[1])

    assert "Garcia, Maria and Brown, David" in result
    assert "<em>Numerical Methods for Engineering Simulation</em>" in result
    assert "<em>Journal of Computational Engineering</em>" in result
    assert "vol. 15" in result
    assert "no. 2" in result
    assert "pp. 145--162" in result
    assert "2023" in result
    assert '<a href="https://doi.org/10.1234/example.2023.001">' in result


def test_formatter_formats_inproceedings(entries, formatter):
    """Checks the HTML representation of conference proceedings."""

    result = formatter.format(entries[2])

    assert "Miller, Robert" in result
    assert "<em>A Finite Element Approach to Mechanical Systems</em>" in result
    assert (
        "<em>Proceedings of the International Conference "
        "on Computational Mechanics</em>"
    ) in result
    assert "pp. 210--218" in result
    assert "Berlin" in result
    assert "2024" in result


def test_formatter_formats_online(entries, formatter):
    """Checks the HTML representation of an online resource."""

    result = formatter.format(entries[3])

    assert "Wilson, Emily" in result
    assert "<em>Scientific Computing with Python</em>" in result
    assert "[Online]" in result
    assert (
        '<a href="https://example.com/scientific-computing">'
        "https://example.com/scientific-computing</a>"
    ) in result
    assert "[Accessed: 2026-08-14]" in result


def test_formatter_escapes_html_content(formatter):
    """Checks that bibliography content is HTML escaped."""

    entry = BibliographyEntry(
        key='book"&',
        entry_type="book",
        fields={
            "author": "Smith & Brown",
            "title": "<Unsafe title>",
            "publisher": "A < B",
            "year": "2026",
        },
    )

    result = formatter.format(entry)

    assert 'id="ref-book&quot;&amp;"' in result
    assert "Smith &amp; Brown" in result
    assert "&lt;Unsafe title&gt;" in result
    assert "A &lt; B" in result


def test_formatter_rejects_unsupported_entry_type(formatter):
    """Checks unsupported bibliography entry types."""

    entry = BibliographyEntry(
        key="unknown",
        entry_type="misc",
        fields={"title": "Unknown entry"},
    )

    with pytest.raises(ValueError, match="Unsupported bibliography entry type"):
        formatter.format(entry)


def test_formatter_does_not_generate_unsafe_links(formatter):
    """Checks that non-HTTP URLs are not rendered as links."""

    entry = BibliographyEntry(
        key="unsafe",
        entry_type="online",
        fields={
            "title": "Unsafe resource",
            "url": "javascript:alert(1)",
        },
    )

    result = formatter.format(entry)

    assert "javascript:alert(1)" in result
    assert "<a " not in result


def test_formatter_escapes_url_attributes(formatter):
    """Checks that URL attributes are escaped."""

    entry = BibliographyEntry(
        key="escaped",
        entry_type="online",
        fields={
            "title": "Resource",
            "url": "https://example.com/?a=1&b=2",
        },
    )

    result = formatter.format(entry)

    assert 'href="https://example.com/?a=1&amp;b=2"' in result


def test_formatter_generates_parseable_html(entries, formatter):
    """Checks that generated entries can be parsed as HTML."""

    parser = BibliographyHTMLParser()

    for entry in entries:
        parser.feed(formatter.format(entry))

    assert len(parser.entries) == 4

    assert "ref-smith2022" in parser.entries
    assert "ref-garcia2023" in parser.entries
    assert "ref-miller2024" in parser.entries
    assert "ref-wilson2025" in parser.entries


def test_format_manual() -> None:
    entry = BibliographyEntry(
        key="blender45_python_api",
        entry_type="manual",
        fields={
            "author": "Blender Foundation",
            "title": "Blender 4.5 Python API",
            "organization": "Blender Foundation",
            "year": "2025",
            "url": "https://docs.blender.org/api/4.5/",
            "urldate": "2026-11-14",
        },
    )

    result = HtmlBibliographyFormatter().format(entry)

    assert 'id="ref-blender45_python_api"' in result
    assert "Blender Foundation" in result
    assert "Blender 4.5 Python API" in result
    assert "2025" in result
    assert "https://docs.blender.org/api/4.5/" in result
    assert "14 de noviembre de 2026" in result
