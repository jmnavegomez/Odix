Technical publishing involves much more than writing text and converting it into a document. A technical book must organise knowledge, maintain consistency, incorporate illustrations and references, and produce a publication that can be revised and maintained over time.

These requirements become increasingly important as a publication grows. A document that begins as a collection of notes can eventually become a complex work involving multiple chapters, figures, mathematical expressions, code examples and bibliographic references. Managing all these elements directly in a final document can make the writing and publishing process unnecessarily difficult.

Odix was created to address this problem.

The project follows an approach inspired by software engineering. Rather than treating a book as a single document, it considers a publication as a structured collection of independent source files. Each unit can be written, reviewed and maintained separately, while the overall organisation is defined explicitly.

This approach introduces a separation between content, structure and presentation.

The content is written in Markdown-based Principia. The book configuration defines how these individual documents are organised into chapters and other publication sections. Typus describes the visual characteristics of the document, while the publishing system transforms the source material into the corresponding output.

This separation makes it possible to concentrate on the content without tying it to a particular publication format. The same source material can be used to generate different representations while preserving the organisation and meaning of the original work.

Odix is also an open-source project. Its purpose is not to impose a particular way of writing technical books, but to provide a foundation that authors can understand, inspect, adapt and extend. The internal organisation of the system is intended to make the publishing process explicit and reproducible.

This guide introduces the main concepts and tools available in Odix. It begins with the creation of a book and progressively explores its configuration, source documents and publication process.

The intention is to provide not only instructions for using the software, but also an understanding of the principles behind it.

Every idea deserves a worthy Codex.

::pagebreak
::