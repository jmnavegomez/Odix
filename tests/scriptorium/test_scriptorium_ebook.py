import pytest

from odix.scriptorium import Compiler, Language
from odix.tabula.lexer import Lexer
from odix.tabula.nodes import (
    Bold,
    Cell,
    Citation,
    Document,
    Figure,
    Image,
    InlineCode,
    Italic,
    Link,
    Paragraph,
    Row,
    Section,
    Strike,
    Table,
    Text,
    Underline,
)
from odix.tabula.parser import Parser

LANGUAGE = Language.EPUB


def compile_node(node) -> str:
    compiler = Compiler(LANGUAGE)
    return compiler.compile(node)


def test_document() -> None:
    document = Document()

    assert compile_node(document) == ""


def test_text() -> None:
    node = Text("Hello world")

    assert compile_node(node) == "Hello world"


def test_text_escape() -> None:
    node = Text("A < B & C > D")

    assert compile_node(node) == "A &lt; B &amp; C &gt; D"


def test_paragraph() -> None:
    node = Paragraph()
    node.add_child(Text("Hello world"))

    assert compile_node(node) == "<p>Hello world</p>\n"


def test_section() -> None:
    document = Document()

    section = Section(level=1)
    section.title = Paragraph()
    section.title.add_child(Text("Introduction"))

    paragraph = Paragraph()
    paragraph.add_child(Text("Content"))
    section.add_child(paragraph)

    document.add_child(section)

    assert compile_node(document) == ("<h2>Introduction</h2>\n" "<p>Content</p>\n")


def test_bold() -> None:
    node = Bold()
    node.add_child(Text("Bold text"))

    assert compile_node(node) == "<b>Bold text</b>"


def test_italic() -> None:
    node = Italic()
    node.add_child(Text("Italic text"))

    assert compile_node(node) == "<i>Italic text</i>"


def test_underline() -> None:
    node = Underline()
    node.add_child(Text("Underlined text"))

    assert compile_node(node) == "<u>Underlined text</u>"


def test_strike() -> None:
    node = Strike()
    node.add_child(Text("Strikethrough text"))

    assert compile_node(node) == ("<del>Strikethrough text</del>")


def test_inline_code() -> None:
    node = InlineCode()
    node.add_child(Text("print('Hello')"))

    assert compile_node(node) == "<code>print('Hello')</code>"


def test_link() -> None:
    node = Link("https://example.com")
    node.add_child(Text("Visit website"))

    # Expected to pass after fixing visit_link()
    assert compile_node(node) == ('<a href="https://example.com">Visit website</a>')


def test_image() -> None:
    node = Image("images/example.png")

    assert compile_node(node) == ('<img src="images/example.png">')


def test_citation() -> None:
    node = Citation("example")

    assert compile_node(node) == '<a href="#ref-example">[example]</a>'


def test_table() -> None:
    table = Table()

    row = Row()

    cell = Cell()
    cell.add_child(Text("Name"))
    row.add_child(cell)

    cell = Cell()
    cell.add_child(Text("Age"))
    row.add_child(cell)

    table.add_child(row)

    assert compile_node(table) == ("<table><tr><td>Name</td><td>Age</td></tr></table>")


def test_empty_table() -> None:
    node = Table()

    assert compile_node(node) == ""


def test_figure() -> None:
    node = Figure()
    node.add_child(Image("images/example.png"))

    assert compile_node(node) == ('<figure><img src="images/example.png"></figure>')


def test_empty_figure() -> None:
    node = Figure()

    assert compile_node(node) == ""


@pytest.mark.parametrize(
    "text",
    [
        "A & B",
        "A < B",
        "A > B",
        '"quoted text"',
    ],
)
def test_html_text_escaping(text: str) -> None:
    node = Text(text)

    result = compile_node(node)

    assert "&amp;" in result or "&lt;" in result or "&gt;" in result or '"' in result


def test_epub_integration() -> None:
    markdown = (
        "# Introduction\n\n"
        "This is **bold** and ·italic· text.\n\n"
        "Visit ``https://docs.python.org/3/·Python documentation``."
    )

    lexer = Lexer()
    parser = Parser()

    tokens = lexer.tokenize(markdown)
    document = parser.parse(tokens)

    compiler = Compiler(Language.EPUB)
    result = compiler.compile(document)

    assert result == (
        "<h2>Introduction</h2>\n"
        "<p>This is <b>bold</b> and <i>italic</i> text.</p>\n"
        '<p>Visit <a href="https://docs.python.org/3/">'
        "Python documentation</a>.</p>\n"
    )


def test_epub_integration_escaping() -> None:
    markdown = "# Comparison\n\nA < B & C > D."

    lexer = Lexer()
    parser = Parser()

    tokens = lexer.tokenize(markdown)
    document = parser.parse(tokens)

    compiler = Compiler(Language.EPUB)
    result = compiler.compile(document)

    assert result == ("<h2>Comparison</h2>\n" "<p>A &lt; B &amp; C &gt; D.</p>\n")


from xml.etree import ElementTree


def test_epub_xhtml_validity() -> None:
    markdown = (
        "# Introduction\n\n" "This is **bold** and ·italic· text.\n\n" "A < B & C > D."
    )

    lexer = Lexer()
    parser = Parser()

    document = parser.parse(lexer.tokenize(markdown))
    result = Compiler(Language.EPUB).compile(document)

    ElementTree.fromstring(f"<root>{result}</root>")
