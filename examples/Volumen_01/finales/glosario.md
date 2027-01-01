**Codex**

The published document generated from the source material. It represents the result of the publishing process.

**Impressio**

The publishing component responsible for generating the output document. It coordinates the publication process and selects the appropriate publisher for the requested format.

**Markdown**

A lightweight markup language used to write the source content of a publication. Odix extends its syntax with additional constructs for technical documents.

**Ordinatio**

The component responsible for defining the organisation of a book. It loads the book configuration and provides the metadata, chapters and other publication elements.

**Principium**

An individual source document containing part of the content of a book. Principia are written using the Markdown-based syntax supported by Odix.

**Principia**

The plural form of Principium. It refers to the collection of independent source documents used to compose a publication.

**Scriptorium**

The compilation component responsible for transforming the internal document representation into the markup required by the selected publication language.

**Tabula**

The abstract syntax tree (AST) representing the structured content of a Principium. It provides an intermediate representation between source parsing and compilation.

**Typus**

The publication style configuration. It defines document properties such as page dimensions, margins, typography, colours and other presentation settings.

**Publisher**

A component responsible for generating a specific publication format. Each publisher implements the output requirements of its corresponding language.

**YAML**

A human-readable data serialisation format used by Odix configuration files. The `book.yml` and `typus.yml` files use YAML to define the structure and presentation of a publication.