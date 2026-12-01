from odix.scriptorium import Compiler, Language
from odix.tabula.lexer import Lexer
from odix.tabula.parser import Parser


def test_html_integration() -> None:
    markdown = (
        "# Introduction\n\n"
        "This is **bold** and ·italic· text.\n\n"
        "Visit ``https://docs.python.org/3/·Python documentation``."
    )

    lexer = Lexer()
    parser = Parser()

    tokens = lexer.tokenize(markdown)
    document = parser.parse(tokens)

    compiler = Compiler(Language.HTML)
    result = compiler.compile(document)

    assert result == (
        "<h2>Introduction</h2>\n"
        "<p>This is <b>bold</b> and <i>italic</i> text.</p>\n"
        '<p>Visit <a href="https://docs.python.org/3/">'
        "Python documentation</a>.</p>\n"
    )


def test_html_integration_escaping() -> None:
    markdown = "# Comparison\n\nA < B & C > D."

    lexer = Lexer()
    parser = Parser()

    tokens = lexer.tokenize(markdown)
    document = parser.parse(tokens)

    compiler = Compiler(Language.HTML)
    result = compiler.compile(document)

    assert result == ("<h2>Comparison</h2>\n" "<p>A &lt; B &amp; C &gt; D.</p>\n")
