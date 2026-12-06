from __future__ import annotations

import argparse
import json
from pathlib import Path

from odix import Impressio, Ordinatio, Tabula, Typus
from odix.exceptions import OdixError
from odix.scriptorium.language import Language
from odix.tabula import Serializer

SUFFIX = {
    "html": ".html",
    "epub": ".epub",
    "latex": ".tex",
}


def build(
    book_file: Path,
    typus_file: Path,
    language: Language = Language.LATEX,
) -> None:
    """Builds a book from YAML configuration files."""

    book = Ordinatio.from_file(
        book_file,
    )

    typus = Typus.from_file(
        typus_file,
    )

    impressio = Impressio(
        book=book,
        typus=typus,
        language=language,
    )

    output = book_file.with_suffix(
        f"{SUFFIX[language.value]}",
    )

    impressio.publish(
        output,
    )

    print(f"Book published to: {output}")


def tabula(document_file: Path) -> None:
    """Displays the Tabula AST of a Markdown document."""

    document = Tabula.from_file(document_file)

    print(
        json.dumps(
            Serializer().visit(document.ast),
            indent=4,
            ensure_ascii=False,
        )
    )


def main() -> None:
    """Runs the Odix command-line interface."""

    parser = argparse.ArgumentParser(
        prog="odix",
        description=("An open-source publishing system " "for technical books."),
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    build_parser = subparsers.add_parser(
        "build",
        help="Build a book from YAML configuration files.",
        description=(
            "Build a book from its YAML configuration file. "
            "The output format can be specified at the end "
            "of the command. Supported formats are LaTeX, HTML "
            "and EPUB. LaTeX is used by default."
        ),
    )

    build_parser.add_argument(
        "book",
        type=Path,
        help="Path to the book.yml file.",
    )

    build_parser.add_argument(
        "--typus",
        type=Path,
        required=True,
        help="Path to the Typus configuration file.",
    )

    build_parser.add_argument(
        "format",
        nargs="?",
        choices=[
            Language.LATEX.value,
            Language.HTML.value,
            Language.EPUB.value,
        ],
        default=Language.LATEX.value,
        help=("Output format: latex, html or epub. " "Defaults to latex."),
    )

    tabula_parser = subparsers.add_parser(
        "tabula",
        help="Display the Tabula AST of a Markdown document.",
    )

    tabula_parser.add_argument(
        "document",
        type=Path,
        help="Path to the Markdown document.",
    )

    args = parser.parse_args()

    try:
        if args.command == "build":
            build(
                book_file=args.book,
                typus_file=args.typus,
                language=Language(args.format),
            )

        elif args.command == "tabula":
            tabula(
                document_file=args.document,
            )

    except OdixError as error:
        print()
        print(f"Error: {error}")
        print()


if __name__ == "__main__":
    main()
