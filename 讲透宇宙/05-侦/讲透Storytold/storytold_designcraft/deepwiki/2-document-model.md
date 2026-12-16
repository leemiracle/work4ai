<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 2 Document Model · fetched 2026-11-16 -->

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



The `designcraft-doc` crate provides the core document model for DesignCraft, implemented as pure data structures with full `serde` serialization support [crates/doc/src/lib.rs:1-8]. A publication is rooted in a central `Document` structure that manages spreads, parent ("master") spreads, layers, stories, styles, swatches, sections, and embedded assets [crates/doc/src/lib.rs:1-8]. To ensure $O(1)$ undo snapshots and efficient cloning, heavy structures like spreads, items, and stories are shared via `Arc` [crates/doc/src/lib.rs:1-8].

```mermaid
graph TD
    Document["Document"] --> Spreads["spreads: Vec<Arc<Spread>>"]
    Document --> Parents["parents: Vec<Arc<Spread>>"]
    Document --> Stories["stories: BTreeMap<StoryId, Arc<Story>>"]
    Document --> Styles["styles: Styles"]
    Document --> Swatches["swatches: Vec<Swatch>"]
    Document --> Assets["assets: BTreeMap<AssetId, Asset>"]
    
    Spreads --> Pages["pages: Vec<Page>"]
    Spreads --> Items["items: Vec<Arc<Item>>"]
    
    Item["Item"] --> Content["Content (TextFrame | Shape | Group)"]
    Item --> Transform["xf: Affine"]
    
    Story["Story"] --> Text["text: String"]
    Story --> Paras["paras: Vec<ParaRun>"]
    Story --> Chars["chars: Vec<CharRun>"]
    Story --> Frames["frames: Vec<ItemId>"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

Sources: [crates/doc/src/lib.rs:1-8]()

---

## 2.1. Pages, Spreads and Layout Geometry

The geometry model handles positioning across spreads, pages, and coordinate systems. Spreads contain one or more `Page` instances positioned sequentially along the x-axis starting from $x = 0$ with tops aligned at $y = 0$ [crates/doc/src/lib.rs:1-8]. Coordinate space is measured in points with the $y$-axis pointing downward [crates/doc/src/lib.rs:1-8]. Parent ("master") spreads provide template geometry and repeating elements like page numbers or running headers.

For detailed information on page/spread/master-spread structures, margins, columns, liquid layout rules, sections, document build helpers, and geometry primitives, see [Pages, Spreads and Layout Geometry](#2.1).

Sources: [crates/doc/src/lib.rs:1-8](), [crates/idml/src/export.rs:114-130]()

---

## 2.2. Items, Effects and Flex Layout

Page items are encapsulated by the `Item` structure, which supports multiple content types including text frames, graphic frames, unassigned containers, paths, lines, and groups [crates/doc/src/item.rs:1-2]. Items store appearance properties such as `Fill` [crates/doc/src/item.rs:13-26], `StrokeType` [crates/doc/src/item.rs:132-157], transparency effects, corner options, text wrap settings, and flex container layouts.

For details on the item tree, fills, strokes, corner effects, transparency effects, text wrap, anchored objects, and flex containers, see [Items, Effects and Flex Layout](#2.2).

Sources: [crates/doc/src/item.rs:1-8](), [crates/doc/src/item.rs:13-26](), [crates/doc/src/item.rs:132-157]()

---

## 2.3. Stories, Text Attributes and Styles

Editorial text content is stored independently of layout frames inside `Story` structures [crates/doc/src/lib.rs:1-8]. Stories maintain contiguous text strings alongside `CharAttrs` and `ParaAttrs` run vectors that specify formatting attributes. The styling engine resolves hierarchical styles across paragraph, character, object, and table definitions, integrating swatches, variables, cross-references, and notes.

For details on story text storage, attribute resolution, styles, swatch references, variables, cross-references, and notes, see [Stories, Text Attributes and Styles](#2.3).

Sources: [crates/doc/src/lib.rs:1-8](), [crates/idml/src/tests.rs:34-54]()

---

## 2.4. Tables

Tables are integrated directly into the document model as structured grid contents within stories. The table data model manages cell ranges, explicit row height modes, column widths, and cell formatting attributes.

For details on the table data model, table composition, table commands, and the table panel, see [Tables](#2.4).

Sources: [crates/doc/src/lib.rs:1-64]()

---

## Document Model Entity Mapping

The following diagram bridges natural language concepts of the document model to their exact Rust code entities within the `designcraft-doc` crate:

```mermaid
graph TD
    Doc["DocumentContainer<br/>designcraft_doc::Document"] --> SpreadEntity["SpreadDefinition<br/>designcraft_doc::Spread"]
    Doc --> StoryEntity["EditorialContent<br/>designcraft_doc::Story"]
    Doc --> StyleCollection["StyleRegistry<br/>designcraft_doc::Styles"]
    Doc --> SwatchRegistry["ColorSwatches<br/>designcraft_color::Swatch"]

    SpreadEntity --> PageEntity["PageBounds<br/>designcraft_doc::Page"]
    SpreadEntity --> ItemEntity["PageItemTree<br/>designcraft_doc::Item"]

    ItemEntity --> FillAttr["ItemFill<br/>designcraft_doc::Fill"]
    ItemEntity --> StrokeAttr["ItemStroke<br/>designcraft_doc::StrokeType"]

    StoryEntity --> CharRunEntity["CharacterRun<br/>designcraft_doc::CharRun"]
    StoryEntity --> ParaRunEntity["ParagraphRun<br/>designcraft_doc::ParaRun"]
    StoryEntity --> FrameThread["ThreadedFrames<br/>designcraft_doc::ItemId"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

Sources: [crates/doc/src/lib.rs:1-8](), [crates/doc/src/item.rs:13-26](), [crates/doc/src/item.rs:132-157]()

---

