# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.
#
# Odix is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Odix. If not, see <https://www.gnu.org/licenses/>.

from __future__ import annotations

from dataclasses import dataclass

from .language import Language

# EPUB mappings use XHTML-compatible markup. The EPUB renderer is responsible
# for packaging the content, adding metadata/navigation, and applying CSS.


@dataclass(frozen=True)
class Syntax:
    """Represents the syntax of a markup construct."""

    opening: str
    closing: str = ""


SYNTAX: dict[str, dict[Language, Syntax]] = {
    "Bold": {
        Language.LATEX: Syntax(
            r"\textbf{",
            "}",
        ),
        Language.HTML: Syntax(
            "<b>",
            "</b>",
        ),
        Language.EPUB: Syntax(
            "<b>",
            "</b>",
        ),
        Language.MARKDOWN: Syntax(
            "**",
            "**",
        ),
    },
    "Italic": {
        Language.LATEX: Syntax(
            r"\textit{",
            "}",
        ),
        Language.HTML: Syntax(
            "<i>",
            "</i>",
        ),
        Language.EPUB: Syntax(
            "<i>",
            "</i>",
        ),
        Language.MARKDOWN: Syntax(
            "*",
            "*",
        ),
    },
    "InlineCode": {
        Language.LATEX: Syntax(
            r"{\scriptsize \texttt{",
            "}}",
        ),
        Language.HTML: Syntax(
            "<code>",
            "</code>",
        ),
        Language.EPUB: Syntax(
            "<code>",
            "</code>",
        ),
        Language.MARKDOWN: Syntax(
            "`",
            "`",
        ),
    },
    "Paragraph": {
        Language.LATEX: Syntax(
            "",
            "\n\n",
        ),
        Language.HTML: Syntax(
            "<p>",
            "</p>\n",
        ),
        Language.EPUB: Syntax(
            "<p>",
            "</p>\n",
        ),
        Language.MARKDOWN: Syntax(
            "",
            "\n",
        ),
    },
    "Section1": {
        Language.LATEX: Syntax(
            r"\section{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h2>",
            "</h2>\n",
        ),
        Language.EPUB: Syntax(
            "<h2>",
            "</h2>\n",
        ),
        Language.MARKDOWN: Syntax(
            "# ",
            "\n",
        ),
    },
    "Section2": {
        Language.LATEX: Syntax(
            r"\subsection{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h3>",
            "</h3>\n",
        ),
        Language.EPUB: Syntax(
            "<h3>",
            "</h3>\n",
        ),
        Language.MARKDOWN: Syntax(
            "## ",
            "\n",
        ),
    },
    "Section3": {
        Language.LATEX: Syntax(
            r"\subsubsection{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h4>",
            "</h4>\n",
        ),
        Language.EPUB: Syntax(
            "<h4>",
            "</h4>\n",
        ),
        Language.MARKDOWN: Syntax(
            "### ",
            "\n",
        ),
    },
    "Section4": {
        Language.LATEX: Syntax(
            r"\paragraph{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h4>",
            "</h4>\n",
        ),
        Language.EPUB: Syntax(
            "<h4>",
            "</h4>\n",
        ),
        Language.MARKDOWN: Syntax(
            "#### ",
            "\n",
        ),
    },
    "Section5": {
        Language.LATEX: Syntax(
            r"\subparagraph{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h5>",
            "</h5>\n",
        ),
        Language.EPUB: Syntax(
            "<h5>",
            "</h5>\n",
        ),
        Language.MARKDOWN: Syntax(
            "##### ",
            "\n",
        ),
    },
    "Section6": {
        Language.LATEX: Syntax(
            r"\subparagraph{",
            "}\n",
        ),
        Language.HTML: Syntax(
            "<h6>",
            "</h6>\n",
        ),
        Language.EPUB: Syntax(
            "<h6>",
            "</h6>\n",
        ),
        Language.MARKDOWN: Syntax(
            "###### ",
            "\n",
        ),
    },
    "MathInline": {
        Language.LATEX: Syntax(
            "$",
            "$",
        ),
        Language.HTML: Syntax(
            r"\(",
            r"\)",
        ),
        Language.EPUB: Syntax(
            r"\(",
            r"\)",
        ),
        Language.MARKDOWN: Syntax(
            "$",
            "$",
        ),
    },
    "Underline": {
        Language.LATEX: Syntax(
            r"\underline{",
            "}",
        ),
        Language.HTML: Syntax(
            "<u>",
            "</u>",
        ),
        Language.EPUB: Syntax(
            "<u>",
            "</u>",
        ),
        Language.MARKDOWN: Syntax(
            "<u>",
            "</u>",
        ),
    },
    "Strike": {
        Language.LATEX: Syntax(
            r"\sout{",
            "}",
        ),
        Language.HTML: Syntax(
            "<del>",
            "</del>",
        ),
        Language.EPUB: Syntax(
            "<del>",
            "</del>",
        ),
        Language.MARKDOWN: Syntax(
            "~~",
            "~~",
        ),
    },
    "MathBlock": {
        Language.LATEX: Syntax(
            "\n" r"\begin{equation}" "\n",
            "\n" r"\label{{label}}" r"\end{equation}" "\n",
        ),
        Language.HTML: Syntax(
            '<div class="math-block"{label}>',
            "</div>",
        ),
        Language.EPUB: Syntax(
            '<div class="math-block"{label}>',
            "</div>",
        ),
        Language.MARKDOWN: Syntax(
            "$$\n",
            "\n$$",
        ),
    },
    "CodeBlock": {
        Language.LATEX: Syntax(
            "\n\n"
            r"\begin{odixcode}"
            "\n"
            r"\scriptsize"
            "\n"
            r"\begin{verbatim}"
            "\n",
            r"\end{verbatim}" "\n" r"\end{odixcode}" "\n",
        ),
        Language.HTML: Syntax(
            "<pre><code>",
            "</code></pre>",
        ),
        Language.EPUB: Syntax(
            "<pre><code>",
            "</code></pre>",
        ),
        Language.MARKDOWN: Syntax(
            "```\n",
            "\n```",
        ),
    },
    "Quote": {
        Language.LATEX: Syntax(
            "\n" r"\begin{odixquote}" "\n",
            r"\end{odixquote}" "\n",
        ),
        Language.HTML: Syntax(
            "<blockquote>",
            "</blockquote>",
        ),
        Language.EPUB: Syntax(
            "<blockquote>",
            "</blockquote>",
        ),
        Language.MARKDOWN: Syntax(
            "> ",
            "",
        ),
    },
    "List": {
        Language.LATEX: Syntax(
            "\n" r"\begin{itemize}" "\n",
            r"\end{itemize}" "\n",
        ),
        Language.HTML: Syntax(
            "<ul>",
            "</ul>",
        ),
        Language.EPUB: Syntax(
            "<ul>",
            "</ul>",
        ),
        Language.MARKDOWN: Syntax("", ""),
    },
    "ListItem": {
        Language.LATEX: Syntax(
            r"\item ",
            "",
        ),
        Language.HTML: Syntax(
            "<li>",
            "</li>",
        ),
        Language.EPUB: Syntax(
            "<li>",
            "</li>",
        ),
        Language.MARKDOWN: Syntax(
            "- ",
            "",
        ),
    },
    "Table": {
        Language.LATEX: Syntax(
            "\n"
            r"\begin{odixtable}"
            "\n"
            r"\begin{xltabular}{\linewidth}{{{structure}}}"
            "\n",
            "\n" r"\end{xltabular}" "\n" "{caption}" "{label}" r"\end{odixtable}" "\n",
        ),
        Language.HTML: Syntax(
            "<table{label}>",
            "{caption}</table>",
        ),
        Language.EPUB: Syntax(
            "<table{label}>",
            "{caption}</table>",
        ),
        Language.MARKDOWN: Syntax(
            "",
            "",
        ),
    },
    "Label": {
        Language.LATEX: Syntax(
            r"\label{",
            "}\n",
        ),
        Language.HTML: Syntax("", ""),
        Language.MARKDOWN: Syntax("", ""),
    },
    "CrossReference": {
        Language.LATEX: Syntax(
            r"\ref{{target}}",
            "",
        ),
        Language.HTML: Syntax(
            '<a href="#ref-{target}">',
            "</a>",
        ),
        Language.EPUB: Syntax(
            '<a href="#ref-{target}">',
            "</a>",
        ),
        Language.MARKDOWN: Syntax(
            "[",
            "](#{target})",
        ),
    },
    "Row": {
        Language.LATEX: Syntax(
            "",
            r"\\",
        ),
        Language.HTML: Syntax(
            "<tr>",
            "</tr>",
        ),
        Language.EPUB: Syntax(
            "<tr>",
            "</tr>",
        ),
        Language.MARKDOWN: Syntax("", "|"),
    },
    "Cell": {
        Language.LATEX: Syntax(
            " & ",
            "",
        ),
        Language.HTML: Syntax(
            "<td>",
            "</td>",
        ),
        Language.EPUB: Syntax(
            "<td>",
            "</td>",
        ),
        Language.MARKDOWN: Syntax(
            "|",
            "",
        ),
    },
    "Figure": {
        Language.LATEX: Syntax(
            "\n" "\\begin{figure}\n",
            "\n" "\\end{figure}" "\n" "\n",
        ),
        Language.HTML: Syntax(
            "<figure{label}>",
            "</figure>",
        ),
        Language.EPUB: Syntax(
            "<figure{label}>",
            "</figure>",
        ),
        Language.MARKDOWN: Syntax("", ""),
    },
    "Caption": {
        Language.LATEX: Syntax(
            "\n" r"\caption{",
            r"}" "\n",
        ),
        Language.HTML: Syntax(
            "<figcaption>",
            "</figcaption>",
        ),
        Language.EPUB: Syntax(
            "<figcaption>",
            "</figcaption>",
        ),
        Language.MARKDOWN: Syntax("", ""),
    },
    "Image": {
        Language.LATEX: Syntax(
            "\n"
            r"\includegraphics["
            r"width=\textwidth,"
            r"height=\textheight,"
            r"keepaspectratio"
            r"]{",
            r"}" "\n",
        ),
        Language.HTML: Syntax(
            '<img src="',
            '">',
        ),
        Language.EPUB: Syntax(
            '<img src="',
            '">',
        ),
        Language.MARKDOWN: Syntax(
            "![](",
            ")",
        ),
    },
    "Link": {
        Language.LATEX: Syntax(
            r"\href{{target}}{",
            "}",
        ),
        Language.HTML: Syntax(
            '<a href="{target}">',
            "</a>",
        ),
        Language.EPUB: Syntax(
            '<a href="{target}">',
            "</a>",
        ),
        Language.MARKDOWN: Syntax(
            "``{target}·",
            "``",
        ),
    },
    "Citation": {
        Language.LATEX: Syntax(
            r"\cite{",
            "}",
        ),
        Language.HTML: Syntax(
            '<a href="#ref-{key}">[',
            "]</a>",
        ),
        Language.EPUB: Syntax(
            '<a href="#ref-{key}">[',
            "]</a>",
        ),
        Language.MARKDOWN: Syntax(
            "[@",
            "]",
        ),
    },
    "Reference": {
        Language.LATEX: Syntax(
            r"\bibitem{",
            "}",
        ),
        Language.HTML: Syntax(
            '<li id="ref-{key}">',
            "</li>",
        ),
        Language.EPUB: Syntax(
            '<li id="ref-{key}">',
            "</li>",
        ),
        Language.MARKDOWN: Syntax("", ""),
    },
    "Bibliography": {
        Language.LATEX: Syntax(
            "\n" "\\begin{thebibliography}{}",
            "\n" "\\end{thebibliography}" "\n",
        ),
        Language.HTML: Syntax(
            '<section class="bibliography">',
            "</section>",
        ),
        Language.EPUB: Syntax(
            '<section class="bibliography">',
            "</section>",
        ),
        Language.MARKDOWN: Syntax("", ""),
    },
    "Footnote": {
        Language.LATEX: Syntax(
            r"\footnote{",
            "}",
        ),
        Language.HTML: Syntax(
            "<aside>",
            "</aside>",
        ),
        Language.EPUB: Syntax(
            "<aside>",
            "</aside>",
        ),
        Language.MARKDOWN: Syntax(
            "[^",
            "]",
        ),
    },
    "Admonition": {
        Language.LATEX: Syntax(
            "\n" r"\begin{odixadmonition}{" "{key}" "}" "\n",
            "\n" r"\end{odixadmonition}" "\n",
        ),
        Language.HTML: Syntax(
            '<aside class="admonition admonition-{key}">',
            "</aside>",
        ),
        Language.EPUB: Syntax(
            '<aside class="admonition admonition-{key}">',
            "</aside>",
        ),
        Language.MARKDOWN: Syntax(
            "> ",
            "",
        ),
    },
    "PageBreak": {
        Language.LATEX: Syntax(
            "\n" r"\newpage" "\n",
        ),
        Language.HTML: Syntax(
            '<hr class="page-break">',
        ),
        Language.EPUB: Syntax(
            '<hr class="page-break">',
        ),
        Language.MARKDOWN: Syntax(
            "\\newpage",
        ),
    },
}
