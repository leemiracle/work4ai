<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/lib.rs](crates/liteparse/src/lib.rs)
- [crates/liteparse/src/parser.rs](crates/liteparse/src/parser.rs)

</details>



LiteParse is a high-performance Rust library designed to transform various document formats into spatially-aware, structured text, Markdown, and JSON. The architecture follows a "PDF-centric" pipeline: non-PDF inputs are normalized to PDF, text is extracted with character-level precision via PDFium, and a grid projection algorithm reconstructs the visual layout.

## High-Level Pipeline

The end-to-end flow is orchestrated by the `LiteParse` struct [crates/liteparse/src/parser.rs:182-195](). It manages the lifecycle of a document from initial ingestion through final formatting.

### Document Ingestion and Normalization
LiteParse supports a wide range of formats (Office documents, images, etc.) by converting them to PDF. This normalization is handled by `resolve_pdf_input`, which uses system tools like LibreOffice and ImageMagick [crates/liteparse/src/conversion.rs:90-126](). The `PdfInputGuard` provides RAII-style cleanup for any temporary files generated during this stage [crates/liteparse/src/conversion.rs:80-84]().

### The Parsing Loop
The core logic in `parse_input` follows a linear sequence [crates/liteparse/src/parser.rs:248-437]():
1.  **PDF Loading**: The document is loaded into the PDFium engine using `PdfInputGuard` [crates/liteparse/src/parser.rs:260-265]().
2.  **Text Extraction**: Character-level extraction via `extract_pages_from_input` captures text, coordinates, and font metadata [crates/liteparse/src/extract.rs:136-167]().
3.  **OCR Rendering & Execution**: If OCR is triggered by complexity heuristics, pages are rendered to bitmaps [crates/liteparse/src/ocr_merge.rs:328-364]() and processed by an `OcrEngine` implementation [crates/liteparse/src/ocr/mod.rs:7-16]().
4.  **OCR Merging**: OCR results are merged with native PDF text to handle hybrid or garbled documents [crates/liteparse/src/ocr_merge.rs:366-412]().
5.  **Grid Projection**: Raw `TextItem` objects are projected onto a virtual grid to reconstruct the visual layout [crates/liteparse/src/projection.rs:1252-1279]().
6.  **Markdown Classification**: Projected text is classified into headings, tables, and lists [crates/liteparse/src/markdown_layout.rs:163-200]().
7.  **Formatting**: The final `ParseResult` is generated [crates/liteparse/src/parser.rs:21-62]().

### System Component Diagram
The following diagram illustrates the relationship between the orchestration logic and the underlying Rust modules.

**Pipeline Orchestration and Engine Abstraction**
```mermaid
graph TD
    subgraph "Orchestration Layer [crates/liteparse/src/]"
        LP["LiteParse Struct (parser.rs)"]
        Config["LiteParseConfig (config.rs)"]
        Session["ParseSession (parser.rs)"]
    end

    subgraph "Conversion Layer [crates/liteparse/src/]"
        Conv["resolve_pdf_input (conversion.rs)"]
        Guard["PdfInputGuard (conversion.rs)"]
    end

    subgraph "Engine Space"
        Ext["extract.rs"]
        Proj["projection.rs"]
        ML["markdown_layout.rs"]
        
        subgraph "OCR Subsystem"
            Trait["OcrEngine Trait (ocr/mod.rs)"]
            Tess["TesseractOcrEngine (ocr/tesseract.rs)"]
            Http["HttpOcrEngine (ocr/http_simple.rs)"]
            Merge["ocr_merge.rs"]
        end
    end

    LP --> Conv
    Conv --> Guard
    LP --> Session
    Session --> Ext
    Session --> Trait
    Trait -.-> Tess
    Trait -.-> Http
    Session --> Merge
    Session --> Proj
    Session --> ML
```
Sources: [crates/liteparse/src/parser.rs:182-195](), [crates/liteparse/src/conversion.rs:90-126](), [crates/liteparse/src/ocr/mod.rs:7-16](), [crates/liteparse/src/parser.rs:608-620]()

---

## Core Subsystems

### 1. LiteParse Struct and Parsing Pipeline
The `LiteParse` struct is the primary entry point. It handles the sequential execution of extraction, OCR, and projection. It also manages `ParseSession` for stateful parsing and `ParseBatch` for memory-bounded processing of large documents [crates/liteparse/src/parser.rs:608-680]().

For details, see [LiteParse Struct and Parsing Pipeline](#2.1).
Sources: [crates/liteparse/src/parser.rs:182-437](), [crates/liteparse/src/parser.rs:608-680]()

### 2. Data Types and Schemas
The system relies on a strictly typed set of structures. The primary unit is the `TextItem`, containing content, viewport-space coordinates (72 DPI PDF points), and font metadata [crates/liteparse/src/types.rs:134-214](). These are aggregated into `ParsedPage` and finally a `ParseResult` [crates/liteparse/src/parser.rs:21-62]().

For details, see [Data Types and Schemas](#2.2).
Sources: [crates/liteparse/src/types.rs:134-214](), [crates/liteparse/src/parser.rs:21-62]()

### 3. Output Formatters
Once layout is reconstructed and classified, the `ParseResult` data is passed to formatters. The system supports JSON, Plain Text, and Markdown output [crates/liteparse/src/output/mod.rs:3](). The Markdown formatter uses the classified layout blocks to produce structured documents [crates/liteparse/src/output/markdown.rs:11-30]().

For details, see [Output Formatters](#2.3).
Sources: [crates/liteparse/src/output/json.rs:55-80](), [crates/liteparse/src/output/markdown.rs:11-30]()

---

## Data Flow: From Pixels to Code Entities

The following diagram maps the transformation of document data through internal modules, showing how raw PDF character data becomes structured `ProjectedTextItem` objects and finally formatted output.

**Text Processing and Layout Reconstruction Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        Raw["PdfInput (types.rs)"]
        Items["TextItem (types.rs)"]
    end

    subgraph "Extraction & Merging"
        Ext["extract_pages_from_input (extract.rs)"]
        OCR["ocr_and_merge_rendered (ocr_merge.rs)"]
    end

    subgraph "Spatial & Layout Analysis"
        Grid["project_pages_to_grid (projection.rs)"]
        Class["classify_document (markdown_layout.rs)"]
    end

    subgraph "Output Space"
        Result["ParseResult (parser.rs)"]
        MD["format_markdown (output/markdown.rs)"]
        JSON["format_json (output/json.rs)"]
    end

    Raw --> Ext
    Ext --> OCR
    OCR --> Items
    Items --> Grid
    Grid --> Class
    Class --> Result
    Result --> MD
    Result --> JSON
```
Sources: [crates/liteparse/src/extract.rs:136-167](), [crates/liteparse/src/ocr_merge.rs:366-412](), [crates/liteparse/src/projection.rs:1252-1279](), [crates/liteparse/src/markdown_layout.rs:163-200]()

---

