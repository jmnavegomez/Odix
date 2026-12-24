# **Admonitions**

Odix provides admonition blocks to highlight information that deserves special attention within a Principium. They allow authors to distinguish explanations, warnings and errors from the surrounding text without interrupting the document structure.

Admonitions support inline formatting, so their content can include bold text, italic text, links and other inline elements.

## **Info admonition**

The `info` admonition is used to provide additional information, clarifications or useful details that complement the main text.

It is suitable for notes that help readers understand a concept or make better use of a feature without indicating a potential problem.

For example:

```
::info
**Note:** Odix converts admonitions into the corresponding element for each supported publication format.
::
```
::info
**Note:** Odix converts admonitions into the corresponding element for each supported publication format.
::

## **Warning admonition**

The `warning` admonition highlights situations that require attention. It is useful when an operation has limitations, may produce unexpected results or requires the reader to take a precaution.

For example:

```
::warning
**Warning:** Changing the source files after building a book may require rebuilding the affected publication.
::
```

::warning
**Warning:** Changing the source files after building a book may require rebuilding the affected publication.
::

## **Error admonition**

The `error` admonition identifies errors, invalid configurations or situations that prevent an operation from completing correctly.

It can be used to draw attention to common mistakes and explain how to avoid them.

For example:

```
::error
**Error:** A Principium referenced in `book.yml` cannot be compiled if its source file does not exist.
::
```

::error
**Error:** A Principium referenced in `book.yml` cannot be compiled if its source file does not exist.
::

## **Choosing the appropriate admonition**

Each admonition type has a different purpose:

- `info`: provides additional information or clarification;
- `warning`: highlights a potential problem or a situation requiring caution;
- `error`: identifies an error or an invalid situation.

Using these types consistently helps readers recognise the nature of the information at a glance.

## **Summary**

Admonitions provide a simple way to highlight relevant information within a Principium.

The three available types are `info`, `warning` and `error`. They share the same syntax and differ only in their intended meaning and visual presentation.

Admonition content supports inline formatting, allowing authors to combine highlighted messages with the usual text elements available in Odix.

::pagebreak
::