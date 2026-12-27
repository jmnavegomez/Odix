import pytest

from odix.scriptorium import Compiler, Language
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

LANGUAGE = Language.LATEX


def compile_node(node) -> str:
    compiler = Compiler(LANGUAGE)
    return compiler.compile(node)


def test_document() -> None:
    document = Document()

    assert compile_node(document) == ""


def test_text() -> None:
    node = Text("Hello world")

    assert compile_node(node) == "Hello world"


def test_paragraph() -> None:
    node = Paragraph()
    node.add_child(Text("Hello world"))

    assert compile_node(node) == "Hello world\n\n"


@pytest.mark.parametrize(
    ("level", "command"),
    [
        (1, r"\section"),
        (2, r"\subsection"),
        (3, r"\subsubsection"),
        (4, r"\paragraph"),
        (5, r"\subparagraph"),
        (6, r"\subparagraph"),
    ],
)
def test_section(level: int, command: str) -> None:
    node = Section(level=level)
    node.title = Paragraph()
    node.title.add_child(Text("Introduction"))

    assert compile_node(node) == (f"{command}" + "{Introduction}\n")


def test_bold() -> None:
    node = Bold()
    node.add_child(Text("Bold text"))

    assert compile_node(node) == r"\textbf{Bold text}"


def test_italic() -> None:
    node = Italic()
    node.add_child(Text("Italic text"))

    assert compile_node(node) == r"\textit{Italic text}"


def test_underline() -> None:
    node = Underline()
    node.add_child(Text("Underlined text"))

    assert compile_node(node) == r"\underline{Underlined text}"


def test_strike() -> None:
    node = Strike()
    node.add_child(Text("Strikethrough text"))

    assert compile_node(node) == r"\sout{Strikethrough text}"


def test_inline_code() -> None:
    node = InlineCode()
    node.add_child(Text("# $ { } % & _"))

    assert compile_node(node) == (r"{\scriptsize \texttt{# $ { } \% \& \_}}")


def test_link() -> None:
    node = Link("https://example.com")
    node.add_child(Text("Visit website"))

    assert compile_node(node) == (r"\href{https://example.com}{Visit website}")


def test_image() -> None:
    node = Image("images/example.png")

    assert compile_node(node) == (
        "\n"
        r"\includegraphics["
        r"width=\textwidth,"
        r"height=\textheight,"
        r"keepaspectratio"
        r"]{images/example.png}"
        "\n"
    )


def test_citation() -> None:
    node = Citation("example")

    assert compile_node(node) == r"\cite{example}"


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

    assert compile_node(table) == (
        "\n"
        r"\begin{odixtable}"
        "\n"
        r"\begin{xltabular}{\linewidth}{XX}"
        "\n"
        "Name & Age "
        r"\\"
        "\n"
        r"\end{xltabular}"
        "\n"
        r"\end{odixtable}"
        "\n"
    )


def test_table_three_columns() -> None:
    table = Table()

    row = Row()

    for value in ("Name", "Age", "Occupation"):
        cell = Cell()
        cell.add_child(Text(value))
        row.add_child(cell)

    table.add_child(row)

    assert compile_node(table) == (
        "\n"
        r"\begin{odixtable}"
        "\n"
        r"\begin{xltabular}{\linewidth}{XXX}"
        "\n"
        "Name & Age & Occupation "
        r"\\"
        "\n"
        r"\end{xltabular}"
        "\n"
        r"\end{odixtable}"
        "\n"
    )


def test_empty_table() -> None:
    node = Table()

    assert compile_node(node) == ""


def test_figure() -> None:
    node = Figure()
    node.add_child(Image("images/example.png"))

    assert compile_node(node) == (
        "\n"
        r"\begin{figure}"
        "\n"
        "\n"
        r"\includegraphics["
        r"width=\textwidth,"
        r"height=\textheight,"
        r"keepaspectratio"
        r"]{images/example.png}"
        "\n"
        "\n"
        r"\end{figure}"
        "\n\n"
    )


def test_empty_figure() -> None:
    node = Figure()

    assert compile_node(node) == ""
