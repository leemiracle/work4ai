# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/python.md](docs/python.md)
- [src/lib.rs](src/lib.rs)

</details>



`pdf-inspector` is a high-performance Rust library designed for the rapid classification and extraction of text from PDF documents. It is specifically optimized for AI agents and LLM pipelines, prioritizing semantic quality and token efficiency over visual fidelity. By identifying documents that are text-based versus scanned, it allows systems to skip expensive OCR processes for approximately 54% of PDFs, processing them in under 200ms [README.md:1-10]().

## Core Purpose

The primary goal of `pdf-inspector` is to bridge the gap between raw PDF binary data and structured Markdown. It achieves this through a sophisticated pipeline that handles:
- **Smart Classification**: Quickly determines if a PDF is `TextBased`, `Scanned`, `ImageBased`, or `Mixed` in ~10-50ms [README.md:14-14]().
- **Layout Analysis**: Detects multi-column (newspaper) vs. tabular layouts to preserve correct reading order [README.md:19-19]().
- **Table Extraction**: Uses a multi-strategy approach (rectangles, lines, and heuristics) to reconstruct tables without visual OCR [README.md:17-17]().
- **Semantic Mapping**: Converts font size ratios, styles, and Tagged PDF structure trees into Markdown headers, lists, and code blocks [README.md:15-15]().

## System Architecture

The library is structured as a multi-stage pipeline where the document is loaded once and shared across subsystems to minimize I/O overhead [README.md:21-21]().

### High-Level Data Flow

The following diagram illustrates how a PDF buffer moves through the system's major modules:

**System Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PDF["PDF Document (Bytes)"]
        MD["Structured Markdown"]
    end

    subgraph "Code Entity Space"
        LOAD["process_pdf (src/lib.rs)"]
        DETECTOR["detector.rs (Classification)"]
        EXTRACTOR["extractor/mod.rs (Orchestration)"]
        TABLES["tables/ (Table Detection)"]
        MARKDOWN["markdown/ (Formatting)"]
    end

    PDF --> LOAD
    LOAD --> DETECTOR
    LOAD --> EXTRACTOR
    EXTRACTOR --> TABLES
    EXTRACTOR --> MARKDOWN
    MARKDOWN --> MD

    DETECTOR -- "PdfType Result" --> EXTRACTOR
```
Sources: [README.md:165-179](), [src/lib.rs:47-60]()

### Processing Pipeline

The `pdf-inspector` pipeline consists of four primary stages:

| Stage | Module | Responsibility |
| :--- | :--- | :--- |
| **Load** | `src/lib.rs` | Entry point for parsing via `lopdf` and managing `PdfOptions` [src/lib.rs:164-188](). |
| **Detect** | `src/detector.rs` | Samples content streams to identify text vs. image density and font decodability [src/lib.rs:48-51](). |
| **Extract** | `src/extractor/` | Parses content stream operators (e.g., `Tj`, `TJ`) into `TextItem` objects with coordinates [src/lib.rs:52-55](). |
| **Format** | `src/markdown/` | Analyzes font statistics to determine hierarchy and generates final Markdown [src/lib.rs:56-59](). |

Sources: [README.md:165-179](), [src/lib.rs:48-61]()

## Key Capabilities

### 1. Smart Classification and OCR Routing
The `detector` module classifies PDFs to determine if they require downstream OCR. It uses `ScanStrategy` to sample pages and looks for "garbage text"—extracted text that is garbled or decodes incorrectly—to flag pages for OCR via `OCR_REASON_SUSPECTED_GARBLED_TEXT` [src/lib.rs:106-108](), [src/lib.rs:65-69]().
- For details, see [Architecture Overview](#1.2).

### 2. Multi-Strategy Table Detection
Unlike many extractors that rely solely on text alignment, `pdf-inspector` uses a prioritized strategy hierarchy:
1. **Tagged PDF**: Extracts structure from `/StructTreeRoot` when available [src/lib.rs:40-40]().
2. **Rectangle-Based**: Uses clustering on PDF drawing operations (`PdfRect`) [src/lib.rs:61-61]().
3. **Line-Based**: Constructs grids from horizontal and vertical vector lines [src/lib.rs:41-41]().
4. **Heuristic**: Falls back to gap-histogram analysis and font alignment [src/lib.rs:41-41]().
- For details, see [Architecture Overview](#1.2).

### 3. Layout and Reading Order
The system handles complex layouts by detecting columns and distinguishing between "Newspaper" layouts (read column by column) and "Tabular" layouts (read row by row across columns) [README.md:19-19](). It utilizes `LayoutComplexity` to describe the result of this analysis [src/lib.rs:154-155]().
- For details, see [Architecture Overview](#1.2).

## Code Organization

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "src/ (Core Library)"
        LIB["lib.rs (Public API)"]
        TYPES["types.rs (TextItem, PdfRect)"]
        DET["detector.rs (PdfType)"]
    end

    subgraph "Subsystems"
        EXT["extractor/ (Content Stream)"]
        TBL["tables/ (Detection Logic)"]
        MD["markdown/ (Conversion)"]
    end

    subgraph "Language Bindings"
        PY["python.rs (PyO3)"]
        NAPI["napi/ (Node.js)"]
        WASM["wasm/ (wasm-bindgen)"]
    end

    LIB --> DET
    LIB --> EXT
    EXT --> TBL
    EXT --> MD
    LIB --> PY
```
Sources: [README.md:165-179](), [Cargo.toml:27-33](), [src/lib.rs:31-46]()

## Getting Started

`pdf-inspector` can be used as a Rust library, a Python module (via `PyO3`), a Node.js package (via `napi-rs`), or a browser-based WASM module [README.md:8-9](). It also includes three CLI binaries:
- `pdf2md`: Main PDF to Markdown extraction tool [Cargo.toml:97-98]().
- `detect-pdf`: Classification and layout analysis tool [Cargo.toml:101-102]().
- `dump_ops`: Low-level PDF content stream operator debugger [Cargo.toml:105-106]().

For setup and usage instructions, see [Getting Started](#1.1).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/python.md](docs/python.md)
- [napi/package.json](napi/package.json)
- [pyproject.toml](pyproject.toml)

</details>



The `pdf-inspector` library is a high-performance Rust engine designed for PDF classification and text extraction. It is optimized for speed (<200ms for text-based PDFs) and provides structured Markdown output suitable for AI agents, skipping expensive OCR services when native text is available [README.md:1-11](). It supports a selective OCR pipeline that routes only problematic or scanned pages to local inference models [README.md:21-21]().

## Installation and Setup

### Rust
To use `pdf-inspector` in a Rust project, add it to your `Cargo.toml`. The library depends on `lopdf` for parsing and uses `rayon` for parallel processing on non-WASM targets [Cargo.toml:51-53]().

```toml
[dependencies]
pdf-inspector = "1.17.0"
```
Sources: [README.md:119-122](), [Cargo.toml:1-3]()

### Python
The Python bindings are built using `PyO3` and distributed as wheels via `maturin` [pyproject.toml:1-3](). Native packages include OCR integration, though the models and runtimes remain external [README.md:24-24]().

```bash
pip install pdf-inspector
# Or for local development
pip install maturin
maturin develop --release
```
Sources: [README.md:50-52](), [docs/python.md:32-41](), [Cargo.toml:33-33]()

### Node.js
Node.js bindings are powered by `napi-rs`. The package includes pre-built binaries for multiple platforms including Linux (gnu/musl), macOS (arm64), and Windows (x64) [napi/package.json:38-45]().

```bash
npm install @firecrawl/pdf-inspector
```
Sources: [README.md:70-72](), [napi/package.json:1-3]()

### Browser WebAssembly
For browser environments, a WASM version is available which uses `include_dir` to bundle CMaps and runs single-threaded to avoid cross-origin isolation requirements [Cargo.toml:77-79]().

```bash
npm install @firecrawl/pdf-inspector-wasm
```
Sources: [README.md:91-93](), [Cargo.toml:77-79]()

---

## Building from Source

The project includes several feature flags and binary targets.

| Command | Purpose |
|:---|:---|
| `cargo build --release` | Builds the core library and all CLI tools [Cargo.toml:96-106](). |
| `cargo test` | Runs unit and integration tests. |
| `npm run build` | (In `napi/`) Builds Node.js bindings using `napi build --platform --release` [napi/package.json:48-48](). |

### Feature Flags
The crate uses feature flags to manage heavy dependencies like OCR runtimes and vision models [Cargo.toml:84-94]().

- `default`: No features enabled; provides pure native text extraction [Cargo.toml:85-85]().
- `python`: Enables `pyo3` integration and the `ocr` stack [Cargo.toml:86-86]().
- `ocr`: A meta-feature enabling `render-pdfium` (rendering), `ocr-oar` (inference), and `model-download` [Cargo.toml:94-94]().
- `vision`: Base feature for layout and image analysis [Cargo.toml:87-87]().
- `model-cache`: Enables local caching of downloaded OCR models using `dirs` and `fs2` [Cargo.toml:88-88]().

Sources: [Cargo.toml:84-94]()

---

## Quick Start Guide

### Library Usage (Rust)
The primary entry point is `process_pdf`, which handles document loading, classification, and extraction [README.md:124-132]().

```rust
use pdf_inspector::process_pdf;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let result = process_pdf("document.pdf")?;
    println!("Type: {:?}", result.pdf_type);
    if let Some(markdown) = &result.markdown {
        println!("{}", markdown);
    }
    Ok(())
}
```
Sources: [README.md:124-132]()

### Binary Tools
The codebase provides three specialized binaries for different inspection tasks [Cargo.toml:96-106]().

1.  **`pdf2md`**: The main extraction tool. Converts PDF to Markdown [Cargo.toml:97-98]().
    *   `--json`: Output structured JSON [README.md:146-146]().
    *   `--pages`: Insert page break markers [README.md:158-158]().
    *   `--compact`: Collapses long dot leaders for token efficiency [README.md:155-155]().
    *   `--items-json`: Output positioned `TextItem` JSON including `is_underline` metadata [README.md:149-149]().
2.  **`detect-pdf`**: Fast classification utility [Cargo.toml:101-102]().
    *   `--analyze`: Performs layout analysis (tables/columns) [README.md:163-163]().
3.  ****`dump_ops`**: Low-level debugger that prints the PDF content stream operators (e.g., `Tj`, `Tm`, `q`) [Cargo.toml:105-106]().

---

## Data Flow and Implementation

The following diagram illustrates how a document moves from raw bytes to structured output through the core entities.

### Processing Pipeline Data Flow
```mermaid
graph TD
    subgraph "Input Layer"
        Bytes["Raw PDF Bytes"]
    end

    subgraph "Core Orchestration (src/lib.rs)"
        Proc["process_pdf_mem()"]
        Doc["lopdf::Document"]
    end

    subgraph "Detection (src/detector/)"
        Det["detect_pdf_type()"]
        Config["DetectionConfig"]
    end

    subgraph "Extraction (src/extractor/)"
        Ext["extractor::process_page()"]
        Ops["content_stream::ContentStreamParser"]
        Fonts["fonts::FontData"]
    end

    subgraph "Formatting (src/markdown/)"
        MD["markdown::convert_to_markdown()"]
    end

    subgraph "Optional OCR (src/ocr/)"
        OCR["ocr::process_with_ocr()"]
    end

    Bytes --> Proc
    Proc --> Doc
    Doc --> Det
    Config --> Det
    Doc --> Ext
    Ext --> Ops
    Ext --> Fonts
    Ext --> MD
    Ext --> OCR
    OCR --> MD
    MD --> Output["PdfProcessResult"]
```
Sources: [README.md:12-24](), [Cargo.toml:27-30](), [docs/python.md:53-116]()

### Binding Architecture
This diagram bridges the high-level language space to the underlying Rust implementation.

```mermaid
graph LR
    subgraph "Language Bindings"
        JS["@firecrawl/pdf-inspector (Node.js)"]
        PY["pdf_inspector (Python)"]
        WASM["@firecrawl/pdf-inspector-wasm"]
    end

    subgraph "Rust FFI Layer"
        NAPI["napi/src/lib.rs"]
        PYO3["src/python.rs"]
        WB["wasm/src/lib.rs"]
    end

    subgraph "Core Engine"
        API["src/lib.rs (process_pdf_mem)"]
        Types["src/types.rs (PdfProcessResult)"]
    end

    JS --> NAPI
    PY --> PYO3
    WASM --> WB
    NAPI --> API
    PYO3 --> API
    WB --> API
    API --> Types
```
Sources: [Cargo.toml:27-33](), [napi/package.json:36-37](), [pyproject.toml:28-29]()

## Key Dependencies

| Dependency | Purpose |
|:---|:---|
| `lopdf` | PDF parsing and content stream access. Uses `rayon` for parallel page processing on native targets [Cargo.toml:52-53](). |
| `ttf-parser` | Extraction of character maps from Identity-H CID fonts [Cargo.toml:47-47](). |
| `unicode-normalization` | Handling ligatures and character normalization (NFKC) [Cargo.toml:44-44](). |
| `thiserror` | Structured error handling across the pipeline [Cargo.toml:36-36](). |
| `include_dir` | Bundling CJK CMaps for filesystem-less WASM environments [Cargo.toml:79-79](). |
| `oar-ocr` / `ort` | Local OCR inference via ONNX Runtime (optional) [Cargo.toml:66-67](). |

Sources: [Cargo.toml:31-80]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)
- [src/extractor/layout.rs](src/extractor/layout.rs)
- [src/extractor/mod.rs](src/extractor/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/markdown/mod.rs](src/markdown/mod.rs)

</details>



The `pdf-inspector` pipeline is designed for high-performance PDF classification and text extraction, specifically optimized for AI consumption. It follows a strictly decoupled four-stage pipeline: **Load**, **Detect**, **Extract**, and **Format**. By sharing a single document instance across these stages, the system avoids redundant I/O and parsing overhead [src/lib.rs:21-29]().

## High-Level Data Flow

The following diagram illustrates the transition from raw PDF bytes to structured Markdown, mapping system components to their respective modules and key functions.

### System Pipeline and Code Entities
```mermaid
graph TD
    subgraph "1. Load Stage"
        A["PDF Bytes / Path"] --> B["load_document_from_path()"]
        B --> C["lopdf::Document"]
    end

    subgraph "2. Detect Stage (src/detector.rs)"
        C --> D["detect_pdf_type()"]
        D --> E["PdfType (TextBased, Scanned, etc.)"]
        D --> F["PdfTypeResult.pages_needing_ocr"]
    end

    subgraph "3. Extract Stage (src/extractor/mod.rs)"
        C --> G["extract_positioned_text_from_doc()"]
        G --> H["content_stream::extract_page_text_items()"]
        H --> I["tounicode::FontCMaps"]
        G --> J["layout::detect_columns()"]
        J --> K["Vec<TextItem>"]
    end

    subgraph "4. Format Stage (src/markdown/mod.rs)"
        K --> L["to_markdown_from_items()"]
        L --> M["tables/ (Multi-strategy)"]
        L --> N["convert::to_markdown_from_lines()"]
        N --> O["Markdown String"]
    end

    E -.->|"ProcessMode::Full"| G
    K -.-> L
```
**Sources:** [src/lib.rs:47-60](), [src/detector.rs:93-107](), [src/extractor/mod.rs:160-166](), [src/markdown/mod.rs:133-159]()

---

## Stage 1: Load and Resource Management
The library uses `lopdf` for low-level object parsing. A key design decision is the "single load" principle: the `lopdf::Document` is parsed once and passed by reference to subsequent modules [src/lib.rs:21-29](). This is managed via `PdfOptions` which dictates the `ProcessMode` (DetectOnly, Analyze, or Full) and handles configuration like page filters and passwords [src/lib.rs:176-188]().

**Sources:** [src/lib.rs:164-202](), [src/process_mode.rs:3-11]()

---

## Stage 2: Detection and OCR Routing
The `detector.rs` module performs fast classification by sampling page content streams for text operators [src/detector.rs:1-5]().

*   **Smart Classification:** Identifies whether a PDF is `TextBased`, `Scanned`, `ImageBased`, or `Mixed` [src/detector.rs:13-23]().
*   **Scan Strategies:** Supports `EarlyExit` (fast), `Full` (accurate), or `Sample(N)` (balanced) strategies to determine how many pages are inspected [src/detector.rs:26-40]().
*   **OCR Routing:** Detects specific pages that lack decodable text and adds them to `pages_needing_ocr` with specific machine-readable reasons such as `scanned`, `no_text`, `vector_text`, or `suspected_garbled_text` [src/lib.rs:105-119](), [src/detector.rs:57-67]().
*   **Garbage Text Upgrade:** Automatically flags broken font encodings or replacement characters via `has_encoding_issues` so callers can fall back to OCR [src/lib.rs:155-158]().
*   **Confidence Scoring:** Returns a 0.0–1.0 score based on the ratio of text-heavy pages vs. image-heavy pages [src/detector.rs:53-54]().

**Sources:** [src/detector.rs:1-90](), [src/lib.rs:105-158]()

---

## Stage 3: Extraction Engine
The extraction engine converts raw PDF operators into positioned `TextItem` objects [src/types.rs:98-132]().

### Extraction Implementation Detail
```mermaid
graph LR
    subgraph "src/extractor/content_stream.rs"
        OP["Operator Stream"] --> TJ["Tj / TJ (Text)"]
        OP --> TM["Tm / Td (Matrices)"]
        OP --> RECT["re / f / S (Graphics)"]
    end

    subgraph "src/extractor/fonts.rs & src/tounicode.rs"
        TJ --> CMAP["FontCMaps"]
        CMAP --> UNI["Unicode String"]
        TJ --> WIDTH["FontWidthInfo"]
    end

    subgraph "src/extractor/layout.rs"
        UNI --> HIST["Horizontal Projection"]
        HIST --> COLS["detect_columns()"]
        RECT --> MASK["group_into_lines()"]
    end

    COLS --> FINAL["Vec<TextItem>"]
```
*   **Content Stream State Machine:** Processes operators like `Tj`, `TJ` for text and `Tm`, `Td` for positioning in `content_stream.rs`. It handles graphics state transformations to calculate absolute coordinates [src/extractor/mod.rs:24-25]().
*   **Font Handling:** Decodes `Identity-H` and `Type0` fonts using `ToUnicode` CMaps [src/tounicode.rs:1-30](). It supports Adobe Glyph List mapping for glyph names and external CJK CMaps [src/lib.rs:34-37]().
*   **Layout Analysis:** The `detect_columns` function uses horizontal projection histograms to find gutters and handle multi-column layouts [src/extractor/layout.rs:21-42](). It groups items into lines using adaptive thresholds to identify sidebars or overlapping text [src/extractor/layout.rs:35-40]().
*   **Underline/Strikeout Detection:** Since PDFs lack explicit underline flags, the system detects them geometrically by finding thin rectangles or lines drawn under or through text baselines [src/extractor/underline.rs:1-12]().

**Sources:** [src/extractor/mod.rs:1-150](), [src/extractor/layout.rs:1-160](), [src/tounicode.rs:1-30]()

---

## Stage 4: Markdown Generation & Table Detection
The final stage prioritizes semantic structure over visual fidelity, making it ideal for LLM ingestion.

### Three-Stage Table Detection
The system attempts multiple strategies to reconstruct table grids:
1.  **Rectangle-Based:** Uses Union-Find clustering on drawing operations (`PdfRect`) to find grid patterns in `src/tables/detect_rects.rs`.
2.  **Line-Based:** Constructs grids from explicit horizontal and vertical vector lines in `src/tables/detect_lines.rs`.
3.  **Heuristic:** Falls back to analyzing text alignment and whitespace gaps in `src/tables/detect_heuristic.rs` when no vector graphics are present.

### Tagged PDF & Markdown Conversion
*   **Structure Tree:** If the PDF contains a structure tree (`/StructTreeRoot`), the system uses it to identify semantic roles like headers, lists, and tables via `src/structure_tree.rs` [src/lib.rs:40-40]().
*   **Font Heuristics:** In untagged PDFs, the system detects headings (H1-H6) via font size ratios and identifies code blocks through monospace font detection [src/markdown/mod.rs:1-8]().
*   **Markdown Conversion:** The core logic assembles `TextItem` objects into a clean Markdown string using `to_markdown_from_lines`, handling lists, bold/italic formatting, and URL linking while suppressing artifacts like dot leaders or page numbers [src/markdown/mod.rs:17-27]().
*   **Chart Detection:** The `chart_regions_by_page` function identifies chart regions to avoid interleaving chart labels into the main prose flow [src/markdown/mod.rs:134-160]().
*   **Side-by-Side Layouts:** The `split_side_by_side` function detects significant X-position gaps to handle multi-column prose [src/markdown/mod.rs:174-180]().

**Sources:** [src/markdown/mod.rs:1-180](), [src/tables/mod.rs:1-30](), [src/structure_tree.rs:1-40](), [src/lib.rs:135-160]()

---

# Page: Core API and Processing Pipeline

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

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rust-api.md](docs/rust-api.md)
- [src/lib.rs](src/lib.rs)
- [src/process_mode.rs](src/process_mode.rs)
- [src/vision/mod.rs](src/vision/mod.rs)

</details>



The `pdf-inspector` library provides a high-level API for classifying PDFs, extracting structured text with positional metadata, and generating AI-optimized Markdown. The API is designed to be efficient by sharing a single document handle across detection and extraction phases, utilizing a robust internal pipeline to handle complex layouts and broken font encodings.

## Core Processing Functions

The library provides several entry points depending on whether the source is a file path or a memory buffer.

### Full Pipeline Entry Points
These functions execute the complete pipeline: **Load → Detect → Extract → Format**.

| Function | Description |
| :--- | :--- |
| `process_pdf` | Full processing from a file path with default options. [src/lib.rs:252-254]() |
| `process_pdf_mem` | Full processing from a `&[u8]` buffer with default options. [src/lib.rs:280-282]() |
| `process_pdf_with_options` | The primary entry point for file paths allowing customization of `ProcessMode` and `DetectionConfig`. [src/lib.rs:266-277]() |
| `process_pdf_mem_with_options` | The primary entry point for buffers allowing full customization. [src/lib.rs:294-305]() |

### Specialized Extraction Functions
For callers who do not require the full Markdown pipeline or need specific regions, these functions provide raw text, positional data, or per-page analysis.

| Function | Description |
| :--- | :--- |
| `extract_text` | Returns a plain `String` of all text in the PDF. [src/lib.rs:51-54]() |
| `extract_text_with_positions` | Returns a `Vec<TextItem>` containing coordinates, font info, and style metadata. [src/lib.rs:51-54]() |
| `detect_pdf` | Fast metadata-only detection (no text extraction). [src/lib.rs:260-262]() |
| `classify_pdf_mem` | Specialized classification for memory buffers. [src/lib.rs:290-292]() |
| `extract_pages_markdown_mem` | Extracts Markdown on a per-page basis from a buffer, returning `PageMarkdownResult`. [src/lib.rs:335-345]() |
| `extract_text_in_regions_mem` | Extracts text from specific rectangular coordinates on specified pages. [src/lib.rs:369-378]() |
| `extract_tables_in_regions_mem` | Extracts table data (as Markdown) from specific regions. [src/lib.rs:400-409]() |

### API Data Flow and Entity Mapping
The following diagram maps the high-level API functions to their internal processing logic and the resulting data structures.

**API Entity Map**
```mermaid
graph TD
    subgraph "Public API Entry Points (src/lib.rs)"
        P_FILE["process_pdf(path)"]
        P_MEM["process_pdf_mem(buffer)"]
        P_OPT["process_pdf_with_options(path, options)"]
        C_MEM["classify_pdf_mem(buffer)"]
    end

    subgraph "Core Orchestration (src/lib.rs)"
        VALIDATE["validate_pdf_file"]
        LOAD["load_document_from_path"]
        PROC_DOC["process_document"]
    end

    subgraph "Processing Modes (ProcessMode)"
        MODE_DET["ProcessMode::DetectOnly"]
        MODE_ANL["ProcessMode::Analyze"]
        MODE_FULL["ProcessMode::Full"]
    end

    subgraph "Output Structure (src/lib.rs)"
        RESULT["PdfProcessResult"]
        RESULT --> TYPE["pdf_type: PdfType"]
        RESULT --> MD["markdown: Option<String>"]
        RESULT --> LAYOUT["layout: LayoutComplexity"]
    end

    P_FILE --> VALIDATE
    P_MEM --> PROC_DOC
    P_OPT --> VALIDATE
    C_MEM --> PROC_DOC
    VALIDATE --> LOAD
    LOAD --> PROC_DOC
    
    PROC_DOC --> MODE_DET
    PROC_DOC --> MODE_ANL
    PROC_DOC --> MODE_FULL
    
    MODE_DET --> RESULT
    MODE_ANL --> RESULT
    MODE_FULL --> RESULT
```
**Sources:** [src/lib.rs:252-305](), [src/process_mode.rs:1-11]()

---

## Configuration Types

### PdfOptions
The `PdfOptions` struct uses a builder pattern to configure the pipeline. [src/lib.rs:176-188]()

- **`mode`**: Controls how far the pipeline runs. Default is `ProcessMode::Full`. [src/lib.rs:178-178]()
- **`detection`**: A `DetectionConfig` instance to tune OCR detection heuristics. [src/lib.rs:180-180]()
- **`markdown`**: `MarkdownOptions` to control formatting (e.g., page numbers, compact mode). [src/lib.rs:182-182]()
- **`page_filter`**: An optional `HashSet<u32>` of 1-indexed pages to process. [src/lib.rs:184-184]()
- **`password`**: Optional password for encrypted PDFs. [src/lib.rs:187-187]()

### ProcessMode
Determines the depth of analysis to optimize for speed vs. detail. [src/process_mode.rs:3-11]()

| Variant | Description |
| :--- | :--- |
| `DetectOnly` | Classification only. Skips text extraction entirely. |
| `Analyze` | Detects type and extracts text to compute `LayoutComplexity`, but skips Markdown generation. |
| `Full` | Complete pipeline including table detection and Markdown formatting. |

### DetectionConfig
Controls the `ScanStrategy` and thresholds for identifying "garbage" text or scanned pages. [src/detector/mod.rs:56-72]()

- **`strategy`**: Can be `EarlyExit` (stops at first scanned page), `Full` (scans all pages), or `Sample(n)` (scans every Nth page). [src/detector/mod.rs:28-39]()
- **`thresholds`**: Tuning parameters for font decodability and OCR routing.

**Sources:** [src/lib.rs:176-202](), [src/process_mode.rs:1-11](), [src/detector/mod.rs:28-72]()

---

## Result Types

### PdfProcessResult
The primary return type for full processing. [src/lib.rs:136-158]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `pdf_type` | `PdfType` | The classification (TextBased, Scanned, etc). |
| `markdown` | `Option<String>` | The generated Markdown (None if mode != Full). |
| `page_count` | `u32` | Total pages in document. |
| `confidence` | `f32` | Detection confidence (0.0 to 1.0). |
| `layout` | `LayoutComplexity` | Flags for `is_complex`, `pages_with_tables`, etc. |
| `has_encoding_issues` | `bool` | True if garbled text/replacement characters were found. |
| `pages_needing_ocr` | `Vec<u32>` | 1-indexed list of pages requiring OCR. |
| `ocr_reasons_by_page`| `Vec<PageOcrReasons>` | Machine-readable reasons per page (e.g., `vector_text`). |

### PdfType
The classification of the PDF based on content analysis. [src/detector/mod.rs:42-53]()

- **`TextBased`**: Contains valid, decodable text streams.
- **`Scanned`**: Contains images with no underlying text.
- **`ImageBased`**: Primarily images, even if some metadata exists.
- **`Mixed`**: Some pages are text-based, others are scanned.

### TextItem
Represents a single block of text with spatial and stylistic metadata. [src/types.rs:98-132]()

| Field | Description |
| :--- | :--- |
| `text` | The UTF-8 string content. [src/types.rs:100-100]() |
| `x`, `y` | The bottom-left coordinates of the text (PDF space). [src/types.rs:102-104]() |
| `width`, `height` | Dimensions of the text block. [src/types.rs:105-108]() |
| `font_size` | Calculated size in points. [src/types.rs:112-112]() |
| `is_bold` / `is_italic` | Style flags derived from font metadata. [src/types.rs:115-118]() |
| `mcid` | Marked Content ID for Tagged PDF correlation. [src/types.rs:131-131]() |

---

## Internal Logic and Routing
The `process_document` function in `src/lib.rs` acts as the central router, deciding which modules to invoke based on the `ProcessMode`.

**Processing Pipeline Flow**
```mermaid
flowchart TD
    START(["process_document"]) --> LOAD_DOC["lopdf::Document"]
    LOAD_DOC --> DETECT["detector::detect_pdf_type"]
    
    DETECT --> MODE_CHECK{ProcessMode?}
    
    MODE_CHECK -- "DetectOnly" --> FINISH
    
    MODE_CHECK -- "Analyze | Full" --> EXTRACT["extractor::extract_text_with_positions"]
    EXTRACT --> LAYOUT["markdown::analyze_layout"]
    
    LAYOUT --> MODE_CHECK_2{ProcessMode == Full?}
    MODE_CHECK_2 -- "No" --> FINISH
    MODE_CHECK_2 -- "Yes" --> TABLE_DET["tables::detect_tables"]
    TABLE_DET --> MD_GEN["markdown::to_markdown"]
    MD_GEN --> FINISH
    
    FINISH(["Return PdfProcessResult"])
```
**Sources:** [src/lib.rs:434-565](), [src/process_mode.rs:1-11](), [src/types.rs:67-74]()

---

# Page: PDF Classification and Detection

# PDF Classification and Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)
- [src/lib.rs](src/lib.rs)

</details>



The `detector` module is responsible for identifying the nature of a PDF document before heavy processing begins. It determines if a file contains extractable text, consists of scanned images, or is a "Mixed" document requiring selective OCR. This classification allows the pipeline to route pages to the appropriate extraction engine or return early if a document is unprocessable without OCR.

### Overview of detect_pdf_type

The primary entry point for classification is `detect_pdf_type` [src/detector.rs:93-95](), which uses a `DetectionConfig` [src/detector.rs:71-78]() to control the scanning behavior. Unlike extraction, which parses every operator, the detector samples content streams to find specific text-showing operators (`Tj` and `TJ`) [src/detector.rs:3-5]().

#### Data Flow: Detection Pipeline
The following diagram illustrates how a document moves from a raw file/buffer through the classification logic.

**Detection Pipeline Flow**
```mermaid
graph TD
    A["File / Buffer"] --> B["lopdf::Document::load_metadata"]
    B --> C["lopdf::Document::load (Filtered)"]
    C --> D["detector::detect_from_document"]
    D --> E["Phase 1: Sampling & Content Analysis"]
    E --> F["Phase 2: Font Decodability Check"]
    F --> G["Phase 3: Classification & OCR Mapping"]
    G --> H["PdfTypeResult"]
```
**Sources:** [src/detector.rs:93-124](), [src/detector.rs:184-188]()

---

### The Three-Phase Detection Pipeline

The `detect_from_document` [src/detector.rs:184-188]() function executes a multi-stage analysis to ensure high confidence in its classification.

#### Phase 1: Content Sampling
The detector selects pages based on a `ScanStrategy` [src/detector.rs:27-40](). For each sampled page, the detector inspects the PDF content stream for:
- **Text Operators:** Counts occurrences of `Tj` and `TJ` [src/detector.rs:15-16]().
- **Images:** Identifies image-heavy pages or pages consisting solely of rasters [src/detector.rs:17-20]().
- **Vector Graphics:** Detects paths that might represent "outlined" text (text converted to shapes) [src/lib.rs:117-120]().

#### Phase 2: Font Decodability
A page might have `Tj` operators but still be "garbage" if the font encodings are broken. The detector performs a light-weight check on fonts used in the sampled pages to see if they provide a valid `ToUnicode` map or standard encoding. This helps populate the `has_encoding_issues` flag in the final `PdfProcessResult` [src/lib.rs:156-159]() and the `suspected_garbled_text` reason [src/lib.rs:106-108]().

#### Phase 3: Classification & OCR Mapping
The final phase aggregates page-level statistics into a document-level `PdfType` [src/detector.rs:13-23](). It populates `pages_needing_ocr` [src/detector.rs:60-62](), which is a 1-indexed list of pages that either contain no text operators or contain text that is determined to be undecodable.

**Sources:** [src/detector.rs:184-206](), [src/detector.rs:44-67](), [src/lib.rs:126-160]()

---

### Scan Strategies and Configuration

Users can tune the balance between speed and accuracy using `ScanStrategy`.

| Strategy | Description | Best Use Case |
| :--- | :--- | :--- |
| `EarlyExit` | Scans all pages but stops on the first non-text page [src/detector.rs:28-30](). | Fast routing for known-good text PDFs. |
| `Full` | Scans every page in the document without early exit [src/detector.rs:31-33](). | Maximum accuracy for `Mixed` classification. |
| `Sample(n)` | Distributes `n` samples across the doc (first, last, middle) [src/detector.rs:34-36](). | Large documents where speed matters more than precision. |
| `Pages(Vec<u32>)` | Scans specific 1-indexed page numbers [src/detector.rs:37-39](). | Caller-defined interest areas. |

**Default Configuration:**
The `DetectionConfig::default()` [src/detector.rs:80-90]() uses `ScanStrategy::Sample(8)` with a `text_page_ratio_threshold` of `0.6` and a `min_text_ops_per_page` of `3`. This means if 60% of sampled pages have at least 3 text operators, the document is classified as `TextBased`.

**Sources:** [src/detector.rs:27-40](), [src/detector.rs:71-90]()

---

### Classification Results

The output of the detector is a `PdfTypeResult` [src/detector.rs:44-67]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `pdf_type` | `PdfType` | `TextBased`, `Scanned`, `ImageBased`, or `Mixed` [src/detector.rs:13-23](). |
| `confidence` | `f32` | 0.0 to 1.0 score based on operator density [src/detector.rs:53-54](). |
| `ocr_recommended` | `bool` | True if images provide essential context (e.g., templates) [src/detector.rs:57-59](). |
| `pages_needing_ocr`| `Vec<u32>` | 1-indexed list of pages that failed text detection [src/detector.rs:60-62](). |
| `ocr_reasons_by_page`| `BTreeMap<u32, Vec<String>>` | Per-page machine-readable reason codes for OCR [src/detector.rs:63-66](). |

**Sources:** [src/detector.rs:13-23](), [src/detector.rs:44-67]()

---

### Edge Case Handling

The detector includes specific heuristics for common PDF "pathologies":

1.  **Vector-Outlined Text:** Some PDFs convert text to vector paths (lines/curves) to prevent extraction. The detector flags these with `OCR_REASON_VECTOR_TEXT` [src/lib.rs:118-120]().
2.  **Template Images:** Documents like forms or invoices often have a large background image with a few text overlays. The detector identifies these and sets `ocr_recommended` to `true` [src/detector.rs:57-59]().
3.  **Newspaper Layouts:** Complex multi-column layouts are flagged during the `Analyze` phase to inform the extractor that simple top-to-bottom reading order will fail. This is reflected in `layout.pages_with_columns` [src/lib.rs:154-155]().
4.  **Malformed Page Counts:** For PDFs that cannot be fully parsed by `lopdf`, the detector provides `estimate_page_count_from_bytes` [src/detector.rs:131-156](), which scans raw bytes for `/Type /Page` markers as a low-confidence fallback.

**Sources:** [src/detector.rs:131-156](), [src/lib.rs:154-155](), [src/detector.rs:57-59]()

---

### Code Entity Mapping

The following diagrams map the logical detection phases to the internal Rust entities.

**Entity Mapping: Detection Logic**
```mermaid
graph LR
    subgraph "Public API (src/lib.rs)"
        A["detect_pdf_type"] -- "uses" --> B["DetectionConfig"]
    end

    subgraph "Internal Logic (src/detector.rs)"
        C["detect_from_document"] -- "processes" --> D["ScanStrategy"]
        D -- "iterates" --> E["lopdf::Document::get_pages"]
        E -- "analyzes" --> F["PdfType"]
    end

    subgraph "Output"
        F --> G["PdfTypeResult"]
    end
```

**Entity Mapping: Result Structure**
```mermaid
classDiagram
    class PdfTypeResult {
        +PdfType pdf_type
        +u32 page_count
        +f32 confidence
        +bool ocr_recommended
        +Vec~u32~ pages_needing_ocr
        +BTreeMap~u32_Vec_String~~ ocr_reasons_by_page
    }
    class PdfType {
        <<enumeration>>
        TextBased
        Scanned
        ImageBased
        Mixed
    }
    class DetectionConfig {
        +ScanStrategy strategy
        +u32 min_text_ops_per_page
        +f32 text_page_ratio_threshold
    }
    PdfTypeResult --> PdfType
    DetectionConfig --> ScanStrategy
```

**Sources:** [src/detector.rs:13-23](), [src/detector.rs:44-67](), [src/detector.rs:71-78](), [src/detector.rs:93-124]()

---

# Page: Quality Signals and OCR Routing

# Quality Signals and OCR Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)
- [src/lib.rs](src/lib.rs)
- [src/text_quality.rs](src/text_quality.rs)

</details>



This page details the heuristics and logic used by `pdf-inspector` to evaluate the quality of extracted text and determine whether specific pages—or the entire document—should be routed to an OCR (Optical Character Recognition) engine.

## Overview of Quality Analysis

The system performs a multi-phase analysis to identify "garbage" text that results from broken font encodings, missing ToUnicode maps, or malformed PDF content streams. When the quality falls below a configurable threshold, the system flags the content as needing OCR to ensure reliable data extraction.

### Core Quality Metrics
- **Font Decodability**: Presence of valid `ToUnicode` maps or standard encodings.
- **Content Density**: Ratio of text operators to image/vector operations.
- **Encoding Integrity**: Detection of mojibake, CID garbage, and replacement characters (`\u{FFFD}`).
- **Statistical Distribution**: Analyzing letter frequency against natural language profiles to detect substitution-cipher garbling.

---

## The Detection Pipeline

The detection logic is orchestrated primarily in `src/detector.rs`. It operates in two main phases: sampling and detailed per-page analysis.

### System Flow: Detection to Routing

This diagram shows how the `detector` module interacts with the `extractor` and `text_quality` modules to generate quality signals.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["PDF Document"]
        Decision["OCR Routing Decision"]
    end

    subgraph "Code Entity Space"
        D_API["detect_pdf_type_with_config() in src/detector.rs"]
        D_CORE["detect_from_document() in src/detector.rs"]
        T_QUAL["text_quality.rs"]
        UPGRADE["Mixed-to-Scanned Upgrade Logic"]
    end

    subgraph "Quality Signal Entities"
        CS_PARSER["content_stream::analyze_page_content()"]
        CMAP_CHECK["tounicode::CMapDecisionCache"]
        GARBAGE_STATS["CipherGarbleStats struct"]
        RESULT["PdfTypeResult struct"]
    end

    Input --> D_API
    D_API --> D_CORE
    D_CORE --> CS_PARSER
    D_CORE --> CMAP_CHECK
    D_CORE --> T_QUAL
    T_QUAL --> GARBAGE_STATS
    
    D_CORE --> UPGRADE
    UPGRADE --> RESULT
    RESULT --> Decision
```

**Sources:** [src/detector.rs:93-107](), [src/detector.rs:184-210](), [src/text_quality.rs:1-25]()

---

## Garbage Text Detection Heuristics

`pdf-inspector` employs several heuristics in `src/text_quality.rs` to identify when extracted text is technically "present" but semantically useless. These signals are collected both at the page-wide markdown level and the individual `TextItem` level.

### 1. CID Garbage and Replacement Runs
When a PDF uses CID-keyed fonts without a proper `ToUnicode` map, the resulting text often appears as random characters or private use area (PUA) codes.
- **Signal**: Any occurrence of `\u{FFFD}` (replacement character) triggers an encoding issue flag [src/text_quality.rs:42-44]().
- **PUA/Control**: The system specifically looks for clusters of Private Use Area or C1-control characters which indicate CID passthrough failures [src/text_quality.rs:18-20]().

### 2. Dollar-as-Space Heuristic
Some legacy PDF generators use the `$` character as a word separator due to broken CMaps.
- **Detection**: Triggered if more than 50% of `$` characters are between letters, or if there are more than 20 "letter-dollar-letter" occurrences [src/text_quality.rs:35-39]().
- **Implementation**: Handled by `has_dollar_as_space_pattern` [src/text_quality.rs:57-76]().

### 3. Substitution-Cipher Statistics
Broken ToUnicode maps sometimes shift characters by a constant offset (e.g., "Hello" becomes "Ifmmp"). This text is 100% printable ASCII but garbled.
- **Mechanism**: `CipherGarbleStats` calculates the **cosine similarity** between the observed letter histogram and standard `ENGLISH_LETTER_FREQ` [src/text_quality.rs:82-85](), [src/text_quality.rs:142-160]().
- **Result**: If the distribution shape is correct but the letters are wrong (high sorted similarity but low raw similarity), it is flagged as garbled [src/text_quality.rs:54-55]().

### 4. Sparse Extraction in Mixed PDFs
In `PdfType::Mixed` documents, a page might contain a few text operators (e.g., a watermark) but the primary content is an image.
- **Threshold**: `DetectionConfig.min_text_ops_per_page` (default: 3) [src/detector.rs:86-86]().
- **Routing**: Pages below this threshold are added to `pages_needing_ocr` with the reason `no_text` or `scanned` [src/detector.rs:63-65]().

---

## Mixed-to-Scanned Upgrade Logic

A critical feature is the ability to "upgrade" a classification from `Mixed` to `Scanned` if the text found is predominantly garbage or insufficient.

| Input State | Condition | Resulting `PdfType` |
| :--- | :--- | :--- |
| `Mixed` | `pages_with_text` / `pages_sampled` < `text_page_ratio_threshold` | `Scanned` |
| `TextBased` | `has_encoding_issues == true` | `TextBased` (with `OCR_REASON_SUSPECTED_GARBLED_TEXT`) |
| `Any` | No `Tj` or `TJ` operators found | `Scanned` |

**Sources:** [src/detector.rs:14-23](), [src/detector.rs:77-80](), [src/lib.rs:105-107]()

---

## OCR Routing Logic

The `PdfTypeResult` and `PdfProcessResult` structs provide the necessary fields for a caller to decide how to route the document. The routing decision is based on specific reason codes.

### Logic Flow for Routing

```mermaid
flowchart TD
    START["PdfProcessResult from src/lib.rs"] --> TYPE_CHECK{"PdfType?"}
    
    TYPE_CHECK -- "Scanned / ImageBased" --> OCR_ALL["Route ALL pages to OCR"]
    TYPE_CHECK -- "TextBased" --> ENCODING_CHECK{"has_encoding_issues?"}
    TYPE_CHECK -- "Mixed" --> PAGE_MAP["Check pages_needing_ocr Vec"]

    ENCODING_CHECK -- "Yes" --> OCR_WARN["Reason: suspected_garbled_text"]
    ENCODING_CHECK -- "No" --> FAST_EXTRACT["Fast Extraction (No OCR)"]

    PAGE_MAP -- "Page in List" --> OCR_PAGE["Check ocr_reasons_by_page"]
    PAGE_MAP -- "Page not in List" --> FAST_PAGE["Fast Extract specific page"]
```

### Key Data Structures and Constants
- **`OCR_REASON_SUSPECTED_GARBLED_TEXT`**: Used when heuristics like `CipherGarbleStats` or `dollar-as-space` fail [src/lib.rs:107-108]().
- **`OCR_REASON_SCANNED`**: Used when a page is a full-page raster with no text layer [src/lib.rs:111-112]().
- **`OCR_REASON_NO_TEXT`**: Used for blank pages or unreachable content [src/lib.rs:115-116]().
- **`OCR_REASON_VECTOR_TEXT`**: Used when text is drawn as paths/vector outlines [src/lib.rs:119-120]().
- **`pages_needing_ocr`**: A `Vec<u32>` of 1-indexed page numbers [src/lib.rs:146-147]().
- **`ocr_reasons_by_page`**: A map of page numbers to specific machine-readable reasons [src/lib.rs:148-149]().

**Sources:** [src/lib.rs:105-119](), [src/detector.rs:44-67]()

---

## Configuration Impact on Quality

The `DetectionConfig` allows tuning the sensitivity of the quality signals.

| Field | Impact | Default |
| :--- | :--- | :--- |
| `strategy` | Determines how many pages are sampled to form the quality baseline via `ScanStrategy`. | `ScanStrategy::Sample(8)` |
| `min_text_ops_per_page` | Minimum number of `Tj`/`TJ` operators required to consider a page "TextBased". | `3` |
| `text_page_ratio_threshold` | The ratio of "good" text pages required to avoid a `Scanned` upgrade. | `0.6` |

**Sources:** [src/detector.rs:70-90](), [src/lib.rs:176-188]()

---

# Page: Text Extraction Engine

# Text Extraction Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/layout.rs](src/extractor/layout.rs)
- [src/extractor/mod.rs](src/extractor/mod.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)

</details>



The **Text Extraction Engine** is the subsystem responsible for transforming raw PDF content streams into a structured set of `TextItem` objects. Unlike simple text extractors that only recover characters, this engine preserves precise geometric coordinates, font metadata (size, weight, style), and structural markers (Marked Content) required for downstream layout analysis and Markdown generation.

The extraction process is orchestrated by `src/extractor/mod.rs`, which manages the per-page execution of the content stream parser and integrates results from font decoding, XObject processing, and link extraction [src/extractor/mod.rs:160-187]().

## Pipeline Overview

The engine operates in a multi-stage pipeline for each page:

1.  **Resource Loading**: Retrieves page-level resources including Fonts, XObjects, and Annotations [src/extractor/content_stream.rs:174-188]().
2.  **Stream Parsing**: Executes the PDF operator state machine to track the Graphics State (CTM) and Text Matrix (Tm) [src/extractor/content_stream.rs:1-4]().
3.  **Character Mapping**: Resolves raw bytes into Unicode characters using ToUnicode CMaps, Encoding arrays, or fallback glyph name tables [src/extractor/content_stream.rs:177-182]().
4.  **Geometric Projection**: Calculates the bounding box for every character and string based on font metrics and current transformation matrices [src/extractor/content_stream.rs:90-120]().
5.  **Layout Assembly**: Groups individual items into lines and columns based on spatial proximity and reading order heuristics [src/extractor/mod.rs:31-40]().

### From Content Stream to TextItem

The following diagram illustrates how PDF operators are translated into the internal `TextItem` representation within the engine's primary extraction loop.

**Diagram: Content Stream Translation**
```mermaid
graph TD
    subgraph "PDF_Content_Stream"
        OP_BT["BT (Begin Text)"]
        OP_Tf["/F1 12 Tf (Set Font)"]
        OP_Tm["1 0 0 1 x y Tm (Matrix)"]
        OP_Tj["(Hello) Tj (Show Text)"]
        OP_ET["ET (End Text)"]
    end

    subgraph "Code_Entity_Space (src/extractor/content_stream.rs)"
        Parser["extract_page_text_items()"]
        State["GraphicsState / TextMatrix"]
        ItemBuilder["TextItem Constructor"]
    end

    OP_BT --> Parser
    OP_Tf --> State
    OP_Tm --> State
    OP_Tj --> ItemBuilder
    State --> ItemBuilder

    subgraph "Output_Entity (src/types.rs)"
        TI["TextItem { text: 'Hello', x, y, width, height, font_size, ... }"]
    end

    ItemBuilder --> TI
```
**Sources:** [src/extractor/content_stream.rs:145-180](), [src/types.rs:60-100]()

---

## Subsystem Details

### [Content Stream Parser](#3.1)
The core state machine located in `content_stream.rs`. It processes PDF operators (like `Tj`, `TJ`, `cm`, `Tm`) to maintain the current transformation matrix (CTM). It handles coordinate normalization for rotated pages and utilizes `decode_content_bounded` to enforce a safety cap of 1,000,000 operations, preventing CPU exhaustion from malicious or malformed streams [src/extractor/content_decode.rs:11-29]().
*   **Key File:** [src/extractor/content_stream.rs:1-180]()

### [Font Handling and Character Mapping](#3.2)
Translates the bytes found in text operators into searchable Unicode. This involves a complex hierarchy of lookups: `ToUnicode` streams, `Encoding` differences, and `CMap` files for CID fonts. It also calculates string widths using font metrics via `build_font_widths` for accurate layout [src/extractor/content_stream.rs:181-185]().
*   **Key File:** [src/extractor/fonts.rs:1-100]()

### [Layout Analysis and Reading Order](#3.3)
Once `TextItem` objects are extracted, they are unordered. This subsystem uses horizontal projection histograms to detect columns via `detect_columns` [src/extractor/layout.rs:21-25]() and groups items into logical lines via `group_into_lines` [src/extractor/layout.rs:40-40](). It identifies "newspaper" vs. "tabular" layouts via `is_newspaper_layout` [src/extractor/layout.rs:38-38]() and handles Right-to-Left (RTL) text direction via `is_rtl_text` [src/extractor/mod.rs:15-15]().
*   **Key File:** [src/extractor/layout.rs:1-150]()

### [XObjects, Links, and Form Fields](#3.4)
PDFs often embed content in reusable blocks called Form XObjects. This module recursively parses these streams via `extract_form_xobject_text`, governed by a `FormWalkBudget` to prevent infinite recursion and excessive resource consumption [src/extractor/xobjects.rs:32-87](). It also extracts interactive elements like hyperlinks and PDF Form fields via `extract_page_links` and `extract_form_fields` [src/extractor/mod.rs:25-26]().
*   **Key File:** [src/extractor/xobjects.rs:1-92](), [src/extractor/links.rs:1-60]()

---

## Extraction Orchestration

The `extract_positioned_text_from_doc` function serves as the primary internal entry point for the engine, coordinating the various subsystems to produce a `PageExtraction` result.

**Diagram: Extraction Logic Flow**
```mermaid
flowchart LR
    Doc["lopdf::Document"] --> Load["extract_positioned_text_from_doc"]
    Load --> CS["extract_page_text_items"]
    
    subgraph "Resource_Resolution"
        CS --> Fonts["fonts.rs (Encoding/Widths)"]
        CS --> XObj["xobjects.rs (Form XObjects)"]
    end
    
    CS --> Items["Vec<TextItem>"]
    Items --> Layout["layout.rs (Column/Line Detection)"]
    Layout --> Final["PageExtraction Result"]
```
**Sources:** [src/extractor/mod.rs:160-166](), [src/extractor/content_stream.rs:145-153]()

### Key Data Structures

| Type | Description | Location |
| :--- | :--- | :--- |
| `TextItem` | A single string of text with bounding box and font metadata. | [src/types.rs:60-100]() |
| `PageExtraction` | A container for all items, rects, and lines found on a page. | [src/types.rs:135-145]() |
| `FormWalkBudget` | Tracks and limits nested Form XObject expansions (invocations and operations). | [src/extractor/xobjects.rs:32-38]() |

**Sources:** [src/extractor/mod.rs:1-42](), [src/extractor/content_stream.rs:1-180](), [src/extractor/xobjects.rs:1-92](), [src/types.rs:60-145]()

---

# Page: Content Stream Parser

# Content Stream Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractor/content_decode.rs](src/extractor/content_decode.rs)
- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)

</details>



The Content Stream Parser is the core engine responsible for translating raw PDF content stream instructions into positioned geometric and text entities. It implements a robust state machine that tracks the PDF graphics state, handles complex text matrix transformations, and extracts structural metadata like Marked Content IDs (MCIDs).

## Overview and State Management

The parser operates by iterating over a sequence of PDF operators decoded from a page's content stream [src/extractor/content_stream.rs:215-219](). To ensure system stability against malicious or pathological PDFs (e.g., infinite loops in recursive XObjects or massive streams of null operations), the parser enforces a safety cap of **1,000,000 operations** per page or Form XObject [src/extractor/content_stream.rs:222-225](), [src/extractor/content_decode.rs:13-22]().

### The Graphics State Machine
The parser maintains several transformation matrices to calculate the final device-independent coordinates of every item:
*   **CTM (Current Transformation Matrix):** Handles page-level scaling, rotation, and translation [src/extractor/content_stream.rs:242-247]().
*   **Text Matrix ($T_m$):** Defines the origin and orientation of a text object [src/extractor/content_stream.rs:250-252]().
*   **Text Line Matrix ($T_{lm}$):** Tracks the start of the current line of text, updated by move-line operators [src/extractor/content_stream.rs:253-255]().

### Coordinate Normalization
PDFs often use a `Rotate` entry in the page dictionary (e.g., 90, 180, 270 degrees). The parser detects this and applies a normalization matrix to the initial CTM so that all extracted `TextItem` coordinates are relative to a standard top-left orientation regardless of the physical page rotation [src/extractor/content_stream.rs:227-240]().

Sources: [src/extractor/content_stream.rs:215-255](), [src/extractor/content_decode.rs:13-22](), [src/extractor/content_stream.rs:227-240]()

## Text Extraction Operators

The parser handles text through a set of specific operators that manipulate the text state and emit character data.

| Operator | Description | Implementation Detail |
| :--- | :--- | :--- |
| `BT` / `ET` | Begin/End Text Object | Resets the text and line matrices to identity [src/extractor/content_stream.rs:408-413](). |
| `Tj` | Show Text | Processes a string operand using the current font and CTM [src/extractor/content_stream.rs:482-498](). |
| `TJ` | Show Text (with kerning) | Iterates through an array of strings and numerical offsets (kerning/spacing) [src/extractor/content_stream.rs:499-536](). |
| `Td` / `TD` | Move Text Position | Displaces the text matrix by $(tx, ty)$ [src/extractor/content_stream.rs:424-443](). |
| `Tm` | Set Text Matrix | Directly sets the 6-element text transformation matrix [src/extractor/content_stream.rs:444-460](). |
| `Tf` | Set Font | Updates the current font resource and font size in the graphics state [src/extractor/content_stream.rs:414-423](). |
| `Tr` | Set Rendering Mode | Detects "Invisible Text" when `Tr` is set to `3` [src/extractor/content_stream.rs:472-481](). |
| `Ts` | Text Rise | Displaces the glyph origin by $(0, rise)$ without advancing the text matrix [src/extractor/content_stream.rs:121-138](). |

### Text Rendering and Visibility
When the `Tr` operator is set to `3` (Invisible), the text is still parsed but flagged [src/extractor/content_stream.rs:472-481](). Depending on the `include_invisible` configuration, these items may be discarded to prevent "SEO-stuffing" or hidden text from polluting the Markdown output [src/extractor/content_stream.rs:150](). This is also used for Mixed/template PDFs where the OCR text layer is intentionally invisible.

Sources: [src/extractor/content_stream.rs:408-536](), [src/extractor/content_stream.rs:121-138](), [src/extractor/content_stream.rs:150]()

## Path Construction and Painting

Beyond text, the parser tracks vector graphics to assist in table detection and layout analysis. It uses a "path state" to accumulate line segments and rectangles.

*   **Path Construction:** Operators like `m` (moveto), `l` (lineto), and `re` (rectangle) define the geometry [src/extractor/content_stream.rs:295-343]().
*   **Path Painting:** Operators like `S` (stroke), `s` (close and stroke), and `f`/`F` (fill) commit the pending path to the `PageExtraction` result [src/extractor/content_stream.rs:349-397]().
*   **Rectangle Extraction:** The `re` operator specifically populates `PdfRect` objects, which are critical for the rectangle-based table detection strategy [src/extractor/content_stream.rs:323-337]().

### Path Processing Logic
```mermaid
graph TD
    Op_m["m (moveto)"] --> SetStart["Update path_current & path_subpath_start"]
    Op_l["l (lineto)"] --> AddLine["Push to pending_lines"]
    Op_re["re (rect)"] --> AddRect["Push to fill_rects & pending_subpaths"]
    Op_S["S (stroke)"] --> CommitLines["Move pending_lines to lines (PdfLine)"]
    Op_f["f (fill)"] --> CommitRects["Move fill_rects to rects (PdfRect)"]
    
    subgraph "GraphicsState"
    CTM["Current Transformation Matrix"]
    end
    
    AddLine --> CTM
    AddRect --> CTM
```
Sources: [src/extractor/content_stream.rs:295-397](), [src/extractor/content_stream.rs:90-95]()

## Marked Content and Structure

For Tagged PDFs, the parser tracks **Marked Content** operators. This allows the extractor to map raw text items to the logical structure tree (e.g., identifying a string as part of a `Table` or `Heading`).

*   **BMC / BDC:** "Begin Marked Content". If the operator is `BDC` and contains an `/MCID` key, the parser pushes this ID onto a `marked_content_stack` [src/extractor/content_stream.rs:569-594]().
*   **EMC:** "End Marked Content". Pops the last ID from the stack [src/extractor/content_stream.rs:595-598]().
*   **ActualText:** The parser looks for `/ActualText` in the property list of a `BDC` operator. If present, it overrides the subsequent text content, which is essential for handling complex ligatures or "OCR-overlaid" text [src/extractor/content_stream.rs:578-590]().

The resulting `TextItem` stores the current `mcid` from the top of the stack, enabling later association with semantic roles [src/extractor/content_stream.rs:559-564]().

Sources: [src/extractor/content_stream.rs:569-598](), [src/extractor/content_stream.rs:559-564]()

## XObject Handling

The parser recursively processes **Form XObjects**—reusable content blocks that can contain their own text and graphics [src/extractor/xobjects.rs:183-192]().

1.  When a `Do` operator is encountered, the parser checks the resource dictionary for the XObject type [src/extractor/content_stream.rs:541-557]().
2.  If it is a **Form XObject**, `extract_form_xobject_text` is called [src/extractor/xobjects.rs:183-192]().
3.  **Recursion Safety:** The parser maintains a depth limit `MAX_FORM_XOBJECT_DEPTH` (5) and a global invocation cap `MAX_FORM_XOBJECT_INVOCATIONS` (10,000) to prevent stack overflow or DoS via circular/complex references [src/extractor/xobjects.rs:17-22]().
4.  **Work Budget:** A `FormWalkBudget` tracks total operations across all nested forms, capped at **1,000,000** to match page-level limits [src/extractor/xobjects.rs:24-38]().
5.  **Resource Scoping:** Each Form XObject has its own `Resources` dictionary. The parser correctly shadows font names and resource mappings within the XObject's scope [src/extractor/xobjects.rs:123-144]().

### XObject Data Flow
```mermaid
graph LR
    CS["content_stream.rs"] -- "Do /Name" --> XObj["xobjects.rs: get_page_xobjects"]
    XObj -- "If Form" --> Recurse["extract_form_xobject_text"]
    Recurse -- "Check Budget" --> Budget["FormWalkBudget: charge_invocation"]
    Budget -- "New State" --> State["Graphics State (Shadowed)"]
    State -- "Process Ops" --> Items["TextItems"]
    Items -- "Return" --> CS
```
Sources: [src/extractor/content_stream.rs:541-557](), [src/extractor/xobjects.rs:17-38](), [src/extractor/xobjects.rs:123-144]()

## Implementation Details: `extract_page_text_items`

The primary entry point for content stream parsing is `extract_page_text_items` in `content_stream.rs`.

### Key Functions and Entities
*   `strip_pdf_comments`: Pre-processes the raw bytes to remove PDF comments (`%`) that can break the `lopdf` parser. It handles parenthesis nesting to avoid stripping `%` symbols inside string literals [src/extractor/content_stream.rs:30-88]().
*   `decode_content_bounded`: A safety wrapper that counts operators before full decoding to prevent OOM (Out of Memory) on pathological streams [src/extractor/content_decode.rs:19-29]().
*   `CMapDecisionCache`: Optimizes font decoding by caching ToUnicode decisions across multiple operators [src/extractor/fonts.rs:19]().
*   `rise_adjusted`: Adjusts the text matrix for the `Ts` (Text Rise) operator, displacing the glyph origin without affecting the advance [src/extractor/content_stream.rs:126-138]().
*   `transformed_stroke_width`: Calculates the actual device-space width of a line by applying the CTM to the user-space line width, accounting for non-uniform scaling [src/extractor/content_stream.rs:97-119]().

Sources: [src/extractor/content_stream.rs:30-138](), [src/extractor/content_decode.rs:19-29](), [src/extractor/fonts.rs:19]()

---

# Page: Font Handling and Character Mapping

# Font Handling and Character Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/tounicode.rs](src/tounicode.rs)

</details>



This page details the technical implementation of font processing and character mapping within `pdf-inspector`. It covers the transformation of raw PDF character codes and CIDs (Character Identifiers) into Unicode strings, font width calculations for layout positioning, and the multi-layered fallback strategies used to handle malformed or complex font encodings.

## Font Width Parsing and Positioning

To accurately reconstruct document layout, `pdf-inspector` parses font width information to determine the horizontal displacement of each glyph. This is critical for space synthesis and table detection.

### Width Resolution Logic
The system dispatches width parsing based on the font's `Subtype` [src/extractor/fonts.rs:103-108]():
- **Simple Fonts (`Type1`, `TrueType`, `MMType1`, `Type3`):** These fonts typically provide `FirstChar`, `LastChar`, and a `Widths` array [src/extractor/fonts.rs:94-136]().
- **Composite Fonts (`Type0`):** These use CIDFonts as descendants. Widths are defined in the descendant font dictionary using the `W` (horizontal widths) and `W2` (vertical widths) keys [src/extractor/fonts.rs:116-131]().
- **Base-14 Fallback:** For non-embedded standard fonts (e.g., Times-Roman, Helvetica) that omit width arrays, `pdf-inspector` provides built-in metrics derived from Adobe AFM files [src/extractor/base14.rs:3-11]().

### Units and Scaling
PDF font widths are defined in glyph space (usually 1000 units per em).
- **Type 3 Fonts:** These define a custom `FontMatrix`. The system extracts the matrix to determine the correct scaling factor [src/extractor/fonts.rs:181-187](). It calculates a `scale_y` and `bbox_h` to adjust for non-standard coordinate systems often found in TeX-generated PDFs [src/extractor/fonts.rs:198-200]().
- **Nominal Scaling:** For standard fonts, the nominal size is typically scaled by `0.001` to map glyph units to text space units.

**Sources:** [src/extractor/fonts.rs:94-200](), [src/extractor/base14.rs:1-11]()

---

## Character Mapping Pipeline

The conversion from bytes in a content stream (via `Tj` or `TJ` operators) to Unicode text follows a prioritized hierarchy of mapping strategies.

### ToUnicode CMap Parsing
The `tounicode.rs` module handles the parsing of ToUnicode streams, which are the primary mechanism for mapping CIDs to Unicode strings [src/tounicode.rs:1-4]().

- **CMap Structure:** The `ToUnicodeCMap` struct stores direct character mappings (`char_map`), range-based mappings (`ranges`), and the detected `code_byte_length` [src/tounicode.rs:19-30]().
- **Parsing Sections:** It parses `begincodespacerange` to determine the byte length of input codes (1 or 2 bytes) [src/tounicode.rs:112-134](), followed by `beginbfchar` and `beginbfrange` blocks [src/tounicode.rs:142-165]().

### Identity-H and CID Handling
For Type 0 fonts using `Identity-H` or `Identity-V` encodings without a valid ToUnicode map, the system employs several fallbacks orchestrated by `build_cmap_entry_from_stream` [src/tounicode.rs:32-37]():
1. **TrueType `cmap` Fallback:** If the font is an embedded TrueType font, `pdf-inspector` attempts to extract the `cmap` table directly from the font file (using `ttf-parser`) to build a GID-to-Unicode mapping [src/tounicode.rs:56-61]().
2. **Adobe Glyph List:** For simple fonts, glyph names (e.g., `/A`, `/Euro`) are resolved to Unicode characters using the mapping in `glyph_names.rs` [src/glyph_names.rs:9-10]().
3. **CID Passthrough:** As a last resort, if `cid_passthrough` is enabled, CIDs are treated directly as Unicode codepoints [src/tounicode.rs:27-30]().

### External CJK Encodings
For CJK (Chinese, Japanese, Korean) documents using predefined encodings (e.g., `Adobe-Japan1`), the system loads binary CMap files ("bcmaps") from the `external/bcmaps` directory [src/tounicode.rs:14-16](). A supplemental hardcoded mapping for `Adobe-Korea1` is provided in `adobe_korea1.rs` containing 17,056 entries [src/adobe_korea1.rs:7-16]().

### Character Mapping Data Flow
The following diagram illustrates how a character code is resolved to Unicode.

**Title: Unicode Resolution Pipeline**
```mermaid
graph TD
    subgraph "InputSpace"
        A["Content Stream Bytes"] --> B{"Font Subtype?"}
    end

    subgraph "MappingLogic"
        B -- "Simple" --> C["Encoding/Differences Array"]
        B -- "Type0 (CID)" --> D["ToUnicode CMap"]
        
        C --> E{"Resolved?"}
        D --> E
        
        E -- "No" --> F["TrueType 'cmap' Table (ttf-parser)"]
        F -- "No" --> G["Adobe Glyph List (glyph_names.rs)"]
        G -- "No" --> H["CJK Binary CMaps (bcmaps)"]
        H -- "No" --> I["Identity/CID Passthrough"]
    end

    subgraph "OutputSpace"
        E -- "Yes" --> J["Unicode String"]
        F -- "Yes" --> J
        G -- "Yes" --> J
        H -- "Yes" --> J
        I --> J
    end
```
**Sources:** [src/tounicode.rs:31-95](), [src/extractor/fonts.rs:3-5](), [src/glyph_names.rs:1-10](), [src/adobe_korea1.rs:1-16]()

---

## The CMapDecisionCache

In some malformed PDFs, multiple mapping strategies (e.g., a ToUnicode map vs. a remapped sequential GID table) might yield different results. The `CMapDecisionCache` is used to heuristically determine which mapping produces "cleaner" text.

### Implementation Details
- **Sampling:** The cache collects samples of decoded text from both the `primary` mapping and a `remapped` alternative [src/extractor/fonts.rs:38-51]().
- **Scoring:** Once a threshold (`SAMPLE_TARGET_BYTES = 240`) is reached, it uses `score_text` to evaluate the linguistic validity of both samples [src/extractor/fonts.rs:52-60]().
- **Decision:** The better-performing mapping is cached for the remainder of the page processing for that specific font `ObjectId` [src/extractor/fonts.rs:34-36]().

**Sources:** [src/extractor/fonts.rs:17-64]()

---

## System Entity Map

This diagram maps the high-level font handling concepts to the specific Rust entities and files that implement them.

**Title: Font Subsystem Entity Map**
```mermaid
graph LR
    subgraph "ExtractionOrchestration"
        CS["content_stream.rs"] -- "uses" --> FE["PageFontEncodings"]
        CS -- "uses" --> FW["PageFontWidths"]
    end

    subgraph "MappingEntities"
        FE -- "calls" --> TU["ToUnicodeCMap::parse"]
        FE -- "manages" --> CDC["CMapDecisionCache"]
        TU -- "defined in" --> TUR["tounicode.rs"]
    end

    subgraph "DataResources"
        TUR -- "references" --> GN["glyph_names.rs"]
        TUR -- "references" --> AK["adobe_korea1.rs"]
        TUR -- "loads" --> BC["BUILTIN_CMAPS"]
    end

    subgraph "WidthEntities"
        FW -- "calls" --> PFW["parse_font_widths"]
        PFW -- "defined in" --> FR["fonts.rs"]
        PFW -- "uses" --> B14["base14.rs"]
    end
```
**Sources:** [src/tounicode.rs:14-24](), [src/extractor/fonts.rs:17-19](), [src/glyph_names.rs:9-10](), [src/adobe_korea1.rs:16-17](), [src/extractor/base14.rs:33-35]()

## Glyph Name Resolution

When a font uses names (e.g., `/A`, `/AEacute`) instead of CIDs, the `glyph_names.rs` module provides a static mapping based on the Adobe Glyph List [src/glyph_names.rs:1-4]().

| Glyph Name | Unicode | Code Pointer |
| :--- | :--- | :--- |
| `A` | `U+0041` | [src/glyph_names.rs:11]() |
| `AE` | `U+00C6` | [src/glyph_names.rs:12]() |
| `Euro` | `U+20AC` | [src/glyph_names.rs:199]() |
| `Delta` | `U+2206` | [src/glyph_names.rs:118]() |
| `Alpha` | `U+0391` | [src/glyph_names.rs:49]() |

**Sources:** [src/glyph_names.rs:11-212]()

---

# Page: Layout Analysis and Reading Order

# Layout Analysis and Reading Order

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractor/layout.rs](src/extractor/layout.rs)
- [src/extractor/mod.rs](src/extractor/mod.rs)
- [src/extractor/reading_order.rs](src/extractor/reading_order.rs)
- [src/tables/detect_struct.rs](src/tables/detect_struct.rs)
- [src/text_utils.rs](src/text_utils.rs)

</details>



This page describes the algorithms and logic used by `pdf-inspector` to transform raw, positioned `TextItem` objects into a coherent reading order. This process involves detecting multi-column layouts, grouping items into lines, and handling bidirectional (RTL) text.

## Overview of Layout Analysis

The layout analysis engine operates after the [Content Stream Parser](3.1.-Content-Stream-Parser) has extracted individual text fragments. It aims to reconstruct the logical flow of a document, distinguishing between "newspaper" layouts (where text flows down one column before starting the next) and "tabular" or "spanning" layouts (where text flows across the page).

### Data Flow and Key Functions

The primary entry point for layout analysis is within the extraction orchestration in `src/extractor/mod.rs` [src/extractor/mod.rs:27-41]().

1.  **Column Detection**: Identifies vertical gutters using horizontal projection histograms.
2.  **Line Grouping**: Aggregates `TextItem` fragments into `TextLine` objects based on Y-coordinate alignment and X-proximity.
3.  **Reading Order Reconstruction**: Sorts lines and columns to ensure text follows the natural human reading path.

| Function | File | Responsibility |
| :--- | :--- | :--- |
| `detect_columns` | [src/extractor/layout.rs:21-25]() | Identifies vertical column boundaries. |
| `group_into_lines` | [src/extractor/layout.rs:564-566]() | Groups fragments into lines using default thresholds. |
| `group_into_lines_with_thresholds` | [src/extractor/layout.rs:582-588]() | Groups fragments using adaptive or custom thresholds. |
| `is_newspaper_layout` | [src/extractor/layout.rs:499-501]() | Classifies if a page follows a multi-column flow. |

Sources: [src/extractor/mod.rs:27-41](), [src/extractor/layout.rs:1-30](), [src/extractor/layout.rs:564-588]()

---

## Column Detection via Projection Histograms

`pdf-inspector` uses a **Horizontal Projection Profile** to detect columns. It builds an occupancy histogram across the page width, where each "bin" counts how many text items overlap that horizontal position.

### Implementation Details
*   **Outlier Handling**: The algorithm first calculates the page extent and discards detached clusters (e.g., malformed coordinates) that sit beyond a `MAX_PAGE_EXTENT` (14,400 units) [src/extractor/layout.rs:52-135]().
*   **Binning**: The page width is divided into bins (default `BIN_WIDTH = 2.0`). To prevent memory exhaustion from attacker-influenced coordinates, bins are capped at `MAX_BINS = 65,536` [src/extractor/layout.rs:144-160]().
*   **Spanning Item Masking**: Items wider than 60% of the page width are excluded from the histogram [src/extractor/layout.rs:163-170](). This prevents titles or full-width headers from "filling" the gutters and hiding the column structure.
*   **Valley Detection**: The algorithm looks for "valleys" (consecutive bins with counts below a `noise_threshold`) [src/extractor/layout.rs:185-197]().
*   **Relative Valley Fallback**: For justified text where gutters might not be perfectly empty, `find_relative_valleys` looks for local minima significantly lower than surrounding peaks [src/extractor/layout.rs:233-240]().

### Column Validation
Not every gutter represents a column split. The system validates candidate columns using:
*   **Vertical Span Ratio**: Columns must span a significant portion of the page height (default `MIN_VERTICAL_SPAN_RATIO = 0.30`) [src/extractor/layout.rs:28-208]().
*   **Prose Density**: `columns_have_prose` checks if the detected regions contain paragraph-like text rather than sparse table data [src/extractor/layout.rs:258-270]().
*   **XY-Cut Fallback**: If histogram methods fail, `try_xy_cut_split` attempts a recursive spatial decomposition [src/extractor/layout.rs:274-276]().

**Layout Detection Logic Flow**
```mermaid
graph TD
    A["extract_positioned_text_impl"] --> B["detect_columns"]
    B --> C["Build Histogram (Exclude Wide Items)"]
    C --> D{"Absolute Valleys Found?"}
    D -- "Yes" --> E["validate_and_build_columns"]
    D -- "No" --> F{"Dense Page?"}
    F -- "Yes" --> G["find_relative_valleys"]
    F -- "No" --> H["Single Column Fallback"]
    G --> I{"columns_have_prose?"}
    I -- "Yes" --> E
    I -- "No" --> J["try_xy_cut_split"]
    E --> K["Vec<ColumnRegion>"]
```
Sources: [src/extractor/layout.rs:21-276](), [src/extractor/layout.rs:288-312]()

---

## Line Grouping and Reading Order

Once columns are identified (or a single page-width column is assumed), `TextItem` fragments are grouped into `TextLine` objects.

### Line Grouping Algorithm
The core logic resides in `group_into_lines_with_thresholds` [src/extractor/layout.rs:582]().
1.  **Vertical Clustering**: Items are sorted by Y-coordinate. Items within a small Y-delta (default `Y_TOLERANCE = 3.0`) are considered part of the same baseline [src/extractor/layout.rs:610-625]().
2.  **Horizontal Merging**: Within a baseline, items are merged into a single line if the gap between them is smaller than a threshold.
3.  **Adaptive Thresholds**: For documents with unusual letter-spacing (e.g., Canva-generated PDFs), the system uses `PageThresholds` calculated during extraction [src/extractor/mod.rs:155-165]().

### Reading Order Reconstruction
The reading order is determined by sorting:
1.  **By Column**: In a "newspaper" layout, all lines in the left column are processed before the right column [src/extractor/layout.rs:499-562]().
2.  **By Y-Coordinate**: Within a column, lines are sorted from top to bottom.
3.  **By X-Coordinate**: Within a line, items are sorted from left-to-right (LTR) or right-to-left (RTL) via `sort_line_items` [src/text_utils.rs:188-195]().

**Code Entity Mapping: Extraction to Lines**
```mermaid
graph LR
    subgraph "Logic Entities"
        P["Processor"]
        H["Histogram"]
        G["Grouper"]
    end

    subgraph "Code Entities (src/extractor/layout.rs)"
        DR["detect_columns"]
        IL["group_into_lines"]
        CR["ColumnRegion"]
        TL["TextLine"]
    end

    P --> DR
    DR --> H
    H --> CR
    CR --> G
    G --> IL
    IL --> TL
```
Sources: [src/extractor/layout.rs:582-660](), [src/extractor/mod.rs:200-220]()

---

## RTL and Bidirectional Text Handling

`pdf-inspector` provides robust support for Right-to-Left (RTL) languages like Arabic and Hebrew.

### Detection and Sorting
*   **RTL Detection**: `is_rtl_text` examines a sequence of characters. If RTL characters outnumber LTR alphabetic characters, the sequence is flagged as RTL [src/text_utils.rs:127-152]().
*   **Visual-to-Logical Conversion**: Many PDFs store Arabic text in visual order. The system detects Arabic presentation forms via `is_arabic_presentation_form` [src/text_utils.rs:121-125]() and restores embedded LTR phrases to screen order [src/text_utils.rs:182-183]().
*   **Horizontal Sorting**: When grouping items into a `TextLine`, `sort_line_items` checks the RTL status. If RTL, it sorts items by X-coordinate in descending order [src/text_utils.rs:188-195]().

### Sidebar and Newspaper Classification
The function `is_newspaper_layout` determines if a multi-column detection should be treated as a continuous flow or separate regions [src/extractor/layout.rs:499]().
*   **Sidebar Detection**: The logic evaluates column width ratios and item density to distinguish between two-column articles and sidebars.
*   **Tabular vs. Flow**: If text items frequently span across the detected "gutters," the newspaper layout is rejected in favor of a standard top-to-bottom flow to preserve horizontal relationships [src/extractor/layout.rs:530-545]().

Sources: [src/text_utils.rs:121-195](), [src/extractor/layout.rs:499-562]()

---

## Advanced Layout Features

### Spanning-Line Pre-Masking
Before histogram calculation, the engine identifies lines that span across multiple potential columns. This "pre-masking" ensures that page titles and full-width banners do not obscure the underlying column structure during the histogram projection phase [src/extractor/layout.rs:163-170]().

### Local Reading Order (Region Graphs)
For complex pages where a global histogram fails (e.g., text flowing around an image), `src/extractor/reading_order.rs` provides evidence-gated region analysis.
*   **Image Anchoring**: `local_flow_below_full_width_image` detects local column flows below full-width hero images or figures [src/extractor/reading_order.rs:145-150]().
*   **Row Alignment**: Uses `aligned_row_split` to find consistent gutters in specific vertical bands of the page [src/extractor/reading_order.rs:110-143]().
*   **Region Classification**: The system creates `RegionNode` objects classified as either `FullWidth` or `Column` to build a directed acyclic graph of page content [src/extractor/reading_order.rs:29-38]().

**Region Graph Construction**
```mermaid
graph TD
    subgraph "src/extractor/reading_order.rs"
        GR["group_rows"]
        ARS["aligned_row_split"]
        LFB["local_flow_below_full_width_image"]
        RN["RegionNode"]
    end

    Items["TextItem Slices"] --> GR
    GR --> ARS
    ARS --> LFB
    LFB --> RN
    RN --> Output["Logical Reading Order"]
```

Sources: [src/extractor/layout.rs:163-170](), [src/extractor/reading_order.rs:1-203]()

---

# Page: XObjects, Links, and Form Fields

# XObjects, Links, and Form Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/links.rs](src/extractor/links.rs)
- [src/extractor/underline.rs](src/extractor/underline.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)

</details>



This page details the extraction and processing of specialized PDF objects that exist outside the primary page content stream: **Form XObjects**, **Hyperlinks** (Annotations), and **AcroForm Fields**. These elements require specific resource scoping, recursive processing, and DoS-prevention budgets to be correctly integrated into the final document representation.

## Form XObjects

Form XObjects are reusable content blocks within a PDF. Unlike Image XObjects, they contain their own content streams and resource dictionaries (fonts, other XObjects). The `pdf-inspector` processes these by treating them as nested sub-pages, maintaining a graphics state that inherits from the parent caller.

### Implementation and Resource Scoping

When a content stream invokes an XObject via the `Do` operator, the engine determines if it is an `Image` or a `Form` [src/extractor/content_stream.rs:586-599](). For `Form` XObjects, the engine performs a recursive extraction via `extract_form_xobject_text` [src/extractor/xobjects.rs:183-204]():

1.  **Resource Isolation**: Form XObjects have their own `Resources` dictionary. The engine builds a local font encoding map and width cache specifically for the XObject [src/extractor/xobjects.rs:253-264]().
2.  **Font Shadowing**: Because XObjects can redefine font resource names (e.g., `/F1` in the XObject might refer to a different font than `/F1` on the page), the engine scopes these within the recursion by creating new `font_base_names` and `font_tounicode_refs` maps [src/extractor/xobjects.rs:266-274]().
3.  **Coordinate Transformation**: The XObject's internal coordinates are transformed by its `Matrix` and the parent's current transformation matrix (`parent_ctm`) to ensure text items are positioned correctly in global page space [src/extractor/xobjects.rs:326-331]().
4.  **Recursion Depth and Budget**: To prevent infinite loops and CPU exhaustion, recursion is capped at `MAX_FORM_XOBJECT_DEPTH = 5` [src/extractor/xobjects.rs:17](). Additionally, a `FormWalkBudget` tracks total operations and invocations across all nested forms on a page [src/extractor/xobjects.rs:32-38]().

### XObject Extraction Flow

The following diagram illustrates how `extract_form_xobject_text` interacts with the document and font subsystems.

**Form XObject Processing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reusable Content Block"]
        B["Local Font Mapping"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["extract_form_xobject_text()"]
        D["get_form_xobjects()"]
        E["build_font_encodings()"]
        F["decode_content_bounded()"]
        G["parent_ctm"]
        BU["FormWalkBudget"]
    end

    A --> C
    B --> D
    D --> E
    C --> BU
    C --> F
    F -->|"Iterate Operators"| H["TextItem"]
    G -->|"Transform Matrix"| H
```
Sources: [src/extractor/xobjects.rs:183-204](), [src/extractor/xobjects.rs:253-264](), [src/extractor/xobjects.rs:326-331](), [src/extractor/content_stream.rs:586-599]().

## Hyperlinks (Annotations)

Hyperlinks in PDFs are not typically part of the text stream; they are defined in the `Annots` array of a Page dictionary. The `pdf-inspector` extracts these as `TextItem` objects with a specific `ItemType::Link(String)` [src/extractor/links.rs:123]().

### Extraction Logic
The function `extract_page_links` iterates through the page's annotations, filtering for those with a `Subtype` of `Link` [src/extractor/links.rs:50-85]().
*   **Geometry**: The link's clickable area is defined by the `Rect` entry, which is converted to `(x, y, width, height)` [src/extractor/links.rs:88-104]().
*   **Action**: The engine calls `extract_link_uri` to look for an `A` (Action) dictionary containing a `URI` [src/extractor/links.rs:136-153]().
*   **Integration**: These links are returned as `TextItem` objects, allowing the layout engine to interleave them with regular text based on their spatial coordinates [src/extractor/links.rs:109-126]().

Sources: [src/extractor/links.rs:50-132](), [src/extractor/links.rs:136-159]().

## Form Fields (AcroForms)

AcroForms represent interactive form fields. Unlike annotations, they are often organized in a hierarchical tree structure starting from the document root.

### The Form Tree Walk
The engine navigates from the `Trailer` → `Root` → `AcroForm` → `Fields` [src/extractor/links.rs:170-192](). It then performs a recursive walk using `walk_form_fields` to resolve inherited properties:
1.  **Field Names**: Fully qualified names are built by concatenating parent and child names using dot notation (e.g., `Parent.Child`) [src/extractor/links.rs:260-274]().
2.  **Field Values**: Values (`V`) and types (`FT`) are extracted. Types include `Btn` (Button), `Tx` (Text), and `Ch` (Choice) [src/extractor/links.rs:277-281]().
3.  **Positioning**: If a field has a `Rect` and is associated with a specific page (via `/P` or page mapping), it is converted into a `TextItem` with `ItemType::FormField` [src/extractor/links.rs:300-314]().
4.  **DoS Protection**: A `FieldWalkBudget` limits the total number of nodes and entries examined to `MAX_FORM_FIELD_NODES = 100,000` to prevent stack overflow from deep or circular hierarchies [src/extractor/links.rs:14-34]().

**AcroForm Extraction Hierarchy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Root["Document Root"]
        Tree["Field Hierarchy"]
        Leaf["Input Value"]
    end

    subgraph "Code Entity Space"
        doc["lopdf::Document"]
        eff["extract_form_fields()"]
        wff["walk_form_fields()"]
        fwb["FieldWalkBudget"]
        page_map["HashMap<ObjectId, u32>"]
    end

    Root --> doc
    doc --> eff
    eff --> wff
    wff --> fwb
    wff -->|"Recursion"| wff
    page_map -->|"Resolve Page Num"| wff
    wff -->|"Output"| TI["TextItem (ItemType::FormField)"]
```
Sources: [src/extractor/links.rs:163-200](), [src/extractor/links.rs:226-247](), [src/extractor/links.rs:250-314]().

## Underline and Strikeout Detection

PDFs do not have a native "underline" flag for fonts. Instead, these are drawn as vector graphics (stroked lines or thin rectangles) in the content stream. The `pdf-inspector` correlates these graphics with `TextItem` objects after the main extraction pass.

*   **Rule Extraction**: The engine identifies horizontal rules from stroked lines (`l`/`S`) and thin rectangles (`re`/`f`) [src/extractor/underline.rs:81-126]().
*   **Heuristic Filtering**: To avoid misidentifying table borders or decorative bands as underlines, rules are filtered based on thickness (`MAX_RULE_THICKNESS = 2.0`) and repetition [src/extractor/underline.rs:17-26]().
*   **Snugness Check**: A rule is considered an underline if it is "snug" to a text item—meaning it sits just below the baseline and its horizontal span closely matches the text [src/extractor/underline.rs:162-171]().
*   **Strikeout Detection**: Similarly, rules that intersect the middle of a text item's height are flagged as strikeouts [src/extractor/underline.rs:47-55]().

Sources: [src/extractor/underline.rs:1-12](), [src/extractor/underline.rs:81-126](), [src/extractor/underline.rs:162-171]().

## Summary Table: Specialized Objects

| Object Type | Source Location | Data Structure | Output Type |
| :--- | :--- | :--- | :--- |
| **Form XObject** | Page `Resources` | `lopdf::Stream` | `Vec<TextItem>` |
| **Hyperlink** | Page `Annots` | `Annot` Dictionary | `ItemType::Link` |
| **Form Field** | Catalog `AcroForm` | Hierarchical Tree | `ItemType::FormField` |
| **Underline** | Content Stream | Stroked Lines / Rects | `is_underline: true` |

Sources: [src/extractor/xobjects.rs:89-92](), [src/extractor/links.rs:123](), [src/extractor/links.rs:313](), [src/extractor/underline.rs:1-12]().

---

# Page: Table Detection

# Table Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tables/format.rs](src/tables/format.rs)
- [src/tables/grid.rs](src/tables/grid.rs)
- [src/tables/mod.rs](src/tables/mod.rs)
- [src/types.rs](src/types.rs)

</details>



The table detection system in `pdf-inspector` is a multi-strategy pipeline designed to identify tabular structures by combining geometric evidence (rectangles and lines), semantic metadata (Tagged PDF structure), and layout heuristics (alignment and gaps). 

The pipeline operates on a per-page basis, attempting to reconcile physical page markings with extracted `TextItem` objects [src/types.rs:98-145](). It is orchestrated primarily within the `markdown` coordination layer, which evaluates which detection strategy yields the highest fidelity for a given page region.

## Detection Pipeline Overview

The system does not rely on a single algorithm. Instead, it executes multiple strategies in a hierarchical fallback sequence or in parallel to find the best fit for the page layout.

### High-Level Flow
1.  **Structure Tree Detection**: If the PDF is "Tagged," it first attempts to use internal `/Table` tags via `detect_tables_from_struct_tree` [src/tables/mod.rs:24]().
2.  **Geometric Detection**:
    *   **Rectangle-Based**: Identifies tables by clustering background fill rectangles or border boxes using `detect_tables_from_rects` [src/tables/mod.rs:23]().
    *   **Line-Based**: Identifies tables by analyzing vector line segments (path painting operators) via `detect_tables_from_lines` [src/tables/mod.rs:18]().
3.  **Heuristic Detection**: Falls back to analyzing text alignment, horizontal gaps, and font consistency via `detect_tables` [src/tables/mod.rs:14]() to infer tables without visible borders.
4.  **Specialized Handlers**: Includes logic for "calendar-style" layouts via `try_build_rect_guided_table` [src/tables/mod.rs:37-186]() and financial data tokenization in `financial.rs` [src/tables/mod.rs:9]().

### Data Flow Diagram: Code Entity Space
The following diagram illustrates how the different detection modules interact and which code entities are responsible for the transformation from raw items to a `Table` structure.

```mermaid
graph TD
    subgraph "InputSpace"
        TI["TextItem (types.rs)"]
        GR["PdfRect (types.rs)"]
        GL["PdfLine (types.rs)"]
        ST["Structure Tree (structure_tree.rs)"]
    end

    subgraph "DetectionLogic"
        DS["detect_tables_from_struct_tree (detect_struct.rs)"]
        DR["detect_tables_from_rects (detect_rects.rs)"]
        DL["detect_tables_from_lines (detect_lines.rs)"]
        DH["detect_tables (detect_heuristic.rs)"]
        RGT["try_build_rect_guided_table (tables/mod.rs)"]
    end

    subgraph "Assembly"
        GRID["find_column_boundaries (grid.rs)"]
        T["Table Struct (tables/mod.rs)"]
    end

    TI --> DS & DR & DL & DH & RGT
    ST --> DS
    GR --> DR & RGT
    GL --> DL
    
    DS & DR & DL & DH --> GRID
    GRID --> T
    RGT --> T
```
**Sources:** [src/tables/mod.rs:1-37](), [src/tables/mod.rs:5-12](), [src/types.rs:78-145](), [src/tables/grid.rs:7-10]()

---

## Strategy 1: Rectangle-Based Detection
This strategy targets tables that use background shading (row stripes) or explicit cell borders drawn as closed rectangles. It uses a `UnionFind` clustering algorithm to group adjacent or overlapping rectangles into a single table region.

*   **Key Function**: `detect_tables_from_rects` [src/tables/mod.rs:23]()
*   **Mechanism**: It filters out noise and validates clusters based on "content density"—ensuring the rectangles actually contain text. It also supports `RectHintRegion` for guided detection [src/tables/mod.rs:23]().
*   **Special Case**: `try_build_rect_guided_table` [src/tables/mod.rs:37-40]() handles "Calendar" layouts where text items might be merged (e.g., "10 11 12") across cell boundaries. It derives column boundaries from rect X positions [src/tables/mod.rs:45-57]() and interpolates missing boundaries for gaps [src/tables/mod.rs:66-88]().

For details, see [Rectangle-Based Table Detection](#4.1).

**Sources:** [src/tables/mod.rs:22-23](), [src/tables/mod.rs:37-88](), [src/tables/mod.rs:131-153]()

---

## Strategy 2: Line-Based Detection
When a table is defined by individual horizontal and vertical vector lines (common in legacy PDF generators), this module reconstructs the grid.

*   **Key Function**: `detect_tables_from_lines` [src/tables/mod.rs:18]()
*   **Mechanism**: It performs "line snapping" to account for floating-point inaccuracies. It uses `detect_vector_grid_tables_from_lines` [src/tables/mod.rs:20]() to identify explicit grids formed by intersecting segments. It also detects dense line charts to avoid misidentifying them as tables via `detect_dense_line_chart_regions` [src/tables/mod.rs:19-21]().

For details, see [Line-Based Table Detection](#4.2).

**Sources:** [src/tables/mod.rs:18-21]()

---

## Strategy 3: Heuristic & Structure Tree Detection
This layer handles both perfectly tagged documents and completely "borderless" tables.

*   **Structure Tree**: Uses the `StructTreeRoot` to find `Table`, `TR`, and `TD` elements via `detect_tables_from_struct_tree` [src/tables/mod.rs:24](). This is the highest precision method when available.
*   **Heuristics**: Uses gap-histogram analysis and font consistency via `detect_tables` [src/tables/mod.rs:14](). It includes checks like `is_table_of_contents` [src/tables/mod.rs:16]() to avoid misclassifying TOCs as standard tables.
*   **Grid Computation**: `find_column_boundaries` [src/tables/grid.rs:7-10]() uses a bimodal gap-histogram to distinguish within-column jitter from between-column spacing [src/tables/grid.rs:34-68]().
*   **Financial Splitting**: Logic in `financial.rs` [src/tables/mod.rs:9]() can split a single `TextItem` containing multiple numbers into separate cells if they align with detected column boundaries.

For details, see [Heuristic and Structure-Tree Table Detection](#4.3).

**Sources:** [src/tables/mod.rs:5-17](), [src/tables/mod.rs:24](), [src/tables/grid.rs:7-68]()

---

## Formatting and Output
Once a table is detected and its grid is populated, it is formatted for AI consumption.

*   **Markdown Conversion**: `table_to_markdown` [src/tables/format.rs:5-60]() converts the `Table` struct into a compact Markdown representation.
*   **TOC Handling**: `format_toc_as_list` [src/tables/format.rs:83-149]() treats Table of Contents specially, emitting them as flat lists to maintain alignment between titles and page numbers [src/tables/format.rs:10-18]().
*   **Cell Cleanup**: `clean_table_cells` [src/tables/format.rs:21]() merges continuation rows and extracts footnotes before rendering.
*   **Validation**: `is_complete_data_table` [src/tables/format.rs:68-75]() ensures a detected table has a header and sufficient body rows/columns before it is considered valid for downstream tasks like OCR routing.

### System Integration Diagram
This diagram shows how the `Table` struct is integrated into the final document generation.

```mermaid
graph LR
    subgraph "DetectionLayer"
        DR["detect_rects.rs"]
        DL["detect_lines.rs"]
        DH["detect_heuristic.rs"]
        DS["detect_struct.rs"]
    end

    subgraph "DataStructure"
        T["Table (tables/mod.rs)"]
    end

    subgraph "OutputLayer"
        MD["table_to_markdown (format.rs)"]
        SC["cells_to_markdown (structured.rs)"]
    end

    DR & DL & DH & DS --> T
    T --> SC
    SC --> MD
    MD --> OUT["Final Markdown String"]
```
**Sources:** [src/tables/mod.rs:28-29](), [src/tables/format.rs:5-60](), [src/tables/structured.rs:29]()

**Sources:**
- `src/tables/mod.rs`: [1-208]()
- `src/tables/format.rs`: [1-149]()
- `src/tables/grid.rs`: [1-159]()
- `src/types.rs`: [78-145]()

---

# Page: Rectangle-Based Table Detection

# Rectangle-Based Table Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tables/detect_rects.rs](src/tables/detect_rects.rs)

</details>



Rectangle-based detection is the first geometric strategy in the `pdf-inspector` table detection pipeline. It identifies tables by analyzing vector graphics (specifically rectangles) that represent cell borders, background fills, or row stripes. This strategy is particularly effective for "calendar-style" layouts, tables with shaded headers, and grid-based forms where explicit lines might be absent but rectangular fills define the structure.

## Overview of the Detection Pipeline

The detection process in `src/tables/detect_rects.rs` follows a multi-stage refinement pipeline:

1.  **Pre-processing**: Filtering out invalid or decorative rectangles (e.g., page-sized backgrounds) using `DOMINANT_PAGE_BACKGROUND_MIN_REPETITIONS` [src/tables/detect_rects.rs:11-12]().
2.  **Clustering**: Grouping spatially overlapping or adjacent rectangles using a **Union-Find** algorithm with grid-based acceleration [src/tables/detect_rects.rs:186-221]().
3.  **Validation**: Attempting to build a formal grid from each cluster via `try_build_grid` [src/tables/detect_rects.rs:434-436]().
4.  **Refinement**: Handling merged cells, row-stripe patterns, and pathological cases like oversized clusters.
5.  **Fallback**: Generating `RectHintRegion` objects for clusters that fail grid validation but clearly mark a tabular area [src/tables/detect_rects.rs:326-342]().

### System Flow: From Rectangles to Table Grids

The following diagram illustrates how raw PDF `PdfRect` items are transformed into a structured `Table`.

**Table Construction Flow**
```mermaid
graph TD
    A["Raw PdfRects"] --> B["Filter & Pre-process"]
    B --> C["cluster_rects (Union-Find)"]
    C --> D{"Size < MAX_CLUSTER_RECTS?"}
    D -- "No" --> E["Discard Pathological"]
    D -- "Yes" --> F["try_build_grid"]
    F -- "Success" --> G["Table Object"]
    F -- "Failure" --> H["split_wide_cluster"]
    H -- "New Groups" --> F
    F -- "Final Failure" --> I["RectHintRegion Fallback"]
    G --> J["Text Item Assignment"]
```
Sources: [src/tables/detect_rects.rs:186-250](), [src/tables/detect_rects.rs:326-350](), [src/tables/detect_rects.rs:434-500]()

## Core Implementation Details

### Union-Find Clustering
The system uses a `UnionFind` struct to group rectangles that overlap or sit within a specific `tolerance` [src/tables/detect_rects.rs:15-61](). To optimize performance, it uses a `CLUSTER_GRID_CELL` (64.0 pts) to bucket rectangles, ensuring that far-apart rectangles are never compared [src/tables/detect_rects.rs:173-178]().

### Pathological Handling (`MAX_CLUSTER_RECTS`)
To prevent performance degradation on "pathological" pages (e.g., complex vector maps with tens of thousands of rectangles), the algorithm implements a safety cap. If a cluster exceeds `MAX_CLUSTER_RECTS` (2000), further overlap checks for that component are skipped [src/tables/detect_rects.rs:168-171](). Additionally, `MAX_CLUSTER_PAIRS_PER_CELL` limits pairwise AABB tests within a single grid bucket to 16,384 [src/tables/detect_rects.rs:178-178]().

### Grid Validation (`try_build_grid`)
Once a cluster is formed, `try_build_grid` attempts to derive a structured grid:
*   **Coordinate Extraction**: It extracts unique X and Y coordinates, snapping them within a 2pt tolerance [src/tables/detect_rects.rs:445-460]().
*   **Fill Ratio**: It checks the `fill_ratio` to ensure the rectangles actually cover the area defined by the grid boundaries [src/tables/detect_rects.rs:480-490]().
*   **Content Density**: It validates that the grid contains a sufficient number of `TextItem` objects to be considered a table [src/tables/detect_rects.rs:520-530]().

## Calendar-Style and Rect-Guided Layouts
In `src/tables/mod.rs`, the function `try_build_rect_guided_table` provides specialized logic for layouts where text items are merged (e.g., "10 11 12" in a single PDF text object) but sit inside distinct rectangles [src/tables/mod.rs:26-29]().

**Entity Mapping: Rect-Guided Table Logic**
```mermaid
graph LR
    subgraph "Logic Entities"
        TRGT["try_build_rect_guided_table"]
        SMN["split_merged_numbers"]
        CB["Column Boundaries"]
    end

    subgraph "Code Implementation"
        M_26["src/tables/mod.rs:26"]
        M_180["src/tables/mod.rs:180"]
        M_34["src/tables/mod.rs:34"]
    end

    TRGT --- M_26
    SMN --- M_180
    CB --- M_34
    TRGT --> SMN
    TRGT --> CB
```
Sources: [src/tables/mod.rs:26-175](), [src/tables/mod.rs:180-205]()

## Refinement and Fallbacks

### `RectHintRegion`
When rectangles are present but do not form a perfect grid (e.g., a table with only horizontal dividers), the system returns a `RectHintRegion` [src/tables/detect_rects.rs:326-342](). This region acts as a "bounding box" for the `Heuristic` detection strategy, ensuring that only text within the rectangular area is considered for the table, preventing "bleeding" from sidebar text.

### `split_wide_cluster`
If a large cluster fails validation, the system attempts to find the widest horizontal gap via `split_wide_cluster`. If a significant gap exists, it splits the cluster into two and re-attempts grid validation on each half [src/tables/detect_rects.rs:374-430]().

### Merged Cell Propagation
If a rectangle spans multiple inferred column or row boundaries, the system marks those cells as merged in the resulting `Table` structure, ensuring the final extraction respects the visual layout [src/tables/detect_rects.rs:550-580]().

## Key Functions and Types

| Entity | Description | Location |
| :--- | :--- | :--- |
| `UnionFind` | Disjoint-set data structure for clustering rect indices. | [src/tables/detect_rects.rs:15]() |
| `cluster_rects` | Main entry point for spatial grouping of PDF rectangles. | [src/tables/detect_rects.rs:186]() |
| `rects_overlap` | AABB overlap check with a configurable tolerance (`tol`). | [src/tables/detect_rects.rs:64]() |
| `RectHintRegion` | Fallback struct containing the bounds of a failed rect-cluster. | [src/tables/detect_rects.rs:326]() |
| `try_build_grid` | Core logic for turning a rect cluster into a `Table`. | [src/tables/detect_rects.rs:434]() |
| `split_merged_numbers` | Splits a `TextItem` like "1 2 3" into individual cells based on rect boundaries. | [src/tables/mod.rs:180]() |

**Entity Mapping: Clustering Logic**
```mermaid
graph LR
    subgraph "Data Structures"
        UF["UnionFind"]
        GS["grid_span"]
    end

    subgraph "Process Functions"
        CR["cluster_rects"]
        UBP["union_bucket_pairs"]
        URAB["union_rect_against_bands"]
    end

    CR --> GS
    CR --> UBP
    CR --> URAB
    UBP --> UF
    URAB --> UF
```
Sources: [src/tables/detect_rects.rs:15-61](), [src/tables/detect_rects.rs:87-95](), [src/tables/detect_rects.rs:97-126](), [src/tables/detect_rects.rs:128-162](), [src/tables/detect_rects.rs:186-221]()

Sources: [src/tables/detect_rects.rs:1-600](), [src/tables/mod.rs:1-205]()

---

# Page: Line-Based Table Detection

# Line-Based Table Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tables/detect_lines.rs](src/tables/detect_lines.rs)
- [src/tables/grid.rs](src/tables/grid.rs)
- [src/types.rs](src/types.rs)

</details>



Line-based table detection is a strategy designed to identify tables that are explicitly defined by vector graphics path operators (such as `m` for move, `l` for line, and `S` for stroke) rather than filled rectangles. This approach is particularly effective for government forms (like IRS documents), financial statements, and academic papers where tables are constructed using ruled gridlines.

## Overview of detect_lines.rs

The line-based detection logic in `src/tables/detect_lines.rs` processes raw line segments extracted from the PDF content stream. Unlike rectangle-based detection which looks for filled areas, this module focuses on the "skeleton" of the table. It handles segments that may be fragmented—for example, a single horizontal rule that is actually drawn as multiple short segments between cell boundaries.

### Data Flow and Pipeline

The detection follows a sophisticated pipeline to handle complex layouts like "booktabs" (tables with horizontal rules but no vertical ones) and multi-table pages.

1.  **Segment Merging**: Merges touching or nearly-touching horizontal segments into logical rules [src/tables/detect_lines.rs:61-99]().
2.  **Span Grouping**: Groups horizontal rules that share the same start and end x-coordinates [src/tables/detect_lines.rs:102-127]().
3.  **Run Splitting**: Identifies independent table runs within the same span group by looking for explicit separators like numbered captions (e.g., "Table 1") or large empty gaps [src/tables/detect_lines.rs:149-208]().
4.  **Text Anchoring**: Uses `collect_anchored_rows` to associate `TextItem` objects with the detected horizontal rules [src/tables/detect_lines.rs:210-282]().
5.  **Grid Synthesis**: Infers vertical columns based on text alignment when explicit vertical lines are missing [src/tables/detect_lines.rs:284-358]().

### Line Classification and Snapping

The system uses specific tolerances to handle the imprecision of PDF vector generation.

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `RULE_Y_TOLERANCE` | `2.0` | Vertical distance within which segments are considered on the same line [src/tables/detect_lines.rs:15](). |
| `RULE_JOIN_GAP` | `6.0` | Maximum horizontal gap between segments to be merged into one rule [src/tables/detect_lines.rs:16](). |
| `RULE_SPAN_TOLERANCE` | `8.0` | Tolerance for comparing x-endpoints when grouping rules by span [src/tables/detect_lines.rs:17](). |
| `TEXT_ROW_TOLERANCE` | `2.5` | Tolerance for grouping text items into rows [src/tables/detect_lines.rs:18](). |
| `DENSE_CHART_MIN_VERTICAL_EDGES` | `27` | Threshold for identifying dense charts with many vertical lines [src/tables/detect_lines.rs:19](). |

**Sources:** [src/tables/detect_lines.rs:15-21](), [src/tables/detect_lines.rs:61-99]()

## Handling Fragmented Segments

PDF generators often stroke one segment per cell. `merge_horizontal_segments` ensures these are treated as a single continuous rule. It sorts segments by Y-coordinate and then merges those that overlap or are within `RULE_JOIN_GAP` [src/tables/detect_lines.rs:85-97]().

### Splitting Independent Tables
A common challenge is when two distinct tables appear vertically on a page with identical widths. The function `split_independent_rule_runs` prevents them from being merged by:
*   Searching for `numbered_table_caption` text (e.g., "Table 5") between rules [src/tables/detect_lines.rs:129-140](), [src/tables/detect_lines.rs:162-167]().
*   Checking for a "mostly-empty" gap where the largest empty vertical interval is at least 36pt or 45% of the total gap [src/tables/detect_lines.rs:170-204]().

**Sources:** [src/tables/detect_lines.rs:102-127](), [src/tables/detect_lines.rs:149-208]()

## Code Entity Relationship

The following diagram illustrates how the `detect_tables_from_lines` function (and its internal helpers) orchestrates the transformation from raw segments to a `Table`.

### Logic Flow: Line to Table

```mermaid
graph TD
    subgraph "detect_lines.rs"
        A["detect_tables_from_lines(items, lines, page)"] --> B["merge_horizontal_segments"]
        B --> C["group_rules_by_span"]
        C --> D["split_independent_rule_runs"]
        D --> E["collect_anchored_rows"]
        E --> F["Grid Synthesis & try_build_grid"]
        F --> G["Table Object"]
    end

    subgraph "detect_rects.rs"
        F -.-> |"Utility Import"| H["snap_edges"]
        F -.-> |"Utility Import"| I["assign_items_to_grid"]
    end

    subgraph "src/tables/mod.rs"
        G --> J["Table { columns, rows, cells, .. }"]
    end
```
**Sources:** [src/tables/detect_lines.rs:61-61](), [src/tables/detect_lines.rs:149-149](), [src/tables/detect_lines.rs:210-210](), [src/tables/mod.rs:5-9]()

## Data Mapping and Item Assignment

Once rules are grouped into a potential table region, `collect_anchored_rows` identifies which text belongs within the table boundaries.

### Anchoring Logic
1.  **Boundary Detection**: Calculates the `y_top`, `y_bottom`, and `x_min`/`x_max` based on the rule group [src/tables/detect_lines.rs:217-233]().
2.  **Text Filtering**: Collects all `TextItem` objects within these bounds that are not already consumed by other detection strategies [src/tables/detect_lines.rs:236-248]().
3.  **Row Assignment**: Text items are grouped into rows based on their Y-coordinate. A row is "anchored" if it sits between two horizontal rules or just below/above the table boundaries [src/tables/detect_lines.rs:252-281]().

### Structural Integrity Diagram

This diagram shows how `PdfLine` and `TextItem` entities are transformed into the final `Table` structure.

```mermaid
classDiagram
    class PdfLine {
        +f32 x1
        +f32 y1
        +f32 x2
        +f32 y2
    }
    class TextItem {
        +String text
        +f32 x
        +f32 y
        +f32 width
    }
    class HorizontalRule {
        +f32 y
        +f32 x_min
        +f32 x_max
    }
    class Table {
        +Vec~f32~ columns
        +Vec~f32~ rows
        +Vec~Vec~String~~ cells
    }

    PdfLine --> HorizontalRule : "merge_horizontal_segments"
    HorizontalRule --> Table : "defines rows"
    TextItem --> Table : "provides content via collect_anchored_rows"
```
**Sources:** [src/tables/detect_lines.rs:23-24](), [src/tables/mod.rs:9-9](), [src/types.rs:78-145]()

## Grid Synthesis for Borderless Columns

Many line-based tables only have horizontal rules (header, footer, and separator). In these cases, `detect_lines.rs` synthesizes column boundaries by:
1.  Analyzing the horizontal positions of text items in the anchored rows.
2.  Identifying clusters of text that represent columns using `find_column_boundaries` in `grid.rs` [src/tables/grid.rs:7-159]().
3.  Using `snap_edges` from `detect_rects.rs` to finalize the column boundaries [src/tables/detect_lines.rs:12-12]().
4.  Passing the final edges to `assign_items_to_grid` to produce the 2D cell matrix [src/tables/detect_lines.rs:12-12]().

**Sources:** [src/tables/detect_lines.rs:12-12](), [src/tables/detect_lines.rs:284-358](), [src/tables/grid.rs:7-10]()

---

# Page: Heuristic and Structure-Tree Table Detection

# Heuristic and Structure-Tree Table Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/analysis.rs](src/markdown/analysis.rs)
- [src/markdown/heading.rs](src/markdown/heading.rs)
- [src/tables/detect_heuristic.rs](src/tables/detect_heuristic.rs)
- [src/tables/detect_struct.rs](src/tables/detect_struct.rs)
- [src/tables/financial.rs](src/tables/financial.rs)
- [src/tables/structured.rs](src/tables/structured.rs)
- [src/text_utils.rs](src/text_utils.rs)

</details>



This page details the advanced table detection strategies used when geometric rectangle or vector line analysis fails to identify tabular structures. It covers semantic extraction from the Tagged PDF structure tree, gap-histogram-based heuristic detection, and specialized handling for financial and calendar-style layouts.

## 1. Structure-Tree Table Detection

When a PDF is "Tagged" (contains a `/StructTreeRoot`), `pdf-inspector` prioritizes semantic information over geometric heuristics. This ensures high accuracy for complex tables that may lack visible borders.

### Implementation and Data Flow
The process begins in `src/structure_tree.rs` where the document's structure hierarchy is parsed into `StructElement` nodes [src/structure_tree.rs:212-227](). The detection logic in `src/tables/detect_struct.rs` then maps these semantic elements to physical `TextItem` objects using Marked Content IDs (MCIDs).

1.  **MCID Mapping**: A map of `MCID -> Vec<usize>` (indices of `TextItem`s) is built for the current page [src/tables/detect_struct.rs:24-29]().
2.  **Table Reconstruction**: The detector iterates through `StructTable` descriptors. It follows the hierarchy: `Table` -> `TR` (Row) -> `TD|TH` (Cell) [src/tables/detect_struct.rs:1-5]().
3.  **Alignment Logic**: Because structure trees can sometimes be sparse or misaligned with the visual layout, `align_positions_to_columns` uses dynamic programming to align cell X-coordinates with inferred column anchors [src/tables/detect_struct.rs:115-156]().
4.  **Geometry Recovery**: Even though the structure is semantic, the `Table` struct requires physical coordinates. These are derived by reducing the `x` and `y` bounds of all items within the cell MCIDs [src/tables/detect_struct.rs:162-201]().

**Structure Tree Mapping**
```mermaid
graph TD
    subgraph "PDF Structure Space (src/structure_tree.rs)"
        STR["/StructTreeRoot"] --> SE["StructElement (Role: Table)"]
        SE --> TR["StructTableRow (TR)"]
        TR --> TD["StructTableCell (TD/TH)"]
        TD --> MCID["MarkedContentRef"]
    end

    subgraph "Code Entity Space (src/tables/detect_struct.rs)"
        DT["detect_tables_from_struct_tree"]
        TI["TextItem"]
        T["Table Struct"]
        APC["align_positions_to_columns"]
    end

    MCID -.->|Matches via MCID Map| TI
    DT -->|Parses| SE
    TI -->|Provides Geometry| T
    APC -->|Refines Alignment| T
    DT -->|Produces| T
```
Sources: [src/tables/detect_struct.rs:1-201](), [src/structure_tree.rs:1-227]()

---

## 2. Heuristic Table Detection

The heuristic engine in `detect_heuristic.rs` is the fallback for untagged PDFs without clear borders. It relies on text alignment, font size changes, and white-space gaps.

### Pre-processing: Merging and Splitting
Before detection, raw `TextItem`s are transformed to improve signal quality:
*   **`merge_adjacent_items`**: Merges single-character items (common in some PDF generators) into words/phrases based on a 5pt Y-tolerance and font size similarity [src/tables/detect_heuristic.rs:21-144]().
*   **`expand_consolidated_items`**: Uses `financial.rs` to split single items containing multiple numeric values (e.g., "$ 1,234 $ 5,678") which often occur in tight financial reports [src/tables/detect_heuristic.rs:148-163]().

### The Detection Pipeline
The heuristic engine uses several specialized detection modes to identify tables in different contexts:
*   **Redline Detection**: Identifies regions with multiple strikeout rows, common in legislative redline documents, to avoid misidentifying them as table columns via `RedlineEditRegion` [src/tables/detect_heuristic.rs:166-171](), [src/tables/detect_heuristic.rs:191-205]().
*   **Underlined Tables**: Detects tables where columns are defined by underlined text items, using `UnderlinedTableColumn` to track spans [src/tables/detect_heuristic.rs:174-178]().
*   **Gap Thresholding**: Uses `x_gap_max` (based on font size) to distinguish between word spacing and inter-column gaps [src/tables/detect_heuristic.rs:70-104]().

Sources: [src/tables/detect_heuristic.rs:1-205](), [src/tables/financial.rs:83-118]()

---

## 3. Grid Computation and Gap Histograms

The `grid.rs` module is responsible for turning a collection of `TextItem`s into a coherent `Table` grid.

### Column Boundary Detection
`find_column_boundaries` uses a **Gap Histogram** to handle different table densities [src/tables/grid.rs:7-68]():
1.  It calculates all consecutive horizontal gaps between items [src/tables/grid.rs:39-43]().
2.  It looks for a **bimodal distribution**: small gaps (within-column jitter) vs. large gaps (between columns) [src/tables/grid.rs:45-65]().
3.  For dense tables (e.g., >500 items), it switches to **edge-based clustering** to prevent "center-drift" from merging narrow adjacent columns [src/tables/grid.rs:75-77]().

### Numeric Merge Logic
`merge_numeric_adjacent_clusters` fixes a common failure where multi-line wrapped headers have slightly different X-offsets than the numeric data below them. If a sparse header cluster is adjacent to a dense numeric cluster, they are merged [src/tables/grid.rs:112-114]().

**Heuristic Grid Logic**
```mermaid
graph LR
    subgraph "Logic Entities"
        GH["Gap Histogram"]
        EC["Edge-based Clustering"]
        NM["Numeric Merge"]
        APA["Anti-paragraph Safeguard"]
    end

    subgraph "Functions (src/tables/grid.rs)"
        FCB["find_column_boundaries"]
        MNAC["merge_numeric_adjacent_clusters"]
        ISN["is_numeric_text"]
    end

    FCB --> GH
    GH -->|Dense Table Trigger| EC
    FCB --> MNAC
    MNAC --> NM
    NM --> ISN
    FCB --> APA
```
Sources: [src/tables/grid.rs:7-159](), [src/tables/grid.rs:162-172]()

---

## 4. Specialized Layout Handlers

### Financial Item Splitting (`financial.rs`)
This module handles "pathological" financial PDFs where a single text object contains multiple columns of data separated by spaces. The `try_split_financial_item` function uses tokenization to identify currency symbols and numeric patterns, splitting them into distinct `TextItem`s to allow the column detector to see the gap [src/tables/financial.rs:83-119](). It uses `is_numeric_token` and `is_dash_token` to validate candidate financial fragments [src/tables/financial.rs:7-25]().

### Rect-Guided (Calendar) Tables
The `try_build_rect_guided_table` function handles "calendar-style" layouts where background rectangles exist but don't form a complete grid. It uses these rectangles as "hints" for row/column boundaries while relying on text alignment for the final assignment.

### Structured TSR Tables (`structured.rs`)
The `structured.rs` module handles output from external Table Structure Recognition (TSR) models. It parses HTML-like structure tokens (e.g., `<thead>`, `<tr>`, `<td>`) and maps them to bounding boxes using a state machine that tracks `rowspan` and `colspan` [src/tables/structured.rs:64-148]().

**TSR Parsing Flow**
```mermaid
graph TD
    subgraph "Input Tokens"
        TKS["HTML Structure Tokens"]
        BBS["Cell Bounding Boxes"]
    end

    subgraph "Parser (src/tables/structured.rs)"
        PS["parse_structure"]
        PIA["parse_int_attr"]
        PTA["polygon_to_aabb"]
    end

    subgraph "Output"
        CS["CellSlot / StructuredCell"]
    end

    TKS --> PS
    PS --> PIA
    BBS --> PTA
    PIA --> CS
    PTA --> CS
```
Sources: [src/tables/financial.rs:1-119](), [src/tables/structured.rs:1-174]()

---

# Page: Markdown Generation

# Markdown Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/convert.rs](src/markdown/convert.rs)
- [src/markdown/mod.rs](src/markdown/mod.rs)

</details>



The markdown generation subsystem is the final stage of the `pdf-inspector` pipeline. It transforms raw `TextItem` objects and detected table structures into clean, semantically structured Markdown. This process moves beyond simple text extraction by analyzing font statistics, layout patterns, and PDF structure tags to reconstruct headings, lists, code blocks, and multi-column flows.

## Overview of the Generation Pipeline

The generation process is orchestrated in `src/markdown/mod.rs` and follows a multi-stage transformation:

1.  **Layout Coordination**: Analyzing the page for side-by-side content or multi-column layouts using geometric gaps [src/markdown/mod.rs:173-200]().
2.  **Preprocessing**: Merging fragmented text (like drop caps or split headings) and stripping recurring headers/footers [src/markdown/preprocess.rs:1-10]().
3.  **Line Conversion**: Classifying individual lines into Markdown elements (headings, lists, etc.) based on visual and structural cues [src/markdown/convert.rs:468-520]().
4.  **Interleaving**: Inserting detected tables and images into the text flow at the correct reading order positions using `positioned_blocks_for_page` [src/markdown/convert.rs:133-157]() and `positioned_block_precedes_line` [src/markdown/convert.rs:90-102]().
5.  **Post-processing**: Cleaning up artifacts like hyphenation, dot leaders, and malformed URLs [src/markdown/postprocess.rs:1-15]().

### Data Flow and Entity Mapping

The following diagram maps the conceptual "Natural Language" structures to the specific code entities responsible for their generation.

**Diagram: Markdown Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-column Layout"]
        B["Data Table"]
        C["Section Heading"]
        D["Bulleted List"]
        E["Code Snippet"]
    end

    subgraph "Code Entity Space (src/markdown/)"
        A1["split_side_by_side()"]
        B1["merge_continuation_tables()"]
        C1["calculate_font_stats_from_items()"]
        D1["is_list_item()"]
        E1["is_code_like()"]
    end

    A --> A1["src/markdown/mod.rs:173-173"]
    B --> B1["src/markdown/convert.rs:664-664"]
    C --> C1["src/markdown/analysis.rs:52-52"]
    D --> D1["src/markdown/classify.rs:11-11"]
    E --> E1["src/markdown/classify.rs:105-105"]
```
Sources: [src/markdown/mod.rs:173-173](), [src/markdown/convert.rs:664-664](), [src/markdown/analysis.rs:52-52](), [src/markdown/classify.rs:11-11](), [src/markdown/classify.rs:105-105]()

## Layout Coordination and Multi-Column Handling

Before text is converted, the system must determine the reading order. `pdf-inspector` identifies side-by-side layouts by looking for significant X-position gaps between groups of `TextItem` objects.

*   **Side-by-Side Detection**: The `split_side_by_side` function identifies vertical gutters (minimum 30pt) in the middle 60% of a page [src/markdown/mod.rs:173-200]().
*   **Table Protection**: It includes heuristics to prevent splitting a single wide table into two columns if the left side is text and the right side is numeric data with high Y-correlation [src/markdown/mod.rs:261-276]().
*   **Chart Region Filtering**: Items inside identified chart regions (complex vector graphics or dense line clusters) are filtered out using `items_outside_chart_regions` [src/markdown/mod.rs:85-94]() to avoid polluting the text flow with fragmented chart labels.

For more details on layout logic and band coordination, see [Layout Coordination and Multi-Column Handling](#5.1).

Sources: [src/markdown/mod.rs:72-276]()

## Line-to-Markdown Conversion

The core conversion logic resides in `convert.rs`. This module is responsible for the "intelligence" of the markdown output, determining whether a line of text is a paragraph, a heading, or a list.

### Heading Detection
Headings are detected using a combination of:
*   **Font Statistics**: `calculate_font_stats_from_items` analyzes the distribution of font sizes to identify outliers that represent titles [src/markdown/analysis.rs:52-80]().
*   **Structure Tree**: If the PDF is tagged, the system utilizes structural roles like `H1`-`H6`. However, it suppresses roles that appear too frequently to be true headings via `detect_overused_struct_heading_levels` [src/markdown/convert.rs:168-210]().
*   **Visual Cues**: The conversion loop checks for bold formatting and font size ratios relative to the body text [src/markdown/convert.rs:480-500]().

### Element Classification
*   **Lists**: `is_list_item` checks for common bullet characters or alphanumeric sequences (e.g., "1.", "a)", "•") [src/markdown/classify.rs:11-40]().
*   **Code Blocks**: `is_code_like` identifies code snippets using monospace font detection and syntax keywords [src/markdown/classify.rs:105-130]().
*   **Tables**: Tables detected in the extraction phase are merged across page breaks using `merge_continuation_tables` [src/markdown/convert.rs:664-700]().

For a deep dive into classification heuristics, see [Line-to-Markdown Conversion](#5.2).

Sources: [src/markdown/convert.rs:168-700](), [src/markdown/classify.rs:11-130](), [src/markdown/analysis.rs:52-80]()

## Pre- and Post-Processing

The final quality of the Markdown is refined through two specialized passes:

1.  **Preprocessing**: Performed in `preprocess.rs`, this stage merges "drop caps" (large initial letters) back into their parent paragraphs using `merge_drop_caps` [src/markdown/preprocess.rs:25-50]() and rejoins headings that were split across multiple lines in the PDF stream via `merge_heading_lines` [src/markdown/preprocess.rs:52-80]().
2.  **Post-processing**: Performed in `postprocess.rs`, this stage applies "polishing" logic such as rejoining words split by end-of-line hyphens, collapsing dot leaders (common in Tables of Contents), and ensuring URLs are properly formatted via `clean_markdown` [src/markdown/postprocess.rs:10-50]().

For details on the cleaning pipeline, see [Pre- and Post-Processing](#5.3).

Sources: [src/markdown/preprocess.rs:1-100](), [src/markdown/postprocess.rs:1-60]()

## System Assembly Pipeline

The following diagram illustrates how the various modules collaborate to produce the final output string.

**Diagram: Document Assembly Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Items["TextItems & Tables"]
    end

    subgraph "markdown/mod.rs"
        Coord["split_side_by_side"]
    end

    subgraph "markdown/preprocess.rs"
        Pre["merge_drop_caps"]
    end

    subgraph "markdown/convert.rs"
        Conv["to_markdown_from_lines"]
        Stats["calculate_font_stats"]
    end

    subgraph "markdown/postprocess.rs"
        Post["clean_markdown"]
    end

    Items --> Coord["src/markdown/mod.rs:173-173"]
    Coord --> Pre["src/markdown/preprocess.rs:25-25"]
    Pre --> Stats["src/markdown/analysis.rs:52-52"]
    Stats --> Conv["src/markdown/convert.rs:468-468"]
    Conv --> Post["src/markdown/postprocess.rs:10-10"]
    Post --> Final["Markdown String"]
```
Sources: [src/markdown/mod.rs:173-173](), [src/markdown/preprocess.rs:25-25](), [src/markdown/analysis.rs:52-52](), [src/markdown/convert.rs:468-468](), [src/markdown/postprocess.rs:10-10]()

---

# Page: Layout Coordination and Multi-Column Handling

# Layout Coordination and Multi-Column Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/mod.rs](src/markdown/mod.rs)
- [src/tables/detect_rects.rs](src/tables/detect_rects.rs)

</details>



The Layout Coordinator is the top-level orchestration layer within the markdown generation subsystem, implemented primarily in `src/markdown/mod.rs` [src/markdown/mod.rs:1-16](). It is responsible for analyzing the geometric arrangement of `TextItem` objects and vector graphics to determine the optimal reading order and document structure. This involves detecting side-by-side layouts (multi-column text or side-by-side tables), resolving the hierarchy of table detection strategies, and assembling the final document through a pipeline of band splitting and line grouping.

## Document Assembly Pipeline

The assembly process transforms raw, positioned `TextItem` objects into a structured Markdown document. This pipeline ensures that complex layouts, such as side-by-side tables or multi-column text, are interleaved correctly with the main flow.

### Pipeline Stages
1.  **Band Splitting**: The page is analyzed for vertical gaps to identify side-by-side regions using `split_side_by_side` [src/markdown/mod.rs:174-255]().
2.  **Table Detection**: For each band, tables are detected using a hierarchical strategy (Structure Tree → Rectangles → Lines → Heuristics) [src/markdown/mod.rs:1044-1146]().
3.  **Line Grouping**: Items not belonging to tables are grouped into `TextLine` objects using `group_into_lines` or `group_into_lines_with_thresholds` [src/markdown/analysis.rs:61-91]().
4.  **Interleaving**: Tables and images are inserted into the text flow based on their Y-coordinate positions via `to_markdown_from_lines_with_tables_and_images` [src/markdown/mod.rs:25-28]().
5.  **Cleaning**: Post-processing filters out redundant artifacts like dot leaders or page numbers via `postprocess.rs` [src/markdown/mod.rs:14-14]().

### Data Flow for Page Processing
The following diagram illustrates how a single page's items are processed through the coordinator.

**Title: Page Processing Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ITEMS["TextItem[]"]
        RECTS["PdfRect[]"]
        ST["StructureTree"]
    end

    subgraph "Layout Analysis (mod.rs)"
        SPLIT["split_side_by_side()"]
        HINTS["split_from_hint_regions()"]
        BAND["BandSpec"]
    end

    subgraph "Table Detection Hierarchy"
        DT["detect_tables_on_page()"]
        S_STRAT["detect_tables_from_struct_tree"]
        R_STRAT["detect_tables_from_rects"]
        L_STRAT["detect_tables_from_lines"]
        H_STRAT["detect_tables_heuristic"]
    end

    ITEMS --> SPLIT
    RECTS --> HINTS
    SPLIT --> BAND
    HINTS --> BAND

    BAND --> DT
    ST --> S_STRAT
    DT --> S_STRAT
    S_STRAT -- "fallback" --> R_STRAT
    R_STRAT -- "fallback" --> L_STRAT
    L_STRAT -- "fallback" --> H_STRAT

    DT -- "TableResults" --> CONV["convert::to_markdown"]
```
Sources: [src/markdown/mod.rs:174-255](), [src/markdown/mod.rs:437-512](), [src/markdown/mod.rs:1044-1146]()

---

## Multi-Column and Side-by-Side Handling

The coordinator uses two primary methods to detect if a page should be split into horizontal "Bands" (e.g., left and right columns).

### 1. `split_side_by_side`
This function identifies vertical gaps in text. It requires a gap of at least 30pt within the middle 60% of the page's X-range [src/markdown/mod.rs:183-203](). To ensure the split is balanced, each side must contain at least 20 items [src/markdown/mod.rs:183-189]().
*   **Crossing Check**: The split is rejected if more than 5% of items cross the boundary, allowing for spanning headers [src/markdown/mod.rs:232-236]().
*   **Table Protection**: It avoids splitting when the left side is text labels and the right side is numeric data with high Y-correlation, which typically indicates a single wide table rather than independent columns [src/markdown/mod.rs:259-317]().

### 2. `split_from_hint_regions`
When text-based splitting fails (e.g., small gaps), the coordinator looks at "hint regions" derived from clusters of vector rectangles (`PdfRect`). If large rectangular blocks (like form sections or calendar months) align in Y-bands but are separated in X, a split is enforced [src/markdown/mod.rs:437-512]().

**Title: Side-by-Side Split Heuristics**
```mermaid
flowchart TD
    START["Input TextItems"] --> GAP_CHECK{"Gap >= 30pt?"}
    GAP_CHECK -- "No" --> HINT_CHECK{"Hint Regions Exist?"}
    GAP_CHECK -- "Yes" --> BAL_CHECK{"Balanced (20+ items each)?"}
    
    BAL_CHECK -- "Yes" --> CROSS_CHECK{"Crossings < 5%?"}
    BAL_CHECK -- "No" --> HINT_CHECK
    
    CROSS_CHECK -- "Yes" --> NUMERIC_PROTECT{"Numeric Table Pattern?"}
    CROSS_CHECK -- "No" --> HINT_CHECK
    
    NUMERIC_PROTECT -- "No" --> SPLIT["Create BandSpec"]
    NUMERIC_PROTECT -- "Yes" --> SINGLE["Single Band"]
    
    HINT_CHECK -- "Yes" --> SPLIT
    HINT_CHECK -- "No" --> SINGLE
```
Sources: [src/markdown/mod.rs:174-255](), [src/markdown/mod.rs:437-512]()

---

## Table Detection Hierarchy

The coordinator manages a prioritized hierarchy of table detection strategies. It attempts the most reliable methods first, falling back to heuristics only when necessary.

| Priority | Strategy | Implementation | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Structure Tree** | `detect_tables_from_struct_tree` | Uses Tagged PDF `/Table` tags. Evaluates coverage; if tags cover >50% of page text, this strategy is trusted [src/markdown/mod.rs:1055-1068](). |
| 2 | **Rect-Based** | `detect_tables_from_rects` | Clusters `PdfRect` objects to find grid patterns. Handles thin-rect border synthesis for tables drawn with filled paths [src/markdown/mod.rs:1085-1097](). |
| 3 | **Line-Based** | `detect_tables_from_lines` | Uses explicit horizontal and vertical vector lines to build a grid [src/markdown/mod.rs:1105-1114](). |
| 4 | **Heuristic** | `detect_tables_heuristic` | Analyzes text alignment and horizontal gaps to infer table structures in the absence of vector graphics [src/markdown/mod.rs:1122-1131](). |

### Structure Tree Coverage Evaluation
The coordinator performs a "coverage" check to decide if the Tagged PDF structure is reliable. It calculates the ratio of `TextItem` objects associated with a `StructElement` versus the total items. If the structure tree is sparse (e.g., only tags the first page), the coordinator falls back to geometric detection [src/markdown/mod.rs:1055-1078]().

### Thin-Rect Border Synthesis
In many PDFs, table borders are drawn as thin, filled rectangles rather than vector lines. The `detect_rects.rs` module uses a `UnionFind` data structure to cluster these rectangles based on spatial overlap [src/tables/detect_rects.rs:15-61](). This clustering is performance-optimized using a grid-based hashing approach to avoid quadratic complexity [src/tables/detect_rects.rs:186-211]().

Sources: [src/markdown/mod.rs:1044-1146](), [src/tables/detect_rects.rs:15-211]()

---

## Band and BandSpec Structures

To handle multi-column layouts, the coordinator uses `BandSpec` to define the horizontal segments of a page and `Band` to hold the items and detected tables for that segment.

*   **`BandSpec`**: Defines the `x_min` and `x_max` boundaries for a vertical slice of the page [src/markdown/mod.rs:519-523]().
*   **`Band`**: A container for a `BandSpec` that includes the subset of `TextItem`s, `PdfRect`s, and `PdfLine`s that fall within those boundaries [src/markdown/mod.rs:525-532]().

### Document Assembly (Interleaving)
The `to_markdown_from_lines_with_tables_and_images` function in `convert.rs` is the final step where text lines and tables are merged. It iterates through the bands and interleaves `TableResult` objects into the stream of `PdfLine` objects based on their vertical `y` position [src/markdown/mod.rs:25-28]().

**Title: Code Entity Relationship - Layout Assembly**
```mermaid
classDiagram
    class BandSpec {
        +f32 x_min
        +f32 x_max
    }
    class Band {
        +BandSpec spec
        +Vec items
        +Vec rects
        +Vec tables
    }
    class mod_rs {
        +split_side_by_side(items)
        +detect_tables_on_page(items, rects)
    }
    class convert_rs {
        +to_markdown_from_lines_with_tables_and_images()
    }

    mod_rs --> BandSpec : "calculates"
    BandSpec --* Band : "defines"
    mod_rs --> Band : "populates items/rects"
    Band --> convert_rs : "assembles into markdown"
```
Sources: [src/markdown/mod.rs:519-532](), [src/markdown/mod.rs:174-255](), [src/markdown/mod.rs:11-15]()

---

## Font Statistics and Analysis

The `analysis.rs` module provides the coordinator with document-wide font metadata to assist in layout decisions.

*   **`calculate_font_stats_from_items`**: Scans all items to determine the `most_common_size` (body text) and the frequency distribution of other sizes [src/markdown/analysis.rs:32-58]().
*   **`font_size_rarity`**: Calculates a percentile rank for a font size. Sizes that appear on very few lines (high rarity) are strong candidates for headings [src/markdown/analysis.rs:21-29]().
*   **`detect_header_level`**: Determines heading hierarchy (H1-H6) based on font size ratios relative to the document's body font [src/markdown/analysis.rs:168-204]().

Sources: [src/markdown/analysis.rs:32-58](), [src/markdown/analysis.rs:21-29](), [src/markdown/analysis.rs:168-204]()

---

# Page: Line-to-Markdown Conversion

# Line-to-Markdown Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/analysis.rs](src/markdown/analysis.rs)
- [src/markdown/convert.rs](src/markdown/convert.rs)
- [src/markdown/heading.rs](src/markdown/heading.rs)
- [src/tables/detect_heuristic.rs](src/tables/detect_heuristic.rs)

</details>



The line-to-markdown conversion process is the final stage of the `pdf-inspector` pipeline. It transforms a sequence of `TextLine` objects—which have already been grouped and ordered—into semantically meaningful Markdown. This process involves complex heuristics to distinguish between body text, headings, lists, code blocks, and captions, while also interleaving tables and images into the correct positions within the text flow.

## Core Conversion Loop

The primary entry point for this stage is the `lines_to_markdown` function in [src/markdown/mod.rs:411-413](). This function orchestrates several passes over the document:

1.  **Global Analysis**: Calculating document-wide font statistics and paragraph spacing thresholds using `calculate_font_stats` and `compute_paragraph_threshold` [src/markdown/convert.rs:265-272]().
2.  **Structural Pre-processing**: Detecting overused heading tags in the PDF structure tree via `detect_overused_struct_heading_levels` to prevent "heading spam" [src/markdown/convert.rs:276-279]().
3.  **Heuristic Classification**: Identifying isolated lines that act as headings even without font size changes via `detect_isolated_heading_lines` [src/markdown/convert.rs:281-282]().
4.  **The Iterative Loop**: Processing each line while maintaining state (e.g., `in_code_block`) and checking for interleaved elements (tables/images) [src/markdown/convert.rs:311-315]().

### Conversion State Machine
The conversion logic uses a stateful approach to handle multi-line constructs like code blocks and paragraphs.

Title: Line Processing Flow
```mermaid
graph TD
    subgraph "State_Management"
        START["Start Line Loop"] --> Interleave["Check for Interleaved Tables/Images"]
        Interleave --> CodeCheck{"Is Code Block?"}
    end

    subgraph "Classification_Logic"
        CodeCheck -- "Yes" --> AppendCode["Append to Code Block"]
        CodeCheck -- "No" --> HeadingCheck{"Is Heading?"}
        
        HeadingCheck -- "Yes" --> FormatHeading["Format as # Heading"]
        HeadingCheck -- "No" --> ListCheck{"Is List Item?"}
        
        ListCheck -- "Yes" --> FormatList["Format as - Item"]
        ListCheck -- "No" --> Body["Format as Paragraph"]
    end

    AppendCode --> NEXT["Next Line"]
    FormatHeading --> NEXT
    FormatList --> NEXT
    Body --> NEXT
    NEXT --> START
```
Sources: [src/markdown/convert.rs:311-450]()

## Heading Detection

Heading detection uses a multi-layered approach, prioritizing explicit structural metadata when available, but falling back to sophisticated geometric heuristics.

### Structural vs. Heuristic Headings
1.  **Structure Tree**: If the PDF is "Tagged," the `StructRole` (e.g., `H1`, `H2`) is resolved for the line using `resolve_line_struct_role` [src/markdown/convert.rs:183-188]().
2.  **Overuse Suppression**: Some PDFs incorrectly tag every line as a heading. `detect_overused_struct_heading_levels` checks if a specific heading level accounts for >15% of all lines and suppresses it [src/markdown/convert.rs:168-209]().
3.  **Font Rarity & Tiers**: The system computes "heading tiers" based on font size ratios. Fonts that are significantly larger than the most common size and appear rarely are classified as headings [src/markdown/analysis.rs:21-29]().
4.  **Isolated Lines**: Lines that are short, have significant Y-gaps above and below, and are not part of a list are treated as "isolated" headings by `detect_isolated_heading_lines` [src/markdown/convert.rs:215-251]().
5.  **Sequence Promotion**: `classify_heading_sequences` looks for repeated visual styles and coherent numbering (e.g., "1.1", "1.2") across the document to promote lines that heuristics might otherwise miss [src/markdown/heading.rs:6-9]().

### Font Statistics and Tiers
The `FontStats` struct [src/markdown/analysis.rs:9-16]() tracks the distribution of font sizes. The `compute_heading_tiers` function identifies clusters of font sizes that likely represent different levels of the document hierarchy [src/markdown/analysis.rs:43-55](). `font_size_rarity` computes a percentile-like rank where heading fonts, appearing on few lines, receive a high score [src/markdown/analysis.rs:21-29]().

Sources: [src/markdown/convert.rs:168-251](), [src/markdown/analysis.rs:1-103](), [src/markdown/heading.rs:1-42]()

## Specialized Content Detection

### List Detection
Lists are detected in `src/markdown/classify.rs`. The system looks for:
*   **Bullet Patterns**: `•`, `-`, `*`, `○`, `●`, `◦` [src/markdown/classify.rs:88-96]().
*   **Numbered/Lettered**: Patterns like `1.`, `1)`, `(a)`, or `a.` [src/markdown/classify.rs:98-119]().
The `format_list_item` function normalizes various bullet styles into standard Markdown `-` syntax [src/markdown/classify.rs:125-153]().

### Code Block Detection
Code blocks are identified through two primary signals:
1.  **Monospace Fonts**: `is_monospace_font` checks for names containing "Courier", "Mono", "Consolas", etc. [src/markdown/classify.rs:207-227]().
2.  **Syntax Keywords**: `is_code_like` looks for keywords like `import`, `function`, `pub fn`, or high density of special characters like `{`, `}`, `[` [src/markdown/classify.rs:156-204]().

### Caption Detection
`is_caption_line` identifies figure and table captions to prevent them from being merged into surrounding paragraphs. It checks for prefixes like "Figure ", "Table ", "Source:", and "Fig." followed by digits or identifiers [src/markdown/classify.rs:4-65]().

Sources: [src/markdown/classify.rs:1-227]()

## Interleaving Tables and Images

Because tables and images are detected as regions (bounding boxes) rather than text lines, they must be "injected" into the text stream at the correct logical position.

The `lines_to_markdown` loop maintains a list of `PositionedBlockRef` objects sorted by `compare_positioned_blocks` [src/markdown/convert.rs:135-159](). Before processing a text line, it uses `positioned_block_precedes_line` to determine if any tables or images should be rendered first [src/markdown/convert.rs:335-360]().

Title: Content Interleaving Logic
```mermaid
sequenceDiagram
    participant C as convert::lines_to_markdown
    participant P as PositionedMarkdown
    participant L as TextLine

    Note over C: Iterate through TextLines
    C->>C: Get current line Y-coord
    loop For each PositionedBlock
        C->>P: positioned_block_precedes_line(Block, Line)
        alt Yes (Block is logically before line)
            C->>C: Render Table/Image Markdown
            C->>C: Mark Block as Processed
        end
    end
    C->>L: Process Line to Markdown
```
Sources: [src/markdown/convert.rs:92-159](), [src/markdown/convert.rs:335-360]()

## Pre- and Post-Processing

Before the final Markdown string is returned, the content undergoes several cleaning steps:

*   **Heading Merging**: `merge_heading_lines` combines multi-line headings (common in PDFs with narrow columns) into a single line [src/markdown/preprocess.rs:61-148]().
*   **Drop Cap Merging**: `merge_drop_caps` rejoins large initial letters with their following text [src/markdown/preprocess.rs:153-205]().
*   **Dot Leader Collapse**: `has_dot_leaders` identifies Table of Contents lines with `....` to prevent incorrect paragraph joining [src/markdown/analysis.rs:108-131]().
*   **Clean Markdown**: `clean_markdown` removes redundant whitespace, fixes punctuation spacing, and ensures consistent line breaks [src/markdown/postprocess.rs:18-20]().

Sources: [src/markdown/convert.rs:18-19](), [src/markdown/analysis.rs:108-131](), [src/markdown/postprocess.rs:1-20](), [src/markdown/preprocess.rs:61-205]()

---

# Page: Pre- and Post-Processing

# Pre- and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/classify.rs](src/markdown/classify.rs)
- [src/markdown/furniture.rs](src/markdown/furniture.rs)
- [src/markdown/postprocess.rs](src/markdown/postprocess.rs)
- [src/markdown/preprocess.rs](src/markdown/preprocess.rs)
- [tests/snapshots/p1244-1996.md](tests/snapshots/p1244-1996.md)
- [tests/snapshots/real-estate-pricing.md](tests/snapshots/real-estate-pricing.md)

</details>



This section details the transformation layers that sit between raw text extraction and final Markdown output. These layers handle the "messiness" of PDF layouts, such as multi-line headings, drop caps, repeated headers/footers, and artifacts like dot leaders or broken hyphenation.

## Pre-processing

Preprocessing occurs in `src/markdown/preprocess.rs` and `src/markdown/furniture.rs`, focusing on structural merging and noise reduction before the Markdown conversion loop begins.

### Heading Merging
PDF generators often split a single logical heading into multiple `TextLine` objects if it wraps. `merge_heading_lines` identifies consecutive lines that share the same heading level and merges them into a single line to prevent the output from having multiple `#` markers for one title [src/markdown/preprocess.rs:61-66]().

The logic uses `effective_heading_level` to determine the tier, prioritizing Tagged PDF `StructRole` (H1-H6) over font-size heuristics [src/markdown/preprocess.rs:12-17](). Lines are merged if:
1. They are on the same page [src/markdown/preprocess.rs:80]().
2. They share the same heading level [src/markdown/preprocess.rs:81]().
3. The vertical gap ($Y$ distance) is less than $2\times$ the font size [src/markdown/preprocess.rs:84]().
4. The combined word count does not exceed 20, which prevents accidental merging of body text misclassified as headings [src/markdown/preprocess.rs:89]().

A narrow secondary check also merges bold body-text lines that appear to be wrapped continuations (starting with a lowercase letter, small Y-gap, and no terminal punctuation on the previous line) [src/markdown/preprocess.rs:102-128]().

### Drop Cap Handling
Drop caps (large initial letters) often appear as isolated characters in the PDF stream, sometimes even appearing *after* the line they belong to due to coordinate sorting. `merge_drop_caps` identifies these by looking for single uppercase characters at least $3\times$ larger than the document's base font [src/markdown/preprocess.rs:153-166](). It then finds the subsequent paragraph start and prepends the character [src/markdown/preprocess.rs:188-210]().

### Repeated Header and Footer Stripping
To produce clean, continuous Markdown, the system employs two strategies for removing running headers and footers:

1.  **Cross-Page Repetition**: `strip_repeated_lines` removes lines that appear on multiple pages at the exact same $Y$ coordinate with identical text. This requires at least three pages to prove repetition [src/markdown/preprocess.rs:245-256]().
2.  **Edge Furniture Analysis**: For documents too short for repetition evidence, `strip_edge_furniture` uses positional and typographic evidence. It targets isolated blocks at the extreme top or bottom of a page that are set at or below body font size and sit at a clear gap ($1.8\times$ median leading) from the rest of the content [src/markdown/furniture.rs:39-44]().

| Feature | Logic | File Reference |
| :--- | :--- | :--- |
| **Heading Merging** | Combines wrapped lines into one `#` block | [src/markdown/preprocess.rs:61-66]() |
| **Drop Caps** | Reattaches large initials to paragraphs | [src/markdown/preprocess.rs:153-166]() |
| **Header/Footer** | Removes identical text at fixed $Y$ offsets | [src/markdown/preprocess.rs:245-256]() |
| **Short-Doc Furniture** | Positional isolation and font-size heuristics | [src/markdown/furniture.rs:39-152]() |

**Sources:** [src/markdown/preprocess.rs:1-256](), [src/markdown/furniture.rs:1-152]()

---

## Post-processing

Post-processing in `src/markdown/postprocess.rs` cleans the final Markdown string to remove artifacts and improve readability for LLMs.

### Dot Leader Collapse
Common in Tables of Contents (e.g., `Introduction..........1`), dot leaders are collapsed by `collapse_dot_leaders`. It uses a regex `\.{4,}` to replace runs of 4 or more dots with a standardized ` ... ` [src/markdown/postprocess.rs:126-131](). This is reserved for the `MarkdownProfile::Compact` profile to save tokens [src/markdown/postprocess.rs:10-14]().

### Hyphenation and Space Cleanup
*   **Hyphenation**: `fix_hyphenation` rejoins compound words split by spaces (e.g., "word - word" to "word-word") using a regex that targets alphabetic characters surrounding a hyphen [src/markdown/postprocess.rs:135-151](). It also handles line-break dehyphenation based on document vocabulary evidence via `join_decision` [src/markdown/postprocess.rs:170-175]().
*   **Consecutive Spaces**: `collapse_consecutive_spaces` reduces multiple inner spaces to a single space while preserving leading indentation [src/markdown/postprocess.rs:57-82]().
*   **Punctuation Cleanup**: `remove_spaces_before_sentence_punctuation` fixes stray spaces before periods, commas, or semicolons (e.g., "word ." → "word.") [src/markdown/postprocess.rs:105-122]().

### Page Number Filtering
`remove_page_numbers` filters out lines that represent page markers [src/markdown/postprocess.rs:26-29](). It identifies patterns using `is_page_number_line` [src/text_utils.rs:66-78](), which checks for:
1.  Standalone numbers (1-4 digits) [src/text_utils.rs:24-26]().
2.  "Page X", "Page X of Y" [src/text_utils.rs:36-51]().
3.  Centered numbers wrapped in hyphens (e.g., `- 12 -`) [src/text_utils.rs:28-33]().

### Logic Flow: Markdown Refinement
Title: "Markdown Post-processing Pipeline"
```mermaid
graph TD
    Input["Raw Markdown String"] --> CL["collapse_dot_leaders"]
    CL --> FH["fix_hyphenation"]
    FH --> RPN["remove_page_numbers"]
    RPN --> FU["format_urls"]
    FU --> CCS["collapse_consecutive_spaces"]
    CCS --> RBS["remove_spaces_before_closing_brackets"]
    RBS --> RSP["remove_spaces_before_sentence_punctuation"]
    RSP --> TNL["Trim & Ensure Single Trailing Newline"]
    TNL --> Output["Cleaned Markdown"]

    subgraph "src/markdown/postprocess.rs"
        CL["collapse_dot_leaders"]
        FH["fix_hyphenation"]
        RPN["remove_page_numbers"]
        FU["format_urls"]
        CCS["collapse_consecutive_spaces"]
        RBS["remove_spaces_before_closing_brackets"]
        RSP["remove_spaces_before_sentence_punctuation"]
    end
```
**Sources:** [src/markdown/postprocess.rs:1-185](), [src/text_utils.rs:10-78]()

---

## Classification and Analysis

The `src/markdown/analysis.rs`, `src/markdown/classify.rs`, and `src/text_utils.rs` modules provide utility functions to identify document structures.

### Line Classification
*   **ToC Detection**: `has_dot_leaders` detects Table of Contents lines with consecutive or spaced dots [src/markdown/analysis.rs:108-131](). `is_toc_entry_line` specifically looks for lines ending in a page number preceded by dots [src/markdown/analysis.rs:137-154]().
*   **Lists and Captions**: `is_list_item` identifies bulleted or numbered patterns [src/markdown/classify.rs:84-122](). `is_caption_line` identifies figure/table labels or source citations by checking for prefixes like "Figure ", "Source:", or "Note:" [src/markdown/classify.rs:4-65]().
*   **Monospace Detection**: `line_is_monospace` calculates if a line is $\ge 90\%$ monospace by character count, helping distinguish code blocks from prose with inline code [src/markdown/classify.rs:213-228]().

### Entity Space Mapping
Title: "Processing Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        H["Document Headings"]
        DC["Large Initials"]
        HF["Page Headers"]
        PN["Page Numbers"]
        DL["TOC Dots"]
        URL["Plain Text URLs"]
        LI["List Items"]
        C["Figure Captions"]
    end

    subgraph "Code Entity Space"
        H -- "merged by" --> f1["preprocess::merge_heading_lines"]
        DC -- "merged by" --> f2["preprocess::merge_drop_caps"]
        HF -- "stripped by" --> f3["preprocess::strip_repeated_lines"]
        PN -- "filtered by" --> f4["postprocess::remove_page_numbers"]
        DL -- "collapsed by" --> f5["postprocess::collapse_dot_leaders"]
        URL -- "linked by" --> f6["postprocess::format_urls"]
        LI -- "identified by" --> f7["classify::is_list_item"]
        C -- "identified by" --> f8["classify::is_caption_line"]
    end
```

**Sources:** [src/markdown/preprocess.rs:1-256](), [src/markdown/postprocess.rs:1-185](), [src/markdown/analysis.rs:1-200](), [src/markdown/classify.rs:1-228](), [src/text_utils.rs:1-169]()

---

# Page: Language Bindings and CLI Tools

# Language Bindings and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rust-api.md](docs/rust-api.md)
- [napi/package.json](napi/package.json)
- [napi/src/lib.rs](napi/src/lib.rs)
- [napi/test.mjs](napi/test.mjs)
- [pdf_inspector.pyi](pdf_inspector.pyi)
- [src/python.rs](src/python.rs)
- [src/vision/mod.rs](src/vision/mod.rs)
- [tests/test_python.py](tests/test_python.py)

</details>



The `pdf-inspector` core is written in Rust to provide high-performance PDF analysis and extraction. To make this functionality accessible across different ecosystems, the project provides native bindings for **Node.js**, **Python**, and **WebAssembly**, alongside a suite of **CLI tools** for direct terminal usage and debugging.

### Overview of Integration Layers

The project uses a "core-out" architecture where the Rust library in `src/lib.rs` serves as the single source of truth for PDF processing logic. Language bindings wrap this core using FFI (Foreign Function Interface) libraries like `napi-rs`, `PyO3`, and `wasm-bindgen`. Recent updates have expanded these bindings to support selective OCR routing and vision capabilities [src/vision/mod.rs:1-9]().

The following diagram illustrates how the different entry points interact with the core Rust engine:

**Binding Architecture**
```mermaid
graph TD
    subgraph "Consumer Space"
        JS["Node.js / Bun"]
        PY["Python"]
        WASM["Browser / Web Workers"]
        CLI["Terminal / Shell"]
    end

    subgraph "Binding Layer"
        NAPI["napi-rs (napi/src/lib.rs)"]
        PYO3["PyO3 (src/python.rs)"]
        WBSM["wasm-bindgen (wasm/src/lib.rs)"]
        BINS["Binaries (src/bin/*)"]
    end

    subgraph "Core Entity Space"
        CORE["pdf_inspector (src/lib.rs)"]
        VIS["vision/ (OCR/Rendering)"]
        EXT["extractor/"]
        DET["detector.rs"]
        MD["markdown/"]
    end

    JS --> NAPI
    PY --> PYO3
    WASM --> WBSM
    CLI --> BINS

    NAPI --> CORE
    PYO3 --> CORE
    WBSM --> CORE
    BINS --> CORE

    CORE --> DET
    CORE --> EXT
    CORE --> MD
    CORE -.-> VIS
```
Sources: [napi/src/lib.rs:248-260](), [wasm/src/lib.rs:230-232](), [napi/package.json:1-9](), [src/vision/mod.rs:1-9]()

---

### Node.js Bindings (napi-rs)
The Node.js bindings are located in the `napi/` directory. They utilize `napi-rs` to compile the Rust core into a native `.node` module that can be imported directly into JavaScript or TypeScript projects.

- **Key Exports**: Provides `processPdf`, `classifyPdf`, and `processPdfWithOcr` [napi/src/lib.rs:248-310]().
- **Result Types**: Uses `PdfResult` [napi/src/lib.rs:56-71](), `OcrPdfResult` [napi/src/lib.rs:214-228](), and `TextItem` [napi/src/lib.rs:92-118]().
- **Distribution**: Published to NPM as `@firecrawl/pdf-inspector` [napi/package.json:2-3]().
- **Build Tooling**: Uses `napi build --platform --release` [napi/package.json:48-48]().
- **Targets**: Supports multiple platforms including `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, and `x86_64-pc-windows-msvc` [napi/package.json:38-45]().

For implementation details and API usage, see **[Node.js Bindings (napi-rs)](#6.1)**.

---

### Python Bindings (PyO3)
Python support is integrated via `PyO3` in `src/python.rs`. It exposes Rust structs as Python classes, typically wrapping them with `Py` prefixes to maintain Pythonic naming conventions and memory management.

- **Key Exports**: Provides `process_pdf`, `process_pdf_with_ocr`, `detect_pdf`, and `classify_pdf` [pdf_inspector.pyi:157-208]().
- **Wrapper Types**: Uses `PyPdfResult` [src/python.rs:15-54](), `PyOcrPdfResult` [src/python.rs:150-177](), and `PyTextItem` [src/python.rs:260-286]().
- **Type Safety**: Includes a `pdf_inspector.pyi` stub file for IDE autocompletion and type hints [pdf_inspector.pyi:1-155]().
- **Build Tooling**: Uses `maturin` for building and publishing wheels.

For details on PyO3 wrappers and the Maturin workflow, see **[Python Bindings (PyO3)](#6.2)**.

---

### WebAssembly Bindings
The WASM bindings are located in the `wasm/` directory and use `wasm-bindgen`. These bindings are optimized for browser environments, where single-threaded execution is preferred to avoid complex cross-origin isolation requirements.

- **Key Exports**: Provides `processPdf`, `detectPdf`, `classifyPdf`, and `extractText` [wasm/src/lib.rs:62-65]().
- **Types**: Exports TypeScript interfaces such as `PdfProcessResult` [wasm/src/lib.rs:40-52]() and `ProcessOptions` [wasm/src/lib.rs:13-24]().
- **Distribution**: Designed for browser-specific behavior with embedded CMaps.

For implementation details and browser usage, see **[WebAssembly Bindings](#6.4)**.

---

### CLI Tools
The project includes specialized binary tools that provide a way to use the library's features without writing any code. These are installed via `cargo install pdf-inspector` [docs/rust-api.md:42-46]().

| Binary | Purpose | Key Flags |
| :--- | :--- | :--- |
| `pdf2md` | High-level PDF to Markdown conversion. | `--json`, `--raw`, `--pages`, `--select-pages`, `--compact` |
| `detect-pdf` | Fast classification and layout analysis. | `--analyze`, `--json` |
| `dump_ops` | Low-level content stream operator debugging. | N/A |

**CLI to Core Mapping**
```mermaid
graph LR
    subgraph "CLI Tools (src/bin/)"
        P2M["pdf2md.rs"]
        DPD["detect_pdf.rs"]
        DMP["dump_ops.rs"]
    end

    subgraph "Core API (src/lib.rs)"
        PROC["process_pdf()"]
        DETC["classify_pdf_mem()"]
        OPR["ContentStreamParser"]
    end

    subgraph "Vision API (src/vision/)"
        OCR["process_pdf_with_ocr()"]
    end

    P2M -- "calls" --> PROC
    P2M -.-> OCR
    DPD -- "calls" --> DETC
    DMP -- "instantiates" --> OPR
```
Sources: [napi/package.json:7-9](), [docs/rust-api.md:42-46](), [src/vision/mod.rs:53-55]()

For usage examples and flag definitions, see **[CLI Tools](#6.3)**.

---

### Summary Table

| Feature | Rust Core | Node.js (NAPI) | Python (PyO3) | WebAssembly | CLI |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Classification** | `classify_pdf_mem` | `classifyPdf` | `classify_pdf` | `classifyPdf` | `detect-pdf` |
| **Markdown** | `process_pdf` | `processPdf` | `process_pdf` | `processPdf` | `pdf2md` |
| **Selective OCR** | `process_pdf_with_ocr` | `processPdfWithOcr` | `process_pdf_with_ocr` | N/A | `pdf2md` |
| **Region Extraction** | `extract_text_in_regions_mem` | `extractTextInRegions` | `extract_text_in_regions` | `extractText` | N/A |
| **Debug** | `log` / `env_logger` | N/A | N/A | N/A | `dump_ops` |

Sources: [napi/src/lib.rs:13-28](), [wasm/src/lib.rs:10-11](), [src/python.rs:15-54](), [src/vision/mod.rs:53-55]()

---

# Page: Node.js Bindings (napi-rs)

# Node.js Bindings (napi-rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [napi/Cargo.toml](napi/Cargo.toml)
- [napi/package.json](napi/package.json)
- [napi/src/lib.rs](napi/src/lib.rs)
- [napi/test.mjs](napi/test.mjs)
- [pdf_inspector.pyi](pdf_inspector.pyi)
- [src/python.rs](src/python.rs)
- [tests/test_python.py](tests/test_python.py)

</details>



The `napi/` directory contains the Node.js bindings for `pdf-inspector`, implemented using the [napi-rs](https://napi.rs) framework. These bindings allow JavaScript and TypeScript environments (Node.js, Bun) to consume the high-performance Rust PDF processing engine with native speed.

## Architecture and Data Flow

The bindings act as a bridge between the V8 heap and the Rust core. Data typically flows from a JavaScript `Buffer` into a Rust `Vec<u8>`, is processed by the core library, and the results are mapped back into N-API objects.

### Entity Mapping Diagram

This diagram shows how JavaScript-facing N-API entities map to the internal Rust core entities.

"N-API to Core Mapping"
```mermaid
graph TD
    subgraph "JavaScript / N-API Space"
        JS_Buffer["Buffer"]
        NAPI_PdfResult["PdfResult (Object)"]
        NAPI_TextItem["TextItem (Object)"]
        NAPI_PdfType["PdfType (String Enum)"]
    end

    subgraph "Rust Core Space (pdf_inspector)"
        Core_Bytes["Vec<u8>"]
        Core_Result["PdfProcessResult (Struct)"]
        Core_TextItem["TextItem (Struct)"]
        Core_Type["PdfType (Enum)"]
    end

    JS_Buffer -->|buffer.to_vec| Core_Bytes
    Core_Result -->|to_napi_result| NAPI_PdfResult
    Core_TextItem -->|convert_item_type| NAPI_TextItem
    Core_Type -->|convert_pdf_type| NAPI_PdfType
```
Sources: [napi/src/lib.rs:234-245](), [napi/src/lib.rs:343-350]()

### Execution Flow

The bridge uses a `catch_panic` helper to ensure that any unexpected Rust panics do not crash the Node.js process, instead converting them into standard JavaScript Errors. The library also provides asynchronous variants of key functions that run on the libuv thread pool.

"Processing Flow with Panic Handling"
```mermaid
sequenceDiagram
    participant JS as Node.js / Bun
    participant NAPI as napi/src/lib.rs
    participant CORE as pdf_inspector (Core)

    JS->>NAPI: processPdf(buffer, pages)
    activate NAPI
    NAPI->>NAPI: catch_panic()
    NAPI->>CORE: process_pdf_mem_with_options(bytes, opts)
    activate CORE
    CORE-->>NAPI: Result<PdfProcessResult, Error>
    deactivate CORE
    NAPI->>NAPI: to_napi_result(r)
    NAPI-->>JS: PdfResult (JS Object)
    deactivate NAPI
```
Sources: [napi/src/lib.rs:335-352](), [napi/src/lib.rs:355-364]()

## Exported Types and Enums

The bindings export several key structures and enums to TypeScript via `napi-derive`.

### Classification and Mode Enums
*   **`PdfType`**: Categorizes the document as `TextBased`, `Scanned`, `ImageBased`, or `Mixed` [napi/src/lib.rs:13-19]().
*   **`ItemType`**: Identifies the nature of a positioned element: `Text`, `Image`, `Link`, or `FormField` [napi/src/lib.rs:22-28]().
*   **`OcrMode`**: Controls the selective OCR routing: `Off`, `Auto`, or `Force` [napi/src/lib.rs:31-40]().
*   **`PageContentSource`**: Tracks how page content was derived: `Native`, `Ocr`, or `Fused` [napi/src/lib.rs:43-48]().

### Result Structures
| Type | Description | Key Fields |
| :--- | :--- | :--- |
| `PdfResult` | Comprehensive processing output. | `markdown`, `pdf_type`, `page_count`, `pages_with_tables`, `has_encoding_issues` [napi/src/lib.rs:55-71]() |
| `OcrPdfResult` | Final output for OCR-integrated calls. | `markdown`, `pages` (Vec of `OcrPageResult`), `pages_routed_to_ocr` [napi/src/lib.rs:213-228]() |
| `PdfClassification` | Lightweight detection output. | `pdf_type`, `page_count`, `pages_needing_ocr`, `confidence` [napi/src/lib.rs:81-88]() |
| `TextItem` | A single positioned element. | `text`, `x`, `y`, `width`, `height`, `font`, `is_bold`, `link_url`, `mcid` [napi/src/lib.rs:91-118]() |
| `RegionText` | Result of a targeted extraction. | `text`, `needs_ocr` (signals unreliable text), `ocr_reason` [napi/src/lib.rs:129-136]() |
| `PageRegions` | Page-specific bounding boxes. | `page`, `regions` (Vec of `[x1, y1, x2, y2]`) [napi/src/lib.rs:121-126]() |

Sources: [napi/src/lib.rs:12-228]()

## Build Pipeline and Platform Support

The project targets specific platforms to provide pre-built native binaries, removing the requirement for a Rust toolchain on the consumer's machine.

### Targets
The `package.json` defines the supported N-API targets, covering major OS and architecture combinations:
*   `x86_64-unknown-linux-gnu` / `musl` [napi/package.json:39-40]()
*   `aarch64-unknown-linux-gnu` / `musl` [napi/package.json:41-42]()
*   `aarch64-apple-darwin` (macOS Apple Silicon) [napi/package.json:43]()
*   `x86_64-pc-windows-msvc` (Windows x64) [napi/package.json:44]()

### Build Commands
The build is orchestrated via `@napi-rs/cli`:
*   **Release Build**: `napi build --platform --release` [napi/package.json:48]()
*   **Debug Build**: `napi build --platform` [napi/package.json:49]()

Sources: [napi/package.json:36-53]()

## Automated Publish Workflow

The NPM package is published automatically via GitHub Actions when the version in `napi/package.json` is updated on the `main` branch.

### Workflow Steps (`.github/workflows/publish.yml`)
1.  **Version Check**: Compares the `version` field in `napi/package.json` between the current commit and `HEAD~1` [.github/workflows/publish.yml:34-56]().
2.  **Cross-Platform Build**:
    *   Uses a strategy matrix to build for Linux (GNU/Musl), macOS (ARM64), and Windows [.github/workflows/publish.yml:62-84]().
    *   For `musl` targets, it utilizes `zig` and `cargo-zigbuild` via the `-x` flag [.github/workflows/publish.yml:76-80](), [.github/workflows/publish.yml:135]().
    *   Executes `bunx napi build --platform --release --target ${{ matrix.target }}` [.github/workflows/publish.yml:135]().
3.  **Smoke Testing**: Runs a `test.mjs` script on each target platform to verify binary integrity before publishing [.github/workflows/publish.yml:154-200]().
4.  **NPM Publish**: Downloads all platform artifacts and publishes the package with provenance [.github/workflows/publish.yml:214-231]().

Sources: [.github/workflows/publish.yml:1-231]()

## Usage and Testing

The package provides several top-level functions for different levels of inspection.

*   **`processPdf(buffer, pages?)`**: Full pipeline including classification and Markdown generation [napi/src/lib.rs:335-352]().
*   **`processPdfWithOcr(buffer, options?)`**: Unified entry point for native extraction with selective OCR fallback [napi/src/lib.rs:379-409]().
*   **`detectPdf(buffer)`**: Detailed metadata and layout analysis without full Markdown conversion [napi/src/lib.rs:412-429]().
*   **`classifyPdf(buffer)`**: High-speed classification to determine if a PDF needs OCR (~10-50ms) [napi/src/lib.rs:432-452]().
*   **`extractTextInRegions(buffer, pageRegions)`**: Targeted extraction for hybrid pipelines. Returns `needs_ocr` and `ocr_reason` to signal unreliable text [napi/src/lib.rs:509-537]().
*   **`detectVectorGridInRegion(buffer, page, region, dpi)`**: Detects table structures using vector graphics within a specific bounding box [napi/src/lib.rs:540-568]().

### Tagged PDF Support
In `extractTextWithPositions`, the `mcid` field is populated for tagged PDFs [napi/src/lib.rs:117](). This can be joined with structure elements extracted via `extractStructureElements` to recover semantic roles like `H1` or `Table` [napi/test.mjs:108-117]().

Sources: [napi/src/lib.rs:335-568](), [napi/test.mjs:1-186]()

---

# Page: Python Bindings (PyO3)

# Python Bindings (PyO3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [napi/src/lib.rs](napi/src/lib.rs)
- [napi/test.mjs](napi/test.mjs)
- [pdf_inspector.pyi](pdf_inspector.pyi)
- [pyproject.toml](pyproject.toml)
- [src/python.rs](src/python.rs)
- [tests/test_python.py](tests/test_python.py)

</details>



The `pdf-inspector` Python bindings provide a high-performance interface to the Rust core using [PyO3](https://pyo3.rs). These bindings allow Python developers to perform PDF classification, structured text extraction, and Markdown conversion without the overhead of a subprocess, while maintaining the safety and speed of the Rust implementation.

## Build and Installation

The Python bindings are built using `maturin`. This process compiles the Rust source code into a shared library that Python can import as a module.

*   **Build Tool**: `maturin` [pyproject.toml:1-3]()
*   **Module Name**: `pdf_inspector` [pyproject.toml:6]()
*   **Stubs**: `pdf_inspector.pyi` provides type hints for IDEs and static analysis [pdf_inspector.pyi:1-248]().
*   **Configuration**: The `pyproject.toml` file specifies the build backend and enabled features, specifically the `python` feature flag [pyproject.toml:28-29]().
*   **CI/CD**: Automated builds for Linux (x86_64, aarch64), macOS (Intel, Apple Silicon), and Windows are handled via GitHub Actions [ .github/workflows/publish-pypi.yml:83-123]().

### Local Development Setup
To build and install the bindings into your current Python environment:
```bash
pip install maturin
maturin develop --release
```
Sources: [pyproject.toml:1-3](), [pyproject.toml:28-29]()

## Data Mapping: Rust to Python

The bindings map internal Rust structures to Python classes decorated with `#[pyclass]`. Data flow typically involves calling a Rust API, wrapping the result in a `PyO3` compatible struct, and returning it to the Python interpreter.

### Code Entity Space Mapping

The following diagram illustrates how Python-exposed classes relate to the underlying Rust implementation types and internal enums.

**Python-Rust Entity Bridge**
```mermaid
graph TD
    subgraph "Python Space (pdf_inspector module)"
        PyResult["class PdfResult"]
        PyClassify["class PdfClassification"]
        PyItem["class TextItem"]
        PyRegion["class RegionText"]
        PyOcrResult["class OcrPdfResult"]
        PyOcrProv["class OcrPageProvenance"]
        PyStruct["class StructureElement"]
    end

    subgraph "Rust Core (src/)"
        RResult["struct PyPdfResult"]
        RClassify["struct PyPdfClassification"]
        RItem["struct PyTextItem"]
        RRegion["struct PyRegionText"]
        ROcrResult["struct PyOcrPdfResult"]
        ROcrProv["struct PyOcrPageProvenance"]
        RType["enum PdfType"]
    end

    PyResult -- "implements" --> RResult
    PyClassify -- "implements" --> RClassify
    PyItem -- "implements" --> RItem
    PyRegion -- "implements" --> RRegion
    PyOcrResult -- "implements" --> ROcrResult
    PyOcrProv -- "implements" --> ROcrProv
    
    RResult -- "maps string from" --> RType

    style PyResult stroke-dasharray: 5 5
    style PyClassify stroke-dasharray: 5 5
```
Sources: [src/python.rs:15-54](), [src/python.rs:111-132](), [src/python.rs:148-177](), [src/python.rs:194-209](), [src/python.rs:226-238](), [pdf_inspector.pyi:5-156]()

## Core Wrapper Types

### PyPdfResult
The primary return type for `process_pdf` and `detect_pdf`. It contains comprehensive document analysis.
*   **`pdf_type`**: A string representation of `PdfType` ("text_based", "scanned", "image_based", or "mixed") [src/python.rs:18-20]().
*   **`markdown`**: The generated Markdown string, or `None` if in detection-only mode [src/python.rs:21-23]().
*   **`is_complex_layout`**: Boolean indicating if tables or multiple columns were detected [src/python.rs:42-44]().
*   **`pages_needing_ocr`**: 1-indexed list of pages where text extraction failed or was poor quality [src/python.rs:30-32]().
*   **`has_encoding_issues`**: Flag indicating broken font encodings (mojibake) [src/python.rs:51-53]().

### PyOcrPdfResult
A specialized result for the `process_pdf_with_ocr` pipeline, including timing and provenance data.
*   **`pages`**: A list of `PyOcrPageResult` containing per-page markdown and metadata [src/python.rs:153-154]().
*   **`pages_routed_to_ocr`**: Tracks which pages were actually processed by an OCR engine [src/python.rs:160]().
*   **`ocr_time_ms`**: Total time spent in OCR inference [src/python.rs:176]().

### PyTextItem
Represents an individual text fragment with its geometric and typographic properties.
*   **Coordinates**: `x`, `y`, `width`, `height` (standardized PDF points) [src/python.rs:271-274]().
*   **Typography**: `font`, `font_size`, `is_bold`, `is_italic` [src/python.rs:275-279]().
*   **Marked Content**: Includes `mcid` (Marked Content ID) to join with structure tree data [src/python.rs:286]().

Sources: [src/python.rs:15-288](), [pdf_inspector.pyi:5-156]()

## API Functions and Data Flow

The Python API mirrors the Rust library's high-level functions, providing both file-path and byte-buffer variants.

**Processing Data Flow (OCR Example)**
```mermaid
sequenceDiagram
    participant P as Python Script
    participant B as PyO3 Bindings (src/python.rs)
    participant R as Rust Core (src/lib.rs)

    P->>B: process_pdf_with_ocr("doc.pdf", mode="auto")
    B->>B: Validate mode string ("off"|"auto"|"force")
    B->>R: Call Rust process_pdf_with_ocr logic
    Note over R: Native Extract -> Quality Check -> Selective OCR
    R-->>B: Return PyOcrPdfResult wrapper
    B-->>P: Return OcrPdfResult object
```
Sources: [src/python.rs:374-428](), [pdf_inspector.pyi:165-196]()

### Primary Functions

| Function | Stub Definition | Purpose |
| :--- | :--- | :--- |
| `process_pdf` | `process_pdf(path, pages)` | Full Markdown extraction from file [pdf_inspector.pyi:157]() |
| `process_pdf_with_ocr` | `process_pdf_with_ocr(path, ...)` | Integrated Native + OCR pipeline [pdf_inspector.pyi:165]() |
| `detect_pdf` | `detect_pdf(path)` | Metadata and type detection only [pdf_inspector.pyi:198]() |
| `classify_pdf` | `classify_pdf(path)` | Fast classification without layout analysis [pdf_inspector.pyi:206]() |
| `extract_text_with_positions` | `extract_text_with_positions(path, pages)` | Detailed glyph-level positioning [pdf_inspector.pyi:222]() |
| `extract_structure_elements` | `extract_structure_elements(path, pages)` | Semantic tags from Tagged PDFs [pdf_inspector.pyi:230]() |
| `extract_text_in_regions` | `extract_text_in_regions(path, page_regions)` | Targeted extraction for specific bounding boxes [pdf_inspector.pyi:238]() |

Sources: [src/python.rs:307-550](), [pdf_inspector.pyi:157-248]()

## Usage Example

The following example demonstrates how to use the selective OCR capabilities via the Python bindings.

```python
import pdf_inspector

# Process with automatic OCR routing for low-quality pages
result = pdf_inspector.process_pdf_with_ocr(
    "mixed_doc.pdf",
    mode="auto",
    dpi=300,
    minimum_confidence=0.6
)

print(f"Total pages: {result.page_count}")
print(f"Pages that used OCR: {result.pages_routed_to_ocr}")

for page in result.pages:
    print(f"Page {page.page_number} source: {page.provenance.source}")
    # page.markdown contains the fused native/OCR text
```
Sources: [tests/test_python.py:87-105](), [pdf_inspector.pyi:165-181]()

## Error Handling

Internal Rust errors (e.g., file not found, invalid PDF structure) are propagated through the PyO3 bridge. In the Python layer, these manifest as exceptions. 

*   **`PyValueError`**: Used when arguments like `mode` or `page_numbers` are invalid [src/python.rs:3](), [src/python.rs:383]().
*   **Result Wrapping**: Most functions return a `PyResult<T>`, where `Err` variants are converted by PyO3 into Python `RuntimeError` or similar exceptions if not explicitly mapped [src/python.rs:315](), [src/python.rs:347]().

Sources: [src/python.rs:3](), [src/python.rs:383-393](), [tests/test_python.py:112-123]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/dump_ops.rs](src/bin/dump_ops.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)

</details>



The `pdf-inspector` crate provides three binary tools designed for high-level document conversion, classification, and low-level debugging. These tools leverage the core Rust library to provide command-line access to the PDF processing pipeline.

### Tool Overview

| Tool | Binary Name | Primary Purpose | Key Features |
|:---|:---|:---|:---|
| **PDF to Markdown** | `pdf2md` | Semantic text extraction | Page selection, JSON output, layout preservation, OCR integration. |
| **PDF Detector** | `detect-pdf` | Classification | Scanned vs. Text-based detection, layout complexity analysis. |
| **Operator Dumper** | `dump_ops` | Low-level Debugging | Content stream inspection, operator searching, graphics state debugging. |

Sources: [src/bin/pdf2md.rs:1-12](), [src/bin/detect_pdf.rs:1-6](), [src/bin/dump_ops.rs:1-9]()

---

### 1. pdf2md (PDF to Markdown)

`pdf2md` is the primary CLI tool for converting PDF documents into structured Markdown. It utilizes the `process_pdf_with_options` function to execute the full extraction pipeline [src/bin/pdf2md.rs:326-326]().

#### Implementation and Data Flow
The tool maps CLI arguments to the `PdfOptions` struct, which controls the `ProcessMode` and `MarkdownOptions` [src/bin/pdf2md.rs:306-324](). It includes a custom `json_escape` function to handle backslashes, double-quotes, and control characters for safe JSON output [src/bin/pdf2md.rs:23-41]().

**Data Flow Diagram: pdf2md Conversion**
```mermaid
graph TD
    subgraph "CLI_Entry_pdf2md_rs"
        A["main()"] --> B["parse_page_spec()"]
        A --> C["PdfOptions::new()"]
        A --> PM["ProcessMode::Full"]
    end

    subgraph "Core_Engine_lib_rs"
        C --> D["process_pdf_with_options()"]
        D --> E["PdfProcessResult"]
    end

    subgraph "Output_Formatting_pdf2md_rs"
        E --> F{"--json flag?"}
        F -- "Yes" --> G["format_items_json()"]
        F -- "No" --> H["Markdown Output"]
        G --> J["json_escape()"]
    end
```
Sources: [src/bin/pdf2md.rs:23-41](), [src/bin/pdf2md.rs:68-110](), [src/bin/pdf2md.rs:236-269](), [src/bin/pdf2md.rs:326-326]()

#### Key Features
*   **Page Selection**: The `parse_page_spec` function allows users to define specific pages or ranges (e.g., `1,3,5-10`) using a `HashSet<u32>` for filtering [src/bin/pdf2md.rs:236-269]().
*   **Positioned JSON**: The `--json` flag (when used with `--raw`) triggers `extract_text_with_positions_pages_with_password`, returning detailed coordinates, font metadata, and `mcid` for every text element [src/bin/pdf2md.rs:104-110]().
*   **OCR Integration**: If the `ocr` feature is enabled, `pdf2md` can route pages to the vision subsystem using `process_pdf_with_ocr`, supporting `OcrMode`, `ModelDownloadPolicy`, and `RenderOptions` [src/bin/pdf2md.rs:4-8](), [src/bin/pdf2md.rs:360-366]().
*   **Layout Complexity**: It reports whether a document has complex features like tables or multiple columns via the `print_layout_info` helper, checking the `LayoutComplexity` struct [src/bin/pdf2md.rs:271-283]().
*   **OCR Diagnostics**: It provides per-page reasons for why OCR might be required, such as `scanned` or `suspected_garbled_text`, via `format_ocr_reasons_by_page` [src/bin/pdf2md.rs:43-57]().

---

### 2. detect-pdf (Classification & Analysis)

`detect-pdf` focuses on identifying the nature of the PDF (Text-Based, Scanned, Image-Based, or Mixed) and analyzing its layout without necessarily performing full text extraction.

#### Detection vs. Analysis
The tool operates in two primary modes:
1.  **Detect Only**: Calls `run_detect_only`, which uses `detect_pdf_type` to sample `Tj`/`TJ` operators via the `detector` module [src/bin/detect_pdf.rs:89-91](), [src/bin/detect_pdf.rs:175-175]().
2.  **Analyze**: Calls `run_analyze`, which uses `process_pdf_with_options` with `ProcessMode::Analyze` to identify tables and columns [src/bin/detect_pdf.rs:87-88](), [src/bin/detect_pdf.rs:130-130]().

**System Mapping: Detection Entities**
```mermaid
graph LR
    subgraph "CLI_Entities_detect_pdf_rs"
        BIN["detect-pdf binary"]
        RA["run_analyze()"]
        RD["run_detect_only()"]
    end

    subgraph "Logic_Entities_detector_rs"
        DPT["detect_pdf_type()"]
        EP["estimate_page_count_from_bytes()"]
    end

    subgraph "Logic_Entities_lib_rs"
        PPWO["process_pdf_with_options()"]
        PM["ProcessMode::Analyze"]
    end

    BIN --> RA
    BIN --> RD
    RD --> DPT
    RA --> PPWO
    RD -.-> EP
```
Sources: [src/bin/detect_pdf.rs:87-91](), [src/bin/detect_pdf.rs:130-130](), [src/bin/detect_pdf.rs:175-175](), [src/detector.rs:93-95]()

#### Classification Logic
The tool outputs the `PdfType`, which is determined by the `detector` module based on:
*   **Text Operators**: Presence of `Tj` or `TJ` operators [src/detector.rs:14-23]().
*   **Confidence Scores**: A value from 0.0 to 1.0 indicating the certainty of the classification [src/bin/detect_pdf.rs:189-194]().
*   **Page Count Hint**: Uses `estimate_page_count_from_bytes` to provide a hint even if the PDF structure is malformed and cannot be fully parsed by `lopdf` [src/bin/detect_pdf.rs:103-108](), [src/detector.rs:131-156]().

---

### 3. dump_ops (Low-level Inspector)

`dump_ops` is a specialized debugging utility that bypasses the high-level extraction logic to print raw PDF content stream operations. It is essential for diagnosing font encoding issues or coordinate transformations.

#### Implementation Details
The tool uses the `lopdf` crate to load the document and access page content streams [src/bin/dump_ops.rs:11-14](). It decompresses the streams and decodes them into individual operations using `lopdf::content::Content::decode` [src/bin/dump_ops.rs:20-24]().

**Key Functionality:**
*   **Page Targeting**: Users can specify a target page (defaulting to page 1) via CLI arguments [src/bin/dump_ops.rs:4-8]().
*   **Operator Search**: It supports a search string to find specific operators (e.g., `Tm` for text matrices or `Tj` for text strings). When a match is found, it prints the matching line and the subsequent 60 operations for context [src/bin/dump_ops.rs:27-38]().
*   **Raw Output**: Directly formats `lopdf::content::Operation` objects into strings for inspection, allowing developers to see the exact parameters passed to PDF operators [src/bin/dump_ops.rs:25-26]().

Sources: [src/bin/dump_ops.rs:11-43]()

---

# Page: WebAssembly Bindings

# WebAssembly Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-wasm.yml](.github/workflows/publish-wasm.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [wasm/Cargo.toml](wasm/Cargo.toml)
- [wasm/src/lib.rs](wasm/src/lib.rs)

</details>



The `pdf-inspector-wasm` package provides browser-compatible WebAssembly (WASM) bindings for the `pdf-inspector` Rust core. It allows for high-performance PDF classification and structured Markdown extraction directly within the browser or Node.js environments without requiring native binary compilation or uploading PDF data to a server [[wasm/Cargo.toml:2-9]]().

## Overview and Implementation

The WASM subsystem is located in the `wasm/` directory and utilizes `wasm-bindgen` to create a bridge between Rust and TypeScript/JavaScript [[wasm/Cargo.toml:16-22]](). 

### Key Characteristics
- **Single-Threaded**: The build is configured for single-threaded execution, ensuring compatibility across all modern browsers without requiring Cross-Origin Isolation (COOP/COEP) headers.
- **Embedded Assets**: CJK Character Maps (CMaps) are handled by the core library which is compiled into the WASM binary, allowing for robust font decoding in environments without a filesystem [[wasm/Cargo.toml:19-19]]().
- **Zero-Dependency Extraction**: All processing happens locally on the `Uint8Array` provided by the caller via the `processPdf` or `classifyPdf` surface [[wasm/src/lib.rs:62-64]]().
- **Optimized Binary**: The release profile uses `opt-level = "s"` and `lto = true` to minimize the WASM payload size, while `wasm-opt` is disabled to avoid validation issues with `rustc` 1.95 bulk-memory instructions [[wasm/Cargo.toml:27-37]]().

### Data Flow Diagram

The following diagram illustrates the flow from JavaScript call sites through the `wasm-bindgen` bridge into the Rust core.

**WASM API Execution Flow**
```mermaid
graph TD
    subgraph "JavaScript Space"
        JS_CALL["processPdf(data, options)"]
        JS_OPTS["ProcessOptions interface"]
        JS_RES["PdfProcessResult interface"]
    end

    subgraph "WASM Bridge (wasm/src/lib.rs)"
        INIT["initialize()"]
        DESER["deserialize_options()"]
        BUILD["build_options()"]
        EXEC["pdf_inspector::process_pdf_mem()"]
        SER["serialize()"]
    end

    subgraph "Rust Core (src/lib.rs)"
        CORE_PROC["process_pdf_mem"]
    end

    JS_CALL --> INIT
    INIT --> DESER
    DESER --> BUILD
    BUILD --> EXEC
    EXEC --> CORE_PROC
    CORE_PROC --> SER
    SER --> JS_RES
```
Sources: [[wasm/src/lib.rs:225-231]](), [[wasm/src/lib.rs:178-184]](), [[wasm/src/lib.rs:186-219]]()

## API Surface

The WASM module exports a set of functions and types defined via a `typescript_custom_section` in the bridge code [[wasm/src/lib.rs:8-67]]().

### Exported Functions

| Function | Purpose | Return Type |
| :--- | :--- | :--- |
| `processPdf` | Full extraction including Markdown generation. | `PdfProcessResult` |
| `detectPdf` | High-level classification and layout analysis. | `PdfProcessResult` |
| `classifyPdf` | Lightweight classification (matches Node.js API). | `PdfClassification` |
| `extractText` | Plain text extraction only. | `string` |
| `version` | Returns the package version. | `string` |

Sources: [[wasm/src/lib.rs:62-66]]()

### Exported Types

The bridge maps internal Rust structures to TypeScript interfaces to ensure type safety for consumers.

- **`ProcessOptions`**: Configures the extraction, including `pages` (1-indexed), `password`, and `profile` ("fidelity" vs "compact") [[wasm/src/lib.rs:13-24]]().
- **`PdfProcessResult`**: Contains the generated `markdown`, `pdfType`, `pageCount`, and `layout` complexity metrics [[wasm/src/lib.rs:40-52]]().
- **`LayoutComplexity`**: Identifies which pages contain tables or multi-column layouts [[wasm/src/lib.rs:32-38]]().
- **`PdfClassification`**: A lightweight result shape that provides `pdfType`, `pageCount`, `pagesNeedingOcr` (0-indexed for Node.js parity), and `confidence` [[wasm/src/lib.rs:54-60]]().

## Implementation Details

### Option Mapping
The `WasmProcessOptions` struct handles the transition from JavaScript's camelCase to Rust's snake_case using `serde` [[wasm/src/lib.rs:69-77]](). The `build_options` function validates these inputs, specifically ensuring that page numbers are 1-indexed; providing `0` results in a `JsValue` error [[wasm/src/lib.rs:186-197]]().

### Error Handling
Errors in the Rust core are caught and converted into JavaScript `Error` objects via the `js_error` helper, which formats the context and error message for the browser console [[wasm/src/lib.rs:174-176]](). The bridge also sets up `console_error_panic_hook` once during initialization to provide readable Rust panics in the browser console [[wasm/src/lib.rs:225-227]]().

### Bridge Logic Entity Mapping
The following diagram maps the WASM-specific wrapper types to their corresponding core Rust types.

**Type Mapping: WASM to Core**
```mermaid
classDiagram
    class WasmPdfProcessResult {
        +pdf_type: &'static str
        +markdown: Option~String~
        +layout: WasmLayoutComplexity
    }
    class PdfProcessResult {
        +pdf_type: PdfType
        +markdown: Option~String~
        +layout: LayoutComplexity
    }
    class WasmProcessOptions {
        +pages: Option~Vec~u32~~
        +profile: Option~WasmMarkdownProfile~
    }
    class PdfOptions {
        +pages: Option~Vec~u32~~
        +markdown: MarkdownOptions
    }

    WasmPdfProcessResult --|> PdfProcessResult : From implementation
    WasmProcessOptions ..> PdfOptions : build_options()
```
Sources: [[wasm/src/lib.rs:135-154]](), [[wasm/src/lib.rs:186-219]]()

## Build and Publish Workflow

### Build Process
The package is built using `wasm-pack`. The build is configured to target `web` and uses the `--scope firecrawl` flag to publish under the `@firecrawl` organization [[.github/workflows/publish-wasm.yml:100-100]](). 

```bash
wasm-pack build wasm --target web --scope firecrawl --out-dir pkg --release
```
Sources: [[.github/workflows/publish-wasm.yml:100-100]]()

### CI/CD and Automated Publishing
The project uses GitHub Actions to automate version checks and publishing:

1.  **Version Sync Check**: The `check-version` job uses a Python script `scripts/version.py` to ensure that `wasm/Cargo.toml` version changes are synced and that the version hasn't already been published to NPM [[.github/workflows/publish-wasm.yml:32-32]](), [[.github/workflows/publish-wasm.yml:62-66]]().
2.  **Metadata Injection**: After the `wasm-pack` build, a Node.js script modifies the generated `pkg/package.json` to set the correct package name (`@firecrawl/pdf-inspector-wasm`), description, repository, and homepage [[.github/workflows/publish-wasm.yml:102-115]]().
3.  **Publish Pipeline**: Triggered on changes to `wasm/Cargo.toml` on the `main` branch. It publishes to NPM with `--provenance` to provide a verifiable link between the package and the source code [[.github/workflows/publish-wasm.yml:148-148]]().

Sources: [[.github/workflows/publish-wasm.yml:1-7]](), [[.github/workflows/publish-wasm.yml:102-115]](), [[.github/workflows/publish-wasm.yml:148-148]]()

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration_tests.rs](tests/integration_tests.rs)
- [tests/ocr_tests.rs](tests/ocr_tests.rs)

</details>



The `pdf-inspector` project maintains a robust testing infrastructure designed to handle the inherent complexity of PDF parsing, font encoding, and layout analysis. The system combines unit tests for core logic, extensive integration tests using real-world PDF fixtures, and specialized debugging tools for inspecting low-level PDF content streams and OCR pipelines.

## Test Infrastructure Overview

The testing suite is primarily located in the `tests/` directory and is integrated into the project's CI/CD pipeline. It ensures that changes to the extraction engine do not regress on complex document layouts or font mappings.

### CI Pipeline
The project uses GitHub Actions to enforce code quality and correctness. The CI workflow includes:
*   **Automated Testing**: Runs `cargo test --verbose` on every push to ensure no regressions [ .github/workflows/ci.yml:30-31]().
*   **Linting and Formatting**: Enforces `rustfmt` and `clippy` standards across the main crate and the WASM bindings [ .github/workflows/ci.yml:48-53](), [ .github/workflows/ci.yml:71-72]().
*   **Cross-Platform Builds**: Validates builds on both Linux and macOS [ .github/workflows/ci.yml:78-79]().
*   **WASM Validation**: Ensures WebAssembly bindings compile and pass tests in a Node.js environment [ .github/workflows/ci.yml:128-129]().

### Test Organization
The codebase separates tests into four main categories:

| Test Category | Location | Purpose |
| :--- | :--- | :--- |
| **Unit Tests** | Inline in `src/` files | Validates individual functions like `group_into_lines` or `DetectionConfig` defaults [ tests/integration_tests.rs:3-6](). |
| **Integration Tests** | `tests/integration_tests.rs` | End-to-end validation of the processing pipeline using PDF files [ tests/integration_tests.rs:1-14](). |
| **OCR Tests** | `tests/ocr_tests.rs` | Validates the OCR routing logic, model loading, and fusion of native/OCR text [ tests/ocr_tests.rs:1-11](). |
| **Regression Snapshots** | `tests/snapshots/` | Golden files used to compare Markdown output against known good versions. |

**Sources:** [ .github/workflows/ci.yml:1-130](), [ tests/integration_tests.rs:1-14](), [ tests/ocr_tests.rs:1-11]()

## Integration and Regression Testing

The integration test suite is the primary defense against regressions in layout analysis and table detection. It utilizes a set of fixture PDFs to verify that the library correctly identifies document types via `detect_pdf_type`, extracts text in specific regions, and generates accurate Markdown [ tests/integration_tests.rs:7-14](). The suite includes utilities like `make_text_pdf` and `make_recurring_contextual_folio_pdf` to generate minimal PDF files programmatically for targeted testing of edge cases like malformed pages or recurring footers [ tests/integration_tests.rs:17-82](), [ tests/integration_tests.rs:84-156]().

Specialized OCR integration tests in `tests/ocr_tests.rs` verify the `process_pdf_with_ocr_mem` pipeline, ensuring that pages are correctly routed to OCR when native text is garbled and that the results are fused appropriately [ tests/ocr_tests.rs:108-144]().

For details on how to add new fixtures and update golden files, see **[Integration Tests and Snapshot Regression](#7.1)**.

### Testing Workflow Diagram
The following diagram illustrates how the `integration_tests.rs` suite interacts with the core library entities.

**Integration Test Data Flow**
```mermaid
graph TD
    subgraph "Test_Fixtures"
        ["tests/fixtures/*.pdf"]
        ["tests/snapshots/*.snap"]
    end

    subgraph "Integration_Test_Suite_[tests/integration_tests.rs]"
        ["test_process_pdf_mem"]
        ["test_extract_tables_in_regions"]
        ["test_detection_logic"]
    end

    subgraph "Core_Library_API_[src/lib.rs]"
        ["process_pdf_mem"]
        ["extract_tables_in_regions_mem"]
        ["detect_pdf_type"]
    end

    ["tests/fixtures/*.pdf"] --> ["test_process_pdf_mem"]
    ["tests/fixtures/*.pdf"] --> ["test_extract_tables_in_regions"]
    ["tests/fixtures/*.pdf"] --> ["test_detection_logic"]

    ["test_process_pdf_mem"] --> ["process_pdf_mem"]
    ["test_extract_tables_in_regions"] --> ["extract_tables_in_regions_mem"]
    ["test_detection_logic"] --> ["detect_pdf_type"]

    ["process_pdf_mem"] -- "Compare Result" --> ["tests/snapshots/*.snap"]
```
**Sources:** [ tests/integration_tests.rs:7-14](), [ tests/integration_tests.rs:17-82]()

## Debugging and Inspection Tools

When extraction fails or produces "garbage" text, the project provides several layers of debugging tools.

### Structured Logging
The library uses the `log` and `env_logger` crates. By setting the `RUST_LOG` environment variable, developers can see detailed traces of:
*   **Content Stream Parsing**: Individual PDF operators (e.g., `Tj`, `Tm`, `Do`) as they are processed.
*   **Font Mapping**: Decisions made by the `CMapDecisionCache` and `ToUnicode` parser.
*   **Table Detection**: Scoring and clustering logic for rectangle-based and line-based detection.
*   **OCR Routing**: Decisions to skip or invoke OCR based on text quality signals [ tests/ocr_tests.rs:148-168]().

### The dump_ops Binary
For low-level inspection, the `dump_ops` utility allows developers to see the raw sequence of PDF operators within a page's content stream. This is essential for identifying whether a problem lies in the PDF's encoding or the library's state machine.

For specific debugging workflows and logging targets, see **[Debugging Techniques](#7.2)**.

### Debugging Entity Mapping
This diagram bridges the high-level debugging concepts to the specific code entities responsible for providing diagnostic data.

**Debugging and Logging Architecture**
```mermaid
graph LR
    subgraph "Diagnostic_Tools"
        ["bin/dump_ops.rs"]
        ["RUST_LOG_Variable"]
    end

    subgraph "Internal_Observability"
        ["content_stream.rs:ContentStreamParser"]
        ["tounicode.rs:ToUnicode"]
        ["detect_rects.rs:TableDetection"]
        ["vision/mod.rs:OcrPipeline"]
    end

    ["bin/dump_ops.rs"] -- "Parses" --> ["content_stream.rs:ContentStreamParser"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["content_stream.rs:ContentStreamParser"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["tounicode.rs:ToUnicode"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["detect_rects.rs:TableDetection"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["vision/mod.rs:OcrPipeline"]
```
**Sources:** [ tests/integration_tests.rs:1-14](), [ tests/ocr_tests.rs:4-11](), [ .github/workflows/ci.yml:30-31]()

---
**Child Pages:**
*   [Integration Tests and Snapshot Regression](#7.1)
*   [Debugging Techniques](#7.2)

---

# Page: Integration Tests and Snapshot Regression

# Integration Tests and Snapshot Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration_tests.rs](tests/integration_tests.rs)
- [tests/ocr_tests.rs](tests/ocr_tests.rs)
- [tests/snapshots/2013-app2.md](tests/snapshots/2013-app2.md)
- [tests/snapshots/nexo-price-en.md](tests/snapshots/nexo-price-en.md)
- [tests/snapshots/td9264.md](tests/snapshots/td9264.md)
- [tests/snapshots/thermo-freon12.md](tests/snapshots/thermo-freon12.md)

</details>



The `pdf-inspector` integration test suite provides end-to-end validation of the PDF processing pipeline, ensuring that changes to font parsing, layout analysis, or table detection do not introduce regressions. It utilizes **snapshot testing** (also known as golden file testing) to compare current engine output against verified "truth" files.

## Test Infrastructure Overview

The integration suite is centered around `tests/integration_tests.rs`, which orchestrates tests using a collection of real-world PDF fixtures and expected Markdown snapshots.

### Directory Structure
*   **`tests/fixtures/`**: Contains various PDF files representing different edge cases, such as `td9264.pdf` (multi-column legal text) and `nexo-price-en.pdf` (dense technical pricing) [tests/integration_tests.rs:1-14]().
*   **`tests/snapshots/`**: Contains `.md` files that represent the expected output of the extraction engine. These are the "golden files" used for regression comparison [tests/snapshots/thermo-freon12.md:1-10]().
*   **`tests/integration_tests.rs`**: The main test runner containing unit-like tests for internal types and large-scale integration tests [tests/integration_tests.rs:1-14]().
*   **`tests/ocr_tests.rs`**: Specialized integration tests for the OCR pipeline, requiring the `ocr` feature and external model files [tests/ocr_tests.rs:1-11]().

### Integration Data Flow
The following diagram illustrates how a PDF fixture is processed and validated against a snapshot.

**Integration Test Execution Flow**
```mermaid
graph TD
    subgraph "Test_Runner [tests/integration_tests.rs]"
        A["PDF_Fixture [tests/fixtures/*.pdf]"] --> B["process_pdf_mem()"]
        B --> C["Markdown_Output"]
        D["Snapshot_File [tests/snapshots/*.md]"] --> E["String_Comparison"]
        C --> E
        E --> F{"Match?"}
        F -- "Yes" --> G["Test_Pass"]
        F -- "No" --> H["Test_Fail_or_Update"]
    end
```
Sources: [tests/integration_tests.rs:7-11](), [tests/snapshots/2013-app2.md:1-15]()

---

## Test Categories and Coverage

The suite covers specific functional areas of the library to ensure modular reliability.

### 1. Detection and Classification
Tests validate that the `detector` module correctly identifies the type of PDF and respects `DetectionConfig` settings.
*   **Default Config**: Ensures `ScanStrategy::Sample(8)` is the default [tests/integration_tests.rs:3]().
*   **Custom Config**: Validates that custom thresholds for text-to-page ratios are respected [tests/integration_tests.rs:11-13]().
*   **Type Equality**: Validates `PdfType` variants like `TextBased`, `Scanned`, `ImageBased`, and `Mixed` [tests/integration_tests.rs:13]().

### 2. Text Grouping and Layout
Validates the logic in `extractor::group_into_lines` and `TextLine` methods.
*   **Line Text Assembly**: Tests that `TextLine` correctly joins `TextItem` objects with appropriate spacing [tests/integration_tests.rs:4-6]().
*   **Item Creation**: Validates `TextItem` property assignment including coordinates and page indices [tests/integration_tests.rs:13]().

### 3. Region and Table Extraction
Integration tests specifically target specialized extraction modes:
*   **Region Extraction**: `extract_text_in_regions_mem` ensures text is only pulled from defined bounding boxes [tests/integration_tests.rs:9-10]().
*   **Vector Grid Detection**: `detect_vector_grid_in_region_mem` validates that line-based tables are identified via vector graphics [tests/integration_tests.rs:8]().

### 4. OCR Pipeline Validation
Located in `tests/ocr_tests.rs`, these tests verify the hybrid native/OCR routing logic:
*   **Pipeline Routing**: `complete_ocr_pipeline_routes_and_assembles_a_scanned_fixture` ensures scanned pages are correctly routed to the OCR engine and fused with native text [tests/ocr_tests.rs:108-144]().
*   **Native Recovery**: `auto_recovers_credible_native_text_before_loading_ocr_models` tests the optimization where high-quality native text (even in complex encodings like `Identity-H`) bypasses OCR [tests/ocr_tests.rs:148-168]().
*   **Garbage Rejection**: `auto_rejects_garbled_native_recovery_and_continues_to_ocr` ensures that if native text recovery results in mojibake, the system falls back to OCR [tests/ocr_tests.rs:172-188]().

### 5. Snapshot Regression Tests
These are the primary integration tests that process full documents and compare the resulting Markdown. Key fixtures include:

| Fixture | Focus Area | Snapshot File |
| :--- | :--- | :--- |
| `2013-app2.pdf` | Complex multi-page tables, Tagged PDF structure [tests/snapshots/2013-app2.md:1-10]() | `2013-app2.md` |
| `td9264.pdf` | Multi-column legal text, nested layouts [tests/snapshots/td9264.md:1-5]() | `td9264.md` |
| `nexo-price-en.pdf` | Dense pricing tables, mixed Korean/English [tests/snapshots/nexo-price-en.md:1-7]() | `nexo-price-en.md` |
| `thermo-freon12.pdf` | Technical SI units, saturation property tables [tests/snapshots/thermo-freon12.md:48-52]() | `thermo-freon12.md` |

Sources: [tests/snapshots/2013-app2.md:1-40](), [tests/snapshots/td9264.md:1-20](), [tests/snapshots/nexo-price-en.md:1-9](), [tests/snapshots/thermo-freon12.md:46-50](), [tests/ocr_tests.rs:108-168]()

---

## Implementation Details

### Synthetic PDF Generation
To test specific parser behaviors without large binary blobs, `integration_tests.rs` includes helpers to generate valid PDF buffers in memory:
*   `make_text_pdf(content, media_box)`: Constructs a valid `%PDF-1.4` buffer with a single page [tests/integration_tests.rs:17-82]().
*   `make_recurring_contextual_folio_pdf()`: Generates a 4-page PDF with repeating footers to test header/footer stripping logic [tests/integration_tests.rs:84-156]().
*   `make_pdf_with_malformed_unselected_page()`: Creates a PDF with a broken stream (`BI` without `ID/EI`) to test error resilience [tests/integration_tests.rs:158-228]().

### Code-to-System Mapping
The integration tests bridge high-level library functions with the underlying processing types.

**API to Entity Mapping**
```mermaid
graph LR
    subgraph "Public_API [src/lib.rs]"
        P1["process_pdf_mem()"]
        P2["extract_text_in_regions_mem()"]
        P3["extract_tables_in_regions_mem()"]
    end

    subgraph "Internal_Types [src/types.rs]"
        T1["TextItem"]
        T2["TextLine"]
        T3["PdfProcessResult"]
    end

    subgraph "Integration_Tests [tests/integration_tests.rs]"
        IT1["test_text_line_text_method"]
        IT2["test_detection_config_default"]
        IT3["make_text_pdf()"]
    end

    IT1 --> T2
    IT3 --> P1
    P1 --> T3
    P2 --> T1
```
Sources: [tests/integration_tests.rs:7-14](), [tests/integration_tests.rs:17-45](), [tests/integration_tests.rs:215-227]()

---

## Adding New Regression Tests

To add a new test for a specific PDF bug or feature:

1.  **Add Fixture**: Place the PDF in `tests/fixtures/`.
2.  **Create Test Case**: Add a new `#[test]` function in `tests/integration_tests.rs`. Use `include_bytes!` to load the fixture.
3.  **Generate Snapshot**: Run the `pdf2md` CLI tool to generate the initial "golden" markdown and save it to `tests/snapshots/`.
4.  **Verify**: Manually inspect the generated Markdown (e.g., check table alignment in `thermo-freon12.md` [tests/snapshots/thermo-freon12.md:48-52]()).
5.  **Commit**: Commit both the PDF fixture and the `.md` snapshot.

Sources:
- `tests/integration_tests.rs` [1-228]()
- `tests/ocr_tests.rs` [1-188]()
- `tests/snapshots/thermo-freon12.md` [48-52]()
- `tests/snapshots/2013-app2.md` [1-10]()
- `tests/snapshots/td9264.md` [1-20]()
- `tests/snapshots/nexo-price-en.md` [1-10]()

---

# Page: Debugging Techniques

# Debugging Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/debugging.md](docs/debugging.md)
- [src/bin/dump_ops.rs](src/bin/dump_ops.rs)

</details>



This page details the tools and methodologies for diagnosing issues within the `pdf-inspector` pipeline. Because PDF processing involves complex interactions between coordinate systems, font encodings, and geometric heuristics, the codebase relies heavily on structured logging and specialized inspection binaries rather than traditional step-through debugging.

## RUST_LOG Structured Logging

The primary mechanism for debugging is the `RUST_LOG` environment variable. The codebase uses the `log` crate to emit detailed state information from specific subsystems. Setting `RUST_LOG` allows you to isolate issues in font mapping, layout analysis, or table detection without overwhelming the console with unrelated data [docs/debugging.md:1-4]().

### Subsystem Log Targets

| Target | Purpose | Common Use Case |
|:---|:---|:---|
| `pdf_inspector::extractor::content_stream` | PDF Operator Trace | Debugging missing text or incorrect `CTM` (Current Transformation Matrix) shifts [docs/debugging.md:6-7](). |
| `pdf_inspector::extractor::fonts` | Font Metadata & Encodings | Diagnosing Mojibake, CID mapping failures, or missing glyph widths [docs/debugging.md:9-10](). |
| `pdf_inspector::tounicode` | CMap Parsing | Inspecting how `/ToUnicode` streams are parsed into character maps [docs/debugging.md:12-13](). |
| `pdf_inspector::extractor::layout` | Column & Reading Order | Debugging horizontal projection histograms and column boundary detection [docs/debugging.md:18-19](). |
| `pdf_inspector::markdown::analysis` | Font Stats & Thresholds | Investigating why a line wasn't identified as a heading or a paragraph break [docs/debugging.md:21-22](). |
| `pdf_inspector::tables` | Table Detection | Tracing Union-Find clustering for rects or line-grid construction [docs/debugging.md:24-25](). |
| `pdf_inspector::detector` | PDF Classification | Debugging why a PDF was flagged as `Scanned` instead of `TextBased` [docs/debugging.md:29](). |

### Logging Data Flow
The following diagram illustrates how `RUST_LOG` captures state across the transformation pipeline.

**Diagram: Logging Tracepoints in the Extraction Pipeline**
```mermaid
graph TD
    subgraph "PDF_Source"
        A["lopdf::Document"]
    end

    subgraph "Extractor_Subsystem"
        B["content_stream.rs"]
        C["fonts.rs"]
        D["layout.rs"]
    end

    subgraph "Analysis_Subsystem"
        E["tables/mod.rs"]
        F["markdown/analysis.rs"]
    end

    A -->|"ops"| B
    B -->|"TextItems"| D
    C -.->|"Encodings"| B
    D -->|"Lines"| E
    E -->|"Grid"| F

    %% Log Points
    B -.->|"trace: op(Tj, Tm, q)"| L1["[content_stream]"]
    C -.->|"debug: CMap/Widths"| L2["[fonts]"]
    D -.->|"debug: Columns/Hist"| L3["[layout]"]
    E -.->|"debug: Clusters/Lines"| L4["[tables]"]
    F -.->|"debug: FontStats"| L5["[analysis]"]
```
**Sources:** [docs/debugging.md:1-29](), [src/bin/dump_ops.rs:11-25](), [AGENTS.md:23-48](), [CLAUDE.md:23-48]()

---

## Low-Level Inspection with `dump_ops`

The `dump_ops` binary [src/bin/dump_ops.rs:1-3]() allows for raw inspection of the PDF content stream. This is critical when text is missing or coordinates appear shifted, as it bypasses the internal state machine and shows exactly what operators are present in the PDF file [src/bin/dump_ops.rs:4-10]().

### Usage
```bash
# Dump all operations for page 1
cargo run --bin dump_ops -- file.pdf 1

# Search for a specific text fragment and see surrounding operators (60 lines context)
cargo run --bin dump_ops -- file.pdf 1 "TargetText"
```

### Implementation Details
The utility performs the following steps:
1. Loads the document via `lopdf::Document::load` [src/bin/dump_ops.rs:11-11]().
2. Locates the content stream IDs for the target page via `get_page_contents` [src/bin/dump_ops.rs:13-14]().
3. Decompresses the stream and decodes the operations using `lopdf::content::Content::decode` [src/bin/dump_ops.rs:20-24]().
4. Iterates through operations, printing their debug representation [src/bin/dump_ops.rs:25-34](). If a search string is provided, it filters for that string and provides a 60-line window of context [src/bin/dump_ops.rs:36-39]().

**Sources:** [src/bin/dump_ops.rs:1-43]()

---

## Common Debugging Workflows

### 1. Font Encoding & Mojibake
If the output contains gibberish (e.g., `(cid:123)` or random symbols), the issue lies in the font mapping.
*   **Check `RUST_LOG=pdf_inspector::extractor::fonts=debug`**: Look for font metadata and encoding resolution logs [docs/debugging.md:9-10]().
*   **Verify CMap Decisions**: Check if `tounicode.rs` is correctly parsing the `/ToUnicode` streams [docs/debugging.md:12-13]().
*   **Inspect `dump_ops`**: Look at the `Tj` or `TJ` operators. If the bytes inside the parentheses do not match standard ASCII/UTF-8 and there is no `/ToUnicode` map, the PDF is likely using a custom encoding [src/bin/dump_ops.rs:25-34]().

### 2. Layout & Reading Order
If text from a sidebar is interleaved into the middle of a paragraph:
*   **Check `RUST_LOG=pdf_inspector::extractor::layout=debug`**: This will print column detection and reading order logs [docs/debugging.md:18-19]().
*   **Histograms**: Layout analysis relies on horizontal projection histograms to find gutters between columns [AGENTS.md:54-55](), [CLAUDE.md:54-55]().

### 3. Table Detection Failures
The system uses multiple strategies including rectangle-based, line-based, and heuristic-based detection [AGENTS.md:53-53](), [CLAUDE.md:53-53]().
*   **Strategy Trace**: Set `RUST_LOG=pdf_inspector::tables=debug`. The logs will indicate which strategy (e.g., `detect_rects.rs` or `detect_lines.rs`) was attempted [docs/debugging.md:24-25]().
*   **Y-Gap Analysis**: For tables without borders, check `RUST_LOG=pdf_inspector::markdown::analysis=debug` to see how vertical gaps are being evaluated [docs/debugging.md:21-22]().

---

## Debugging Entity Mapping

The following diagram maps high-level debugging concepts to the specific code entities responsible for the logic.

**Diagram: Debugging Concepts to Code Entities**
| Natural Language Problem | Code Entity / Module | Log Target |
|:---|:---|:---|
| "Text is in the wrong order" | `extractor/layout.rs` | `pdf_inspector::extractor::layout` |
| "Table is missing its borders" | `tables/detect_lines.rs` | `pdf_inspector::tables` |
| "Headings are just normal text" | `markdown/analysis.rs` | `pdf_inspector::markdown::analysis` |
| "PDF is wrongly called 'Scanned'" | `detector.rs` | `pdf_inspector::detector` |
| "Characters are squares/gibberish" | `tounicode.rs` | `pdf_inspector::tounicode` |

**Diagram: Code Entity Interaction**
```mermaid
graph LR
    subgraph "CLI_Tools"
        bin1["pdf2md.rs"]
        bin2["detect-pdf.rs"]
        bin3["dump_ops.rs"]
    end

    subgraph "Core_Logic"
        L1["lib.rs::process_pdf_with_options"]
        D1["detector.rs::detect_pdf_type"]
        E1["extractor/mod.rs"]
    end

    bin1 --> L1
    bin2 --> D1
    bin3 -->|"raw_stream"| S1["lopdf::Document"]
    
    L1 --> D1
    L1 --> E1
    
    subgraph "Debugging_Surface"
        LOG["log::debug! / log::trace!"]
        ENV["RUST_LOG Env Var"]
    end

    D1 -.-> LOG
    E1 -.-> LOG
    LOG --> ENV
```
**Sources:** [docs/debugging.md:1-29](), [src/bin/dump_ops.rs:1-15](), [AGENTS.md:18-48](), [CLAUDE.md:18-48]()

---

# Page: External Data and Tagged PDF Support

# External Data and Tagged PDF Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/structure_tree.rs](src/structure_tree.rs)
- [src/tounicode.rs](src/tounicode.rs)

</details>



This section provides an overview of how `pdf-inspector` handles data external to the primary PDF content stream, including Adobe-licensed character maps (CMaps) for CJK languages and the semantic structure tree used in Tagged PDFs.

## Overview

While most PDF extraction relies on parsing content streams and internal font dictionaries, high-fidelity extraction—especially for CJK (Chinese, Japanese, Korean) documents and semantically complex layouts—requires additional data sources:

1.  **External Font Data**: Binary CMap files provided by Adobe are used to decode Character IDs (CIDs) when a PDF font lacks an internal `ToUnicode` map or uses standard predefined encodings.
2.  **Tagged PDF Structure**: The `/StructTreeRoot` provides a logical hierarchy (headings, tables, lists) that `pdf-inspector` uses to override geometric heuristics.

### System Integration

The following diagram illustrates how external assets and structure tree parsing integrate into the core extraction pipeline.

**Data Integration Pipeline**
```mermaid
graph TD
    subgraph "External_Assets"
        ["external/bcmaps/"] -- "169 Binary CMaps" --> ["BUILTIN_CMAPS"]
        ["adobe_korea1.rs"] -- "CID-to-Unicode" --> ["lookup_korea1()"]
    end

    subgraph "Code_Entity_Space"
        ["lopdf::Document"] -- "Catalog" --> ["StructTree::from_doc()"]
        ["StructTree::from_doc()"] -- "Parses" --> ["StructElement"]
        ["StructElement"] -- "MCID Mapping" --> ["mcid_to_roles()"]
        
        ["BUILTIN_CMAPS"] -- "Decodes" --> ["ToUnicodeCMap"]
        ["lookup_korea1()"] -- "Binary Search" --> ["ADOBE_KOREA1_CID_TO_UNICODE"]
        
        ["mcid_to_roles()"] -- "Enriches" --> ["TextItem"]
    end

    subgraph "Output_Logic"
        ["TextItem"] -- "Semantic Role" --> ["detect_struct.rs"]
        ["detect_struct.rs"] -- "Builds" --> ["Table"]
    end
```
**Sources:** [src/structure_tree.rs:1-10](), [src/adobe_korea1.rs:1-12](), [src/tounicode.rs:14-16]()

The font engine also employs a scoring mechanism to choose between different character mapping strategies when a font provides conflicting or sparse information.

**Font Decoding Decision Space**
```mermaid
graph TD
    subgraph "src/extractor/fonts.rs"
        ["CMapDecisionCache"] -- "Tracks" --> ["CMapDecision"]
        ["CMapDecision"] -- "Stores" --> ["primary_sample"]
        ["CMapDecision"] -- "Stores" --> ["remapped_sample"]
        ["CMapDecisionCache::consider()"] -- "Calls" --> ["score_text()"]
        ["score_text()"] -- "Result" --> ["CMapChoice"]
    end

    subgraph "src/tounicode.rs"
        ["build_cmap_entry_from_stream()"] -- "Orchestrates" --> ["ToUnicodeCMap::parse()"]
        ["build_cmap_entry_from_stream()"] -- "Fallback" --> ["build_fallback_cmap_for_type0()"]
        ["build_cmap_entry_from_stream()"] -- "Fallback" --> ["build_fallback_cmap_for_simple()"]
    end
```
**Sources:** [src/extractor/fonts.rs:17-64](), [src/tounicode.rs:32-95]()

---

## Child Pages

### [CJK CMaps and External Font Data](#8.1)
This page details the handling of CJK encodings using the 169 Adobe-licensed binary CMap files stored in `external/bcmaps/`. In WASM environments, these are embedded via `BUILTIN_CMAPS` [src/tounicode.rs:14-16](). It covers the loading of families such as `Adobe-Japan1`, `Adobe-CNS1`, `Adobe-GB1`, and `Adobe-Korea1`. It also explains the supplemental mapping provided in `src/adobe_korea1.rs` [src/adobe_korea1.rs:16-20](), which contains 17,056 entries for the `UniKS-UCS2` column. This is used by the font engine to resolve CID-keyed fonts when standard `ToUnicode` maps are missing or broken.

### [Tagged PDF and Structure Tree](#8.2)
This page covers the `src/structure_tree.rs` subsystem. It explains the parsing of the `/StructTreeRoot` from the document catalog and the construction of the `StructElement` tree [src/structure_tree.rs:3-7](). It details how `StructRole` enums (e.g., `H1-H6`, `P`, `Table`, `TR`, `TH`, `TD`, `Code`, `Figure`) are defined [src/structure_tree.rs:18-76]() and mapped to content via `MCID` (Marked Content ID). Finally, it describes how the system uses this semantic data to identify non-heading content [src/structure_tree.rs:96-123]() and build complex structures directly from the semantic hierarchy.

---

## Key Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `StructTree` | [src/structure_tree.rs:1-7]() | Entry point for parsing the logical structure of Tagged PDFs. |
| `StructRole` | [src/structure_tree.rs:18-76]() | Defines standard PDF semantic types (ISO 32000-1) and provides `is_non_heading_content` checks. |
| `lookup_korea1` | [src/adobe_korea1.rs:7-12]() | Performs binary search on `ADOBE_KOREA1_CID_TO_UNICODE` for CID decoding. |
| `ToUnicodeCMap` | [src/tounicode.rs:18-30]() | Core structure for holding CID-to-Unicode mappings, byte lengths, and passthrough settings. |
| `CMapDecisionCache` | [src/extractor/fonts.rs:17-27]() | Heuristic cache that decides between primary and remapped CMaps based on text scoring. |
| `glyph_to_char` | [src/glyph_names.rs:9-10]() | Maps Adobe Glyph List names (e.g., "A", "AEacute") to Unicode characters. |

**Sources:** [src/structure_tree.rs:18-76](), [src/adobe_korea1.rs:7-12](), [src/tounicode.rs:18-30](), [src/extractor/fonts.rs:17-27](), [src/glyph_names.rs:1-10]()

---

# Page: CJK CMaps and External Font Data

# CJK CMaps and External Font Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/tounicode.rs](src/tounicode.rs)

</details>



This page describes the handling of Chinese, Japanese, and Korean (CJK) character mappings within `pdf-inspector`. It details the external binary CMap (BCMap) resources, the logic for loading them at runtime, and supplemental mapping tables used to decode CID-keyed fonts.

## Overview and Purpose

PDF files frequently use CID-keyed fonts for CJK text to manage the vast number of glyphs in these languages. Unlike simple fonts that map 8-bit codes to glyphs, CID fonts map Character Identifiers (CIDs) to glyphs using CMap files. `pdf-inspector` includes 169 Adobe-licensed binary CMap files to ensure high-fidelity text extraction for documents using standard CJK character collections (Adobe-Japan1, Adobe-CNS1, Adobe-GB1, Adobe-Korea1). These assets are included in the crate distribution via `Cargo.toml` [Cargo.toml:14-17]().

## External BCMap Resources

The engine relies on a collection of binary CMap files located in the `external/bcmaps/` directory. These files are essential when a PDF refers to a named predefined CMap (e.g., `UniGB-UTF16-H`) rather than embedding the full mapping data [src/tounicode.rs:137-139]().

### Supported CJK Families
The library supports the following major CJK character collections:
*   **Adobe-GB1 / UniGB**: Simplified Chinese.
*   **Adobe-CNS1 / UniCNS**: Traditional Chinese.
*   **Adobe-Japan1 / UniJIS**: Japanese.
*   **Adobe-Korea1 / UniKS**: Korean.

### Loading and Parsing Logic
When the `ToUnicodeCMap::parse` function encounters a `usecmap` operator via `find_usecmap_name`, it identifies the external dependency [src/tounicode.rs:137-139](). The system then attempts to locate and load the corresponding binary file from the external data directory. For WebAssembly builds, these are embedded using the `include_dir` crate [src/tounicode.rs:14-16]().

The parser also handles `begincodespacerange` blocks to determine the byte width of source codes (typically 1 or 2 bytes for CJK) [src/tounicode.rs:110-134](). If a codespace is defined as 2-byte but all entries use 1-byte codes, the system handles this as a 1-byte encoding [src/tounicode.rs:172-177]().

**Sources:** [src/tounicode.rs:14-26](), [src/tounicode.rs:104-139](), [src/tounicode.rs:172-177](), [Cargo.toml:14-17]()

## CID-to-Unicode Data Flow

The following diagram illustrates how the system resolves a CID to a Unicode string, incorporating both embedded `ToUnicode` streams and external fallbacks.

### CID Resolution Pipeline
Title: "CID Resolution and Mapping Flow"
```mermaid
graph TD
    subgraph "PDF Entity Space"
        A["Font Dictionary"]
        B["ToUnicode Stream"]
        C["Encoding Name (e.g. /UniGB-UTF16-H)"]
    end

    subgraph "Code Entity Space"
        D["build_cmap_entry_from_stream()"]
        E["ToUnicodeCMap::parse()"]
        F["external/bcmaps/"]
        G["adobe_korea1.rs"]
        H["CMapEntry"]
    end

    A -->|"obj_num"| D
    B -->|"data"| E
    C -->|"usecmap"| F
    E -->|"Success"| H
    D -->|"If Sparse/Fail"| G
    G -->|"lookup_korea1()"| H
```
**Sources:** [src/tounicode.rs:32-37](), [src/tounicode.rs:104-105](), [src/adobe_korea1.rs:7-12]()

## Supplemental Mapping: Adobe-Korea1

For Korean documents where the `ToUnicode` mapping is missing or corrupt, `pdf-inspector` includes a hardcoded supplemental mapping table in `src/adobe_korea1.rs`.

### Implementation Details
*   **Data Structure**: The table `ADOBE_KOREA1_CID_TO_UNICODE` contains 17,056 entries mapping CIDs to Unicode codepoints [src/adobe_korea1.rs:16-17]().
*   **Lookup Mechanism**: The `lookup_korea1` function performs a binary search over the sorted static slice to retrieve the character [src/adobe_korea1.rs:7-12]().
*   **Source**: This data is derived from the official Adobe-Type-Tools `cid2code.txt` resources [src/adobe_korea1.rs:3-4]().

**Sources:** [src/adobe_korea1.rs:1-12](), [src/adobe_korea1.rs:16-50]()

## Integration with Font Handling

The CJK mapping logic is integrated into the broader font extraction pipeline via `src/extractor/fonts.rs`.

### CMap Decision Logic
The `CMapDecisionCache` is used to determine which mapping strategy yields the most "decodable" text. This is particularly important for CJK fonts where multiple mapping paths (embedded CMap vs. remapped CMap) might exist [src/extractor/fonts.rs:17-27](). The `consider` function scores text samples using `score_text` to decide between `CMapChoice::Primary` and `CMapChoice::Remapped` [src/extractor/fonts.rs:38-63]().

### Runtime Data Flow
Title: "Runtime Font Decoding Logic"
```mermaid
graph LR
    subgraph "Natural Language Space"
        "PDF Content Stream"
        "CJK Glyphs"
    end

    subgraph "Code Entity Space"
        CS["ContentStream Parser"]
        FT["src/extractor/fonts.rs"]
        TU["src/tounicode.rs"]
        BC["external/bcmaps/"]
        AK["src/adobe_korea1.rs"]
    end

    "PDF Content Stream" --> CS
    CS -->|"CID Bytes"| FT
    FT -->|"Request Mapping"| TU
    TU -->|"Search External"| BC
    TU -->|"Fallback"| AK
    AK -->|"Unicode Result"| "CJK Glyphs"
```

### Key Functions and Structs
| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ToUnicodeCMap` | Struct containing character maps, ranges, and byte length metadata. | [src/tounicode.rs:20-30]() |
| `build_cmap_entry_from_stream` | Orchestrates the creation of `CMapEntry` using primary and fallback data. | [src/tounicode.rs:32-37]() |
| `ToUnicodeCMap::parse` | Parses raw CMap text/binary and handles `begincodespacerange`. | [src/tounicode.rs:104-134]() |
| `lookup_korea1` | Provides a hardcoded fallback for Korean CID fonts. | [src/adobe_korea1.rs:7-12]() |
| `CMapDecisionCache` | Maintains heuristic scores for font decoding choices. | [src/extractor/fonts.rs:17-19]() |
| `CMapDecisionCache::consider` | Scores different CMap outputs to choose the best encoding. | [src/extractor/fonts.rs:38-63]() |
| `glyph_to_char` | Maps Adobe Glyph List names to Unicode characters. | [src/glyph_names.rs:9-10]() |

**Sources:** [src/tounicode.rs:20-95](), [src/extractor/fonts.rs:17-64](), [src/adobe_korea1.rs:1-12](), [src/glyph_names.rs:9-10]()

---

# Page: Tagged PDF and Structure Tree

# Tagged PDF and Structure Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/structure_tree.rs](src/structure_tree.rs)

</details>



The `pdf-inspector` utilizes the PDF Structure Tree (Tagged PDF) to derive high-fidelity semantic information that geometric heuristics alone cannot always capture. By parsing the `/StructTreeRoot`, the engine maps raw content stream items to logical roles like headings, list items, and table cells.

## Overview and Purpose

When a PDF is "Tagged," it contains an internal hierarchy of structure elements. This subsystem is responsible for:
1.  **Parsing the `/StructTreeRoot`**: Navigating the document catalog to find the root of the semantic tree [src/structure_tree.rs:238-245]().
2.  **Building the `StructElement` Tree**: Recursively resolving nodes, handling role maps (custom-to-standard tag mapping), and identifying leaf nodes (MCIDs) [src/structure_tree.rs:202-227]().
3.  **MCID-to-Role Mapping**: Creating a lookup table that allows the extraction engine to ask: "What is the semantic role of the text at this specific Marked Content ID?" [src/structure_tree.rs:265-274]().
4.  **Semantic Priority**: Determining if the structure tree is "well-formed" enough to override geometric layout heuristics for table detection and heading classification [src/tables/detect_struct.rs:3-5]().

**Sources:** [src/structure_tree.rs:1-8](), [src/structure_tree.rs:238-274](), [src/tables/detect_struct.rs:1-5]()

## The Structure Tree Pipeline

The following diagram illustrates how the `StructureTree` is built and then consumed by the Markdown and Table detection modules.

### Data Flow: PDF Catalog to Semantic Markdown
```mermaid
graph TD
    subgraph "PDF Data Space"
        Catalog["/Catalog"]
        STR["/StructTreeRoot"]
        RoleMap["/RoleMap"]
        K["/K (Kids)"]
    end

    subgraph "Code Entity Space: src/structure_tree.rs"
        ST_from_doc["StructTree::from_doc()"]
        ParseKids["parse_kids()"]
        SR_from_name["StructRole::from_name_with_role_map()"]
        MCID_Map["StructTree::mcid_to_roles()"]
    end

    subgraph "Downstream Consumers"
        TableDet["detect_tables_from_struct_tree()"]
        LineConv["resolve_line_struct_role()"]
    end

    Catalog -->|get StructTreeRoot| STR
    STR --> ST_from_doc
    ST_from_doc -->|Resolves| RoleMap
    ST_from_doc -->|Recursively calls| ParseKids
    ParseKids -->|Maps tags| SR_from_name
    ParseKids -->|Extracts| K
    
    MCID_Map -->|Provides Page -> MCID -> Role| TableDet
    MCID_Map -->|Provides Page -> MCID -> Role| LineConv
```
**Sources:** [src/structure_tree.rs:238-259](), [src/structure_tree.rs:181-196](), [src/structure_tree.rs:265-274]()

## Key Components

### StructRole Enum
The `StructRole` enum represents standard PDF structure types (ISO 32000-1, Table 333–340). It includes:
*   **Grouping**: `Document`, `Part`, `Art`, `Sect`, `Div`.
*   **Headings**: `H`, `H1` through `H6`.
*   **Paragraphs & Lists**: `P`, `L`, `LI`, `Lbl`, `LBody`.
*   **Tables**: `Table`, `TR`, `TH`, `TD`, `THead`, `TBody`, `TFoot`.
*   **Inline/Special**: `Span`, `Quote`, `Note`, `Reference`, `Code`, `Link`.
*   **Illustration**: `Figure`, `Formula`, `Form`.
*   **CJK Specific**: `Ruby`, `Warichu`.

**Sources:** [src/structure_tree.rs:16-76]()

### Role Mapping and Normalization
Many PDF generators use custom tag names (e.g., `Normal` instead of `P`). The `from_name_with_role_map` function resolves these by following the `/RoleMap` dictionary defined in the `StructTreeRoot` [src/structure_tree.rs:181-196](). It supports a chain of up to 8 hops to prevent infinite cycles while resolving custom aliases to standard roles.

### Handling Malformed Generators
The engine includes a `fix_bare_struct_names` utility to handle malformed PDFs where structure types are stored as bare names rather than required PDF Name objects [src/structure_tree.rs:410-425](). This is particularly useful for PDFs generated by tools that omit the leading slash on names like `H1` or `Code`.

Additionally, the `is_non_heading_content` method identifies roles that should never be promoted to headings (e.g., `Caption`, `Note`, `Table`, `Code`, `Formula`), even if they appear visually isolated [src/structure_tree.rs:96-123]().

**Sources:** [src/structure_tree.rs:96-123](), [src/structure_tree.rs:181-196](), [src/structure_tree.rs:410-425]()

## Table Detection via Structure Tree

When a well-formed structure tree is present with `/Table` > `/TR` > `/TD|TH` hierarchies, the engine builds `Table` structs directly from the semantic tree [src/tables/detect_struct.rs:1-5]().

### Table Resolution Logic
```mermaid
graph TD
    ST["StructTable"]
    Items["TextItems (with MCIDs)"]
    
    subgraph "src/tables/detect_struct.rs"
        Match["match_mcids_to_items()"]
        CovCheck["Coverage Check (> 30%)"]
        BuildGrid["align_struct_rows()"]
        InferPos["infer_column_positions()"]
    end

    ST --> Match
    Items --> Match
    Match --> CovCheck
    CovCheck -->|Success| BuildGrid
    BuildGrid --> InferPos
    InferPos --> Result["Table Struct"]
```

The `detect_tables_from_struct_tree` function:
1.  Filters rows and cells belonging to the current page [src/tables/detect_struct.rs:360-380]().
2.  Matches `MCID` values in the structure tree to `TextItem` objects using `match_mcids_to_items` [src/tables/detect_struct.rs:385-405]().
3.  **Coverage Guard**: If fewer than 30% of cells resolve to actual text items, the structure tree for that table is considered stale or broken, and the engine falls back to geometric detection [src/tables/detect_struct.rs:410-425]().
4.  **Geometry Recovery**: The engine uses `infer_column_positions` and `align_struct_rows` to calculate physical coordinates for the semantic cells, ensuring the table integrates correctly with surrounding text [src/tables/detect_struct.rs:53-113](), [src/tables/detect_struct.rs:160-203](). It handles column alignment using a Dynamic Programming approach in `align_positions_to_columns` to snap cells to the most likely column anchors [src/tables/detect_struct.rs:115-158]().

**Sources:** [src/tables/detect_struct.rs:53-450]()

## Integration with Markdown Generation

During the conversion of lines to Markdown, the structure tree is used to provide semantic hints.

*   **Role Mapping**: If a line contains items with an MCID, the engine can map those items to a `StructRole` to determine if the line is a heading, a list item, or part of a table [src/structure_tree.rs:265-274]().
*   **Public API**: The structure tree is exposed via language bindings. For example, in Python, `extract_structure_elements` returns a list of `StructureElement` objects containing `page`, `mcid`, and `role`.
*   **Item Merging**: The `mcid` is preserved during text item merging so that semantic associations remain intact even after items are consolidated into words or lines.

**Sources:** [src/structure_tree.rs:96-123](), [src/structure_tree.rs:265-274]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)
- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/lib.rs](src/lib.rs)
- [src/markdown/mod.rs](src/markdown/mod.rs)
- [src/tables/detect_rects.rs](src/tables/detect_rects.rs)
- [src/tounicode.rs](src/tounicode.rs)
- [tests/integration_tests.rs](tests/integration_tests.rs)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `pdf-inspector` project.

## Core Concepts

### PDF Classification Types
The system categorizes PDFs into four primary types during the detection phase to determine if fast text extraction is possible or if OCR is required.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **TextBased** | PDF has extractable text via `Tj` or `TJ` operators. | [src/detector.rs:15-16]() |
| **Scanned** | PDF appears to be a scan (images only, no text operators). | [src/detector.rs:17-18]() |
| **ImageBased** | PDF contains mostly images with minimal/insignificant text. | [src/detector.rs:19-20]() |
| **Mixed** | A document containing both text-heavy and image-heavy pages. | [src/detector.rs:21-22]() |

**Sources:** [src/detector.rs:12-23]()

### Graphics State & Operators
PDFs are composed of a stream of operators that manipulate a graphics state.

*   **Content Stream**: A series of 8-bit bytes representing objects and operators that describe the appearance of a page [src/extractor/content_stream.rs:1-4]().
*   **Tj / TJ**: The primary PDF operators for showing text strings. `Tj` takes a single string, while `TJ` takes an array of strings and numerical offsets (used for kerning) [src/detector.rs:4-5]().
*   **CTM (Current Transformation Matrix)**: A 3x3 matrix that maps user space coordinates to device space [src/extractor/content_stream.rs:90-95]().
*   **Text Matrix (Tm)**: A matrix that specifies the relationship between text space and user space [src/extractor/content_stream.rs:1-4]().
*   **Safety Cap**: The content stream parser limits operations to 1,000,000 per page to prevent pathological execution times [src/extractor/xobjects.rs:28-28]().

**Sources:** [src/detector.rs:1-5](), [src/extractor/content_stream.rs:1-5](), [src/extractor/xobjects.rs:28-28](), [src/extractor/content_stream.rs:90-95]()

---

## Technical Jargon & Abbreviations

### CID (Character Identifier)
In PDF, a CID is a numeric index used to look up a glyph in a CIDFont. Unlike "simple" fonts where a byte maps directly to a character, CID fonts (Type 0) require a **CMap** to translate the byte sequence (often 2 bytes) into a Unicode value [src/tounicode.rs:1-4]().

### CMap (Character Map)
A file or stream that defines the mapping from character codes to CIDs or Unicode codepoints.
*   **ToUnicode CMap**: A special CMap used specifically to map CIDs back to Unicode for text extraction [src/tounicode.rs:18-20]().
*   **Identity-H / Identity-V**: Common CMaps where the character code is used directly as the CID [src/tounicode.rs:28-29]().
*   **CMapDecisionCache**: A mechanism that samples text extraction results to decide whether a primary or remapped CMap produces better quality text [src/extractor/fonts.rs:17-27]().

### XObject (External Object)
A graphics object defined outside the page's primary content stream.
*   **Form XObject**: A reusable content block (like a header or logo) that can contain its own text operators. The engine uses a `FormWalkBudget` to prevent infinite recursion [src/extractor/xobjects.rs:32-38]().
*   **Image XObject**: A raster image (often checked during detection to identify scanned pages) [src/extractor/xobjects.rs:90-90]().

**Sources:** [src/tounicode.rs:1-30](), [src/extractor/xobjects.rs:32-90](), [src/extractor/fonts.rs:17-27]()

---

## Pipeline Data Flow

The following diagrams illustrate the transition from raw PDF data to structured entities in the code.

### Natural Language to Code Entity Space: Detection
"What kind of PDF is this?"

Title: "PDF Detection Logic Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Is it a scan?"]
        B["Is there text?"]
        C["Does it need OCR?"]
    end

    subgraph "Code Entity Space"
        D["detect_pdf_type"]
        E["ScanStrategy"]
        F["PdfTypeResult"]
        G["detect_from_document"]
        H["estimate_page_count_from_bytes"]
    end

    A --> D
    B --> D
    D --> G
    G --> E
    E --> F
    F -->|"PdfType::Scanned"| C
    A --> H
```

**Sources:** [src/detector.rs:12-67](), [src/detector.rs:93-95](), [src/detector.rs:131-132](), [src/detector.rs:184-188]()

### Natural Language to Code Entity Space: Extraction
"Turn this page into Markdown."

Title: "Extraction and Markdown Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Page Content"]
        I["Lines of Text"]
        J["Tables"]
    end

    subgraph "Code Entity Space"
        K["extract_page_text_items"]
        L["TextItem"]
        M["PdfLine"]
        N["Table"]
        O["to_markdown_from_lines"]
        P["postprocess"]
    end

    H --> K
    K --> L
    L -->|"group_into_lines"| M
    L -->|"detect_rects"| N
    M --> O
    N --> O
    O --> P
    P -->|"Markdown String"| Q["Final Output"]
```

**Sources:** [src/extractor/content_stream.rs:145-153](), [src/lib.rs:55-58](), [src/markdown/mod.rs:11-16](), [src/lib.rs:61-61](), [tests/integration_tests.rs:4-6]()

---

## Domain Concepts

### Reading Order & Layout Analysis
PDFs do not store text in reading order; they store text items at absolute coordinates.
*   **Split Side-by-Side**: Logic to detect two distinct vertical columns by finding significant X-position gaps [src/markdown/mod.rs:174-176]().
*   **Chart Region Detection**: Logic to identify and mask non-textual regions like charts or complex graphics to avoid corrupting text extraction [src/markdown/mod.rs:134-159]().
*   **Line Grouping**: The process of aggregating individual `TextItem` objects into lines based on Y-coordinate proximity [tests/integration_tests.rs:4-6]().

### Table Detection Strategies
The engine uses three primary methods to identify tables:
1.  **Rectangle-Based**: Uses `UnionFind` to cluster vector-drawing rectangles (`PdfRect`) that likely represent cell borders [src/tables/detect_rects.rs:15-19](). It includes a `MAX_CLUSTER_RECTS` cap to avoid pathological performance on vector-heavy pages [src/tables/detect_rects.rs:168-168]().
2.  **Line-Based**: Uses explicit horizontal and vertical vector lines (`PdfLine`) [src/lib.rs:61-61]().
3.  **Heuristic**: Uses text alignment and white-space gaps when no vector borders are present.

**Sources:** [src/tables/detect_rects.rs:15-168](), [src/markdown/mod.rs:134-176](), [src/lib.rs:61-61]()

### Coordinate Systems
*   **PDF Space**: Origin `(0,0)` is typically the bottom-left of the page. Y increases upwards [src/tables/detect_rects.rs:64-67]().
*   **Normalized Space**: The `extractor` normalizes coordinates to account for page rotation and media boxes, ensuring `TextItem` coordinates are consistent [src/extractor/content_stream.rs:1-5]().

**Sources:** [src/tables/detect_rects.rs:64-79](), [src/extractor/content_stream.rs:1-5]()