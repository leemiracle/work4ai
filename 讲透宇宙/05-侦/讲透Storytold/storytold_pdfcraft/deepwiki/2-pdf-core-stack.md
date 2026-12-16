<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 2 PDF Core Stack · fetched 2026-11-16 -->

# PDF Core Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/content/src/lib.rs](crates/content/src/lib.rs)
- [crates/cos/src/document.rs](crates/cos/src/document.rs)
- [crates/cos/src/lib.rs](crates/cos/src/lib.rs)
- [crates/cos/src/writer.rs](crates/cos/src/writer.rs)
- [crates/cos/tests/writer.rs](crates/cos/tests/writer.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/zip.rs](crates/export/src/zip.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/ocr/src/lib.rs](crates/ocr/src/lib.rs)
- [crates/preflight/src/lib.rs](crates/preflight/src/lib.rs)

</details>



The PDF Core Stack forms the low-level foundation of PdfCraft, implementing the fundamental data structures, parsing algorithms, and specifications defined in ISO 32000-2. These layers handle the raw byte representation of PDF files, turning them into structured object graphs, decoding compressed or encrypted streams, computing text and page geometry, and parsing content streams. Higher-level document feature crates depend directly on this stack.

---

## 2.1 COS Object Layer & Parsing

The COS (Carousel Object System) layer, housed in `pdfcraft-cos`, provides the core document and object model (`Document`, `Object`, `Dict`, `Stream`, `ObjRef`) [crates/cos/src/document.rs:88-112, crates/cos/src/lib.rs:21]. It features a tolerant parser that recovers from damaged cross-reference chains and syntax errors, populating a repair log (`Document::open`) [crates/cos/src/document.rs:156-172]. Edits are maintained in a copy-on-write overlay, providing cheap snapshots for undo/redo workflows without modifying original file bytes [crates/cos/src/document.rs:1-7, crates/cos/src/document.rs:88-96].

For details, see [COS Object Layer & Parsing](#2.1).

Sources: [crates/cos/src/document.rs:1-173](), [crates/cos/src/lib.rs:1-46]()

---

## 2.2 Filters & Encryption

PDF streams are frequently encoded using compression filters (Flate, LZW, ASCIIHex, ASCII85, RunLength) and secured via encryption handlers. The stack delegates stream decoding to `pdfcraft-filters` (inclusive of fuzz targets) and manages standard security handlers (RC4 and AES implementations) via `pdfcraft-crypt`, integrated directly into document loading and serialization pipelines [crates/cos/src/lib.rs:23-24].

For details, see [Filters & Encryption](#2.2).

Sources: [crates/cos/src/lib.rs:1-46]()

---

## 2.3 Fonts & Text Metrics

Text rendering and layout rely on `pdfcraft-fonts`, which manages standard 14 Type 1 font metrics, WinAnsi and custom encodings, character substitution tables, and font embedding structures. It also incorporates script handling and optional build inputs (`craft-fonts`) to ensure consistent glyph layout and subsetting during content generation.

For details, see [Fonts & Text Metrics](#2.3).

Sources: [crates/ocr/src/lib.rs:15-15]()

---

## 2.4 Rendering & Text Extraction

Built on top of the COS and content stream layers, `pdfcraft-content` parses page content streams into structured operator lists while preserving source spans [crates/content/src/lib.rs:1-26]. The `pdfcraft-model` crate projects typed views over the PDF object graph (such as resolving inherited page attributes like `/MediaBox`, `/CropBox`, and `/Rotate`) [crates/model/src/lib.rs:1-104], while rendering pipelines and text extraction rely heavily on vendored rendering engines (`hayro`).

For details, see [Rendering & Text Extraction](#2.4).

Sources: [crates/content/src/lib.rs:1-142](), [crates/model/src/lib.rs:1-104]()

---

## 2.5 Vendored Dependencies (hayro, lopdf)

PdfCraft vendors specific external libraries under `vendor/` to apply critical local patches—particularly fixes for stack overflows on cyclic page trees, performance enhancements in `hayro-interpret`, `hayro-syntax`, and `hayro-jbig2`, and compatibility adjustments in `lopdf`. These patches are maintained locally to ensure stability and deterministic execution.

For details, see [Vendored Dependencies (hayro, lopdf)](#2.5).

Sources: [crates/cos/tests/writer.rs:136-141]()

---

## Core Stack Architecture and Code Entities

The following diagram bridges natural language concepts of the core stack to their concrete implementation crates and data structures in the codebase.

Title: "Core Stack Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["COS Object Model"]
        B["Content Stream Parsing"]
        C["Page & Geometry Model"]
        D["Encryption & Filters"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["pdfcraft_cos::Document" --- crates/cos/src/document.rs:88]
        F["pdfcraft_content::Op" --- crates/content/src/lib.rs:17]
        G["pdfcraft_model::Page" --- crates/model/src/lib.rs:12]
        H["pdfcraft_crypt::SecurityHandler" --- crates/cos/src/document.rs:102]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [crates/cos/src/document.rs:88-112](), [crates/content/src/lib.rs:15-26](), [crates/model/src/lib.rs:11-16]()

---

## Document Mutation and Saving Flow

Title: "Incremental and Full Save Execution Path"
```mermaid
graph TD
    I["Document::open" --- crates/cos/src/document.rs:158] --> J["Document Mutated in Overlay" --- crates/cos/src/document.rs:96]
    J --> K{"Full Save Required?" --- crates/cos/src/document.rs:108}
    K -->|Yes| L["pdfcraft_cos::writer::write_full" --- crates/cos/src/writer.rs:179]
    K -->|No| M["pdfcraft_cos::writer::write_incremental" --- crates/cos/src/writer.rs:175]
    L --> N["Garbage-Collected Output Bytes" --- crates/cos/src/writer.rs:6-7]
    M --> O["Appended Incremental Bytes" --- crates/cos/src/writer.rs:4-5]
```
Sources: [crates/cos/src/document.rs:88-112](), [crates/cos/src/writer.rs:1-180]()

---

