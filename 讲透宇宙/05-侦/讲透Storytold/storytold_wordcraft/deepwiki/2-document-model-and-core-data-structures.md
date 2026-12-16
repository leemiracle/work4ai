<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 2 Document Model and Core Data Structures · fetched 2026-11-16 -->

# Document Model and Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/block.rs](crates/doc/src/block.rs)
- [crates/doc/src/compare.rs](crates/doc/src/compare.rs)
- [crates/doc/src/document.rs](crates/doc/src/document.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/parts.rs](crates/doc/src/parts.rs)
- [crates/doc/src/position.rs](crates/doc/src/position.rs)
- [crates/doc/src/settings.rs](crates/doc/src/settings.rs)
- [crates/doc/src/text_walk.rs](crates/doc/src/text_walk.rs)
- [crates/engine/src/cmd/format.rs](crates/engine/src/cmd/format.rs)
- [crates/engine/src/cmd/review.rs](crates/engine/src/cmd/review.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/cmd/tools.rs](crates/engine/src/cmd/tools.rs)
- [docs/typing-parity.md](docs/typing-parity.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the `wordcraft-doc` crate, which defines the core document model, data structures, and in-memory representation for WordCraft. It covers documents, stories, blocks, paragraphs, runs, inline objects, style sheets, numbering definitions, math models, and section properties.

As a parent page, this section outlines how these components relate to each other and interact within the larger engine and layout pipelines. For deep technical details, refer to the child pages:
- [Blocks, Paragraphs and Runs](#2.1) — Block/Paragraph/Run model, inline objects, fields, revisions, paths and positions addressing, editing primitives in `doc/edit.rs`.
- [Styles, Numbering and Sections](#2.2) — Style sheets and resolution, list numbering definitions, section properties and page setup, char/para/table property structs.
- [Math, Equations and Geometry Primitives](#2.3) — OMML/linear/LaTeX math models in `doc`, equation editing commands, math layout, and the `wordcraft-geom` picture/pixel primitives.

Sources: `crates/doc/src/lib.rs:1-12`

---

## Document and Story Architecture

At the heart of the document model is the `Document` structure (`[crates/doc/src/lib.rs:93-130]()`), which manages both primary text content and secondary content containers known as stories and parts. A document contains a main narrative story (`body`) alongside secondary stories (`parts`), which include headers, footers, footnotes, endnotes, comments, and text boxes (`[crates/doc/src/parts.rs:26-36]()`).

Stories consist of a vector of `Block` elements (`[crates/doc/src/block.rs:3-10]()`). The `Block` type is an enumeration supporting paragraphs (`Block::Para`) and tables (`Block::Table`), where each table cell contains its own nested block list. To make operations like undo/redo snapshots and handing frozen copies to the renderer extremely cheap, blocks are wrapped in `Arc` references. Edits utilize copy-on-write semantics via `Arc::make_mut` to duplicate only the modified blocks (`[crates/doc/src/lib.rs:3-7]()`).

```mermaid
graph TD
    Document["Document"] --> Body["body: Blocks"]
    Document --> Parts["parts: BTreeMap<u32, Part>"]
    Document --> Styles["styles: StyleSheet"]
    Document --> Numbering["numbering: Numbering"]
    Body --> BlockEnum["Block::Para(Paragraph) or Block::Table(Table)"]
    BlockEnum --> TableStruct["Table -> rows: Vec<Row>"]
    TableStruct --> CellStruct["Cell -> blocks: Blocks"]

    subgraph CodeEntitySpace ["Code Entity Mapping"]
    Document
    Body
    Parts
    Styles
    Numbering
    BlockEnum
    TableStruct
    CellStruct
    end
```
*Figure 1: Natural Language to Code Entity Mapping for Document and Story Architecture.*

Sources: `crates/doc/src/lib.rs:3-7`, `crates/doc/src/lib.rs:93-130`, `crates/doc/src/block.rs:3-10`, `crates/doc/src/parts.rs:26-36`

---

## Blocks, Paragraphs, and Runs

Paragraphs represent sequences of text accompanied by formatting `runs`, paragraph properties, and inline objects (`[crates/doc/src/lib.rs:61]()`). Each paragraph owns a single `String` containing its text, while formatting runs divide this text string into contiguous spans that share a `CharProps` style configuration. 

Special elements such as images, shapes, fields, bookmarks, and comments are embedded directly into the text stream using the Unicode object replacement character (`\u{FFFC}`), which maps to an `InlineObject` entry. Addressing positions across these nested structures uses `Pos` objects containing a `StoryRef`, a hierarchical `Path` vector, and a character byte offset (`[crates/doc/src/lib.rs:9-10]`, `[crates/doc/src/lib.rs:85]()`).

For comprehensive details on block layout models, inline elements, revisions, and position addressing, see [Blocks, Paragraphs and Runs](#2.1).

Sources: `crates/doc/src/lib.rs:9-10`, `crates/doc/src/lib.rs:61`, `crates/doc/src/lib.rs:85`

---

## Styles, Numbering, and Sections

Formatting and structural layout are governed by three core subsystems within `wordcraft-doc`:
1. **Styles**: The `StyleSheet` struct maintains paragraph, character, table, and numbering styles (`[crates/doc/src/lib.rs:64]()`). Formatting is resolved dynamically through inheritance chains (`based_on`) cascading down from document defaults to direct formatting.
2. **Numbering**: The `Numbering` structure defines abstract numbering schemes and concrete instances across multiple levels to handle bullets, legal outlines, and numbered lists (`[crates/doc/src/lib.rs:60]()`).
3. **Sections**: Document pagination, page setup, header/footer assignments, and column geometries are controlled via `SectionProps` (`[crates/doc/src/lib.rs:63]()`).

```mermaid
graph TD
    StyleSheet["StyleSheet"] --> Style["Style (kind, based_on, para, chr)"]
    Numbering["Numbering"] --> AbstractNum["AbstractNum / Num instances"]
    SectionProps["SectionProps"] --> PageGeometry["Margins, Columns, Header/Footer Refs"]

    subgraph CodeEntitySpace ["Code Entity Mapping"]
    StyleSheet
    Style
    Numbering
    AbstractNum
    SectionProps
    PageGeometry
    end
```
*Figure 2: Natural Language to Code Entity Mapping for Styles, Numbering, and Sections.*

For comprehensive details on style resolution algorithms, numbering overrides, and page geometry setups, see [Styles, Numbering and Sections](#2.2).

Sources: `crates/doc/src/lib.rs:60-64`, `crates/doc/src/styles.rs:1-3`, `crates/doc/src/numbering.rs:1-3`, `crates/doc/src/section.rs:1-3`

---

## Math, Equations, and Geometry Primitives

Mathematical content and vector geometry primitives are modeled directly within the document tree and layout modules (`[crates/doc/src/lib.rs:25-39]()`):
- **Math Models**: OMML, linear math representations, and LaTeX structures allow complex mathematical typesetting and equation editing commands (`[crates/doc/src/math.rs:1-3]`, `[crates/doc/src/math_edit.rs:1-3]`).
- **Geometry Primitives**: The `wordcraft-geom` crate handles low-level picture, coordinate spaces, and pixel primitives consumed by renderers and layout engines.

For comprehensive details on equation trees, math layout algorithms, and geometry definitions, see [Math, Equations and Geometry Primitives](#2.3).

Sources: `crates/doc/src/lib.rs:25-39`, `crates/doc/src/math.rs:1-3`, `crates/doc/src/math_edit.rs:1-3`

---

