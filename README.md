# Odix

> Every idea deserves a worthy Codex.
>
> Technical publishing with the discipline of software engineering.

An open-source publishing system for creating technical books from Markdown.

Odix is designed around a simple idea: **technical books deserve the same discipline, structure and reproducibility as software projects.**

Authors write human-readable source documents. Odix transforms them into a structured document model and publishes them according to a defined book structure and visual style.

## The journey of a book

Every book begins as a **Principia**.

A Principia is analysed into a **Tabula**, compiled by the **Scriptorium**, and transformed into a **Codex**. The Codex is then organized according to the book structure defined by **Ordinatio** and given its visual identity through **Typus**. Finally, **Impressio** brings everything together to produce the publication.

```text
Markdown
   │
   ▼
Principia
   │
   ▼
Tabula
   │
   ▼
Scriptorium
   │
   ▼
Codex
   │
   ├──────────────────┐
   │                  │
Ordinatio           Typus
   │                  │
   └────────┬─────────┘
            │
            ▼
         Impressio
            │
      ┌─────┼─────┐
      ▼     ▼     ▼
    LaTeX  HTML  EPUB
      │     │     │
      ▼     ▼     ▼
     PDF   HTML  EPUB
```

The terminology is inspired by the historical traditions of bookmaking. These names describe the different stages of the publishing process and provide a common language for the project.

## Why Odix?

Technical books are more than collections of text.

They contain structure, mathematics, figures, tables, references, cross-references and carefully designed typography. Managing all of these elements manually can make the publishing process difficult to reproduce and maintain.

Odix treats a book as a **structured, reproducible software artifact**.

The source remains human-readable, while the publishing system handles the transformation from source material to the final document.

## Current status

Odix is currently in **pre-alpha development**.

The project provides a working publishing pipeline supporting three output formats: **LaTeX, HTML and EPUB**.

- LaTeX output generates documents that can be compiled into PDF using a LaTeX distribution.
- HTML output produces self-contained documents with embedded CSS.
- EPUB output generates reflowable electronic books compatible with common e-book readers.

The publishing architecture separates document structure, content compilation, book organization and visual styling from the final output format.

Odix is designed to provide a consistent publishing workflow across different output formats while preserving a common source and publication configuration.

The project is still evolving and breaking changes are expected before the first stable release.

## Features

The current version includes:

- Markdown-based technical authoring
- Semantic document model
- Abstract syntax tree (Tabula)
- YAML-based book configuration
- YAML-based publication styles
- Chapters and structured content
- Images and book covers
- Captions and labels
- Mathematical expressions
- Information, warning and error admonitions
- Tables with configurable styling
- Bibliography and citations
- Cross-references
- Table of contents
- LaTeX generation
- HTML generation with embedded CSS
- EPUB generation
- Multiple publication formats
- Command-line interface
- Deterministic publishing workflow

Additional publication formats and features are planned for future releases.

## Installation

Odix requires Python 3.12 or newer.

Install the package with:

```bash
pip install odix
```

## Quick Start

A book is described by a `book.yml` file and a Typus configuration file.

For example:

```text
my-book/
├── book.yml
├── typus.yml
├── references.bib
├── img/
└── chapters/
```

Build the book using the default output format (LaTeX):

```bash
odix build book.yml --typus typus.yml
```

To generate an HTML document:

```bash
odix build book.yml --typus typus.yml html
```

To generate an EPUB electronic book:

```bash
odix build book.yml --typus typus.yml epub
```

The output format can be selected explicitly:

- `latex`: Generates a LaTeX document (`.tex`).
- `html`: Generates a self-contained HTML document (`.html`).
- `epub`: Generates an EPUB electronic book (`.epub`).

LaTeX is the default format when no output format is specified.

## Book configuration

The `book.yml` file defines the structure of the publication.

A simplified example is:

```yaml
metadata:
  title: "My Technical Book"
  subtitle: "An Introduction"
  author: "Author Name"
  date: "2026"
  edition: "1st edition"

cover: "img/cover.jpg"

bibliography:
  file: "references.bib"
  style: "plain"

chapters:
  - title: Introduction
    principia:
      - introduction.md

  - title: Fundamentals
    principia:
      - fundamentals.md
      - examples.md
```

The `cover` field is optional. When provided, Odix uses the specified image as the book cover in the generated publication.

The book configuration separates the **content of the book** from its **publication style**.

## Publication styles

The visual appearance of a book is defined separately through a Typus configuration file.

```bash
odix build book.yml --typus typus.yml
```

Typus separates the visual identity of a publication from its source content and document structure.

The same book can therefore be published in different formats while preserving a common publication style configuration.

Each output publisher interprets the style configuration according to the requirements of its target format.

## Example

A complete example publication is available in:

```text
examples/Volumen_01/
```

It contains:

- The book configuration.
- The Typus configuration.
- Markdown source files.
- Bibliography data.
- Images.

From that directory, the book can be built with:

```bash
odix build book.yml --typus typus.yml
```

## Architecture

Odix is organised around a sequence of semantic transformations:

```text
Principia ──→ Tabula ──→ Scriptorium ──→ Codex
                                              │
Ordinatio ────────────────────────────────────┤
                                              │
Typus ────────────────────────────────────────┤
                                              ▼
                                          Impressio
                                              │
                                      ┌───────┼───────┐
                                      │       │       │
                                      ▼       ▼       ▼
                                    LaTeX    HTML    EPUB
                                      │       │       │
                                      ▼       ▼       ▼
                                     PDF    HTML    EPUB
```

The main components are:

| Component | Responsibility |
|---|---|
| **Principia** | Markdown source documents |
| **Tabula** | Abstract syntax tree (AST) |
| **Scriptorium** | Compilation of the document model |
| **Codex** | Compiled document content |
| **Ordinatio** | Book structure and content organization |
| **Typus** | Publication style and visual identity |
| **Impressio** | Publication orchestration and output generation |

This architecture is designed so that the representation of a document remains independent from the final publication format.

## Roadmap

Odix is developed incrementally, with each release expanding its publishing capabilities and improving the underlying architecture.

| Version | Main milestone | Status |
|---|---|---|
| `0.1.0` | Principia → Tabula | Completed |
| `0.2.0` | Tabula → Codex | Completed |
| `0.3.0` | LaTeX publishing and publication architecture | Completed |
| `0.4.0` | HTML publishing | Completed |
| `0.5.0` | EPUB publishing | Completed |
| `0.6.0` | Unified publication styles and themes | Completed |
| `0.7.0` | Extended document features and publishing capabilities | Planned |
| `0.8.0` | Performance, validation and extensibility | Planned |
| `0.9.0` | API consolidation and release preparation | Planned |
| `1.0.0` | Stable production release | Planned |

The roadmap may evolve as the project develops. Priorities are guided by architectural consistency, reliability and the quality of the publishing workflow.

See [`docs/roadmap.md`](docs/roadmap.md) for more information.

## Documentation

Project documentation is available in the [`docs/`](docs/) directory.

Current documentation includes:

- [Roadmap](docs/roadmap.md)
- [Journal](docs/journal.md)
- [Parser architecture](docs/parser_architecture.md)

The project's philosophy is described in [`PHILOSOPHY.md`](PHILOSOPHY.md).

## Development

Clone the repository and install Odix in development mode.

```bash
git clone https://github.com/jmnavegomez/Odix.git
cd Odix
pip install -e .
```

Run the test suite with:

```bash
pytest
```

Run Ruff with:

```bash
ruff check .
```

Format the code with:

```bash
black .
```

The project currently contains a test suite covering the main document, parser, compiler, publication and configuration components.

## Contributing

Odix is open-source software and contributions are welcome.

Before contributing, please read the project's philosophy and documentation to understand the architecture and design principles behind the project.

## License

Odix is released under the [GNU General Public License v3.0](LICENSE).

Odix is free software because the tools used to create and preserve knowledge should remain free.

> Ideas deserve permanence.
>
> Books deserve craftsmanship.
>
> Software deserves freedom.