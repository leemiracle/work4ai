<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 1 Overview · fetched 2026-11-19 -->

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

