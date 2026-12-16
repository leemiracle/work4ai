<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 2 Core API and Processing Pipeline · fetched 2026-11-19 -->

# Core API and Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [tests/integration_tests.rs](tests/integration_tests.rs)

</details>



The `pdf-inspector` library provides a high-level Rust API for classifying PDFs and extracting their content into structured Markdown. The pipeline is designed for speed, typically processing documents in under 200ms by avoiding OCR and sharing a single document handle across detection and extraction phases [src/lib.rs:7-17](), [src/lib.rs:143-143]().

The core logic is orchestrated in `src/lib.rs`, which defines the public interface, configuration builders, and the primary execution flow.

## Public API Surface

The API is centered around the `PdfOptions` builder and the `PdfProcessResult` struct. Users can choose between fast metadata-only detection or full extraction.

*   **Full Processing**: `process_pdf` and `process_pdf_mem` provide one-line entry points for full extraction [src/lib.rs:252-258](), [src/lib.rs:276-282]().
*   **Detection Only**: `detect_pdf` and `detect_pdf_mem` perform fast classification (e.g., Text-Based vs. Scanned) without full text extraction [src/lib.rs:260-266](), [src/lib.rs:284-290]().
*   **Specialized Extraction**: Functions like `extract_pages_markdown_mem` [src/lib.rs:555-560]() and `extract_text_in_regions_mem` [src/lib.rs:608-613]() allow for targeted processing of specific page ranges or geometric coordinates.
*   **Configuration**: `PdfOptions` allows fine-tuning the `ProcessMode` (DetectOnly, Analyze, or Full), `DetectionConfig`, and `MarkdownOptions` [src/lib.rs:176-188]().

For a detailed list of all functions and types, see [Public API Reference](#2.1).

### Code Entity Relationship: API to Result
This diagram maps the public API functions to the internal data structures they produce.

```mermaid
graph TD
    subgraph "Public_API_[src/lib.rs]"
        A["process_pdf()"]
        B["detect_pdf()"]
        C["process_pdf_with_options()"]
        D1["extract_pages_markdown_mem()"]
        D2["extract_text_in_regions_mem()"]
    end

    subgraph "Configuration_[src/lib.rs]"
        E["PdfOptions"]
        F["ProcessMode_[src/process_mode.rs]"]
        G["DetectionConfig_[src/detector/mod.rs]"]
    end

    subgraph "Result_Types_[src/lib.rs_/_src/types.rs]"
        H["PdfProcessResult"]
        I["PdfType_[src/detector/mod.rs]"]
        J["LayoutComplexity_[src/types.rs]"]
        K["RegionText_[src/lib.rs]"]
    end

    A --> C
    B --> C
    D1 --> C
    E -->|configures| C
    F -->|defines_depth| E
    G -->|configures_detector| E
    C --> H
    H -->|contains| I
    H -->|contains| J
    D2 --> K
```
Sources: [src/lib.rs:136-158](), [src/lib.rs:176-188](), [src/process_mode.rs:1-11](), [src/lib.rs:252-290](), [src/lib.rs:608-620]().

## Processing Pipeline

The pipeline follows a linear path managed by the `process_document` function [src/lib.rs:319-319](). By loading the `lopdf::Document` once, the system avoids redundant I/O when moving from classification to extraction [src/lib.rs:322-332]().

### Pipeline Stages

1.  **Load**: The PDF is parsed into a `lopdf::Document` handle via `load_document_from_path` or `load_document_from_mem` [src/lib.rs:293-293](), [src/lib.rs:307-307]().
2.  **Detect**: The `detector` module analyzes content streams to determine if the PDF is `TextBased`, `Scanned`, `ImageBased`, or `Mixed` [src/lib.rs:47-50](). It also identifies pages with broken encodings or vector-only text [src/lib.rs:107-120]().
3.  **Extract**: If the mode is `Analyze` or `Full`, the `extractor` module parses content streams into `TextItem` objects, preserving coordinates and font metadata [src/lib.rs:51-54]().
4.  **Format**: In `Full` mode, the `markdown` module performs layout analysis (columns, tables) and converts the items into a final Markdown string [src/lib.rs:55-58]().

### System Flow: End-to-End Execution
This diagram bridges the high-level processing stages to the specific Rust modules and functions that execute them.

```mermaid
sequenceDiagram
    participant App as "Consumer"
    participant Lib as "src/lib.rs"
    participant Det as "src/detector/mod.rs"
    participant Ext as "src/extractor/mod.rs"
    participant Tab as "src/tables/mod.rs"
    participant Md as "src/markdown/mod.rs"

    App->>Lib: process_pdf(path)
    Lib->>Lib: load_document_from_path()
    Lib->>Det: detect_pdf_type_mem_with_config()
    Note over Det: Sampling & Font Decodability
    Det-->>Lib: PdfTypeResult
    
    alt ProcessMode == Full
        Lib->>Ext: extract_text_with_positions_pages()
        Note over Ext: Content Stream Parsing
        Ext-->>Lib: Vec<TextItem>
        Lib->>Tab: detect_tables()
        Note over Tab: Rect/Line/Heuristic Strategies
        Tab-->>Lib: Vec<Table>
        Lib->>Md: to_markdown_from_items_with_rects()
        Note over Md: Layout & Heading Analysis
        Md-->>Lib: Markdown String
    end

    Lib-->>App: PdfProcessResult
```
Sources: [src/lib.rs:319-450](), [src/lib.rs:47-58](), [src/process_mode.rs:2-11](), [src/tables/mod.rs:34-45]().

## Subsystem Overviews

### PDF Classification and Detection
The detector samples pages to look for text operators (`Tj`, `TJ`) and image operators (`Do`). It calculates a confidence score and identifies "garbage" text caused by missing CMaps or broken encodings. It can also detect "Vector Text" where characters are drawn as paths rather than text [src/lib.rs:119-120]().
For details, see [PDF Classification and Detection](#2.2).

### Quality Signals and OCR Routing
The system generates a list of `pages_needing_ocr` [src/lib.rs:146-146](). This is triggered when a page is purely image-based (`OCR_REASON_SCANNED`), contains path-based text (`OCR_REASON_VECTOR_TEXT`), or when the extracted text layer appears garbled due to broken font decoding or mojibake (`OCR_REASON_SUSPECTED_GARBLED_TEXT`) [src/lib.rs:107-120]().
For details, see [Quality Signals and OCR Routing](#2.3).

### Text and Table Extraction
The extraction engine transforms raw PDF drawing instructions into structured data. It handles multi-column layouts and uses a multi-strategy approach for tables, including vector-based rectangle detection, line-based detection, and text-alignment heuristics [src/tables/mod.rs:34-45]().
For details, see [Text Extraction Engine](#3) and [Table Detection](#4).

### Markdown Generation
The final stage converts positioned text and detected tables into clean Markdown. It uses font size ratios to determine heading levels, detects lists and code blocks, and performs post-processing like hyphenation rejoining and repeated header/footer stripping.
For details, see [Markdown Generation](#5).

## Summary Table of Key Types

| Type | Location | Purpose |
| :--- | :--- | :--- |
| `PdfProcessResult` | [src/lib.rs:136]() | The final output containing Markdown, type, and metadata. |
| `PdfOptions` | [src/lib.rs:176]() | Builder for configuring the pipeline depth and behavior. |
| `ProcessMode` | [src/process_mode.rs:3]() | Enum defining how far the pipeline should run (DetectOnly, Analyze, Full). |
| `PdfType` | [src/detector/mod.rs:17]() | Classification result: `TextBased`, `Scanned`, `ImageBased`, or `Mixed`. |
| `TextItem` | [src/types.rs:98]() | The fundamental unit of extracted text with coordinates and font info. |
| `PageOcrReasons` | [src/lib.rs:127]() | Machine-readable reasons why a specific page requires OCR. |

Sources: [src/lib.rs:127-158](), [src/lib.rs:176-188](), [src/process_mode.rs:1-11](), [src/detector/mod.rs:17-26](), [src/types.rs:98-132]().

---

