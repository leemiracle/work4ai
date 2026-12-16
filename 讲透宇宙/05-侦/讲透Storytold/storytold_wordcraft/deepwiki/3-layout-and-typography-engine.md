<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 3 Layout and Typography Engine · fetched 2026-11-16 -->

# Layout and Typography Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/examples/export_bench.rs](crates/engine/examples/export_bench.rs)
- [crates/layout/src/boxes.rs](crates/layout/src/boxes.rs)
- [crates/layout/src/cache.rs](crates/layout/src/cache.rs)
- [crates/layout/src/ctx.rs](crates/layout/src/ctx.rs)
- [crates/layout/src/flow.rs](crates/layout/src/flow.rs)
- [crates/layout/src/headers.rs](crates/layout/src/headers.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/notes.rs](crates/layout/src/notes.rs)
- [crates/layout/src/page.rs](crates/layout/src/page.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/pass.rs](crates/layout/src/pass.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/table_flow.rs](crates/layout/src/table_flow.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



## Purpose and Scope

The WordCraft layout and typography engine (housed in the `wordcraft-layout` crate) is responsible for transforming a hierarchical abstract syntax tree (`Document`) into a concrete, paginated representation (`DocLayout`) [crates/layout/src/lib.rs:1-8](). It bridges the logical document structure (stories, paragraphs, runs, and tables) with visual page geometry (lines, coordinates, glyph runs, borders, and fills) [crates/layout/src/lib.rs:55-152](). 

The engine implements paragraph shaping, first-fit line breaking, multi-column pagination, table cell calculations, header/footer integration, and coordinate mapping for hit-testing and user selections [crates/layout/src/lib.rs:3-8](). 

This is a parent overview page. Detailed technical mechanics are documented in the following child pages:
- [Pagination and PageBuilder](#3.1)
- [Paragraph Layout and Line Breaking](#3.2)
- [Table Layout](#3.3)
- [Fonts, Shaping and Proofing](#3.4)
- [Hit Testing and Display Lists](#3.5)

```mermaid
graph TD
    Doc["Document"] --> Opts["LayoutOptions"]
    Cache["LayoutCache"] --> Engine["layout()"]
    Doc --> Engine
    Opts --> Engine
    Engine --> Layout["DocLayout"]
    Layout --> Pages["Vec<Page>"]
    Pages --> PlacedItems["Vec<Placed>"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: High-level document-to-layout transformation pipeline associating architectural inputs (`Document`, `LayoutOptions`, `LayoutCache`) with execution functions (`layout`) and output structures (`DocLayout`, `Page`, `Placed`).*

Sources: [crates/layout/src/lib.rs:1-153]()

---

## 3.1. Pagination and PageBuilder

The pagination pipeline coordinates how document blocks flow across physical or virtual pages [crates/layout/src/lib.rs:5-6](). Managed primarily via the `layout()` function and helper builders, it evaluates section margins, column configurations, exclusion zones, footnotes, endnotes, and running headers/footers [crates/layout/src/lib.rs:5-6](). 

It enforces pagination constraints such as widow/orphan control and explicit page breaks, while caching stable paragraph layouts in `LayoutCache` to minimize redundant calculations [crates/layout/src/lib.rs:3-4, 166-188]().

For detailed mechanics, see [Pagination and PageBuilder](#3.1).

Sources: [crates/layout/src/lib.rs:1-188]()

---

## 3.2. Paragraph Layout and Line Breaking

Paragraph layout (`layout_para`) translates individual paragraph blocks into ordered lines of text [crates/layout/src/lib.rs:3-4](). It performs cluster analysis, processes tab stops against default or custom intervals, handles drop caps, executes text justification algorithms, and applies hyphenation rules within designated hyphenation zones [crates/layout/src/lib.rs:3-4]().

For detailed mechanics, see [Paragraph Layout and Line Breaking](#3.2).

Sources: [crates/layout/src/lib.rs:1-10](), [crates/layout/src/tests.rs:28-105]()

---

## 3.3. Table Layout

The table layout engine (`layout_table`) processes complex grid structures, calculating explicit and proportional column widths, cell padding margins, vertical alignments, cell background fills, and custom borders [crates/layout/src/table.rs:1-173](). It treats rows as free-standing layout blocks, allowing multi-line table rows to split gracefully across page boundaries when necessary [crates/layout/src/table.rs:1-3]().

For detailed mechanics, see [Table Layout](#3.3).

Sources: [crates/layout/src/table.rs:1-173]()

---

## 3.4. Fonts, Shaping and Proofing

Typography services rely on external integrations—specifically `wordcraft-fonts` for font resolution, fallback chains, metric extraction, and symbol mapping, alongside spelling dictionaries and hyphenation pattern assets [crates/layout/src/lib.rs:196-199](). These subsystems ensure platform-independent text shaping and glyph placement.

For detailed mechanics, see [Fonts, Shaping and Proofing](#3.4).

Sources: [crates/layout/src/lib.rs:1-10](), [crates/layout/src/tests.rs:1-67]()

---

## 3.5. Hit Testing and Display Lists

The hit-testing and coordinate mapping engine allows user interaction by translating screen or page coordinates back to logical document positions via `DocLayout::hit()`, calculating caret rendering geometries via `DocLayout::caret()`, and managing vertical line navigation via `DocLayout::vertical()` [crates/layout/src/tests.rs:48-63](). It outputs structured display primitives (`Placed`) consumed directly by rendering backends [crates/layout/src/lib.rs:7-8, 54-100]().

For detailed mechanics, see [Hit Testing and Display Lists](#3.5).

```mermaid
graph TD
    Coord["(x, y) Point"] --> DocHit["DocLayout::hit()"]
    DocHit --> PosStruct["Pos (StoryRef, Path, offset)"]
    
    PosStruct --> DocCaret["DocLayout::caret()"]
    DocCaret --> CaretGeom["Caret Geometry (page, x, top, height)"]

    PosStruct --> DocVert["DocLayout::vertical()"]
    DocVert --> TargetPos["Adjacent Line Position"]

    DocLayoutStruct["DocLayout"] --> PlacedList["Vec<Placed>"]
    PlacedList --> Renderers["Rendering Backends"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping natural user interactions to code entities such as `DocLayout::hit`, `DocLayout::caret`, `DocLayout::vertical`, and `Placed` display items.*

Sources: [crates/layout/src/lib.rs:54-100](), [crates/layout/src/tests.rs:48-63]()

---

