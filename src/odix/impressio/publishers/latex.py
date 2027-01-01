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

import os
from pathlib import Path
from typing import ClassVar

from odix.ordinatio import Chapter, Principium
from odix.scriptorium import Compiler, Language

from .publisher import Publisher


class LatexPublisher(Publisher):
    """Publishes an Odix book as a LaTeX document."""

    _FONTS: ClassVar[dict[str, str | None]] = {
        "computer-modern": None,
        "palatino": "mathpazo",
        "helvetica": "helvet",
        "times": "mathptmx",
    }

    def _render_principium(
        self,
        principium: Principium,
    ) -> str:
        """Renders a principium as LaTeX."""

        tabula = self._parse_principium(principium)

        compiler = Compiler(
            Language.LATEX,
        )

        return compiler.compile(
            tabula.ast,
        )

    def _render_cover(self) -> str:
        """Renders the optional book cover."""

        cover = self._book.cover

        if cover is None:
            return ""

        source = Path(os.path.relpath(cover, self._book.root)).as_posix()

        return "\n".join(
            [
                r"\begin{titlepage}",
                r"\centering",
                r"\thispagestyle{empty}",
                r"\vspace*{\fill}",
                rf"\includegraphics[width=\textwidth,height=0.9\textheight,keepaspectratio]{{{source}}}",
                r"\vspace*{\fill}",
                r"\end{titlepage}",
            ]
        )

    def _render_chapter(
        self,
        chapter: Chapter,
        numbered: bool = True,
    ) -> str:
        """Renders a chapter and its principia as LaTeX."""

        command = r"\chapter" if numbered else r"\chapter*"

        parts = [
            rf"{command}{{{chapter.title}}}",
        ]

        if not numbered:
            parts.append(
                rf"\addcontentsline{{toc}}{{chapter}}{{{chapter.title}}}"
            )

        parts.append("")

        for principium in chapter.principia:
            parts.append(self._render_principium(principium))

        return "\n".join(parts)

    def _render_chapters(
        self,
        chapters: list[Chapter],
        numbered: bool = True,
    ) -> str:
        """Renders a collection of chapters."""

        return "\n\n".join(
            self._render_chapter(chapter, numbered)
            for chapter in chapters
        )

    def _render_titlepage(self) -> str:
        """Renders the book metadata as a LaTeX title page."""

        metadata = self._book.metadata

        parts = [
            r"\begin{titlepage}",
            r"\centering",
            "",
            r"\vspace*{3cm}",
            "",
            rf"{{\Huge\bfseries {metadata.title}\par}}",
        ]

        if metadata.subtitle:
            parts.extend(
                [
                    "",
                    r"\vspace{1cm}",
                    rf"{{\Large {metadata.subtitle}\par}}",
                ]
            )

        parts.extend(
            [
                "",
                r"\vfill",
            ]
        )

        if metadata.author:
            parts.append(rf"{{\Large {metadata.author}\par}}")

        if metadata.edition:
            parts.extend(
                [
                    "",
                    r"\vspace{0.5cm}",
                    rf"{{\large {metadata.edition}\par}}",
                ]
            )

        if metadata.date:
            parts.extend(
                [
                    "",
                    r"\vspace{0.5cm}",
                    rf"{{\large {metadata.date}\par}}",
                ]
            )

        parts.extend(
            [
                "",
                r"\end{titlepage}",
            ]
        )

        return "\n".join(parts)

    def _render_bibliography(self) -> str:
        """Renders the bibliography as LaTeX."""

        bibliography = self._book.bibliography

        if bibliography is None:
            return ""

        file = Path(bibliography.file).stem

        return "\n".join(
            [
                r"\addcontentsline{toc}{chapter}{\bibname}",
                rf"\bibliographystyle{{{bibliography.style}}}",
                rf"\bibliography{{{file}}}",
            ]
        )

    def _render_frontmatter(self) -> str:
        """Renders the preliminary sections."""

        return "\n".join(
            [
                r"\frontmatter",
                "",
                self._render_chapters(
                    self._book.frontmatter,
                    numbered=False,
                ),
            ]
        )


    def _render_mainmatter(self) -> str:
        """Renders the main chapters."""

        return "\n".join(
            [
                r"\mainmatter",
                "",
                self._render_chapters(self._book.chapters),
            ]
        )


    def _render_appendices(self) -> str:
        """Renders the book appendices."""

        appendices = self._book.appendices

        if not appendices:
            return ""

        return "\n".join(
            [
                r"\appendix",
                "",
                self._render_chapters(appendices),
            ]
        )


    def _render_backmatter(self) -> str:
        """Renders the final sections."""

        return self._render_chapters(
            self._book.backmatter,
            numbered=False,
        )

    def _render_preamble(self) -> str:
        """Renders the LaTeX preamble from Typus."""

        document = self._typus.document
        margins = document.margins
        language = document.language
        colors = document.colors

        options = [
            document.font_size,
            document.page_size,
        ]

        if document.orientation != "portrait":
            options.append(document.orientation)

        if document.twoside:
            options.append("twoside")

        if document.chapters_start_on_odd_page:
            options.append("openright")

        document_class = (
            rf"\documentclass[{','.join(options)}]" rf"{{{document.document_class}}}"
        )

        # Pass the table option before loading xcolor.
        packages = [
            r"\PassOptionsToPackage{table}{xcolor}",
            r"\usepackage{xcolor}",
            *[
                rf"\usepackage{{{package}}}"
                for package in document.packages
                if package
                not in (
                    "xcolor",
                    "tcolorbox",
                    "tabularx",
                    "xltabular",
                    "hyperref",
                    "graphicx",
                )
            ],
            r"\usepackage{graphicx}",
            r"\usepackage{tcolorbox}",
            r"\usepackage{tabularx}",
            r"\usepackage{xltabular}",
            r"\tcbuselibrary{skins,breakable,listings}",
        ]

        font_package = self._FONTS[document.font]

        if font_package is not None:
            packages.append(rf"\usepackage{{{font_package}}}")

        geometry = (
            f"\\usepackage["
            f"top={margins.top},"
            f"bottom={margins.bottom},"
            f"left={margins.left},"
            f"right={margins.right}"
            f"]{{geometry}}"
        )

        babel = rf"\usepackage[{language}]{{babel}}"

        numbering = ""

        if document.page_numbering:
            if document.page_numbering_position == "top":
                numbering = "\n".join(
                    [
                        r"\usepackage{fancyhdr}",
                        r"\pagestyle{fancy}",
                        r"\fancyhf{}",
                        r"\fancyhead[R]{\thepage}",
                    ]
                )
            else:
                numbering = "\n".join(
                    [
                        r"\usepackage{fancyhdr}",
                        r"\pagestyle{fancy}",
                        r"\fancyhf{}",
                        r"\fancyfoot[C]{\thepage}",
                    ]
                )

        def latex_color(name: str) -> str:
            """Converts a CSS hexadecimal color into a LaTeX color value."""

            return colors[name].lstrip("#").upper()

        color_definitions = [
            rf"\definecolor{{primary}}{{HTML}}{{{latex_color('primary')}}}",
            rf"\definecolor{{secondary}}{{HTML}}{{{latex_color('secondary')}}}",
            rf"\definecolor{{textcolor}}{{HTML}}{{{latex_color('text')}}}",
            rf"\definecolor{{codebackground}}{{HTML}}{{{latex_color('code_background')}}}",
            rf"\definecolor{{codeborder}}{{HTML}}{{{latex_color('code_border')}}}",
            rf"\definecolor{{codetext}}{{HTML}}{{{latex_color('code_text')}}}",
            rf"\definecolor{{tableheader}}{{HTML}}{{{latex_color('table_header_background')}}}",
            rf"\definecolor{{tablealternate}}{{HTML}}{{{latex_color('table_alternate_background')}}}",
            rf"\definecolor{{tableborder}}{{HTML}}{{{latex_color('table_border')}}}",
            rf"\definecolor{{quotebackground}}{{HTML}}{{{latex_color('quote_background')}}}",
            rf"\definecolor{{quoteborder}}{{HTML}}{{{latex_color('quote_border')}}}",
            rf"\definecolor{{mathbackground}}{{HTML}}{{{latex_color('math_background')}}}",
            rf"\definecolor{{mathborder}}{{HTML}}{{{latex_color('math_border')}}}",
        ]

        for key in ("info", "warning", "error"):
            color_definitions.extend(
                [
                    rf"\definecolor{{{key}background}}{{HTML}}{{{latex_color(f'{key}_background')}}}",
                    rf"\definecolor{{{key}border}}{{HTML}}{{{latex_color(f'{key}_border')}}}",
                ]
            )

        boxes = [
            r"\tcbset{",
            r"  odixbase/.style={",
            r"    enhanced,",
            r"    breakable,",
            r"    boxrule=0pt,",
            r"    leftrule=3pt,",
            r"    arc=2pt,",
            r"    boxsep=4pt,",
            r"    left=6pt,",
            r"    right=6pt,",
            r"    top=6pt,",
            r"    bottom=6pt,",
            r"  }",
            r"}",
            "",
            r"\newtcblisting{odixcode}{",
            r"  odixbase,",
            r"  listing only,",
            r"  colback=codebackground,",
            r"  colframe=codeborder,",
            r"  listing options={",
            r"    basicstyle=\color{codetext}\scriptsize\ttfamily,",
            r"    breaklines=true,",
            r"  },",
            r"}",
            "",
            r"\newtcolorbox{odixquote}{",
            r"  odixbase,",
            r"  colback=quotebackground,",
            r"  colframe=quoteborder,",
            r"  coltext=textcolor,",
            r"}",
            "",
            r"\newtcolorbox{odixmath}{",
            r"  odixbase,",
            r"  colback=mathbackground,",
            r"  colframe=mathborder,",
            r"  coltext=textcolor,",
            r"  halign=center,",
            r"}",
            "",
            r"\newtcolorbox{odixtable}{",
            r"  odixbase,",
            r"  colback=white,",
            r"  colframe=tableborder,",
            r"  coltext=textcolor,",
            r"  boxrule=0.4pt,",
            r"  leftrule=0.4pt,",
            r"  before upper={\rowcolors{1}{tablealternate}{white}},",
            r"}",
            r"\newtcolorbox{odixadmonition}[1]{",
            r"    enhanced,",
            r"    breakable,",
            r"    boxrule=0pt,",
            r"    leftrule=3pt,",
            r"    arc=2pt,",
            r"    boxsep=4pt,",
            r"    left=6pt,",
            r"    right=6pt,",
            r"    top=6pt,",
            r"    bottom=6pt,",
            r"    colback=#1background,",
            r"    colframe=#1border,",
            r"    coltext=textcolor,",
            r"}",
        ]

        style = [
            r"\setcounter{secnumdepth}{1}",
            rf"\setstretch{{{document.line_spacing}}}",
            "",
            *color_definitions,
            "",
            *boxes,
            "",
            r"\titleformat{\chapter}",
            r"  {\Huge\bfseries\color{primary}}",
            r"  {\thechapter}",
            r"  {1em}",
            r"  {}",
            "",
            r"\titleformat{\section}",
            r"  {\Large\bfseries\color{primary}}",
            r"  {\thesection}",
            r"  {1em}",
            r"  {}",
            "",
            r"\titleformat{\subsection}",
            r"  {\large\bfseries\color{secondary}}",
            r"  {\thesubsection}",
            r"  {1em}",
            r"  {}",
        ]

        return "\n".join(
            [
                document_class,
                "",
                "\n".join(packages),
                geometry,
                babel,
                "",
                numbering,
                "\n".join(style),
                "",
                r"\usepackage{hyperref}",
            ]
        )

    def _render_document(self) -> str:
        """Renders the complete LaTeX document."""

        preamble = self._render_preamble()
        cover = self._render_cover()
        metadata = self._render_titlepage()

        frontmatter = self._render_frontmatter()
        mainmatter = self._render_mainmatter()
        appendices = self._render_appendices()
        backmatter = self._render_backmatter()
        bibliography = self._render_bibliography()

        document = [
            preamble,
            "",
            r"\begin{document}",
            "",
        ]

        if cover:
            document.extend([cover, ""])

        document.extend([metadata, ""])

        document.extend([frontmatter, ""])

        if self._typus.document.chapters_table_of_contents:
            document.extend(
                [
                    r"\setcounter{tocdepth}{1}",
                    r"\tableofcontents",
                    "",
                ]
            )

        document.extend([mainmatter, ""])

        if appendices:
            document.extend([appendices, ""])

        if backmatter or bibliography:
            document.extend([r"\backmatter", ""])

        if backmatter:
            document.extend([backmatter, ""])

        if bibliography:
            document.extend([bibliography, ""])

        document.extend(
            [
                "",
                r"\end{document}",
                "",
            ]
        )

        return "\n".join(document)

    def publish(
        self,
        path: str | Path,
    ) -> None:
        """Publishes the book to a LaTeX file."""

        path = Path(path)

        latex = self._render_document()

        path.write_text(
            latex,
            encoding="utf-8",
        )
