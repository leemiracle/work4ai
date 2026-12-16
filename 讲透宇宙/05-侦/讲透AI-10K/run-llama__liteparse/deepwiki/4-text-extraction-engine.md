<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 4 Text Extraction Engine · fetched 2026-11-19 -->

# Text Extraction Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/extract.rs](crates/liteparse/src/extract.rs)
- [crates/liteparse/src/markdown_layout/test_helpers.rs](crates/liteparse/src/markdown_layout/test_helpers.rs)
- [crates/liteparse/src/output/json.rs](crates/liteparse/src/output/json.rs)
- [crates/liteparse/src/output/markdown.rs](crates/liteparse/src/output/markdown.rs)
- [crates/liteparse/src/projection.rs](crates/liteparse/src/projection.rs)
- [crates/liteparse/src/types.rs](crates/liteparse/src/types.rs)

</details>



The Text Extraction Engine is the primary subsystem responsible for converting raw PDF character data into structured, spatially-aware `TextItem` objects. Unlike traditional extractors that rely on PDFium's default block-splitting logic, LiteParse implements a custom state-machine-based approach to group characters into meaningful segments based on spatial proximity, font metadata, and visual rendering properties.

## Character-Level Extraction Strategy

LiteParse performs extraction at the character level to maintain high fidelity in complex layouts. Instead of using high-level PDFium APIs that split text at every font attribute change, the engine iterates through individual characters using `TextPage::char_at_unchecked` [crates/liteparse/src/extract.rs:185-188]() and groups them into `TextItem` segments.

This strategy ensures that:
*   **Punctuation and Symbols**: Commas, semicolons, and mathematical symbols stay attached to their parent words even if they use different font sizes or styles.
*   **Small-Caps and Subscripts**: Words containing mixed font attributes are kept as single units.
*   **Ligature Handling**: Special codepoints (e.g., `0x1C`) are expanded into their multi-character equivalents (e.g., "fi").

### The SegmentBuilder State Machine
The `SegmentBuilder` pattern manages the accumulation of characters into segments. It flushes the current segment and starts a new one based on specific conditions:
*   **Horizontal Gaps**: If the distance between the current character and the previous one exceeds a calculated threshold, a split is triggered.
*   **Vertical Shifts**: Large vertical movements indicate a new line or column.
*   **Rotation Changes**: Changes in character rotation.
*   **Explicit Newlines**: PDF newline characters force an immediate flush.

**Sources:** [crates/liteparse/src/extract.rs:185-220](), [crates/liteparse/src/types.rs:59-134]()

## System Entity Map

The following diagrams illustrate the relationship between PDFium primitives and the LiteParse extraction logic.

### Extraction Component Hierarchy

```mermaid
graph TD
    subgraph "PDFium Primitive Space"
        Doc["pdfium::Document"]
        Page["pdfium::Page"]
        TPage["pdfium::TextPage"]
        Fnt["pdfium::Font"]
    end

    subgraph "LiteParse Extraction Space"
        EPFI["extract_pages_from_input()"]
        EPFD["extract_pages_from_document()"]
        EPAS["extract_pages_and_images()"]
        ESP["extract_single_page()"]
        TI["TextItem (struct)"]
    end

    EPFI --> EPFD
    EPFD --> EPAS
    EPAS --> ESP
    ESP --> Page
    ESP --> TPage
    ESP -- "produces" --> TI
    TI -- "metadata from" --> Fnt
```
**Sources:** [crates/liteparse/src/extract.rs:39-65](), [crates/liteparse/src/extract.rs:90-169](), [crates/liteparse/src/types.rs:61-134]()

### Data Transformation Flow

```mermaid
graph LR
    subgraph "Raw PDF Data"
        Char["Unicode + CharCode"]
        Matrix["Text Matrix (CTM)"]
        Attr["Render Mode / Color"]
    end

    subgraph "Processing Logic"
        direction TB
        LIG["Ligature Expansion"]
        BUG["Buggy Font Detection"]
        VP["Viewport Transform"]
        GD["GlyphDecoder"]
    end

    subgraph "Output Entity"
        TI["TextItem"]
    end

    Char --> LIG
    Matrix --> VP
    Attr --> BUG
    LIG --> GD
    GD --> TI
    VP --> TI
    BUG --> TI
```
**Sources:** [crates/liteparse/src/extract.rs:90-100](), [crates/liteparse/src/types.rs:61-134]()

## Advanced Extraction Features

LiteParse includes sophisticated heuristics to handle "invisible" text (Render Mode 3), buggy font encodings, and complex document objects like vector graphics and forms.

### Form and Graphics Handling
*   **AcroForm Flattening**: The engine can flatten form widgets to recover text entered into fields [crates/liteparse/src/extract.rs:74-84]().
*   **Vector Graphics**: Path objects are extracted as `GraphicPrimitive` and `VectorGraphics` [crates/liteparse/src/types.rs:7-9](), which are used later for table detection.
*   **Image Deduplication**: An `ImageCache` [crates/liteparse/src/extract.rs:102-102]() ensures that identical images repeated across pages (like logos) are only stored once, using a `duplicate_of` reference [crates/liteparse/src/output/json.rs:106-106]().

### Buggy Font Detection
The engine flags `TextItem` objects as `font_is_buggy` [crates/liteparse/src/types.rs:89-89]() or `has_unicode_map_error` [crates/liteparse/src/types.rs:94-94]() if:
*   The characters fall within the Private Use Area (PUA) range.
*   The font name contains specific prefixes that indicate non-standard subsetting.
*   PDFium cannot resolve a valid Unicode mapping for the glyph.

**Sources:** [crates/liteparse/src/extract.rs:102-169](), [crates/liteparse/src/types.rs:59-134]()

## Sub-Topic Overviews

### PDF Text Extraction Details
A deep dive into the implementation of `extract.rs`. Covers coordinate system normalization (Viewport Space), the state machine logic for segmenting characters, dot leader detection, ligature expansion, and the `GlyphDecoder` for resolving problematic font encodings.

For details, see [PDF Text Extraction (extract.rs)](#4.1).

### Grid Projection Algorithm
An overview of `projection.rs`, which takes the raw `TextItem` list and projects it onto a virtual grid. This stage handles reading order, column detection, and rotation normalization (via `canonical_rotation` [crates/liteparse/src/projection.rs:98-98]()) to produce the final human-readable text output.

For details, see [Grid Projection Algorithm](#4.2).

### Markdown Layout Engine
How the projected grid is classified into high-level structural blocks. This includes table detection (both ruled and borderless), list identification, heading promotion, and the suppression of repeating headers and footers.

For details, see [Markdown Layout Engine](#4.3).

**Sources:** [crates/liteparse/src/extract.rs:39-169](), [crates/liteparse/src/projection.rs:98-120](), [crates/liteparse/src/output/markdown.rs:20-65]()

---

