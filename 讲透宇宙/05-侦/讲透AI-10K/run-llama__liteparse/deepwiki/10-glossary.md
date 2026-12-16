<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [crates/liteparse/Cargo.toml](crates/liteparse/Cargo.toml)
- [crates/liteparse/src/conversion.rs](crates/liteparse/src/conversion.rs)
- [crates/liteparse/src/extract.rs](crates/liteparse/src/extract.rs)
- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/markdown_layout/classify.rs](crates/liteparse/src/markdown_layout/classify.rs)
- [crates/liteparse/src/markdown_layout/flags.rs](crates/liteparse/src/markdown_layout/flags.rs)
- [crates/liteparse/src/markdown_layout/tables.rs](crates/liteparse/src/markdown_layout/tables.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [crates/liteparse/src/output/json.rs](crates/liteparse/src/output/json.rs)
- [crates/liteparse/src/parser.rs](crates/liteparse/src/parser.rs)
- [crates/liteparse/src/types.rs](crates/liteparse/src/types.rs)
- [crates/pdfium-sys/bindings.rs](crates/pdfium-sys/bindings.rs)
- [crates/pdfium-sys/build.rs](crates/pdfium-sys/build.rs)
- [crates/pdfium-sys/wrapper.h](crates/pdfium-sys/wrapper.h)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the LiteParse project. It serves as a technical reference for engineers to understand the internal nomenclature and how these concepts map to specific Rust code entities.

## Core Domain Terms

### Anchor
A horizontal coordinate (X-axis) representing a significant alignment point on a page, such as a column start, column end, or center line. The grid projection algorithm uses these to snap `TextItem` objects into a consistent character grid.
*   **Types**: `SnapKind::Left`, `SnapKind::Right`, `SnapKind::Center` [crates/liteparse/src/types.rs:243-247]().
*   **Mapping**: Anchors are maintained in an `AnchorMap` which associates integer coordinates with item indices [crates/liteparse/src/types.rs:276-277]().

### Buggy Font
Refers to PDF fonts with broken encoding, typically using Private Use Area (PUA) codepoints (0xE000–0xF8FF) or subsetted fonts that don't map to standard Unicode. LiteParse detects these during extraction to warn downstream consumers or apply heuristics.
*   **Detection**: Identified in `extract.rs` by checking Unicode ranges and font name prefixes like "TT" [crates/liteparse/src/extract.rs:904-943]().
*   **Flag**: Stored in `TextItem.font_is_buggy` [crates/liteparse/src/types.rs:89-89]().

### Complexity Reason
A classification of why a page requires advanced parsing (like OCR) instead of a simple text-only extraction.
*   **Categories**: Includes `Scanned`, `Garbled` (broken cmap), `VectorText` (text as paths), and `AnnotationText` [crates/liteparse/src/ocr_merge.rs:56-83]().
*   **Trigger**: Determined by `calculate_page_complexity()` [crates/liteparse/src/ocr_merge.rs:144-147]().

### Grid Projection
The process of mapping floating-point PDF coordinates (72 DPI viewport space) into a 2D character array. This reconstruction allows LiteParse to output plain text that visually resembles the original document layout, maintaining columns and tables.
*   **Orchestrator**: `project_pages_to_grid` [crates/liteparse/src/projection.rs:189]().
*   **Output**: Produces `ParsedPage` which contains both the structured `text_items` and the reconstructed `text` string [crates/liteparse/src/types.rs:159-173]().

### SegmentBuilder
A state machine used during text extraction to group individual PDF characters into logical text segments (words or phrases) based on spatial proximity.
*   **Logic**: It handles gap calculation, missing-space recovery, and line-change detection [crates/liteparse/src/extract.rs:555-752]().
*   **Implementation**: Defined in `crates/liteparse/src/extract.rs`.

### Selective OCR
A performance optimization where OCR is only triggered when native text is insufficient or images are present. LiteParse uses heuristics to decide when to invoke the `OcrEngine`.
*   **Heuristics**: Based on `ComplexityReason` and layout analysis [crates/liteparse/src/ocr_merge.rs:56-142]().
*   **Merging**: OCR results are integrated with native text via `ocr_and_merge_rendered()` [crates/liteparse/src/parser.rs:244-255]().

---

## Technical Mapping: Natural Language to Code

The following diagrams illustrate how conceptual operations map to specific Rust structs and functions.

### Document Ingestion and Conversion
This diagram shows the flow from a raw file input to a standardized PDF format handled by the conversion layer.

```mermaid
graph TD
    Input["PdfInput (Path or Bytes)"] --> Resolve["conversion::resolve_pdf_input()"]
    Resolve --> Guard["PdfInputGuard (RAII Cleanup)"]
    
    subgraph "Format Normalization"
        Resolve --> Detect["is_pdf() / guess_extension_from_data()"]
        Detect -- "Office (.docx, .pptx)" --> Libre["convert_office_document()"]
        Detect -- "Image (.png, .jpg)" --> Magick["convert_image_to_pdf()"]
    end
    
    Libre --> Exec["execute_command()"]
    Magick --> Exec
    
    Exec --> Output["Standardized PDF File"]
```
**Sources:** [crates/liteparse/src/conversion.rs:104-140](), [crates/liteparse/src/conversion.rs:162-213](), [crates/liteparse/src/conversion.rs:216-220]()

### Text Extraction and OCR Pipeline
This diagram bridges the conceptual "Parsing" phase to the internal PDFium extraction and OCR integration logic.

```mermaid
graph LR
    subgraph "Extraction (extract.rs)"
        PDF["pdfium::Document"] --> Items["extract_pages_and_images()"]
        Items --> Seg["SegmentBuilder"]
    end

    subgraph "OCR Subsystem (ocr_merge.rs)"
        Complexity["calculate_page_complexity()"]
        Render["render_pages_for_ocr()"]
        Engine["OcrEngine::recognize()"]
        Merge["ocr_and_merge_rendered()"]
    end

    subgraph "Projection (projection.rs)"
        Proj["project_pages_to_grid()"]
    end

    Items --> Complexity
    Complexity -- "needs_ocr == true" --> Render
    Render --> Engine
    Engine --> Merge
    Merge --> Proj
    Proj --> Final["ParseResult"]
```
**Sources:** [crates/liteparse/src/parser.rs:182-276](), [crates/liteparse/src/extract.rs:90-97](), [crates/liteparse/src/ocr_merge.rs:144-180]()

---

## Abbreviations and Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DPI** | Dots Per Inch. Used to scale PDF points (1/72") to pixel dimensions for OCR rendering. | [crates/liteparse/src/parser.rs:204]() |
| **FFI** | Foreign Function Interface. Specifically the bindings to the PDFium C library. | [crates/pdfium-sys/build.rs:80]() |
| **MCID** | Marked Content Identifier. Used in PDF structure trees to associate text with logical elements. | [crates/liteparse/src/types.rs:97]() |
| **RAII** | Resource Acquisition Is Initialization. Used in `PdfInputGuard` to ensure temp files are deleted. | [crates/liteparse/src/conversion.rs:86-89]() |
| **Viewport Space** | The coordinate system where (0,0) is top-left, adjusted for page rotation (72 DPI). | [crates/liteparse/src/types.rs:64-65]() |
| **XFA** | XML Forms Architecture. A legacy method for forms in PDFs, handled as raw packets. | [crates/liteparse/src/types.rs:434-438]() |

---

## Implementation Details: Snap and Anchor Types

The `SnapKind` and `ProjectedTextItem` structs in `types.rs` determine how text is positioned during layout reconstruction.

| Type | Description | Code Pointer |
| :--- | :--- | :--- |
| `SnapKind::Left` | Align the start of the text to a left-side anchor. | [crates/liteparse/src/types.rs:244]() |
| `SnapKind::Right` | Align the end of the text to a right-side anchor. | [crates/liteparse/src/types.rs:245]() |
| `SnapKind::Center` | Align the midpoint of the text to a center anchor. | [crates/liteparse/src/types.rs:246]() |
| `ProjectedTextItem` | Internal struct holding snapping state, space counts, and duplicate flags. | [crates/liteparse/src/types.rs:259-273]() |

**Sources:** [crates/liteparse/src/types.rs:243-273](), [crates/liteparse/src/projection.rs:189]()