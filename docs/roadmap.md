
# Odix Roadmap

Odix is developed incrementally, following a modular architecture that
separates document analysis, content compilation, book organization,
visual styling and final publication.

The roadmap describes the main development phases and release
milestones. Priorities may evolve as the project develops.

## 0. Research

Understand the publishing ecosystem before implementing the compiler.

- [x] Markdown analysis
- [x] LaTeX analysis
- [x] Compiler structure and performance
- [x] Pandoc architecture study
- [x] Existing technical publishing systems
- [x] AST design patterns
- [x] LaTeX publishing requirements
- [x] HTML publishing requirements
- [ ] EPUB publishing requirements

### Deliverable

A research document summarizing the publishing ecosystem,
design alternatives, architectural decisions and the rationale
behind the Odix architecture.

## I. Foundations

Establish the philosophical and technical foundations of the project.

- [x] Project philosophy
- [x] Repository structure
- [x] Build pipeline
- [x] Development environment
- [x] Coding standards (Ruff, formatting, typing)
- [ ] Contribution guidelines

### Deliverable

A documented project structure and a consistent development
environment.

## II. Principia Language

Define the language used to express a Principia.

- [x] Establish the core concepts
- [x] Markdown syntax analysis
- [x] Enriched Markdown syntax
- [ ] Complete language specification
- [ ] Metadata format and semantics
- [ ] Bibliography model
- [ ] Cross-reference model
- [ ] Error reporting strategy

### Deliverable

A complete specification describing the Principia language,
its syntax and its semantics.

## III. Tabula Core

Design and implement the central representation of a document.

- [x] Tabula node hierarchy
- [x] Document model
- [x] Metadata model
- [x] Section model
- [x] Figure and table nodes
- [x] Equation nodes
- [x] Citation nodes
- [x] Serialization utilities
- [x] AST inspection and debugging utilities
- [ ] API stabilization

### Deliverable

A stable Tabula API independent from any publication format.

## IV. Principia Analysis

Transform a Principia into a validated Tabula.

- [x] Lexer
- [x] Parser
- [x] Tabula generation
- [x] Parser validation tests
- [ ] Semantic validation
- [ ] Reference resolution
- [ ] Extended diagnostics and error messages

### Deliverable

`Principia → Tabula`

A valid and structured document representation generated from
a Markdown source.

## V. Scriptorium

Compile the Tabula AST into the markup required by the target
publication format.

- [x] Compiler architecture
- [x] LaTeX compilation
- [x] HTML compilation
- [ ] EPUB compilation
- [ ] Structural consistency across formats
- [ ] Complete support for document elements
- [ ] Bibliography and reference handling
- [ ] Compiler API stabilization

### Deliverable

`Tabula → Codex`

A compiled document representation suitable for the selected
publication format.

## VI. Book Organization and Typus

Organize the book structure and define its visual identity.

### Ordinatio

- [x] YAML-based book configuration
- [x] Book model
- [x] Chapter model
- [x] Principium organization
- [x] Bibliography configuration
- [ ] Extended book validation
- [ ] Advanced publication metadata

### Typus

- [x] YAML-based style configuration
- [x] Document typography configuration
- [x] Basic page and document layout
- [x] Code block styling
- [x] Figure and table styling
- [ ] Unified styling across publication formats
- [ ] Theme system
- [ ] Default themes

### Deliverable

A structured book and a reusable visual style configuration,
independent from the source content and publication format.

## VII. Impressio

Publish the compiled work using format-specific publishers.

### Publishers

- [x] Publisher architecture
- [x] LaTeX publisher
- [x] HTML publisher
- [ ] EPUB publisher
- [ ] Publisher interface stabilization

### Publication features

- [x] LaTeX document generation
- [x] HTML document generation
- [x] Embedded HTML stylesheets
- [ ] EPUB package generation
- [ ] Asset management
- [ ] Output directory organization
- [ ] Publication metadata
- [ ] Reproducible build verification

### Deliverable

`Codex + Ordinatio + Typus → Impressio`

Publication in the supported output formats:

- LaTeX
- HTML
- EPUB

LaTeX documents can be compiled using an external LaTeX
distribution to generate PDF files.

## VIII. Editorial Workflow

Validate the complete publishing workflow using real technical books.

- [x] Create example book structure
- [x] Create example Typus configuration
- [x] Prepare Markdown source documents
- [x] Generate LaTeX output
- [x] Generate HTML output
- [ ] Generate PDF from the LaTeX output
- [ ] Generate EPUB output
- [ ] Review the complete editorial workflow
- [ ] Improve documentation and reusable templates

### Deliverable

A complete example book published using Odix, demonstrating
the supported publication formats and the editorial workflow.

## IX. Stabilization

Prepare the project for external users and a stable release.

- [x] Unit tests
- [x] Performance benchmarks
- [x] Initial documentation
- [x] PyPI packaging
- [ ] Integration tests
- [ ] Golden-file rendering tests
- [ ] Tutorials and examples
- [ ] CI/CD pipeline review
- [ ] API stabilization
- [ ] Versioning strategy
- [ ] Release preparation
- [ ] Release v1.0.0

### Deliverable

A stable, documented, tested and reproducible publishing system
ready for production use.

## Compiler and Publishing Pipeline

The Odix architecture separates source analysis, compilation,
book organization, visual styling and final publication.

```text
Principia
    |
    v
Tabula
    |
    v
Scriptorium
    |
    v
Codex
    |
    +-------------------+
    |                   |
    v                   v
Ordinatio             Typus
    |                   |
    +---------+---------+
              |
              v
           Impressio
              |
       +------+------+
       |      |      |
       v      v      v
     LaTeX   HTML   EPUB
       |
       v
      PDF
```

## Release Roadmap

| Version | Main milestone | Status |
| ------- | -------------- | ------ |
| `0.1.0` | Principia → Tabula | Completed |
| `0.2.0` | Tabula → Codex | Completed |
| `0.3.0` | LaTeX publishing | Completed |
| `0.4.0` | HTML publishing | In progress |
| `0.5.0` | EPUB publishing | Planned |
| `0.6.0` | Document structure and cross-references | Planned |
| `0.7.0` | Themes and extensibility | Planned |
| `0.8.0` | Performance and reliability | Planned |
| `0.9.0` | API consolidation and release preparation | Planned |
| `1.0.0` | Stable production release | Planned |

## Success Criteria

### v0.1.0 — Principia to Tabula

- Parse a non-trivial Principia.
- Generate a valid Tabula AST.
- Provide a usable programmatic interface.

### v0.2.0 — Tabula to Codex

- Compile the Tabula AST into a Codex representation.
- Support the initial document elements.
- Provide a reusable compiler architecture.

### v0.3.0 — LaTeX publishing

- Generate complete LaTeX documents.
- Support book structure, metadata and publication styles.
- Produce documents that can be compiled into PDF.

### v0.4.0 — HTML publishing

- Generate complete HTML documents.
- Embed publication stylesheets.
- Support book structure, metadata and table of contents.
- Render images, tables and code blocks correctly.
- Pass the HTML integration test suite.

### v0.5.0 — EPUB publishing

- Generate valid EPUB 3 publications.
- Support reflowable content.
- Include images, stylesheets and publication metadata.
- Validate the resulting EPUB package.

### v1.0.0 — Stable production release

- Provide a stable public API.
- Support the documented publication formats.
- Pass the complete test suite.
- Provide installation and usage documentation.
- Ensure reproducible publication workflows.

## Long-term Vision

- Plugin system
- Multi-language books
- Advanced bibliography support
- Interactive HTML editions
- Print-ready publishing workflow
- Collaborative editorial features
- Digital preservation tooling
- Additional publication formats

> May every Principia become a worthy Codex.
