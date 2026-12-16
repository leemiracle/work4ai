# Page: LiteParse Overview

# LiteParse Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/liteparse/README.md](crates/liteparse/README.md)
- [crates/liteparse/src/lib.rs](crates/liteparse/src/lib.rs)
- [packages/wasm/README.md](packages/wasm/README.md)

</details>



LiteParse is an open-source, standalone PDF parsing tool designed for **fast and light** spatial text extraction. It operates entirely locally, providing high-quality document reconstruction with precise bounding boxes without requiring proprietary LLM features or cloud dependencies [README.md:23-24]().

The system is built to handle not only native PDFs but also a variety of office formats (DOCX, XLSX, PPTX) and images by normalizing them into a unified PDF-based processing pipeline via the Rust core [README.md:50-57]().

## Key Capabilities

*   **Spatial Text Reconstruction**: Uses a sophisticated grid projection algorithm to preserve document layouts, columns, and tables [README.md:65-65]().
*   **Markdown Generation**: Produces structured Markdown including headings, tables, lists, images, and links, optimized for RAG pipelines [README.md:43-43]().
*   **Flexible OCR Subsystem**: Includes built-in support for Tesseract, while also supporting external HTTP OCR servers like EasyOCR or PaddleOCR [README.md:36-39]().
*   **Precise Bounding Boxes**: Provides coordinate data (`x, y, width, height`) for every extracted `TextItem` [crates/liteparse/src/lib.rs:15-15]().
*   **Complexity Detection**: A "cheap" pre-parse pass (`is_complex`) to determine if a document needs OCR or heavier processing [README.md:40-40]().
*   **Screenshot Generation**: High-quality page rendering for LLM agents via native PDFium [README.md:41-41]().

## System Architecture

LiteParse is organized into several modular subsystems coordinated by a central Rust orchestrator. The workspace crate structure separates the core logic from the low-level PDFium bindings [Cargo.toml:1-10]().

### High-Level Component Interaction
This diagram illustrates how the core Rust crates and external binaries interact to process a document.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["crates/liteparse/src/main.rs (lit)"]
        Lib["crates/liteparse/src/lib.rs (Library API)"]
    end

    subgraph "Orchestration & Conversion"
        Parser["crates/liteparse/src/parser.rs (LiteParse::parse)"]
        Conv["crates/liteparse/src/conversion.rs (LibreOffice/ImageMagick)"]
    end

    subgraph "Extraction Engines"
        PDFI["crates/pdfium (Safe Wrapper)"]
        SYS["crates/pdfium-sys (FFI)"]
        OCR["crates/liteparse/src/ocr/ (Tesseract/HTTP)"]
    end

    subgraph "Processing & Layout"
        PROJ["crates/liteparse/src/projection.rs (Grid Projection)"]
        MERGE["crates/liteparse/src/ocr_merge.rs"]
        MD["crates/liteparse/src/markdown_layout.rs"]
    end

    CLI --> Parser
    Lib --> Parser
    Parser --> Conv
    Parser --> PDFI
    PDFI --> SYS
    Parser --> OCR
    OCR --> MERGE
    MERGE --> PROJ
    PROJ --> MD
```
**Sources:** [README.md:48-117](), [crates/liteparse/src/lib.rs:7-56](), [Cargo.toml:1-10]()

### Data Flow: From File to Structured Output
This diagram maps the transition from "Natural Language Space" (the document) to "Code Entity Space" (the Rust data structures).

```mermaid
graph LR
    File["Document File"] --> Conv["conversion::convert_to_pdf()"]
    Conv --> Load["LiteParse::parse_input()"]
    
    subgraph "Code Entity Space"
        Load --> TI["Vec<TextItem>"]
        TI --> PTB["ProjectedTextItem"]
        PTB --> GP["projection::project_pages_to_grid()"]
        GP --> PP["ParsedPage"]
        PP --> PR["ParseResult"]
    end

    subgraph "OCR Path (Selective)"
        Load --> REND["render::render_pages_for_ocr()"]
        REND --> OCRE["OcrEngine::recognize()"]
        OCRE --> TI
    end
```
**Sources:** [crates/liteparse/src/parser.rs:13-15](), [crates/liteparse/src/lib.rs:7-56](), [crates/liteparse/src/types.rs:15-15]()

## Core Subsystems

### 1. The Orchestrator (`LiteParse` Struct)
The `LiteParse` struct in `crates/liteparse/src/parser.rs` is the central hub. It manages the lifecycle of a parsing job, including engine initialization, selective OCR triggering, and resource management via `PdfInput` [crates/liteparse/src/lib.rs:13-13]().

### 2. PDFium Engine Layer
LiteParse uses a tiered approach for PDF handling:
*   **liteparse-pdfium-sys**: Low-level FFI bindings to the PDFium C library, handling dynamic loading and cross-platform binary acquisition [Cargo.toml:4-4]().
*   **liteparse-pdfium**: A safe Rust wrapper that provides abstractions for `Document`, `Page`, and `Bitmap` rendering [Cargo.toml:5-5]().

### 3. Layout Reconstruction (Grid Projection)
The `projection.rs` module implements the layout reconstruction. It detects columns and aligns text into a character grid that mirrors the visual layout of the original document [crates/liteparse/src/lib.rs:54-54]().

### 4. Markdown Layout Engine
The `markdown_layout.rs` module transforms projected text into structured Markdown, identifying headings, lists, and tables [crates/liteparse/src/lib.rs:46-46]().

### 5. OCR Subsystem
OCR is pluggable via the `OcrEngine` trait. It can use the internal `TesseractOcrEngine` or delegate to an external `HttpOcrEngine` [crates/liteparse/src/lib.rs:48-48]().

## Getting Started & Configuration

LiteParse can be used as a CLI tool or integrated as a library in multiple languages.

| Interface | Primary Entry Point |
| :--- | :--- |
| **CLI** | `lit parse <file>` [README.md:148-150]() |
| **Rust** | `use liteparse::{LiteParse, LiteParseConfig}` [crates/liteparse/src/lib.rs:8-13]() |
| **Node.js** | `import { LiteParse } from "@llamaindex/liteparse-wasm"` [packages/wasm/README.md:16-16]() |
| **Python** | `from liteparse import LiteParse` [crates/liteparse/README.md:8-8]() |

For detailed instructions on setup and all available configuration options, see the child pages:

*   **[Getting Started](#1.1)**: Installation prerequisites (Rust, PDFium, Tesseract, LibreOffice), and quick-start examples for all supported languages.
*   **[Configuration Reference](#1.2)**: Detailed breakdown of `LiteParseConfig` fields (DPI, OCR language, page targets, etc.) and their default values [crates/liteparse/src/config.rs:8-8]().

**Sources:** [README.md:123-128](), [crates/liteparse/README.md:27-42](), [packages/wasm/README.md:15-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [SECURITY.md](SECURITY.md)
- [crates/liteparse/README.md](crates/liteparse/README.md)
- [docs/src/content/docs/liteparse/getting_started.mdx](docs/src/content/docs/liteparse/getting_started.mdx)
- [docs/src/content/docs/liteparse/guides/browser-usage.md](docs/src/content/docs/liteparse/guides/browser-usage.md)
- [docs/src/content/docs/liteparse/guides/library-usage.mdx](docs/src/content/docs/liteparse/guides/library-usage.mdx)
- [full.Dockerfile](full.Dockerfile)
- [packages/wasm/README.md](packages/wasm/README.md)

</details>



LiteParse is a high-performance, local-first document parsing tool designed for spatial text extraction, OCR, and structured Markdown generation. It operates entirely on-device without cloud dependencies, making it suitable for privacy-conscious RAG pipelines and coding agents [README.md:23-24]().

## Prerequisites

LiteParse is written in Rust for performance and reliability [README.md:59-60](). While core PDF parsing is self-contained via PDFium, extended functionality depends on several system-level tools:

| Dependency | Purpose | Requirement |
| :--- | :--- | :--- |
| **Rust Toolchain** | Building from source / library usage | `rustc` and `cargo` [CONTRIBUTING.md:52-54]() |
| **PDFium** | Core text extraction and rendering | Auto-downloaded by `liteparse-pdfium-sys` [CONTRIBUTING.md:59-60]() |
| **LibreOffice** | Conversion of Office docs (DOCX, XLSX, PPTX) | Required for non-PDF formats [README.md:61-62](), [docs/src/content/docs/liteparse/guides/browser-usage.md:48-49]() |
| **Tesseract** | Built-in local OCR | Optional; requires `libtesseract` and `libleptonica` [full.Dockerfile:4-7]() |
| **ImageMagick** | Raster image processing | Used for advanced image-to-PDF workflows [README.md:61-62]() |

### System Installation

**macOS:**
```bash
brew install --cask libreoffice
brew install tesseract imagemagick
```

**Ubuntu/Debian:**
```bash
sudo apt-get install libreoffice tesseract-ocr libtesseract-dev libleptonica-dev
```

**Windows:**
Install via [Chocolatey](https://chocolatey.org/):
```powershell
choco install libreoffice-fresh tesseract imagemagick.app
```

---

## Installation

LiteParse is available across multiple ecosystems, all sharing the same Rust core engine [CONTRIBUTING.md:31-33]().

### 1. CLI Usage
The `lit` CLI is the unified entry point for all native installations [README.md:121-122]().

```bash
# Via Node.js (global)
npm i -g @llamaindex/liteparse

# Via Python
pip install liteparse

# Via Rust
cargo install liteparse
```

### 2. Library Usage
Add LiteParse to your project dependencies:

| Language | Package | Documentation |
| :--- | :--- | :--- |
| **Rust** | `liteparse` | [crates/liteparse/README.md:10-17]() |
| **Node.js** | `@llamaindex/liteparse` | [docs/src/content/docs/liteparse/guides/library-usage.mdx:14-22]() |
| **Python** | `liteparse` | [docs/src/content/docs/liteparse/guides/library-usage.mdx:133-139]() |
| **WASM** | `@llamaindex/liteparse-wasm` | [packages/wasm/README.md:7-11]() |

---

## Quick Start Examples

### CLI Usage
The CLI provides commands for parsing, batch processing, and visual extraction [README.md:142-172]().

```bash
# Basic text extraction
lit parse document.pdf

# Structured Markdown (with tables and headings)
lit parse document.pdf --format markdown -o output.md

# Structured JSON with bounding boxes
lit parse document.pdf --format json -o results.json

# Generate screenshots for LLM agents
lit screenshot document.pdf -o ./screenshots
```

### Library Usage (Rust)
The `LiteParse` struct handles the orchestration of the parsing pipeline [crates/liteparse/README.md:27-43]().

```rust
use liteparse::{LiteParse, LiteParseConfig};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let parser = LiteParse::new(LiteParseConfig::default());
    let result = parser.parse("document.pdf").await?;
    
    println!("{}", result.text); // Full document text or Markdown
    Ok(())
}
```

### Library Usage (TypeScript/Node.js)
Native bindings are provided via `napi-rs` [CONTRIBUTING.md:38-38]().

```typescript
import { LiteParse } from "@llamaindex/liteparse";

const parser = new LiteParse({ ocrEnabled: true, outputFormat: "markdown" });
const result = await parser.parse("document.pdf");
console.log(result.text);
```

---

## Configuration Basics

The `LiteParseConfig` struct (or its language-specific equivalents) controls the engine behavior [crates/liteparse/README.md:50-66]().

*   **`ocr_enabled`**: Whether to run OCR on pages where native text is sparse or garbled (Default: `true`).
*   **`output_format`**: One of `Json`, `Text`, or `Markdown` [crates/liteparse/README.md:58-58]().
*   **`dpi`**: The resolution used when rendering pages for OCR or screenshots (Default: `150`) [crates/liteparse/README.md:57-57]().
*   **`target_pages`**: A string defining specific pages to parse, e.g., `"1-5,10"` [crates/liteparse/README.md:56-56]().

### Implementation Flow: Interface to Engine
The following diagram illustrates how user configuration and input through various bindings reach the core Rust `LiteParse` engine.

**System Initialization and Data Flow**
```mermaid
graph TD
    subgraph "Language Bindings (Code Entity Space)"
        NAPI["liteparse-napi (crates/liteparse-napi/src/lib.rs)"]
        PYO3["liteparse-python (crates/liteparse-python/src/lib.rs)"]
        WASM["liteparse-wasm (crates/liteparse-wasm/src/lib.rs)"]
    end

    subgraph "Core Rust Engine (Code Entity Space)"
        LP["LiteParse struct (crates/liteparse/src/parser.rs)"]
        LPC["LiteParseConfig struct (crates/liteparse/src/config.rs)"]
        OcrT["TesseractOcrEngine (crates/liteparse/src/ocr/tesseract.rs)"]
        OcrH["HttpOcrEngine (crates/liteparse/src/ocr/http_simple.rs)"]
    end

    NAPI -->|Initializes| LP
    PYO3 -->|Initializes| LP
    WASM -->|Initializes| LP
    
    LP -->|Reads| LPC
    LP -->|Uses| OcrT
    LP -->|Uses| OcrH
```
Sources: [CONTRIBUTING.md:31-46](), [crates/liteparse/README.md:45-66](), [README.md:48-117]()

---

## Technical Architecture

The parsing pipeline follows a linear sequence: Ingestion → Format Normalization → PDFium Extraction → OCR (if required) → Grid Projection → Layout Classification [README.md:48-117]().

### The Parsing Pipeline
When `parse()` is called, the system determines the input type. If it is an Office document or raw image, it invokes the conversion layer to generate a temporary PDF [README.md:61-69]().

**Data Transformation Pipeline**
```mermaid
sequenceDiagram
    participant U as User/Caller
    participant LP as LiteParse::parse()
    participant CV as Format Conversion (LibreOffice/resvg)
    participant PD as PDFium (liteparse-pdfium)
    participant OCR as OcrEngine (Tesseract/HTTP)
    participant GP as Grid Projection (projection.rs)
    participant LC as Layout Classification (classify.rs)

    U->>LP: filePath or bytes
    LP->>CV: Normalization (if not PDF)
    CV-->>LP: PdfInputGuard (RAII Temp PDF)
    LP->>PD: extract_pages_from_input()
    PD-->>LP: Raw TextItems
    LP->>OCR: recognize() (Selective OCR)
    OCR-->>LP: OCR TextItems
    LP->>GP: project_pages_to_grid()
    GP-->>LP: ProjectedTextItems
    LP->>LC: classify_document()
    LC-->>LP: ParseResult (Markdown/JSON)
    LP->>U: Final Output
```
Sources: [README.md:48-117](), [crates/liteparse/README.md:116-124](), [CONTRIBUTING.md:31-46]()

### OCR Triggering
OCR is not run on every page. The system uses `is_complex()` and `calculate_page_complexity()` to detect scanned pages, garbled fonts, or sparse text layers before deciding to render the page for an `OcrEngine` [crates/liteparse/README.md:126-151]().

Sources: [README.md:33-46](), [crates/liteparse/README.md:126-151](), [docs/src/content/docs/liteparse/guides/browser-usage.md:54-78]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/config.rs](crates/liteparse/src/config.rs)
- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)

</details>



This page provides a comprehensive technical reference for the `LiteParseConfig` struct, its default values, and how configuration flows from various interfaces (CLI, Node.js, Python, WASM) into the core Rust engine.

## Overview

Configuration in LiteParse is centralized in the `LiteParseConfig` struct [crates/liteparse/src/config.rs:5-133](). The library follows a "sensible defaults" philosophy, where the `LiteParse` constructor accepts a config object and uses it to drive the extraction, OCR, and layout classification pipeline.

### Configuration Data Flow

The following diagram illustrates how configuration flows from initialization through the various subsystems of the parsing pipeline.

**Diagram: Configuration Injection and Subsystem Mapping**
```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["lit CLI (main.rs)"]
        NAPI["LiteParse N-API (types.rs)"]
        PY["Python Bindings (lib.rs)"]
        WASM["LiteParse WASM (lib.rs)"]
    end

    CLI -- "Clap Args" --> CoreConfig["LiteParseConfig (config.rs)"]
    NAPI -- "into_rust()" --> CoreConfig
    PY -- "PyLiteParseConfig" --> CoreConfig
    WASM -- "into_core()" --> CoreConfig

    subgraph "LiteParse Engine (parser.rs)"
        CoreConfig --> LP["LiteParse::new(config)"]
    end

    LP -- "ocr_enabled, ocr_server_url" --> Trigger["OCR Heuristics (ocr_merge.rs)"]
    LP -- "num_workers, ocr_hedge_delays_ms" --> OcrExec["OcrEngine (ocr/mod.rs)"]
    LP -- "dpi, render_form_fields" --> Render["render.rs (Bitmap Rendering)"]
    LP -- "target_pages, max_pages" --> Extract["extract.rs (Page Filtering)"]
    LP -- "preserve_very_small_text" --> Segment["SegmentBuilder (extract.rs)"]
    LP -- "extract_blocks, keep_headers_footers" --> Layout["Markdown Layout (classify.rs)"]
    LP -- "output_format" --> Output["output/ (json.rs / text.rs / markdown.rs)"]

    style CoreConfig stroke-width:2px
```
**Sources:** [crates/liteparse/src/config.rs:5-133](), [crates/liteparse/src/parser.rs:52-78](), [crates/liteparse/src/main.rs:41-173]()

---

## Default Configuration

The `Default` implementation for `LiteParseConfig` defines the baseline behavior for the parser.

| Field | Default Value | Description |
| :--- | :--- | :--- |
| `ocr_language` | `"eng"` | Primary language for OCR engines (Tesseract format). |
| `ocr_enabled` | `true` | Whether to attempt OCR on sparse or image-heavy pages. |
| `ocr_server_url` | `None` | If `None`, uses local Tesseract; otherwise uses HTTP OCR. |
| `ocr_server_headers` | `[]` | Extra headers for HTTP OCR (e.g., Auth tokens). |
| `tessdata_path` | `None` | Path to Tesseract data; falls back to `TESSDATA_PREFIX` env var. |
| `max_pages` | `1000` | Safety limit for total document length. |
| `target_pages` | `None` | Parses all pages by default. |
| `dpi` | `150.0` | Resolution for page rendering (affects OCR and screenshots). |
| `output_format` | `OutputFormat::Text` | Default serialization format for CLI. |
| `preserve_very_small_text` | `false` | If false, filters out tiny characters to reduce noise. |
| `num_workers` | `CPU cores - 1` | Parallelism for OCR processing (minimum 1). |
| `extract_images` | `false` | Extract embedded image bytes and metadata. |
| `image_mode` | `Placeholder` | How images are referenced in Markdown. |
| `extract_links` | `true` | Extract hyperlink annotations. |
| `ocr_failure_fatal` | `true` | Whether systemic OCR failure aborts the parse. |

**Sources:** [crates/liteparse/src/config.rs:142-177](), [crates/liteparse/src/main.rs:50-110]()

---

## Detailed Field Reference

### OCR Subsystem

#### `ocr_enabled`
*   **Type:** `bool`
*   **Implementation:** When `true`, the `LiteParse` engine calls `calculate_page_complexity` [crates/liteparse/src/ocr_merge.rs:144-147](). If the page meets `ComplexityReason` criteria (e.g., `Scanned`, `Garbled`, `VectorText`), OCR is triggered [crates/liteparse/src/ocr_merge.rs:56-83]().

#### `ocr_server_url` & `ocr_server_headers`
*   **Type:** `Option<String>` and `Vec<(String, String)>`
*   **Implementation:** If a URL is provided, the parser uses `HttpOcrEngine` [crates/liteparse/src/ocr/http_simple.rs:30-42](). Headers are passed to the `reqwest` client for every request, enabling authentication with external providers [crates/liteparse/src/config.rs:12-15]().

#### `ocr_hedge_delays_ms`
*   **Type:** `Vec<u64>`
*   **Implementation:** Used by the HTTP OCR engine to fire duplicate requests at specified intervals. The first successful response is used, reducing tail latency in distributed environments [crates/liteparse/src/config.rs:124-130]().

#### `ocr_failure_fatal`
*   **Type:** `bool`
*   **Implementation:** If `true`, a systemic failure (e.g., OCR server down) will return a `LiteParseError`. If `false`, the parser will return whatever native text it could extract, even if incomplete [crates/liteparse/src/config.rs:116-123]().

### Extraction & Metadata

#### `extract_images` & `image_output_dir`
*   **Type:** `bool` and `Option<String>`
*   **Implementation:** When enabled, the parser extracts raw image bytes (preserving JPEG or converting to PNG) and stores them in `ParseResult.images` [crates/liteparse/src/config.rs:47-50](). If a directory is provided, images are written to disk [crates/liteparse/src/config.rs:51-53]().

#### `extract_blocks`
*   **Type:** `bool`
*   **Implementation:** Exposes the internal layout classification data (headings, paragraphs, tables, list items) in the final output. This is the same data used to generate Markdown, but provided as structured bounding boxes [crates/liteparse/src/config.rs:85-85]().

#### `extract_document_metadata`
*   **Type:** `bool`
*   **Implementation:** Collects PDF-level metadata such as `Creator`, `Producer`, `CreationDate`, and `ModDate` into the `DocumentMetadata` struct [crates/liteparse/src/config.rs:98-102]().

### Rendering & Layout

#### `render_form_fields`
*   **Type:** `bool`
*   **Implementation:** If enabled, PDFium initializes a form-fill environment. This ensures that user-entered values in AcroForms are visible in OCR renders and screenshots [crates/liteparse/src/config.rs:109-115]().

#### `keep_headers_footers`
*   **Type:** `bool`
*   **Implementation:** Controls the Markdown layout engine's repetition detection. By default, LiteParse strips recurring text in top/bottom bands across pages. Setting this to `true` disables that filter [crates/liteparse/src/config.rs:58-65]().

---

## CLI and Binding Mapping

### CLI Mapping (`lit parse`)
The `lit` CLI uses `clap` to parse flags into a `ParseCommand` struct, which is then mapped to `LiteParseConfig` in `main.rs`.

**Diagram: CLI Flag to Config Entity Mapping**
```mermaid
graph LR
    subgraph "lit parse Flags"
        F1["--ocr-language"]
        F2["--no-ocr"]
        F3["--ocr-server-url"]
        F4["--ocr-server-header"]
        F5["--extract-images"]
        F6["--extract-blocks"]
        F7["--continue-on-page-error"]
    end

    subgraph "LiteParseConfig (Rust)"
        C1["ocr_language"]
        C2["ocr_enabled"]
        C3["ocr_server_url"]
        C4["ocr_server_headers"]
        C5["extract_images"]
        C6["extract_blocks"]
        C7["continue_on_page_error"]
    end

    F1 --> C1
    F2 -- "sets false" --> C2
    F3 --> C3
    F4 -- "Vec<(K,V)>" --> C4
    F5 --> C5
    F6 --> C6
    F7 --> C7
```
**Sources:** [crates/liteparse/src/main.rs:41-173](), [crates/liteparse/src/main.rs:508-540]()

### N-API (Node.js) Mapping
The Node.js bindings map JavaScript-style camelCase objects to the Rust struct.
*   **Source:** [crates/liteparse-napi/src/types.rs:40-83]() defines the `into_rust` conversion for `JsLiteParseConfig`.

### Python Mapping
The Python bindings use a `PyLiteParseConfig` class exposed via PyO3.
*   **Source:** [crates/liteparse-python/src/lib.rs]() (implementation details for `pyclass` mapping).

**Sources:** [crates/liteparse/src/config.rs:5-133](), [crates/liteparse/src/main.rs:41-173](), [crates/liteparse/src/ocr_merge.rs:54-97]()

---

# Page: Core Architecture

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

# Page: LiteParse Struct and Parsing Pipeline

# LiteParse Struct and Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [crates/liteparse/src/parser.rs](crates/liteparse/src/parser.rs)

</details>



The `LiteParse` struct is the central orchestrator of the library, responsible for transforming raw document inputs into structured, spatially-aware text and JSON data. It manages the lifecycle of the parsing pipeline, including format conversion, text extraction via PDFium, OCR execution, and layout reconstruction.

## The LiteParse Struct

The `LiteParse` struct [crates/liteparse/src/parser.rs:182-187]() encapsulates the configuration and optional engine overrides. It is the primary entry point for all parsing operations.

### Constructor and Initialization
The `LiteParse::new()` method [crates/liteparse/src/parser.rs:190-205]() accepts a `LiteParseConfig` struct.

*   **OCR Engine Selection**: If no override is provided via `with_ocr_engine()` [crates/liteparse/src/parser.rs:209-212](), the pipeline selects an engine based on the configuration:
    *   `HttpOcrEngine` if `ocr_server_url` is set [crates/liteparse/src/parser.rs:326-335]().
    *   `TesseractOcrEngine` if the `tesseract` feature is enabled [crates/liteparse/src/parser.rs:337-342]().
*   **Glyph Resolution**: On non-WASM platforms, it automatically wires a `FontDbResolver` if the `LITEPARSE_FONT_DB_DIR` environment variable is set [crates/liteparse/src/parser.rs:82-83](), [crates/liteparse/src/parser.rs:163-170]().

**Sources:** [crates/liteparse/src/parser.rs:182-212](), [crates/liteparse/src/parser.rs:326-342](), [crates/liteparse/src/parser.rs:163-170]()

---

## The Parsing Pipeline (`parse_input`)

The `parse_input()` method [crates/liteparse/src/parser.rs:239-307]() implements a linear pipeline that handles the transition from raw input to a `ParseResult` [crates/liteparse/src/parser.rs:22-62]().

### 1. Input Resolution and RAII Cleanup
The pipeline begins by resolving the `PdfInput` (which can be a `Path` or `Bytes`) [crates/liteparse/src/types.rs:20-24]().
*   **Conversion**: Non-PDF files (Office docs, images) are converted using `conversion::resolve_pdf_input` [crates/liteparse/src/parser.rs:252-253]().
*   **Resource Management**: A `PdfInputGuard` [crates/liteparse/src/parser.rs:178-180]() is returned during conversion. This guard uses the RAII (Resource Acquisition Is Initialization) pattern to automatically delete temporary PDF files when the guard is dropped at the end of the `parse_input` scope [crates/liteparse/src/conversion.rs:227-236]().

### 2. Text Extraction and Form Handling
LiteParse loads the document using the PDFium engine.
*   **AcroForm Repair**: If `render_form_fields` is enabled, the parser performs a "repair" by flattening forms to capture their visual state and then restoring text [crates/liteparse/src/parser.rs:265-273]().
*   **Metadata and XFA**: It extracts `/Info` metadata (Creator, Producer) [crates/liteparse/src/parser.rs:297-298](), Document Metadata [crates/liteparse/src/parser.rs:299](), and raw XFA packets [crates/liteparse/src/parser.rs:300]().

### 3. OCR Triggering Heuristics
OCR is triggered per-page based on `calculate_page_complexity()` [crates/liteparse/src/ocr_merge.rs:144-147](). Reasons for triggering include:
*   **Scanned/NoText**: A single raster covers the page or no text is found [crates/liteparse/src/ocr_merge.rs:59-64]().
*   **Garbled Text**: Heuristics detect broken `cmap` encodings or "vowel ratio" anomalies [crates/liteparse/src/ocr_merge.rs:72](), [crates/liteparse/src/ocr_merge.rs:253-272]().
*   **Vector Text**: Detects text painted as vector paths [crates/liteparse/src/ocr_merge.rs:75]().

### 4. Batch Processing and Merging
*   **ParseSession/ParseBatch**: For memory-bounded processing, LiteParse supports batching via `open_batch_session()` [crates/liteparse/src/parser.rs:431-443]().
*   **Merging**: `ocr_and_merge_rendered` [crates/liteparse/src/ocr_merge.rs:451]() executes OCR in parallel using a semaphore limited by `num_workers`. It filters out OCR results that overlap existing native text to prevent duplicates [crates/liteparse/src/ocr_merge.rs:567-586]().

### Parsing Pipeline Data Flow

```mermaid
graph TD
    subgraph "Input Layer"
        Input["PdfInput (Path/Bytes)"]
    end

    subgraph "Conversion Layer"
        Guard["PdfInputGuard (RAII)"]
        Conv["conversion::resolve_pdf_input"]
    end

    subgraph "Extraction Layer"
        Load["PDFium::load_from_input"]
        Repair["acroform_repair (Optional)"]
        Ext["extract::extract_pages_from_input"]
    end

    subgraph "OCR Subsystem"
        Heur["ocr_merge::calculate_page_complexity"]
        Render["ocr_merge::render_pages_for_ocr"]
        Exec["ocr_merge::ocr_and_merge_rendered"]
    end

    subgraph "Layout & Output"
        Proj["projection::project_pages_to_grid"]
        Class["markdown::classify_document"]
        Result["ParseResult"]
    end

    Input --> Conv
    Conv --> Guard
    Conv --> Load
    Load --> Repair
    Repair --> Ext
    Ext --> Heur
    Heur -- "ComplexityReason" --> Render
    Render --> Exec
    Exec --> Proj
    Heur -- "Simple" --> Proj
    Proj --> Class
    Class --> Result
    Result --> Cleanup["Guard Drop (Cleanup)"]
```
**Sources:** [crates/liteparse/src/parser.rs:239-307](), [crates/liteparse/src/ocr_merge.rs:56-97](), [crates/liteparse/src/ocr_merge.rs:144-210](), [crates/liteparse/src/conversion.rs:227-236]()

---

## Screenshot Workflow

The `screenshot()` method [crates/liteparse/src/parser.rs:376-429]() provides a dedicated path for rendering page images.

1.  **Input Resolution**: Uses the same `resolve_pdf_input` logic to handle non-PDF formats [crates/liteparse/src/parser.rs:388-390]().
2.  **Rendering**: Calls `render::render_pages_to_screenshots` [crates/liteparse/src/parser.rs:408]().
3.  **Rectangle Detection**: If `detect_screenshot_rects` is enabled, it identifies solid lines and rectangles in the raster [crates/liteparse/src/parser.rs:420-424]().

**Sources:** [crates/liteparse/src/parser.rs:376-429](), [crates/liteparse/src/parser.rs:66-76]()

---

## Code Entity Space: Parser Orchestration

This diagram maps the internal Rust modules and structs to their functional roles.

```mermaid
classDiagram
    class LiteParse {
        +parse_input(input)
        +screenshot(input)
        +open_batch_session()
        -config LiteParseConfig
        -ocr_engine Arc~dyn OcrEngine~
    }
    class ParseSession {
        -doc Document
        -lib Library
        +get_batch(start, end)
    }
    class PdfInputGuard {
        -temp_path Option~PathBuf~
        -temp_dir Option~TempDir~
    }
    class "ocr_merge.rs" {
        +calculate_page_complexity()
        +ocr_and_merge_rendered()
    }
    class "extract.rs" {
        +extract_pages_from_input()
        +extract_document_metadata()
    }

    LiteParse --> ParseSession : "creates"
    LiteParse ..> PdfInputGuard : "RAII ownership"
    LiteParse ..> "ocr_merge.rs" : "complexity & merge"
    LiteParse ..> "extract.rs" : "PDFium extraction"
    ParseSession --> "extract.rs" : "uses"
```
**Sources:** [crates/liteparse/src/parser.rs:182-187](), [crates/liteparse/src/parser.rs:431-456](), [crates/liteparse/src/parser.rs:178-180](), [crates/liteparse/src/ocr_merge.rs:144-147](), [crates/liteparse/src/extract.rs:44-50]()

## Complexity Heuristics and OCR Merging

The `is_complex()` method [crates/liteparse/src/parser.rs:345-374]() allows callers to probe a document's difficulty without a full parse. It populates `PageComplexityStats` [crates/liteparse/src/ocr_merge.rs:100-142](), which includes:
*   **Image Coverage**: Summed image-bbox area over page area [crates/liteparse/src/ocr_merge.rs:108-112]().
*   **Uncovered Vector Area**: Area of filled paths not covered by text [crates/liteparse/src/ocr_merge.rs:123-126]().
*   **Annotation Text**: Detection of text inside appearance streams that PDFium's standard text extraction misses [crates/liteparse/src/ocr_merge.rs:76-83]().

**Sources:** [crates/liteparse/src/parser.rs:345-374](), [crates/liteparse/src/ocr_merge.rs:56-97](), [crates/liteparse/src/ocr_merge.rs:100-142]()

---

# Page: Data Types and Schemas

# Data Types and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/extract.rs](crates/liteparse/src/extract.rs)
- [crates/liteparse/src/output/json.rs](crates/liteparse/src/output/json.rs)
- [crates/liteparse/src/parser.rs](crates/liteparse/src/parser.rs)
- [crates/liteparse/src/types.rs](crates/liteparse/src/types.rs)

</details>



This page provides a technical reference for the core data structures and schemas used throughout the LiteParse pipeline. It covers the internal Rust representations of text, spatial data, and the coordinate system that bridges PDF extraction with OCR results.

## Purpose and Scope

LiteParse relies on a unified set of structures to represent document content as it moves from raw PDF extraction (via PDFium) to layout reconstruction and finally to structured output. These types are defined primarily in `crates/liteparse/src/types.rs` and are re-exported by the main crate for use in language bindings.

## Coordinate System

LiteParse uses a standardized coordinate system across all engines and processing modules:
*   **Origin**: Top-left corner of the page (0,0).
*   **Units**: PDF points (1/72 of an inch).
*   **Axes**: X increases to the right; Y increases downward.
*   **Viewport Space**: Coordinates are transformed into viewport space, accounting for page rotation and media box offsets.

Sources: `[crates/liteparse/src/types.rs:64-70]()`, `[crates/liteparse/src/extract.rs:1072-1088]()`

---

## Core Data Entities

The following diagram illustrates how natural language concepts map to specific Rust entities within the codebase.

### Entity Mapping: Natural Language to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["A Document"]
        B["A Page"]
        C["Text Segment / Word"]
        D["Rendered Screenshot"]
        E["Image Bounding Box"]
    end

    subgraph "Code Entity Space"
        A1["ParseResult / ParseResultJson"]
        B1["ParsedPage / LitePage"]
        C1["TextItem / ProjectedTextItem"]
        D1["ScreenshotResult / RenderedPage"]
        E1["ImageBounds / ImageBoundsOutput"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```
Sources: `[crates/liteparse/src/types.rs:59-134]()`, `[crates/liteparse/src/parser.rs:21-76]()`, `[crates/liteparse/src/render.rs:9-14]()`

### TextItem
The `TextItem` is the primary unit of extracted text. It represents a spatially contiguous sequence of characters.

| Property | Type | Description |
| :--- | :--- | :--- |
| `text` | `String` | The actual text content. |
| `x`, `y` | `f32` | Top-left coordinates in viewport-space (72 DPI). |
| `width`, `height` | `f32` | Dimensions in PDF points. |
| `rotation` | `f32` | Rotation in degrees (counter-clockwise). |
| `font_name` | `Option<String>`| Name of the font (e.g., "Helvetica"). |
| `font_size` | `Option<f32>` | Font size in points. |
| `font_is_buggy` | `bool` | True if the font uses PUA or non-standard encoding. |
| `has_unicode_map_error`| `bool` | True if PDFium failed to map char-codes to Unicode. |
| `mcid` | `Option<i32>` | Marked content ID from the structure tree. |
| `fill_color` | `Option<String>`| ARGB hex string (e.g. "ff000000"). |
| `stroke_color` | `Option<String>`| ARGB hex string for text outlines. |
| `char_codes` | `Vec<u32>` | Raw character codes from the content stream. |
| `trailing_space_generated` | `bool` | True if the space was synthesized by PDFium. |
| `confidence` | `Option<f32>` | OCR confidence (0.0–1.0); `None` for native text. |
| `link` | `Option<String>`| Target URI if the item is within a link annotation. |
| `strike` | `bool` | True if a strikethrough vector was detected. |
| `words` | `Vec<WordBox>` | Per-word sub-boxes for fine-grained attribution. |

Sources: `[crates/liteparse/src/types.rs:59-134]()`, `[crates/liteparse/src/extract.rs:1200-1250]()`

### WordBox
A `WordBox` provides sub-item geometry for individual words within a `TextItem`.

| Property | Type | Description |
| :--- | :--- | :--- |
| `text` | `String` | The word text. |
| `x`, `y`, `w`, `h` | `f32` | Viewport-space coordinates of the word. |

Sources: `[crates/liteparse/src/types.rs:161-168]()`

### ProjectedTextItem
Used internally during the grid projection phase (`projection.rs`), this structure wraps a `TextItem` with layout metadata.

| Property | Type | Description |
| :--- | :--- | :--- |
| `item` | `TextItem` | The underlying text data. |
| `snap` | `SnapKind` | Alignment anchor: `Left`, `Right`, or `Center`. |
| `anchor` | `f32` | Horizontal anchor coordinate used for grid alignment. |
| `num_spaces` | `usize` | Number of spaces to prepend for layout preservation. |

Sources: `[crates/liteparse/src/projection.rs:60-72]()`

---

## OCR and Rendering Schemas

When native text is sparse or the document is an image, LiteParse renders pages and executes OCR.

### Data Flow: OCR to TextItem
```mermaid
graph LR
    subgraph "OCR Engines (Tesseract/HTTP/JS)"
        OR["OcrResult"]
    end

    subgraph "OCR Merge (ocr_merge.rs)"
        RP["RenderedPage"]
        TI["TextItem"]
    end

    subgraph "Final Output"
        PP["ParsedPage"]
    end

    OR -->|"Page Space Transform"| TI
    RP -->|"Input to Engine"| OR
    TI -->|"Merged with Native"| PP
```
Sources: `[crates/liteparse/src/render.rs:9-14]()`, `[crates/liteparse/src/ocr_merge.rs:480-520]()`, `[crates/liteparse/src/types.rs:253-268]()`

### RenderedPage and ScreenshotResult
*   **`RenderedPage`**: Internal structure containing RGB bytes of a page rendered at a specific DPI for OCR. `[crates/liteparse/src/render.rs:9-14]()`
*   **`ScreenshotResult`**: Public structure for screenshot operations, containing the `page_num`, `image_bytes` (PNG), and detected `rects`. `[crates/liteparse/src/parser.rs:64-76]()`

---

## Output Schemas

### ParsedPage
Represents the final state of a single document page after extraction, OCR, and projection.

| Field | Type | Description |
| :--- | :--- | :--- |
| `page_number` | `u32` | 1-indexed page number. |
| `page_width` | `f32` | Width in PDF points. |
| `page_height` | `f32` | Height in PDF points. |
| `text` | `String` | The full-page text with layout preserved via whitespace. |
| `markdown` | `String` | Markdown representation of the page. |
| `text_items` | `Vec<TextItem>` | Array of all individual text elements. |
| `form_fields` | `Option<Vec<FormField>>` | Extracted AcroForm field data. |
| `vector_graphics` | `Option<VectorGraphics>` | Extracted paths, lines, and shapes. |

Sources: `[crates/liteparse/src/types.rs:253-268]()`

### ParseResult
The top-level object returned by the `LiteParse::parse` method.

| Field | Type | Description |
| :--- | :--- | :--- |
| `total_pages` | `u32` | Total pages in source document. |
| `pages` | `Vec<ParsedPage>` | List of parsed page objects. |
| `text` | `String` | Concatenated text of all pages. |
| `images` | `Vec<ExtractedImage>` | Deduplicated images extracted from the PDF. |
| `doc_meta` | `Option<DocumentMetadata>` | Provenance metadata (creation dates, version). |
| `xfa_packets` | `Option<Vec<XfaPacket>>` | Raw XML packets from XFA forms. |

Sources: `[crates/liteparse/src/parser.rs:21-62]()`

---

## Input Types

### PdfInput
An enum that abstracts the source of the PDF data, allowing the parser to handle both local files and in-memory buffers.

*   **`PdfInput::Path(String)`**: Path to a file on disk.
*   **`PdfInput::Bytes(Vec<u8>)`**: Raw PDF bytes.

Sources: `[crates/liteparse/src/types.rs:6-11]()`

## Configuration Schema

The `LiteParseConfig` struct governs the behavior of the parsing pipeline.

| Option | Default | Description |
| :--- | :--- | :--- |
| `ocr_enabled` | `true` | Enables/disables OCR triggers. |
| `ocr_language` | `"eng"` | Tesseract/OCR language code. |
| `dpi` | `150.0` | Resolution for OCR rendering. |
| `max_pages` | `usize::MAX` | Limit for page processing. |
| `extract_images` | `false` | Whether to extract and deduplicate raster images. |
| `extract_xfa_packets`| `false` | Whether to extract raw XFA XML data. |

Sources: `[crates/liteparse/src/config.rs:28-100]()` 
*(Note: Language bindings like NAPI and Python use idiomatic naming conventions for this schema, e.g., camelCase in Node.js or snake_case dataclasses in Python)*.
Sources: `[crates/liteparse-napi/src/types.rs:13-64]()`, `[crates/liteparse-wasm/src/lib.rs:41-78]()`

---

# Page: Output Formatters

# Output Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/extract.rs](crates/liteparse/src/extract.rs)
- [crates/liteparse/src/markdown_layout/test_helpers.rs](crates/liteparse/src/markdown_layout/test_helpers.rs)
- [crates/liteparse/src/output/json.rs](crates/liteparse/src/output/json.rs)
- [crates/liteparse/src/output/markdown.rs](crates/liteparse/src/output/markdown.rs)
- [crates/liteparse/src/output/mod.rs](crates/liteparse/src/output/mod.rs)
- [crates/liteparse/src/output/text.rs](crates/liteparse/src/output/text.rs)
- [crates/liteparse/src/projection.rs](crates/liteparse/src/projection.rs)
- [crates/liteparse/src/types.rs](crates/liteparse/src/types.rs)

</details>



The Output Formatters subsystem is responsible for serializing the internal `ParsedPage` representations into structured formats suitable for downstream consumption. LiteParse supports three primary output modes defined in the `OutputFormat` enum: structured JSON, plain text, and Markdown.

## JSON Serialization

JSON output provides a comprehensive view of the document's structure, including spatial coordinates for every text element, detected layout blocks, and document-level metadata.

### Structured JSON Logic
The serialization process is handled by the `build_json` function [crates/liteparse/src/output/json.rs:110-169]() and `format_json_result` function [crates/liteparse/src/output/json.rs:174-180]().

1.  **`build_json(pages: &[ParsedPage], extract_text_metadata: bool)`**: Transforms internal `ParsedPage` objects into a `ParseResultJson` struct. It maps each `ParsedPage` to a `JsonPage` [crates/liteparse/src/output/json.rs:47-67](), which includes the page number, dimensions, content bounds, and a vector of `JsonTextItem`s.
2.  **`JsonTextItem` Mapping**: Each `TextItem` is converted into a `JsonTextItem` [crates/liteparse/src/output/json.rs:8-44](). If `extract_text_metadata` is true, it includes detailed font metrics like `font_ascent`, `font_descent`, `fill_color`, and `char_codes` [crates/liteparse/src/output/json.rs:130-158]().
3.  **`format_json_result`**: Serializes the top-level `ParseResult` (which includes images and XFA packets) into a JSON string using `serde_json::to_string_pretty` [crates/liteparse/src/output/json.rs:174-180]().

### Data Mapping Diagram
This diagram shows how internal engine data types are mapped to the final JSON output structure.

**JSON Output Mapping**
```mermaid
graph TD
    subgraph "Internal Entity Space"
        ParsedPage["ParsedPage"]
        TextItem["TextItem"]
        ParseResult["ParseResult"]
    end

    subgraph "Code Entity Space (JSON)"
        ParseResultJson["ParseResultJson"]
        JsonPage["JsonPage"]
        JsonTextItem["JsonTextItem"]
    end

    ParseResult -- "format_json_result()" --> ParseResultJson
    ParsedPage -- "build_json() map" --> JsonPage
    TextItem -- "text_metadata() filter" --> JsonTextItem
    JsonPage -- "contains" --> JsonTextItem
    ParseResultJson -- "contains pages" --> JsonPage
```
Sources: [crates/liteparse/src/output/json.rs:8-87](), [crates/liteparse/src/output/json.rs:110-169](), [crates/liteparse/src/types.rs:62-134]()

## Markdown Formatting

The Markdown formatter transforms the document into a structured, readable format that preserves semantic elements like headings, tables, and lists.

### Formatting Functions
*   **`format_markdown(pages, outline, image_mode)`**: The primary entry point. It joins per-page Markdown strings with a `\n\n-----\n\n` separator [crates/liteparse/src/output/markdown.rs:20-26]().
*   **`format_markdown_pages`**: Renders each page individually while maintaining document-level context (like global body font size for heading calculation) [crates/liteparse/src/output/markdown.rs:39-47]().
*   **`classify_document`**: The core logic that breaks pages into `PositionedBlock` sequences [crates/liteparse/src/output/markdown.rs:60-124](). It performs chrome suppression (headers/footers), soft-hyphen splicing, and rule deduplication [crates/liteparse/src/output/markdown.rs:157-166]().

### Markdown Fallback
If a page has no projected lines (e.g., it is entirely an image or OCR failed), the formatter falls back to wrapping the raw `page.text` in a fenced code block (` ```text `) to ensure no content is silently dropped [crates/liteparse/src/output/markdown.rs:136-147]().

Sources: [crates/liteparse/src/output/markdown.rs:20-65](), [crates/liteparse/src/output/markdown.rs:136-166]()

## Plain Text Formatting

The plain text formatter provides a simple version of the document while maintaining clear page boundaries.

### Formatting Functions
*   **`format_text(pages: &[ParsedPage])`**: Iterates through each page and prepends a header `--- Page N ---`. It uses the pre-computed `page.text` field, which contains the projected text grid [crates/liteparse/src/output/text.rs:4-10]().

**Text Formatting Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Doc["Physical Document"]
    end

    subgraph "Code Entity Space"
        P1["ParsedPage (page_number: 1)"]
        P2["ParsedPage (page_number: 2)"]
        FT["format_text()"]
        Out["String Output"]
    end

    Doc -- "Ingested" --> P1
    Doc -- "Ingested" --> P2
    P1 --> FT
    P2 --> FT
    FT -- "join with \\n\\n" --> Out
```
Sources: [crates/liteparse/src/output/text.rs:4-10]()

## Implementation Details

### OutputFormat Enum
The `OutputFormat` enum defines the available serialization modes:
```rust
pub enum OutputFormat {
    Json,
    Text,
    Markdown,
}
```
This is typically configured via the CLI `--format` flag or the `LiteParseConfig` struct.

### JSON Schema Details
The `ParseResultJson` struct [crates/liteparse/src/output/json.rs:70-87]() represents the top-level output:
-   `total_pages`: Total count of pages processed.
-   `pages`: A vector of `JsonPage` objects.
-   `page_errors`: A list of any errors encountered during per-page processing.
-   `images`: Metadata for extracted images (id, bbox, format, etc.).
-   `xfa_packets`: Optional raw XML data from XFA forms.

Each `JsonPage` includes:
-   `text`: The full plain text of the page.
-   `text_items`: The individual spatial tokens.
-   `blocks`: Optional layout classification (Paragraph, Table, Heading, etc.) [crates/liteparse/src/output/json.rs:66]().
-   `vector_graphics`: Extracted paths and lines.
-   `form_fields`: Interactive PDF form data.

Sources: [crates/liteparse/src/output/json.rs:47-107](), [crates/liteparse/src/types.rs:16-57]()

## Adding New Output Formats

To add a new output format (e.g., HTML):
1.  **Update Enum**: Add a new variant to `OutputFormat`.
2.  **Create Module**: Create `crates/liteparse/src/output/html.rs`.
3.  **Implement Formatter**: Implement a function accepting `&[ParsedPage]` that returns the desired string or structure.
4.  **Register Module**: Add `pub mod html;` to `crates/liteparse/src/output/mod.rs` [crates/liteparse/src/output/mod.rs:1-3]().
5.  **Wire to Parser**: Update the main `parse` loop to call the new formatter based on the configuration.
6.  **Metadata Handling**: If the format requires specific metadata (like font styles), ensure `extract_text_metadata` is passed to `build_json` or equivalent logic [crates/liteparse/src/output/json.rs:110-130]().

Sources: [crates/liteparse/src/output/mod.rs:1-3](), [crates/liteparse/src/output/json.rs:110-130]()

---

# Page: PDFium Engine Layer

# PDFium Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdfium-sys/Cargo.toml](crates/pdfium-sys/Cargo.toml)
- [crates/pdfium-sys/src/dynamic.rs](crates/pdfium-sys/src/dynamic.rs)
- [crates/pdfium/Cargo.toml](crates/pdfium/Cargo.toml)
- [crates/pdfium/src/document.rs](crates/pdfium/src/document.rs)
- [crates/pdfium/src/lib.rs](crates/pdfium/src/lib.rs)
- [crates/pdfium/src/page.rs](crates/pdfium/src/page.rs)
- [integration_tests_data/filled_acroform.pdf](integration_tests_data/filled_acroform.pdf)
- [scripts/generate_filled_acroform_fixture.py](scripts/generate_filled_acroform_fixture.py)

</details>



The PDFium Engine Layer provides the foundational PDF processing capabilities for LiteParse. It is architected as a two-crate abstraction: a low-level FFI layer (`liteparse-pdfium-sys`) and a high-level safe Rust wrapper (`liteparse-pdfium`). This layer is responsible for loading PDF documents, extracting text with precise character-level metadata, and rendering pages into bitmaps for OCR or screenshots.

## Two-Crate Architecture

LiteParse separates the raw C-style bindings from the idiomatic Rust API to ensure memory safety and maintainability.

| Crate | Responsibility | Key Entities |
|:---|:---|:---|
| `liteparse-pdfium-sys` | Raw FFI bindings, build system, and runtime library loading. | `bindings.rs`, `dynamic.rs` |
| `liteparse-pdfium` | Safe RAII wrappers, coordinate transformations, and high-level extraction. | `Document`, `Page`, `TextPage`, `Bitmap` |

### Engine Layer Class Relationship
The following diagram illustrates how the safe wrapper types in `liteparse-pdfium` encapsulate the raw handles and function pointers provided by the `sys` crate.

**Diagram: PDFium Wrapper Abstraction**
```mermaid
classDiagram
    class "Library" ["Library (library.rs)"] {
        +init()
        +destroy()
    }
    class "Document" ["Document (document.rs)"] {
        -handle: "FPDF_DOCUMENT"
        +page_count()
        +form_type()
        +page(index)
    }
    class "Page" ["Page (page.rs)"] {
        -handle: "FPDF_PAGE"
        +width()
        +height()
        +render(dpi)
        +text()
    }
    class "TextPage" ["TextPage (text_page.rs)"] {
        -handle: "FPDF_TEXTPAGE"
        +char_count()
        +chars()
    }
    class "PdfiumBindings" ["PdfiumBindings (dynamic.rs)"] {
        <<FFI>>
        +FPDF_LoadDocument()
        +FPDF_LoadPage()
        +FPDFText_LoadPage()
    }

    Document --> "PdfiumBindings" : "calls via ffi! macro"
    Page --> "PdfiumBindings" : "calls via ffi! macro"
    TextPage --> "PdfiumBindings" : "calls via ffi! macro"
    Document *-- Page : "owns handle"
    Page *-- TextPage : "owns handle"
```
Sources: [crates/pdfium/src/lib.rs:1-22](), [crates/pdfium/Cargo.toml:9-10](), [crates/pdfium-sys/src/dynamic.rs:38-110](), [crates/pdfium/src/document.rs:11-14]()

---

## liteparse-pdfium-sys: FFI and Build System

The `liteparse-pdfium-sys` crate manages the lifecycle of the PDFium binary. It includes a sophisticated `build.rs` script that handles acquiring the correct binaries for the target platform.

Key responsibilities include:
*   **Acquisition**: Automatically downloading pre-built PDFium binaries (pinned to `chromium/7847`) or using environment variables like `PDFIUM_LIB_PATH` [crates/pdfium-sys/Cargo.toml:17-21]().
*   **Linking**: Supporting static linking for WASM and dynamic loading via `libloading` for native targets [crates/pdfium-sys/Cargo.toml:14-15]().
*   **Runtime Loading**: Providing the `PdfiumBindings` struct in `dynamic.rs` which resolves PDFium symbols at runtime using `libloading::Library`, avoiding hard link-time dependencies [crates/pdfium-sys/src/dynamic.rs:38-40]().

For details on the build pipeline and environment variables, see [liteparse-pdfium-sys: FFI Bindings and Build System](#3.1).

Sources: [crates/pdfium-sys/src/dynamic.rs:1-10](), [crates/pdfium-sys/Cargo.toml:1-15]()

---

## liteparse-pdfium: Safe Rust Wrapper

The `liteparse-pdfium` crate provides a safe, idiomatic Rust interface over the raw FFI. It uses a unified `ffi!` macro to abstract over static calls (WASM) and dynamic dispatch (Native) [crates/pdfium/src/lib.rs:24-40]().

Key features include:
*   **Document Management**: `Document` handles page counts, form type detection, and metadata extraction via `meta_text` [crates/pdfium/src/document.rs:99-162]().
*   **Spatial Extraction**: `Page` and `TextPage` provide methods to iterate through `TextChar` items, each containing location, font, and Unicode data [crates/pdfium/src/text_page.rs:21-45]().
*   **Advanced Objects**: Support for extracting `PathObject` (vector graphics), `ImageObjectInfo` (embedded images), and `PdfFormField` (AcroForm data) [crates/pdfium/src/page.rs:115-220]().
*   **Rendering**: The `Bitmap` type manages memory for page renders, used for both visual screenshots and OCR preprocessing [crates/pdfium/src/lib.rs:11-15]().

For details on the high-level API and coordinate math, see [liteparse-pdfium: Safe Rust Wrapper](#3.2).

Sources: [crates/pdfium/src/document.rs:11-23](), [crates/pdfium/src/page.rs:222-230](), [crates/pdfium/src/lib.rs:24-40]()

---

## Subsystem Data Flow

The PDFium layer transforms raw PDF bytes into structured spatial data or visual bitmaps used by the rest of the LiteParse engine.

**Diagram: PDFium Data Transformation**
```mermaid
flowchart TD
    subgraph "Input Space"
        Bytes["Raw PDF Bytes / Path"]
    end

    subgraph "Code Entity Space (liteparse-pdfium)"
        DOC["Document (document.rs)"]
        PG["Page (page.rs)"]
        TPG["TextPage (text_page.rs)"]
        BMP["Bitmap (bitmap.rs)"]
    end

    subgraph "Output Space"
        TC["TextChar Iterator"]
        IMG["ImageObjectInfo"]
        PATH["PathObject"]
        BUF["RGBA Pixel Buffer"]
    end

    Bytes --> DOC
    DOC -- "page(index)" --> PG
    PG -- "text()" --> TPG
    PG -- "render()" --> BMP
    PG -- "image_objects()" --> IMG
    PG -- "path_objects()" --> PATH

    TPG -- "chars()" --> TC
    BMP -- "buffer()" --> BUF

    TC --> EXT["extract.rs (SegmentBuilder)"]
    BUF --> OCR["ocr/mod.rs (OcrEngine)"]
```
Sources: [crates/pdfium/src/document.rs:129-139](), [crates/pdfium/src/page.rs:115-132](), [crates/pdfium/src/page.rs:161-172](), [crates/pdfium/src/text_page.rs:21-45]()

---

# Page: liteparse-pdfium-sys: FFI Bindings and Build System

# liteparse-pdfium-sys: FFI Bindings and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/pdfium-sys/bindings.rs](crates/pdfium-sys/bindings.rs)
- [crates/pdfium-sys/build.rs](crates/pdfium-sys/build.rs)
- [crates/pdfium-sys/src/lib.rs](crates/pdfium-sys/src/lib.rs)
- [crates/pdfium-sys/wrapper.h](crates/pdfium-sys/wrapper.h)

</details>



The `liteparse-pdfium-sys` crate provides the low-level Foreign Function Interface (FFI) bindings to the PDFium library. It manages the complex lifecycle of acquiring, linking, and loading the PDFium binary across multiple platforms, including Linux, macOS, Windows, and WebAssembly (WASM).

### Build System and Binary Acquisition

The `build.rs` script implements a robust discovery and download mechanism to ensure the PDFium binary is available at compile time.

#### Discovery Lifecycle
The script searches for PDFium using a tiered priority system in `resolve_pdfium_dirs()` [crates/pdfium-sys/build.rs:85-112]():
1.  **Environment Variables**: Checks `PDFIUM_LIB_PATH` and `PDFIUM_INCLUDE_PATH` [crates/pdfium-sys/build.rs:87-89]().
2.  **Vendor Directory**: Looks for a local `vendor/pdfium/release/` directory relative to the workspace root [crates/pdfium-sys/build.rs:92-97]().
3.  **Auto-Download**: Downloads the pre-compiled binary from `run-llama/pdfium-binaries` [crates/pdfium-sys/build.rs:7-7]() to a local cache directory (`~/.cache/pdfium-rs/` on Unix or `LOCALAPPDATA` on Windows) [crates/pdfium-sys/build.rs:115-144]().

#### Target Mapping
The build system maps the Rust `TARGET` triple to specific PDFium release assets (e.g., `aarch64-apple-darwin` maps to `pdfium-mac-arm64`) using the `pdfium_asset_stem()` function [crates/pdfium-sys/build.rs:147-163](). It currently targets `PDFIUM_RELEASE_TAG` version `chromium/7897` [crates/pdfium-sys/build.rs:6-6]().

**PDFium Acquisition and Linking Flow**
```mermaid
graph TD
    subgraph "build.rs Lifecycle"
        START["Start Build"] --> ENV{"Check ENV Vars?"}
        ENV -- "Set" --> VALIDATE["Validate Paths"]
        ENV -- "Not Set" --> VENDOR{"Check vendor/?"}
        VENDOR -- "Exists" --> VALIDATE
        VENDOR -- "Missing" --> CACHE{"Check ~/.cache/?"}
        CACHE -- "Exists" --> VALIDATE
        CACHE -- "Missing" --> DOWNLOAD["download_pdfium()"]
        DOWNLOAD --> EXTRACT["Extract .tgz"]
        EXTRACT --> FIX_MACOS["fix_dylib_install_name()"]
        FIX_MACOS --> VALIDATE
    end

    subgraph "Linking Strategy"
        VALIDATE --> ARCH{"Target Arch?"}
        ARCH -- "wasm32" --> STATIC["Static Link: libpdfium.a"]
        ARCH -- "Native" --> DYNAMIC["Dynamic Load: libloading"]
    end

    STATIC --> BIN_WASM[".wasm binary"]
    DYNAMIC --> BIN_NATIVE["Native executable"]
```
Sources: [crates/pdfium-sys/build.rs:9-81](), [crates/pdfium-sys/build.rs:85-112]()

### Linking and Runtime Loading

The crate employs two distinct strategies for accessing PDFium functions based on the target architecture.

#### Native Targets (Dynamic Loading)
On non-WASM platforms, `liteparse-pdfium-sys` does not link against PDFium at compile time. Instead, it uses the `libloading` crate to load the shared library (`.so`, `.dylib`, or `.dll`) at runtime.
- **Path Baking**: The `PDFIUM_LIB_DIR` is baked into the binary via `cargo:rustc-env` during build [crates/pdfium-sys/build.rs:63-63]().
- **macOS RPATH Fix**: For macOS, the script uses `install_name_tool` to change the library's internal ID to `@rpath/libpdfium.dylib`, ensuring it can be relocated within app bundles or wheels [crates/pdfium-sys/build.rs:189-190]().
- **Runtime Loader**: The `dynamic.rs` module handles the runtime loading of the shared library using `libloading` [crates/pdfium-sys/src/lib.rs:8-9]().

#### WebAssembly (Static Linking)
For `wasm32-unknown-unknown` or `wasm32-wasip1`, PDFium is linked statically as `libpdfium.a` [crates/pdfium-sys/build.rs:29-38]().
- **WASI Sysroot**: To resolve C++ runtime symbols in the browser, the build script explicitly links `libc`, `libc++`, `libc++abi`, and WASI emulated memory/signal libraries [crates/pdfium-sys/build.rs:34-43]().
- **setjmp/longjmp**: For newer PDFium releases, a standalone `libsetjmp.a` is linked if present to support error handling in bundled libraries like `libjpeg` [crates/pdfium-sys/build.rs:44-56]().

### Bindings Architecture

The crate provides the raw C headers converted to Rust types.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **FFI Bindings** | `bindings.rs` | Contains `bindgen`-generated constants and types (e.g., `FPDF_OBJECT_UNKNOWN`, `FPDF_ERR_SUCCESS`) [crates/pdfium-sys/bindings.rs:1-166](). |
| **Wrapper Header** | `wrapper.h` | Includes the necessary PDFium C headers (e.g., `fpdfview.h`, `fpdf_text.h`) for `bindgen` [crates/pdfium-sys/wrapper.h:1-9](). |
| **Module Entry** | `src/lib.rs` | Includes the generated `bindings.rs` from `OUT_DIR` [crates/pdfium-sys/src/lib.rs:6-6](). |

**Natural Language to Code Entity Mapping**
```mermaid
classDiagram
    class build_rs {
        +resolve_pdfium_dirs()
        +download_pdfium()
        +run_bindgen()
    }
    class wrapper_h {
        +fpdfview.h
        +fpdf_text.h
        +fpdf_structtree.h
    }
    class bindings_rs {
        +FPDF_ERR_SUCCESS
        +FPDF_PAGEOBJ_TEXT
        +FPDFBitmap_BGRA
    }
    class dynamic_rs {
        +PdfiumBindings
    }

    build_rs ..> wrapper_h : reads
    build_rs ..> bindings_rs : generates via bindgen
    dynamic_rs ..> bindings_rs : uses signatures
```
Sources: [crates/pdfium-sys/build.rs:9-81](), [crates/pdfium-sys/wrapper.h:1-9](), [crates/pdfium-sys/src/lib.rs:1-9]()

### Key Functions and Macros
- **`run_bindgen()`**: Invokes `bindgen` during the build process to generate Rust bindings from the PDFium include headers [crates/pdfium-sys/build.rs:80-80]().
- **`copy_dylib_to_target_deps()`**: Copies the shared library into the `target/` directory to ensure it is discoverable by CI scripts and packaging tools [crates/pdfium-sys/build.rs:77-77]().
- **`resolve_pdfium_dirs()`**: The primary entry point for locating the library and include directories required for the build [crates/pdfium-sys/build.rs:85-85]().

Sources: [crates/pdfium-sys/build.rs:1-200](), [crates/pdfium-sys/bindings.rs:1-166](), [crates/pdfium-sys/wrapper.h:1-9](), [crates/pdfium-sys/src/lib.rs:1-9]()

---

# Page: liteparse-pdfium: Safe Rust Wrapper

# liteparse-pdfium: Safe Rust Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdfium-sys/src/dynamic.rs](crates/pdfium-sys/src/dynamic.rs)
- [crates/pdfium/src/bitmap.rs](crates/pdfium/src/bitmap.rs)
- [crates/pdfium/src/document.rs](crates/pdfium/src/document.rs)
- [crates/pdfium/src/error.rs](crates/pdfium/src/error.rs)
- [crates/pdfium/src/font.rs](crates/pdfium/src/font.rs)
- [crates/pdfium/src/lib.rs](crates/pdfium/src/lib.rs)
- [crates/pdfium/src/library.rs](crates/pdfium/src/library.rs)
- [crates/pdfium/src/page.rs](crates/pdfium/src/page.rs)
- [crates/pdfium/src/struct_tree.rs](crates/pdfium/src/struct_tree.rs)
- [crates/pdfium/src/text_page.rs](crates/pdfium/src/text_page.rs)
- [integration_tests_data/filled_acroform.pdf](integration_tests_data/filled_acroform.pdf)
- [scripts/generate_filled_acroform_fixture.py](scripts/generate_filled_acroform_fixture.py)

</details>



The `liteparse-pdfium` crate provides a high-level, memory-safe Rust API built on top of the raw PDFium FFI bindings (`liteparse-pdfium-sys`). It abstracts the complexities of PDFium's C-style resource management (manual `Close` calls) into idiomatic Rust types with RAII-based cleanup.

## Library Initialization and Singleton

Before performing any PDF operations, the PDFium library must be initialized. The `Library` struct manages this lifecycle and ensures thread safety for the non-thread-safe PDFium engine.

*   **Initialization**: The library is initialized via `Library::init()` [crates/pdfium/src/library.rs:68](). On non-WASM platforms, this involves loading the shared library at runtime via `pdfium_sys::dynamic::load_default()` [crates/pdfium/src/library.rs:71]().
*   **Serialization Lock**: PDFium's FFI is not thread-safe. The `Library` struct holds a process-global `MutexGuard` for its entire lifetime [crates/pdfium/src/library.rs:12-19](), statically preventing concurrent PDFium calls that would otherwise cause heap corruption [crates/pdfium/src/library.rs:14-16]().
*   **FFI Macro**: The crate uses a `ffi!` macro to abstract calls. On native targets, it routes calls through the dynamic loader [crates/pdfium/src/lib.rs:26-31](); on WASM, it calls the linked functions directly [crates/pdfium/src/lib.rs:33-38]().

Sources: [crates/pdfium/src/lib.rs:24-40](), [crates/pdfium/src/library.rs:1-86]()

---

## Document and Page Management

The `Document` and `Page` structs are the primary entry points for interacting with PDF content.

### Document
The `Document` struct represents a loaded PDF file.
*   **Loading**: Supports `load_document` from a file path [crates/pdfium/src/library.rs:88-92]() or `load_document_from_bytes` from memory [crates/pdfium/src/library.rs:115-119](). It supports encrypted PDFs via password parameters.
*   **Metadata**: Provides access to `/Info` dictionary entries (e.g., "Creator", "Producer") via `meta_text()` [crates/pdfium/src/document.rs:162-171]() and document provenance via `SignatureSummary` [crates/pdfium/src/document.rs:54-61]().
*   **AcroForms**: Supports initializing a `FormEnvironment` for reading interactive form fields [crates/pdfium/src/document.rs:110-127]().
*   **RAII**: When a `Document` is dropped, it automatically calls `FPDF_CloseDocument` via PDFium FFI [crates/pdfium/src/document.rs:214-218]().

### Page
The `Page` struct provides metadata and extraction capabilities for individual pages.
*   **Dimensions**: Methods `width()` and `height()` return dimensions in PDF points (1/72 inch) [crates/pdfium/src/page.rs:236-242]().
*   **Rotation**: `rotation()` returns the page rotation (0, 1, 2, or 3 representing 0°, 90°, 180°, 270°) [crates/pdfium/src/page.rs:244-246]().
*   **Tagged PDF**: `structure_tree()` walks the PDF structure tree to extract semantic roles (e.g., "H1", "Table") and their associated `mcids` (marked content IDs) [crates/pdfium/src/struct_tree.rs:58-76]().

### System Mapping: Code to Entity Space
The following diagram maps the high-level Rust structs to the underlying PDFium FFI handles and operations.

"PDFium Wrapper Entity Mapping"
```mermaid
graph TD
    subgraph "Safe Rust Wrapper (liteparse-pdfium)"
        DOC["Document<'lib>"]
        PG["Page<'doc, 'lib>"]
        TP["TextPage<'page, 'lib>"]
        BM["Bitmap<'lib>"]
        ST["StructureElement"]
    end

    subgraph "Raw FFI (liteparse-pdfium-sys)"
        FDOC["FPDF_DOCUMENT"]
        FPG["FPDF_PAGE"]
        FTP["FPDF_TEXTPAGE"]
        FBM["FPDF_BITMAP"]
        FST["FPDF_STRUCTELEMENT"]
    end

    DOC -- "wraps" --> FDOC
    PG -- "wraps" --> FPG
    TP -- "wraps" --> FTP
    BM -- "wraps" --> FBM
    ST -- "wraps" --> FST

    DOC -- "page()" --> PG
    PG -- "text_page()" --> TP
    PG -- "render()" --> BM
    PG -- "structure_tree()" --> ST
    
    DOC -- "Drop calls" --> C1["FPDF_CloseDocument"]
    PG -- "Drop calls" --> C2["FPDF_ClosePage"]
    TP -- "Drop calls" --> C3["FPDFText_ClosePage"]
    BM -- "Drop calls" --> C4["FPDFBitmap_Destroy"]
```
Sources: [crates/pdfium/src/document.rs:11-23](), [crates/pdfium/src/page.rs:222-230](), [crates/pdfium/src/text_page.rs:11-14](), [crates/pdfium/src/bitmap.rs:12-15](), [crates/pdfium/src/struct_tree.rs:30-41]()

---

## Text Extraction and Font Metadata

Text extraction is handled by the `TextPage` struct, which is obtained from a `Page`.

### TextPage and Iteration
*   **Character Counting**: `char_count()` returns the number of characters on the page, including generated whitespace [crates/pdfium/src/text_page.rs:17-19]().
*   **Iteration**: `chars()` returns a `TextCharIter` for efficient character-by-character processing [crates/pdfium/src/text_page.rs:21-27]().
*   **Bounded Extraction**: `bounded_text()` allows extracting all text within a specific rectangular area [crates/pdfium/src/text_page.rs:84-128]().

### Font and Text Metadata
The `TextChar` view and `Font` struct provide access to granular metadata:
*   **Unicode/Charcode**: Access to the Unicode value [crates/pdfium/src/text_page.rs:176-178]() and the raw character code [crates/pdfium/src/text_page.rs:182-184]().
*   **Font Properties**: The `Font` struct provides `base_name()` [crates/pdfium/src/font.rs:42-71](), `font_type()` [crates/pdfium/src/font.rs:74-85](), and embedding status [crates/pdfium/src/font.rs:88-90]().
*   **Metrics**: `ascent()` and `descent()` for a given em size [crates/pdfium/src/font.rs:93-103](), and `glyph_width_from_char_code()` for precise spacing [crates/pdfium/src/font.rs:107-118]().

Sources: [crates/pdfium/src/text_page.rs:165-234](), [crates/pdfium/src/font.rs:1-120]()

---

## Bitmap Rendering and Image Data

The `Bitmap` struct manages pixel buffers for page rendering and OCR preparation.

*   **Creation**: `Bitmap::new(width, height)` creates a BGRA buffer [crates/pdfium/src/bitmap.rs:38-55]().
*   **Manipulation**: Supports filling regions via `fill_rect()` [crates/pdfium/src/bitmap.rs:74-87]().
*   **Buffer Access**:
    *   `buffer()`: Returns a raw `&[u8]` slice of the BGRA data [crates/pdfium/src/bitmap.rs:91-95]().
    *   `to_rgba()`: Converts the internal BGRA format to RGBA in a new `Vec<u8>` [crates/pdfium/src/bitmap.rs:98-117]().
    *   `to_luma()`: Converts to 8-bit grayscale for OCR processing [crates/pdfium/src/bitmap.rs:143-159]().
*   **Rendering**: The `Page::render()` method calculates scaling and invokes `FPDF_RenderPageBitmap` [crates/pdfium/src/page.rs:334-365]().

Sources: [crates/pdfium/src/bitmap.rs:7-166](), [crates/pdfium/src/page.rs:334-365]()

---

## Error Handling

The `PdfiumError` enum categorizes failures returned by the PDFium engine.

| Error Variant | PDFium Mapping | Description |
| :--- | :--- | :--- |
| `FileNotFound` | `FPDF_ERR_FILE` | The specified file could not be opened. |
| `InvalidFormat` | `FPDF_ERR_FORMAT` | The file is not a valid PDF. |
| `PasswordRequired` | `FPDF_ERR_PASSWORD` | The PDF is encrypted and requires a password. |
| `UnsupportedSecurity` | `FPDF_ERR_SECURITY` | The PDF uses an unsupported security handler. |
| `PageNotFound` | `FPDF_ERR_PAGE` | The requested page index is out of bounds. |
| `OperationFailed` | N/A | Generic failure for bitmap or text operations. |

The `from_last_error()` helper calls `FPDF_GetLastError()` to translate the internal engine state into a Rust enum [crates/pdfium/src/error.rs:17-27]().

Sources: [crates/pdfium/src/error.rs:5-44]()

---

## Implementation Flow: Rendering a Page

The following diagram illustrates the data flow when rendering a PDF page to an image buffer.

"Page Rendering Data Flow"
```mermaid
sequenceDiagram
    participant App as LiteParse Core
    participant PG as Page Struct
    participant BM as Bitmap Struct
    participant FFI as PDFium FFI

    App->>PG: render(dpi)
    PG->>PG: Calculate scale (dpi / 72.0)
    PG->>BM: new(scaled_width, scaled_height)
    BM->>FFI: FPDFBitmap_CreateEx(BGRA)
    FFI-->>BM: FPDF_BITMAP Handle
    PG->>BM: fill_rect(0, 0, w, h, WHITE)
    PG->>FFI: FPDF_RenderPageBitmap(bitmap_handle, page_handle, ...)
    FFI-->>PG: (Pixels written to buffer)
    PG-->>App: Return Bitmap Object
    App->>BM: to_rgba()
    BM-->>App: Vec<u8> (RGBA pixels)
```
Sources: [crates/pdfium/src/page.rs:334-365](), [crates/pdfium/src/bitmap.rs:38-55](), [crates/pdfium/src/bitmap.rs:98-117]()

---

# Page: Text Extraction Engine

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

# Page: PDF Text Extraction (extract.rs)

# PDF Text Extraction (extract.rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/bidi.rs](crates/liteparse/src/bidi.rs)
- [crates/liteparse/src/extract.rs](crates/liteparse/src/extract.rs)
- [crates/liteparse/src/font_cmap.rs](crates/liteparse/src/font_cmap.rs)
- [crates/liteparse/src/font_db_resolver.rs](crates/liteparse/src/font_db_resolver.rs)
- [crates/liteparse/src/glyph_names.rs](crates/liteparse/src/glyph_names.rs)
- [crates/liteparse/src/glyph_resolver.rs](crates/liteparse/src/glyph_resolver.rs)
- [crates/liteparse/src/output/json.rs](crates/liteparse/src/output/json.rs)
- [crates/liteparse/src/types.rs](crates/liteparse/src/types.rs)

</details>



The `extract.rs` module serves as the primary entry point for character-level text extraction from PDF documents using the PDFium engine. It implements a sophisticated state machine to group individual characters into cohesive text segments based on spatial proximity, handles encoding anomalies, and manages invisible text layers common in scanned documents.

## Entry Points and Lifecycle

Text extraction begins with either a file path or raw bytes, which are converted into a PDFium `Document` before page-level iteration occurs.

### `extract_pages_from_input()`
This is the high-level public function that orchestrates the extraction process [crates/liteparse/src/extract.rs:39-48](). It:
1.  Initializes the PDFium library via `Library::init()` [crates/liteparse/src/extract.rs:45]().
2.  Loads the document using `load_document_from_input()` [crates/liteparse/src/extract.rs:46]().
3.  Delegates to `extract_pages_from_document()` for the actual extraction loop.

### `extract_pages_and_images()`
This function is the core extraction loop [crates/liteparse/src/extract.rs:90-169](). It manages:
*   **Page Filtering**: Respects `target_pages` and `max_pages` constraints [crates/liteparse/src/extract.rs:117-125]().
*   **AcroForm Flattening**: Detects documents with forms via `document.form_type()` [crates/liteparse/src/extract.rs:108]() and handles form-widget text recovery.
*   **Image Deduplication**: Uses an `ImageCache` to avoid re-processing identical image objects across pages [crates/liteparse/src/extract.rs:102]().
*   **Error Handling**: Uses `resolve_page_result` to determine if extraction should continue on a per-page failure based on `continue_on_page_error` [crates/liteparse/src/extract.rs:139-144]().

Sources: [crates/liteparse/src/extract.rs:22-169]()

## The SegmentBuilder State Machine

Instead of relying on PDFium's default rectangle-based extraction—which often fragments text at every font or style change—LiteParse iterates through individual characters and groups them using a `SegmentBuilder`.

### Gap Calculation and Flushing
The engine breaks a text segment and "flushes" it into a `TextItem` when specific spatial or logical conditions are met:
*   **Missing Space Recovery**: If the horizontal gap between characters exceeds 20% of the font size, a space is synthesized if not present [crates/liteparse/src/extract.rs:1145-1155]().
*   **Line Change Detection**: A vertical shift or a change in character rotation triggers a flush [crates/liteparse/src/extract.rs:1120-1135]().
*   **Writing Direction**: Uses `is_rtl_char` from `bidi.rs` to measure gaps correctly for right-to-left text [crates/liteparse/src/bidi.rs:20-31]().

### Coordinate Systems
Coordinates are transformed into **Viewport Space** (top-left origin, 72 DPI). The engine also accounts for page rotation via `adjust_angle_for_rotation()` to ensure bounding boxes and rotation values (in degrees counter-clockwise) remain accurate [crates/liteparse/src/extract.rs:1410-1425]().

Title: Character-to-Segment Assembly Pipeline
```mermaid
graph TD
    subgraph "PDFium_Engine"
        CHARS["TextPage::char_at(i)"]
    end

    subgraph "SegmentBuilder_Logic [crates/liteparse/src/extract.rs]"
        SB_INIT["SegmentBuilder::new()"]
        SB_ADD["add_char(ch, i)"]
        GAP_CHK{"Gap > Threshold?"}
        ROT_CHK{"Rotation Change?"}
        SB_FLUSH["flush()"]
    end

    subgraph "Data_Output"
        TI["TextItem [crates/liteparse/src/types.rs]"]
    end

    CHARS --> SB_ADD
    SB_ADD --> GAP_CHK
    SB_ADD --> ROT_CHK
    GAP_CHK -->|Yes| SB_FLUSH
    ROT_CHK -->|Yes| SB_FLUSH
    SB_FLUSH --> TI
    TI --> SB_INIT
```
Sources: [crates/liteparse/src/extract.rs:1080-1200](), [crates/liteparse/src/bidi.rs:1-31]()

## Glyph Decoding and Buggy Fonts

LiteParse employs multiple fallback strategies for fonts with missing or corrupt `/ToUnicode` maps.

### GlyphDecoder
The `GlyphDecoder` attempts to resolve characters in the following order:
1.  **PostScript Names**: Uses `resolve_glyph_name` to map names like `uni0041` or `Aacute` to Unicode [crates/liteparse/src/glyph_names.rs:15-30]().
2.  **Reverse CMAP**: The `reverse_cmap` function parses embedded TrueType/OpenType font programs to invert the glyph-index-to-unicode mapping [crates/liteparse/src/font_cmap.rs:14-40]().
3.  **GlyphResolver Hook**: A trait-based hook (`GlyphResolver`) allows external outline-to-unicode database lookups [crates/liteparse/src/glyph_resolver.rs:29-40](). The `FontDbResolver` provides a BLAKE3-hash-based implementation of this [crates/liteparse/src/font_db_resolver.rs:31-38]().

### Buggy Font Detection
A `TextItem` is flagged with `font_is_buggy` or `has_unicode_map_error` if:
*   Characters fall within the **Private Use Area (PUA)** range (`0xE000` - `0xF8FF`) [crates/liteparse/src/types.rs:87-94]().
*   The font name contains common subset prefixes (e.g., `+TT`) [crates/liteparse/src/extract.rs:1250]().

Sources: [crates/liteparse/src/glyph_names.rs:1-44](), [crates/liteparse/src/font_cmap.rs:1-40](), [crates/liteparse/src/font_db_resolver.rs:1-64]()

## Vector Graphics and Images

### Vector Graphics Extraction
The engine extracts paths as `GraphicPrimitive` objects, which are then grouped into `VectorGraphics` [crates/liteparse/src/types.rs:7]().
*   **White-fill Heuristic**: Rectangles that are large and filled with white are often used as backgrounds and may be filtered [crates/liteparse/src/extract.rs:780]().
*   **Axis-line Merging**: Adjacent line segments are merged to simplify the representation of tables and borders [crates/liteparse/src/extract.rs:810]().

### Image Extraction
Images are extracted using `extract_image_objects()` [crates/liteparse/src/extract.rs:650]().
*   **Deduplication**: `ImageCache` stores hashes of image data to prevent redundant extraction of logos or icons repeated across pages [crates/liteparse/src/extract.rs:102]().
*   **Coordinate Mapping**: Image bounding boxes are mapped to the same viewport space as text items for spatial alignment [crates/liteparse/src/extract.rs:680]().

Title: extract.rs Data Flow and Entity Mapping
```mermaid
flowchart LR
    subgraph "Input"
        PI["PdfInput [crates/liteparse/src/types.rs]"]
    end

    subgraph "Extraction_Core [crates/liteparse/src/extract.rs]"
        LD["load_document_from_input()"]
        EP["extract_pages_and_images()"]
        SB["SegmentBuilder"]
        GD["GlyphDecoder"]
    end

    subgraph "Types [crates/liteparse/src/types.rs]"
        LP["Page as LitePage"]
        TI["TextItem"]
        VG["VectorGraphics"]
        EI["ExtractedImage"]
    end

    PI --> LD
    LD --> EP
    EP --> SB
    EP --> GD
    SB --> TI
    EP --> VG
    EP --> EI
    TI --> LP
    VG --> LP
```
Sources: [crates/liteparse/src/extract.rs:39-169](), [crates/liteparse/src/types.rs:5-134](), [crates/liteparse/src/extract.rs:650-850]()

---

# Page: Grid Projection Algorithm

# Grid Projection Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/markdown_layout/test_helpers.rs](crates/liteparse/src/markdown_layout/test_helpers.rs)
- [crates/liteparse/src/output/markdown.rs](crates/liteparse/src/output/markdown.rs)
- [crates/liteparse/src/projection.rs](crates/liteparse/src/projection.rs)

</details>



The Grid Projection Algorithm is the core layout reconstruction engine of LiteParse. It transforms raw, unordered `TextItem` objects from PDF or OCR engines into a spatially accurate, grid-based text representation. It handles complex document features such as multi-column layouts, rotated text, and cross-page layout consistency.

## Overview and Lifecycle

The algorithm resides in `crates/liteparse/src/projection.rs` and is invoked via `project_pages_to_grid()` [crates/liteparse/src/projection.rs:276-324](). It processes pages sequentially to maintain "Forward Anchors," which allow the layout of one page to influence the alignment of subsequent pages.

### Data Flow: Natural Language Space to Code Entities

The following diagram maps the logical stages of layout reconstruction to the specific functions and types in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Raw PDF/OCR Text"] --> B["Rotation & Order"]
    B --> C["Anchor Detection"]
    C --> D["Grid Mapping"]
    D --> E["Layout Refinement"]
    E --> F["Final Text"]
    end

    subgraph "Code Entity Space"
    A1["TextItem[]"] -- "handle_rotation_reading_order()" --> B1["ProjectedTextItem[]"]
    B1 -- "extract_anchors_points_from_lines()" --> C1["SnapKind (Left/Right/Center)"]
    C1 -- "project_to_grid()" --> D1["AnchorMap & Snap"]
    D1 -- "fix_sparse_blocks() / fill_vertical_gaps()" --> E1["Refined Grid"]
    E1 -- "join('\n')" --> F1["ParsedPage.text"]
    end

    A1 -.-> B1
    B1 -.-> C1
    C1 -.-> D1
    D1 -.-> E1
    E1 -.-> F1
```
Sources: [crates/liteparse/src/projection.rs:122-262](), [crates/liteparse/src/projection.rs:458-571](), [crates/liteparse/src/projection.rs:276-324]()

## 1. Rotation and Reading Order

The algorithm first normalizes text rotation using `canonical_rotation()`, which snaps rotation values to the nearest 90° increment [crates/liteparse/src/projection.rs:98-120]().

- **`handle_rotation_reading_order`**: This function groups items by rotation. For 90°/270° items, it performs spatial clustering based on Y-proximity to prevent merging distinct labels (e.g., top and bottom pin labels in a diagram) [crates/liteparse/src/projection.rs:122-164]().
- **Overlap Detection**: It checks if rotated items visually overlap non-rotated text. If they do, they are kept inline; otherwise, they are moved to the end of the page text to preserve logical reading flow [crates/liteparse/src/projection.rs:219-262]().
- **Long-Span Guard**: Rotated groups that span a large fraction of the page height are flagged as marginalia/sidebars and forced into separate blocks to prevent them from being flattened onto body lines [crates/liteparse/src/projection.rs:194-214]().

## 2. The Anchor System

LiteParse uses an "Anchor" system to identify vertical alignment points across the page.

### Anchor Types
Defined in the `SnapKind` enum [crates/liteparse/src/projection.rs:28-33]():
- **Left**: Snaps to the `x` coordinate.
- **Right**: Snaps to `x + width`.
- **Center**: Snaps to `x + width / 2`.

### Flowing Text Detection
The algorithm uses several `FLOWING_*` constants to detect paragraphs of text that should not be strictly snapped to anchors to avoid artificial column breaks [crates/liteparse/src/projection.rs:7-26]().
- **`FLOWING_MIN_LINES`**: At least 3 lines are required to trigger flowing text logic [crates/liteparse/src/projection.rs:10]().
- **`FLOWING_WIDE_LINE_THRESHOLD`**: Lines wider than 60% of the page are considered potential flowing text [crates/liteparse/src/projection.rs:12]().
- **`FLOWING_SPACE_ADV_RATIO`**: Set to 0.30, this bounds the height-based threshold to prevent tall display fonts from swallowing inter-word spaces [crates/liteparse/src/projection.rs:25]().

Sources: [crates/liteparse/src/projection.rs:7-33](), [crates/liteparse/src/projection.rs:458-571]()

## 3. Snap Mapping and Forward Anchors

Once anchors are established, the algorithm maps every `ProjectedTextItem` [crates/liteparse/src/types.rs:95-106]() to a grid position.

### `project_to_grid` Lifecycle
1. **Median Sizing**: `compute_median_textbox_size()` calculates the average character width (as a proxy for em-width) and height to establish the base grid unit [crates/liteparse/src/projection.rs:40-96]().
2. **Forward Anchor Integration**: The algorithm incorporates anchors from previous pages (`prev_anchors`) to ensure that a column starting on page 1 stays at the same grid index on page 2 [crates/liteparse/src/projection.rs:624-636]().
3. **Anchor Extraction**: `extract_anchors_points_from_lines()` identifies recurring X-coordinates. An anchor must be shared by multiple lines and not be "intercepted" by other text crossing its path [crates/liteparse/src/projection.rs:458-571]().

### Cross-Page Alignment Logic
```mermaid
sequenceDiagram
    participant P1 as Page 1 Processor
    participant FA as Forward Anchors
    participant P2 as Page 2 Processor

    P1->>P1: extract_anchors_points_from_lines()
    P1->>FA: Update forward_left / forward_right
    Note over FA: Maps X-coord to Grid Index
    P2->>FA: Request prev_anchors
    FA-->>P2: Return mapping
    P2->>P2: project_to_grid(using prev_anchors)
    Note over P2: Maintains column consistency
```
Sources: [crates/liteparse/src/projection.rs:276-324](), [crates/liteparse/src/projection.rs:624-636]()

## 4. Grid Refinement Techniques

### Sparse Block Fixing
`fix_sparse_blocks()` targets regions where lines contain excessive whitespace [crates/liteparse/src/projection.rs:388-425](). It compresses large gaps (defined by `COLUMN_SPACES`) down to `FLOATING_SPACES` (2 spaces) to prevent "exploding" the grid width in sparse documents [crates/liteparse/src/projection.rs:4-5]().

### Vertical Gap Filling
The algorithm calculates the vertical distance between lines. If the gap exceeds a threshold based on the median height, it inserts the appropriate number of newline characters (`\n`) to represent physical space in the output string [crates/liteparse/src/projection.rs:764-771]().

### Column Detection
During projection, `project_to_grid` builds an `AnchorMap` [crates/liteparse/src/types.rs:109]() which stores the relationship between X-coordinates and grid indices. This allows the engine to distinguish between a single wide column and multiple narrow columns [crates/liteparse/src/projection.rs:624-666]().

## 5. Summary of Constants

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `FLOATING_SPACES` | 2 | Minimum spaces between unsnapped items [crates/liteparse/src/projection.rs:4](). |
| `COLUMN_SPACES` | 4 | Minimum spaces between detected columns [crates/liteparse/src/projection.rs:5](). |
| `FLOWING_MIN_LINES` | 3 | Minimum lines to qualify as flowing text [crates/liteparse/src/projection.rs:10](). |
| `FLOWING_MAX_INDENT` | 8 | Maximum character indent for flowing text [crates/liteparse/src/projection.rs:26](). |
| `FLOWING_SPACE_ADV_RATIO` | 0.30 | Bound for height-based word gap detection [crates/liteparse/src/projection.rs:25](). |

Sources: [crates/liteparse/src/projection.rs:4-26](), [crates/liteparse/src/projection.rs:40-120]()

---

# Page: Markdown Layout Engine

# Markdown Layout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/layout.rs](crates/liteparse/src/layout.rs)
- [crates/liteparse/src/markdown_layout/blocks.rs](crates/liteparse/src/markdown_layout/blocks.rs)
- [crates/liteparse/src/markdown_layout/classify.rs](crates/liteparse/src/markdown_layout/classify.rs)
- [crates/liteparse/src/markdown_layout/cross_region.rs](crates/liteparse/src/markdown_layout/cross_region.rs)
- [crates/liteparse/src/markdown_layout/flags.rs](crates/liteparse/src/markdown_layout/flags.rs)
- [crates/liteparse/src/markdown_layout/headings.rs](crates/liteparse/src/markdown_layout/headings.rs)
- [crates/liteparse/src/markdown_layout/hr.rs](crates/liteparse/src/markdown_layout/hr.rs)
- [crates/liteparse/src/markdown_layout/inline.rs](crates/liteparse/src/markdown_layout/inline.rs)
- [crates/liteparse/src/markdown_layout/lists.rs](crates/liteparse/src/markdown_layout/lists.rs)
- [crates/liteparse/src/markdown_layout/mod.rs](crates/liteparse/src/markdown_layout/mod.rs)
- [crates/liteparse/src/markdown_layout/paragraphs.rs](crates/liteparse/src/markdown_layout/paragraphs.rs)
- [crates/liteparse/src/markdown_layout/repetition.rs](crates/liteparse/src/markdown_layout/repetition.rs)
- [crates/liteparse/src/markdown_layout/tables.rs](crates/liteparse/src/markdown_layout/tables.rs)

</details>



The **Markdown Layout Engine** is the final stage of the LiteParse pipeline. It consumes the grid-aligned output from the [Grid Projection Algorithm](4.2.-Grid-Projection-Algorithm) and classifies sequences of `ProjectedLine` objects into structured Markdown blocks (headings, paragraphs, tables, lists, etc.). It employs a state-machine approach combined with heuristic-driven layout analysis to reconstruct document semantics from spatial coordinates.

## 1. Classification Pipeline

The entry point for layout analysis is `classify_document()`, which orchestrates the per-page classification via `classify_page_with_filters()`.

### The FlowState Machine
Classification operates as a linear scan over `ProjectedLine` items using a `FlowState` machine. The engine tracks the current context to decide whether a new line continues the current block or starts a new one.

*   **`ParaAccum`**: A buffer that collects lines belonging to the same paragraph. It tracks uniform styling (bold/italic) to decide whether to wrap the whole block in emphasis markers or use per-span inline formatting [crates/liteparse/src/markdown_layout/blocks.rs:138-158]().
*   **Heading Promotion**: Lines are promoted to headings based on three signals:
    1.  **Structural Nodes**: PDF Tagged structural tree information [crates/liteparse/src/markdown_layout/headings.rs:7]().
    2.  **Document Outline**: Matches against the PDF's internal Table of Contents [crates/liteparse/src/markdown_layout/headings.rs:1]().
    3.  **Heading Map**: A calculated histogram of font sizes where sizes significantly larger than the body text are assigned levels H1–H6 [crates/liteparse/src/markdown_layout/headings.rs:21-22]().

### Document-Level Pre-processing
Before block classification, the engine performs global analysis:
*   **Repetition Detection**: `compute_header_footer_set` identifies running headers and footers by looking for strings that repeat across $\ge 50\%$ of pages in the top/bottom 12% bands [crates/liteparse/src/markdown_layout/repetition.rs:5-20]().
*   **Chrome Detection**: `detect_single_page_chrome` filters out page numbers, URLs, and copyright marks that appear in isolation [crates/liteparse/src/markdown_layout/repetition.rs:139-156]().

**Sources:** [crates/liteparse/src/markdown_layout/classify.rs:74-81](), [crates/liteparse/src/markdown_layout/repetition.rs:70-137]()

---

## 2. Table Detection Subsystem

LiteParse uses a tiered approach to table detection, handling both explicitly ruled and borderless layouts.

### Ruled Tables (Vector Graphics)
The engine uses a **Union-Find** algorithm on `GraphicPrimitive` strokes to find intersecting horizontal and vertical lines that form a grid [crates/liteparse/src/markdown_layout/tables.rs:34-40]().
*   **`detect_ruled_tables`**: Identifies regions bounded by vector graphics and extracts the text contained within the resulting cells.
*   **Validation**: Requires a minimum of 3 columns and 2 rows to distinguish a table from a simple boxed heading [crates/liteparse/src/markdown_layout/tables.rs:7-11]().

### Borderless Tables (Heuristic)
For tables without visible lines, the engine relies on `SpanPiece` and gutter analysis:
1.  **Gutter Splitting**: `split_span_at_gutters` analyzes inter-word gaps within a single `TextItem`. If a gap is $\ge 2.5\times$ the dominant word spacing, it is treated as a column boundary [crates/liteparse/src/markdown_layout/tables.rs:65-81]().
2.  **Column Track Inference**: The engine builds "tracks" based on the x-coordinates of text alignment.
3.  **Description Lists**: A specific fallback for 2-column key-value pairs where the "key" might wrap [crates/liteparse/src/markdown_layout/cross_region.rs:57-63]().

### Grid Fallback
If a region looks tabular but fails strict pipe-table validation (e.g., irregular alignment), the engine emits a `Block::GridFallback`, which renders the text inside a fenced code block to preserve the visual alignment for LLM consumption [crates/liteparse/src/markdown_layout/blocks.rs:120-122]().

**Sources:** [crates/liteparse/src/markdown_layout/tables.rs:1-150](), [crates/liteparse/src/markdown_layout/cross_region.rs:1-12]()

---

## 3. Implementation Logic

### Logic Mapping: Layout to Markdown
The following diagram bridges the "Natural Language" layout concepts to the internal "Code Entity" structures.

**Layout Entity to Code Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Section Title"]
        B["Running Footer"]
        C["Pipe Table"]
        D["Bold Paragraph"]
        E["Bulleted List"]
    end

    subgraph "Code Entity Space (markdown_layout/)"
        A --> H["Block::Heading"]
        B --> R["repetition::is_header_or_footer()"]
        C --> T["Block::Table"]
        D --> P["Block::Paragraph { bold: true }"]
        E --> L["Block::ListItem"]
    end

    H -- "Uses" --> HM["headings::build_heading_map()"]
    T -- "Uses" --> TG["tables::split_span_at_gutters()"]
    P -- "Uses" --> PA["paragraphs::ParaAccum"]
    L -- "Uses" --> LM["lists::parse_list_marker()"]

    Sources["Sources: crates/liteparse/src/markdown_layout/blocks.rs:83-132, crates/liteparse/src/markdown_layout/headings.rs:23, crates/liteparse/src/markdown_layout/lists.rs:24"]
```

### The Pipeline Data Flow
The data flows from projected lines through filters and into the block emitter.

**Markdown Generation Pipeline**
```mermaid
flowchart LR
    PL["ProjectedLine (from projection.rs)"] --> HF["compute_header_footer_set()"]
    HF --> CP["classify_page_with_filters()"]
    
    subgraph "Classification Logic"
        CP --> TD["detect_ruled_tables()"]
        TD --> LC["detect_ordered_list_lines()"]
        LC --> FS["FlowState Machine"]
    end
    
    FS --> PB["PositionedBlock"]
    PB --> SH["splice_soft_hyphens()"]
    SH --> RB["render_blocks()"]
    RB --> MD["Markdown String"]

    Sources["Sources: crates/liteparse/src/markdown_layout/classify.rs:74-164, crates/liteparse/src/markdown_layout/blocks.rs:204-210"]
```

---

## 4. Key Functions and Components

### Heading Classification
The engine uses `compute_body_size` to find the most frequent font size on a page [crates/liteparse/src/markdown_layout/headings.rs:23](). 
*   **`HEADING_SIZE_EPSILON`**: A 0.5pt tolerance used to distinguish body text from slightly larger headings [crates/liteparse/src/markdown_layout/headings.rs:9]().
*   **Caption Detection**: `is_caption_line` prevents "Figure 1" or "Table 2" from being promoted to document headings [crates/liteparse/src/markdown_layout/headings.rs:149-171]().

### List Detection
*   **`parse_list_marker`**: Recognizes bullets (`•`, `·`, `◦`, etc.) and decimal markers (`1.`, `1)`) [crates/liteparse/src/markdown_layout/lists.rs:24-68]().
*   **Sequence Validation**: For Roman numerals (`i`, `ii`) and Alpha markers (`a`, `b`), the engine requires a sequence of at least two items to avoid false positives with initials or section letters [crates/liteparse/src/markdown_layout/lists.rs:72-78]().

### Inline Formatting
The `inline.rs` module handles the transformation of `TextItem` styles into Markdown syntax:
*   **Emphasis**: Wraps text in `*` or `**` based on `SpanStyle` [crates/liteparse/src/markdown_layout/inline.rs:81-117]().
*   **Strikethrough**: Detects strike-through geometry and wraps in `~~` [crates/liteparse/src/markdown_layout/inline.rs:112-116]().
*   **Links**: If `extract_links` is enabled, spans are wrapped in `[text](url)` [crates/liteparse/src/markdown_layout/inline.rs:70-76]().

### Cross-Region Stitching
When a multi-column layout (V-cut) slices through a table, the `cross_region.rs` logic attempts to "heal" the table by aligning baselines across the cut. If $\ge 3$ baselines align and the content doesn't look like flowing prose, the regions are fused back into a single table block [crates/liteparse/src/markdown_layout/cross_region.rs:3-11]().

**Sources:** [crates/liteparse/src/markdown_layout/headings.rs:8-61](), [crates/liteparse/src/markdown_layout/lists.rs:1-160](), [crates/liteparse/src/markdown_layout/inline.rs:1-130](), [crates/liteparse/src/markdown_layout/cross_region.rs:29-63]()

---

# Page: OCR Subsystem

# OCR Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr/http_simple.rs](crates/liteparse/src/ocr/http_simple.rs)
- [crates/liteparse/src/ocr/mod.rs](crates/liteparse/src/ocr/mod.rs)
- [crates/liteparse/src/ocr/tesseract.rs](crates/liteparse/src/ocr/tesseract.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [demo/docs/long_tiny_text.pdf](demo/docs/long_tiny_text.pdf)

</details>



The OCR (Optical Recognition) subsystem in LiteParse is a pluggable architecture designed for both local processing and high-performance external processing. It extracts text from images, scanned PDF pages, or specific regions where native PDF text extraction is insufficient or garbled.

## Pluggable OCR Architecture

The subsystem is built around the `OcrEngine` trait [crates/liteparse/src/ocr/mod.rs:40-60](), which abstracts implementation details from the core parsing logic. This allows the `LiteParse` orchestrator to interact with different engines through a unified interface.

### The OcrEngine Trait
Any OCR implementation must implement:
*   **`name()`**: Returns a string identifier for the engine [crates/liteparse/src/ocr/mod.rs:41-41]().
*   **`prefers_grayscale()`**: Indicates if the engine wants 1-channel grayscale (e.g., Tesseract) or 3-channel RGB [crates/liteparse/src/ocr/mod.rs:44-46]().
*   **`recognize()`**: Processes raw image bytes and returns a `Future` yielding a vector of `OcrResult` [crates/liteparse/src/ocr/mod.rs:47-59]().

### Data Structures
OCR results are standardized into the `OcrResult` struct [crates/liteparse/src/ocr/mod.rs:12-24]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `text` | `String` | The recognized text string. |
| `bbox` | `[f32; 4]` | Pixel coordinates: `[x1, y1, x2, y2]` (left, top, right, bottom). |
| `confidence` | `f32` | Score between `0.0` and `1.0`. |
| `polygon` | `Option<[[f32; 2]; 4]>` | Optional 4-point polygon to recover rotation [crates/liteparse/src/ocr/mod.rs:18-23](). |

**Sources:** [crates/liteparse/src/ocr/mod.rs:1-82]()

## OCR Triggering and Complexity Analysis

OCR is not applied blindly. The `calculate_page_complexity()` function [crates/liteparse/src/ocr_merge.rs:144-147]() evaluates each page to determine if OCR is necessary.

### Complexity Reasons
A page is flagged for OCR if it matches any `ComplexityReason` [crates/liteparse/src/ocr_merge.rs:56-83]():
*   **`Scanned`**: Full-page raster with little native text [crates/liteparse/src/ocr_merge.rs:59-59]().
*   **`Garbled`**: Native text decodes to garbage (broken cmap) [crates/liteparse/src/ocr_merge.rs:72-72]().
*   **`VectorText`**: Text painted as filled vector outlines [crates/liteparse/src/ocr_merge.rs:75-75]().
*   **`SparseText` / `NoText`**: Low text coverage or no text layer at all [crates/liteparse/src/ocr_merge.rs:64-67]().

### Rendering Pipeline
If `needs_ocr` is true, the page enters the `render_pages_for_ocr()` pipeline [crates/liteparse/src/ocr_merge.rs:312-315](). Pages are rendered into `RenderedPage` structs [crates/liteparse/src/ocr_merge.rs:41-49]() at the configured DPI, limited by `MAX_OCR_RENDER_LONG_EDGE_PX` (4096px) to prevent memory exhaustion [crates/liteparse/src/ocr_merge.rs:356-356]().

**Sources:** [crates/liteparse/src/ocr_merge.rs:41-147](), [crates/liteparse/src/ocr_merge.rs:312-380]()

## Available Engines

LiteParse supports multiple OCR workflows via Cargo features and configuration.

### Engine Comparison

| Engine | Implementation | Best For | Cargo Feature |
| :--- | :--- | :--- | :--- |
| **TesseractOcrEngine** | `tesseract-rs` (C++ bindings) | Local, offline processing | `tesseract` |
| **HttpOcrEngine** | `reqwest` (REST client) | GPU-accelerated servers | Always available |

### 1. Tesseract OCR Engine
The `TesseractOcrEngine` [crates/liteparse/src/ocr/tesseract.rs:9-11]() uses local Tesseract installations. It handles automatic language data (`.traineddata`) downloading [crates/liteparse/src/ocr/tesseract.rs:185-188]() and uses `PSM_AUTO` segmentation for complex layouts [crates/liteparse/src/ocr/tesseract.rs:96-96]().

For details, see [Tesseract OCR Engine](#5.1).

### 2. HTTP OCR Engine and External Servers
The `HttpOcrEngine` [crates/liteparse/src/ocr/http_simple.rs:101-108]() allows offloading OCR to external servers (EasyOCR, PaddleOCR, SuryaOCR). It supports **request hedging** via `ocr_hedge_delays_ms` to reduce tail latency [crates/liteparse/src/ocr/http_simple.rs:133-140]().

For details, see [HTTP OCR Engine and External OCR Servers](#5.2).

**Sources:** [crates/liteparse/src/ocr/tesseract.rs:1-151](), [crates/liteparse/src/ocr/http_simple.rs:1-155]()

## Subsystem Entity Map

The following diagrams bridge the gap between configuration and code execution.

### OCR Component Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["LiteParseConfig"]
        ExternalServer["OCR Server (EasyOCR/PaddleOCR/Surya)"]
    end

    subgraph "Code Entity Space"
        LP["LiteParse (crates/liteparse/src/parser.rs)"]
        Trait["trait OcrEngine (crates/liteparse/src/ocr/mod.rs)"]
        Tess["TesseractOcrEngine (crates/liteparse/src/ocr/tesseract.rs)"]
        Http["HttpOcrEngine (crates/liteparse/src/ocr/http_simple.rs)"]
        Calc["calculate_page_complexity (crates/liteparse/src/ocr_merge.rs)"]
    end

    UserConfig -- "ocr_server_url" --> LP
    LP -- "checks" --> Calc
    Calc -- "returns" --> ComplexityReason["ComplexityReason enum"]
    LP -- "invokes via trait" --> Trait
    Trait <|-- Tess
    Trait <|-- Http
    Http -- "POST /ocr" --> ExternalServer
```
**Sources:** [crates/liteparse/src/ocr/mod.rs:40-60](), [crates/liteparse/src/ocr_merge.rs:56-83](), [crates/liteparse/src/ocr/http_simple.rs:101-108]()

### Execution and Merging Pipeline
This diagram shows the transformation from a raw PDF document to merged text.

```mermaid
graph LR
    subgraph "Preparation"
        Doc["pdfium::Document"] --> Render["render_pages_for_ocr"]
        Render --> RP["RenderedPage (RGB/Gray bytes)"]
    end

    subgraph "Execution"
        RP --> Rec["OcrEngine::recognize"]
        Rec --> Res["OcrResult (bbox, text, confidence)"]
    end

    subgraph "Merging"
        Res --> Merge["ocr_and_merge_rendered (ocr_merge.rs)"]
        Merge --> Overlap["overlaps_existing_text check"]
        Overlap --> Final["TextItem (merged into Page)"]
    end
```
**Sources:** [crates/liteparse/src/ocr_merge.rs:312-380](), [crates/liteparse/src/ocr_merge.rs:411-450](), [crates/liteparse/src/ocr/mod.rs:12-24]()

## OCR Merge and Page Rendering
The final stage is the integration of OCR text with native PDF text. This involves:
*   **Coordinate Scaling**: Mapping pixel `bbox` values back to 72 DPI PDF points [crates/liteparse/src/ocr_merge.rs:480-485]().
*   **Overlap Filtering**: Discarding OCR text that duplicates native text within a 2.0pt tolerance [crates/liteparse/src/ocr_merge.rs:583-583]().
*   **Garble Removal**: Stripping corrupt native text if the page was flagged as `Garbled` [crates/liteparse/src/ocr_merge.rs:527-535]().

For details, see [OCR Merge and Page Rendering](#5.3).

---

# Page: Tesseract OCR Engine

# Tesseract OCR Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/ocr/http_simple.rs](crates/liteparse/src/ocr/http_simple.rs)
- [crates/liteparse/src/ocr/mod.rs](crates/liteparse/src/ocr/mod.rs)
- [crates/liteparse/src/ocr/tesseract.rs](crates/liteparse/src/ocr/tesseract.rs)
- [demo/docs/long_tiny_text.pdf](demo/docs/long_tiny_text.pdf)

</details>



The `TesseractOcrEngine` is the built-in Optical Character Recognition (OCR) implementation in LiteParse, provided via the `tesseract-rs` Rust bindings to the native Tesseract C++ library. It is responsible for extracting text from document images or scanned PDF pages when native text is missing, sparse, or garbled.

## Architecture and Configuration

The engine is implemented in `crates/liteparse/src/ocr/tesseract.rs` [crates/liteparse/src/ocr/tesseract.rs:9-11]() and is conditionally compiled under the `tesseract` Cargo feature gate [crates/liteparse/src/ocr/mod.rs:7-8](). It implements the `OcrEngine` trait [crates/liteparse/src/ocr/tesseract.rs:51-54](), allowing it to be plugged into the main parsing pipeline.

### Tessdata Resolution
Tesseract requires trained data files (`.traineddata`) to function. The engine resolves the path to these files using a specific priority order [crates/liteparse/src/ocr/tesseract.rs:80-86]():
1.  **Explicit Config**: The `tessdata_path` field passed during engine initialization [crates/liteparse/src/ocr/tesseract.rs:81-83]().
2.  **Environment Variable**: The `TESSDATA_PREFIX` environment variable [crates/liteparse/src/ocr/tesseract.rs:84]().
3.  **Default Path**: A platform-specific fallback directory determined by `default_tessdata_dir()` [crates/liteparse/src/ocr/tesseract.rs:156-180]().

### Automatic Data Management
If the required `.traineddata` file is missing from the resolved path, the engine attempts to download it automatically from the `tessdata_best` GitHub repository [crates/liteparse/src/ocr/tesseract.rs:7-8](). This is handled by `ensure_traineddata()`, which uses an atomic rename to ensure concurrent calls do not corrupt the file [crates/liteparse/src/ocr/tesseract.rs:185-208]().

### Code Entity Mapping: Engine Setup
The following diagram shows how configuration flows into the `TesseractOcrEngine` and how it interacts with the underlying C++ API.

Title: TesseractOcrEngine Initialization and Data Resolution
```mermaid
graph TD
    subgraph "LiteParse_Config [crates/liteparse/src/config.rs]"
        CFG["LiteParseConfig { ocr_language, tessdata_path }"]
    end

    subgraph "Tesseract_Implementation [crates/liteparse/src/ocr/tesseract.rs]"
        TOE["TesseractOcrEngine::new(tessdata_path)"]
        NORM["normalize_language(lang)"]
        RES["default_tessdata_dir()"]
        ENSURE["ensure_traineddata()"]
    end

    subgraph "Tesseract_RS_FFI [External Crate]"
        TAPI["TesseractAPI::new()"]
        INIT["api.init(resolved_path, language)"]
    end

    CFG --> TOE
    TOE --> NORM
    TOE --> RES
    NORM --> ENSURE
    RES --> ENSURE
    ENSURE --> INIT
    TAPI --> INIT
```
Sources: [crates/liteparse/src/ocr/tesseract.rs:9-49](), [crates/liteparse/src/ocr/tesseract.rs:80-90](), [crates/liteparse/src/ocr/tesseract.rs:156-180]()

## Language Normalization

Tesseract requires specific three-letter language codes (ISO 639-2/B). The `normalize_language_code` function maps common two-letter codes or aliases to the format expected by Tesseract data files [crates/liteparse/src/ocr/tesseract.rs:18-37](). Multiple languages can be specified using a `+` separator (e.g., `eng+fra`), which the engine normalizes component-wise [crates/liteparse/src/ocr/tesseract.rs:42-48]().

| Input Code | Tesseract Code | Language |
| :--- | :--- | :--- |
| `en` | `eng` | English |
| `zh`, `zh-cn` | `chi_sim` | Chinese (Simplified) |
| `zh-tw` | `chi_tra` | Chinese (Traditional) |
| `ja` | `jpn` | Japanese |
| `ko` | `kor` | Korean |
| `ru` | `rus` | Russian |

Sources: [crates/liteparse/src/ocr/tesseract.rs:18-48]()

## Recognition Pipeline

The core logic resides in the `recognize()` method, which processes image data buffers [crates/liteparse/src/ocr/tesseract.rs:62-74]().

### Execution Steps
1.  **Grayscale Preference**: The engine returns `true` for `prefers_grayscale()` [crates/liteparse/src/ocr/tesseract.rs:58-60](), as Tesseract binarizes internally using Leptonica. This reduces memory usage during rendering.
2.  **Segmentation Mode**: It explicitly sets `TessPageSegMode::PSM_AUTO` (3) [crates/liteparse/src/ocr/tesseract.rs:96](), which performs automatic page segmentation.
3.  **Resolution Handling**: Tesseract cannot infer DPI from raw buffers. The engine calls `api.set_source_resolution()` [crates/liteparse/src/ocr/tesseract.rs:117]() using the DPI provided in `OcrOptions` [crates/liteparse/src/ocr/mod.rs:26-32]() to ensure correct point-size heuristics.
4.  **Result Iteration**: The engine uses a `TessPageIterator` at the `RIL_WORD` (word) level [crates/liteparse/src/ocr/tesseract.rs:142]() to traverse the results.
5.  **Filtering**: Tesseract's 0-100 confidence score is normalized to 0.0-1.0 [crates/liteparse/src/ocr/tesseract.rs:129](). Results with confidence below **0.3** or containing only whitespace are discarded [crates/liteparse/src/ocr/tesseract.rs:132]().

### Code Entity Mapping: Result Extraction
This diagram illustrates the transformation from Tesseract's internal iterator to the LiteParse `OcrResult` structure.

Title: Tesseract Result Flattening and Filtering
```mermaid
flowchart LR
    subgraph "Tesseract_Internal_State"
        ITER["TessPageIterator::next(RIL_WORD)"]
        VALS["iter.get_word_with_bounds()"]
    end

    subgraph "TesseractOcrEngine.recognize() [crates/liteparse/src/ocr/tesseract.rs]"
        LOOP["loop { ... }"]
        CONF["confidence / 100.0"]
        FILT["Filter (conf > 0.3 && !text.trim().is_empty())"]
    end

    ITER --> VALS
    VALS --> LOOP
    LOOP --> CONF
    CONF --> FILT
    FILT -->|Valid| OR["OcrResult { text, bbox, confidence }"]
```
Sources: [crates/liteparse/src/ocr/tesseract.rs:121-146](), [crates/liteparse/src/ocr/mod.rs:12-24]()

## Feature Gate

The Tesseract engine is guarded by the `tesseract` Cargo feature [crates/liteparse/src/ocr/mod.rs:7](). This allows the core library to remain lightweight for environments where native Tesseract dependencies (Leptonica, libtesseract) are unavailable, such as basic WASM builds or minimal containers.

Sources: [crates/liteparse/src/ocr/mod.rs:1-9]()

---

# Page: HTTP OCR Engine and External OCR Servers

# HTTP OCR Engine and External OCR Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OCR_API_SPEC.md](OCR_API_SPEC.md)
- [crates/liteparse/src/ocr/http_simple.rs](crates/liteparse/src/ocr/http_simple.rs)
- [crates/liteparse/src/ocr/mod.rs](crates/liteparse/src/ocr/mod.rs)
- [crates/liteparse/src/ocr/tesseract.rs](crates/liteparse/src/ocr/tesseract.rs)
- [demo/docs/long_tiny_text.pdf](demo/docs/long_tiny_text.pdf)
- [ocr/README.md](ocr/README.md)
- [ocr/easyocr/Dockerfile](ocr/easyocr/Dockerfile)
- [ocr/easyocr/README.md](ocr/easyocr/README.md)
- [ocr/easyocr/pyproject.toml](ocr/easyocr/pyproject.toml)
- [ocr/easyocr/server.py](ocr/easyocr/server.py)
- [ocr/easyocr/test_server.py](ocr/easyocr/test_server.py)
- [ocr/paddleocr/Dockerfile](ocr/paddleocr/Dockerfile)
- [ocr/paddleocr/README.md](ocr/paddleocr/README.md)
- [ocr/paddleocr/pyproject.toml](ocr/paddleocr/pyproject.toml)
- [ocr/paddleocr/server.py](ocr/paddleocr/server.py)
- [ocr/paddleocr/test_server.py](ocr/paddleocr/test_server.py)
- [ocr/suryaocr/.dockerignore](ocr/suryaocr/.dockerignore)
- [ocr/suryaocr/Dockerfile](ocr/suryaocr/Dockerfile)
- [ocr/suryaocr/README.md](ocr/suryaocr/README.md)
- [ocr/suryaocr/pyproject.toml](ocr/suryaocr/pyproject.toml)
- [ocr/suryaocr/server.py](ocr/suryaocr/server.py)
- [ocr/suryaocr/test_server.py](ocr/suryaocr/test_server.py)

</details>



The `HttpOcrEngine` provides a pluggable mechanism for offloading Optical Character Recognition (OCR) tasks to external specialized servers. This architecture allows LiteParse to leverage high-performance engines like PaddleOCR, EasyOCR, or SuryaOCR, which offer superior accuracy and speed—especially for CJK (Chinese, Japanese, Korean) languages—compared to the built-in Tesseract engine [ocr/README.md:7-16]().

## HttpOcrEngine Implementation

The `HttpOcrEngine` is a Rust-based client implemented using the `reqwest` crate [crates/liteparse/src/ocr/http_simple.rs:4-7](). It implements the `OcrEngine` trait [crates/liteparse/src/ocr/mod.rs:40-60]().

### Data Flow and Request Lifecycle
1.  **Initialization**: The engine is instantiated with a `server_url`, optional `headers` for authentication, and a `retry` configuration [crates/liteparse/src/ocr/http_simple.rs:101-108]().
2.  **Image Encoding**: Raw RGB image data is converted into a PNG format using the `image` crate before transmission [crates/liteparse/src/ocr/http_simple.rs:198-203]().
3.  **Multipart Request**: The client constructs a `multipart/form-data` request containing:
    *   `file`: The PNG bytes named `image.png` with `image/png` MIME type [crates/liteparse/src/ocr/http_simple.rs:207-212]().
    *   `language`: The target language code from `OcrOptions` [crates/liteparse/src/ocr/http_simple.rs:213-213]().
4.  **Transmission & Hedging**: The request is sent via `reqwest::Client`. If `ocr_hedge_delays_ms` is configured, the engine fires duplicate requests at specified intervals and takes the first to succeed, reducing tail latency [crates/liteparse/src/ocr/http_simple.rs:133-141, 230-245]().
5.  **Response Mapping**: The engine supports both a "Standard" LiteParse schema and a "Prod" positional-tuple schema (EasyOCR/PaddleOCR style) [crates/liteparse/src/ocr/http_simple.rs:75-80](). Results are mapped to the internal `OcrResult` struct [crates/liteparse/src/ocr/http_simple.rs:82-93]().

### Client-Server Interaction
The following diagram illustrates the relationship between the Rust `HttpOcrEngine` and the external Python-based server components.

**OCR Client-Server Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "OCR Request"
        "OCR Result"
    end

    subgraph "Code Entity Space (Rust Client)"
        LP["LiteParseConfig"]
        HOE["HttpOcrEngine"]
        ORC["OcrRetryConfig"]
        REQ["reqwest::Client"]
    end

    subgraph "Code Entity Space (Python Server)"
        EP["POST /ocr"]
        PS["PaddleOCRServer / SuryaOCRServer"]
        OR["OcrResponse (Pydantic)"]
    end

    LP -- "ocr_server_url" --> HOE
    LP -- "ocr_hedge_delays_ms" --> ORC
    HOE -- "multipart/form-data" --> REQ
    REQ -- "HTTP POST" --> EP
    EP -- "invokes" --> PS
    PS -- "returns" --> OR
    OR -- "JSON" --> HOE
```
Sources: [crates/liteparse/src/ocr/http_simple.rs:101-141](), [ocr/paddleocr/server.py:54-57](), [ocr/easyocr/server.py:32-35]()

## OCR API Specification

All external servers must conform to the API contract defined in `OCR_API_SPEC.md` to be compatible with `HttpOcrEngine` [OCR_API_SPEC.md:1-7]().

### Endpoint: `POST /ocr`
*   **Content-Type**: `multipart/form-data` [OCR_API_SPEC.md:17-17]()
*   **Request Fields**:
    *   `file`: The image file binary [OCR_API_SPEC.md:23-23]().
    *   `language`: String code (e.g., "en", "zh") [OCR_API_SPEC.md:24-24]().

### Response Schema (`OcrResult`)
The server must return a JSON object with a `results` key containing an array of detected text items [OCR_API_SPEC.md:47-58]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `text` | `String` | The recognized text string. |
| `bbox` | `[f32; 4]` | Axis-aligned bounding box: `[x1, y1, x2, y2]`. |
| `confidence` | `f32` | Confidence score between 0.0 and 1.0. |
| `polygon` | `[[f32; 2]; 4]` | **Optional.** 4-point detection polygon (TL→TR→BR→BL) for rotation recovery. |

Sources: [crates/liteparse/src/ocr/http_simple.rs:12-22](), [OCR_API_SPEC.md:60-69]()

## Reference Server Implementations

LiteParse provides reference implementations using FastAPI/Flask and `uv` for dependency management [ocr/README.md:24-43]().

### 1. PaddleOCR Server
*   **Port**: 8829 [ocr/paddleocr/README.md:34-34]()
*   **Primary Use**: Optimized for speed and Asian languages (CJK) [ocr/paddleocr/README.md:49-55]().
*   **Implementation**: Extracts results from `rec_texts`, `rec_scores`, and `rec_boxes`. It forwards `rec_polys` to LiteParse to allow recovery of vertical sidebar text rotation [ocr/paddleocr/server.py:106-116, 155-175]().

### 2. SuryaOCR Server
*   **Port**: 8830 [ocr/suryaocr/README.md:40-40]()
*   **Primary Use**: Multilingual foundation model (90+ languages) with excellent accuracy [ocr/suryaocr/README.md:38-42]().
*   **Implementation**: A VLM-backed model requiring an inference backend like `llama.cpp` or `vllm` [ocr/suryaocr/README.md:19-32](). Returns block-level results [ocr/suryaocr/README.md:115-118]().

### 3. EasyOCR Server
*   **Port**: 8828 [ocr/easyocr/README.md:28-28]()
*   **Implementation**: Uses `easyocr.Reader.readtext()`. It converts the 4-point polygon coordinates into axis-aligned bounding boxes by calculating `min/max` extents [ocr/easyocr/server.py:65-75]().

**OCR Server Logic Flow**
```mermaid
sequenceDiagram
    participant C as HttpOcrEngine (Rust)
    participant S as FastAPI/Flask (Python)
    participant E as OCR Engine (Paddle/Easy/Surya)

    C->>S: POST /ocr (multipart: file, language)
    S->>S: normalize_language(language)
    alt Language Changed or First Run
        S->>E: Initialize Reader/Model(lang)
    end
    S->>E: predict(image_numpy_array)
    E-->>S: Raw Data (Polygons, Text, Scores)
    S->>S: Convert Polygons to [x1, y1, x2, y2]
    S-->>C: JSON { "results": [...] }
```
Sources: [ocr/paddleocr/server.py:54-177](), [ocr/easyocr/server.py:32-79](), [ocr/suryaocr/server.py:134-170]()

## Comparison Table

| Feature | Tesseract (built-in) | EasyOCR | PaddleOCR | Surya |
| :--- | :--- | :--- | :--- | :--- |
| **Speed** | Moderate | Moderate | Fast (2-3x) | Moderate (GPU rec.) |
| **Accuracy (CJK)** | Fair | Good | Excellent | Excellent |
| **Languages** | 100+ | 80+ | 80+ | 91 |
| **Setup** | Zero | uv | uv | uv |

Sources: [ocr/README.md:9-16]()

## Implementing a Custom OCR Server

To integrate a custom OCR engine, follow the `OCR_API_SPEC.md`:

1.  **Accept Multipart**: Handle `POST /ocr` with `file` and `language` fields [OCR_API_SPEC.md:19-24]().
2.  **Coordinate Transformation**: Convert engine-specific outputs to axis-aligned `[x1, y1, x2, y2]` boxes. Forwarding the original 4-point `polygon` is highly recommended for rotated text support [OCR_API_SPEC.md:126-132]().
3.  **Auth Support**: If the server requires authentication, LiteParse can send custom headers via the `ocr_server_headers` configuration [crates/liteparse/src/ocr/http_simple.rs:105-105]().

Sources: [OCR_API_SPEC.md:100-114](), [crates/liteparse/src/ocr/http_simple.rs:101-108]()

---

# Page: OCR Merge and Page Rendering

# OCR Merge and Page Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [crates/liteparse/src/render.rs](crates/liteparse/src/render.rs)

</details>



This page details the implementation of OCR page rendering, complexity analysis, and the subsequent merging of OCR results with native PDF text. The subsystem ensures that scanned documents, garbled PDFs, or hybrid documents are processed into a unified coordinate system while deduplicating overlapping content and sanitizing OCR artifacts.

## Complexity Analysis and OCR Triggering

Before invoking OCR, LiteParse performs a multi-stage analysis to determine if a page requires advanced parsing. This is primarily handled by `calculate_page_complexity()` [crates/liteparse/src/ocr_merge.rs:144-147]().

### Complexity Reasons
A page is flagged for OCR if it meets one or more criteria defined in the `ComplexityReason` enum [crates/liteparse/src/ocr_merge.rs:56-83]():

*   **`Scanned`**: A single raster image covers $\ge 90\%$ of the page area with minimal native text [crates/liteparse/src/ocr_merge.rs:57-59]().
*   **`NoText`**: The page contains essentially no extractable native text [crates/liteparse/src/ocr_merge.rs:60-64]().
*   **`SparseText`**: Text coverage is very low relative to page area [crates/liteparse/src/ocr_merge.rs:65-67]().
*   **`EmbeddedImages`**: Substantial raster figures exist alongside native text [crates/liteparse/src/ocr_merge.rs:68-69]().
*   **`Garbled`**: Native text decodes to nonsense (broken cmaps). This is detected via vowel ratio heuristics and PUA (Private Use Area) character detection [crates/liteparse/src/ocr_merge.rs:70-72]().
*   **`VectorText`**: Text is painted as filled vector paths rather than text objects. Triggered if uncovered vector area exceeds `UNCOVERED_VECTOR_AREA_THRESHOLD` (400 pt²) [crates/liteparse/src/ocr_merge.rs:17](), [crates/liteparse/src/ocr_merge.rs:73-75]().
*   **`AnnotationText`**: Text exists only in annotation appearance streams [crates/liteparse/src/ocr_merge.rs:76-82]().

### Layout Complexity
Independent of OCR triggering, `calculate_layout_complexity()` uses an **XY-cut algorithm** to detect structural features [crates/liteparse/src/ocr_merge.rs:408-412]():
*   **`MultiColumn`**: Detected when vertical cuts produce blocks meeting `MIN_COLUMN_ITEMS` and `MIN_COLUMN_ITEM_FRACTION` [crates/liteparse/src/ocr_merge.rs:27-34]().
*   **`TableLikely`**: Flagged based on grid-like alignment of text items.
*   **`DenseGraphics`**: Flagged when figure coverage exceeds `DENSE_GRAPHICS_MIN_COVERAGE` (20%) [crates/liteparse/src/ocr_merge.rs:36-38]().

Sources: [crates/liteparse/src/ocr_merge.rs:17-142](), [crates/liteparse/src/ocr_merge.rs:144-406](), [crates/liteparse/src/ocr_merge.rs:408-542]().

## Page Rendering for OCR

The function `render_pages_for_ocr()` prepares bitmaps for the OCR engines [crates/liteparse/src/ocr_merge.rs:555]().

*   **DPI and Scaling**: Pages are rendered at the configured DPI. If the long edge exceeds `MAX_OCR_RENDER_LONG_EDGE_PX` (4096px), the DPI is downscaled to fit [crates/liteparse/src/ocr_merge.rs:577-584]().
*   **Bitmap Generation**: Uses PDFium to render the page, then converts the buffer to RGB [crates/liteparse/src/ocr_merge.rs:605-618]().
*   **RenderedPage Struct**: Stores the resulting `pixels` (Vec<u8>), `width`, `height`, and the actual `dpi` used for rendering [crates/liteparse/src/ocr_merge.rs:41-49]().

Sources: [crates/liteparse/src/ocr_merge.rs:41-49](), [crates/liteparse/src/ocr_merge.rs:555-634]().

## Parallel OCR and Merging

The `ocr_and_merge_rendered()` function coordinates the execution of OCR engines and integrates their output into the `ParsedPage` structure [crates/liteparse/src/ocr_merge.rs:637]().

### Implementation Details
1.  **Concurrency Control**: A `Semaphore` initialized with `num_workers` limits active OCR tasks [crates/liteparse/src/ocr_merge.rs:650-652]().
2.  **Parallel Dispatch**: Tasks are spawned via `tokio::task::spawn_blocking` to handle the CPU-bound OCR work [crates/liteparse/src/ocr_merge.rs:669]().
3.  **Coordinate Conversion**: OCR results (in pixels) are scaled to PDF points (72 DPI) using the formula `72.0 / rendered_dpi` [crates/liteparse/src/ocr_merge.rs:683-685]().
4.  **Garble Removal**: If a page was flagged with `GarbledScope::WholePage`, native text items are cleared before merging OCR results [crates/liteparse/src/ocr_merge.rs:709-712]().

Sources: [crates/liteparse/src/ocr_merge.rs:637-760]().

## Merging Strategy and Deduplication

To handle hybrid PDFs, LiteParse employs spatial deduplication to prevent OCR text from overlapping with native text.

### Overlap Filtering
The function `overlaps_existing_text()` checks if a new OCR item conflicts with native items [crates/liteparse/src/ocr_merge.rs:762]().
*   **Tolerance**: A 2.0pt tolerance is applied to bounding box comparisons [crates/liteparse/src/ocr_merge.rs:762]().
*   **Logic**: If an OCR box intersects an existing native text box, the OCR item is rejected [crates/liteparse/src/ocr_merge.rs:770-779]().

### OCR Artifact Sanitization
`clean_ocr_table_artifacts()` removes common OCR errors, particularly those involving table borders interpreted as characters [crates/liteparse/src/ocr_merge.rs:784]().
*   **Target Characters**: Strips `|`, `[`, `]`, `(`, `)`, `{`, `}` [crates/liteparse/src/ocr_merge.rs:791-794]().
*   **Numeric Heuristic**: Cleaning is only applied if the remaining text is "numeric-ish" (digits, currency symbols, or "N/A") to avoid corrupting legitimate prose [crates/liteparse/src/ocr_merge.rs:802-813]().

Sources: [crates/liteparse/src/ocr_merge.rs:762-814]().

## System Flow Diagrams

### OCR Complexity and Rendering Pipeline
This diagram maps the logical flow from complexity detection to bitmap rendering.

```mermaid
graph TD
    subgraph "Code Entity Space: crates/liteparse/src/ocr_merge.rs"
        Calc["calculate_page_complexity()"]
        Reason["ComplexityReason"]
        Render["render_pages_for_ocr()"]
        RP["RenderedPage"]
    end

    subgraph "Code Entity Space: crates/liteparse/src/parser.rs"
        Pipe["LiteParse::parse()"]
    end

    Pipe --> Calc
    Calc -->|"If needs_ocr"| Reason
    Reason --> Render
    Render -->|"DPI Scaling & RGB Conv"| RP
    RP -->|"To OCR Engine"| Merge["ocr_and_merge_rendered()"]
```
Sources: [crates/liteparse/src/ocr_merge.rs:56-83](), [crates/liteparse/src/ocr_merge.rs:144](), [crates/liteparse/src/ocr_merge.rs:555](), [crates/liteparse/src/parser.rs:168]().

### OCR Merge Logic
This diagram illustrates the parallel execution and deduplication logic.

```mermaid
graph TD
    subgraph "Code Entity Space: crates/liteparse/src/ocr_merge.rs"
        Merge["ocr_and_merge_rendered()"]
        Sem["Semaphore (num_workers)"]
        Over["overlaps_existing_text()"]
        Clean["clean_ocr_table_artifacts()"]
    end

    subgraph "Code Entity Space: crates/liteparse/src/ocr/mod.rs"
        Eng["OcrEngine::recognize()"]
    end

    Merge --> Sem
    Sem -->|"spawn_blocking"| Eng
    Eng -->|"OcrResult"| Over
    Over -->|"No Overlap"| Clean
    Clean -->|"TextItem"| Final["ParsedPage.text_items"]
```
Sources: [crates/liteparse/src/ocr_merge.rs:637](), [crates/liteparse/src/ocr_merge.rs:650](), [crates/liteparse/src/ocr_merge.rs:762](), [crates/liteparse/src/ocr_merge.rs:784]().

## Summary Table: Constants and Thresholds

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `UNCOVERED_VECTOR_AREA_THRESHOLD` | 400.0 pt² | Minimum vector path area to trigger `VectorText` OCR. |
| `MIN_IMAGE_SIZE_PT` | 25.0 pt | Minimum side length for an image to count toward complexity. |
| `MAX_IMAGE_PAGE_COVERAGE` | 0.9 (90%) | Threshold for flagging a page as `Scanned`. |
| `MAX_OCR_RENDER_LONG_EDGE_PX` | 4096 px | Maximum dimension for OCR bitmaps to prevent OOM. |
| `DENSE_GRAPHICS_MIN_COVERAGE` | 0.2 (20%) | Threshold for `DenseGraphics` layout complexity. |
| `Overlap Tolerance` | 2.0 pt | Tolerance for deduplicating OCR text against native text. |

Sources: [crates/liteparse/src/ocr_merge.rs:17-38](), [crates/liteparse/src/ocr_merge.rs:577](), [crates/liteparse/src/ocr_merge.rs:762]().

---

# Page: Format Conversion Layer

# Format Conversion Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/liteparse/Cargo.toml](crates/liteparse/Cargo.toml)
- [crates/liteparse/src/conversion.rs](crates/liteparse/src/conversion.rs)

</details>



The Format Conversion Layer is a critical preprocessing subsystem in LiteParse that normalizes diverse input formats—including Office documents, spreadsheets, and various image types—into standard PDF files. This normalization ensures that the downstream parsing pipeline, which is optimized for PDF coordinate systems and text extraction, can handle non-PDF inputs seamlessly.

## Architecture and Data Flow

The conversion process follows a strictly defined pipeline: file type detection, environment validation (checking for external tools), command execution via a managed wrapper, and RAII-based temporary file lifecycle management.

### Conversion Pipeline Overview

Title: File Normalization Flow
```mermaid
graph TD
    Input["PdfInput (Path/Bytes)"] --> Detect["guess_extension_from_data()"]
    Detect --> Branch{Extension Category}
    
    Branch -- "PDF" --> Success["Return Original"]
    
    Branch -- "Office/Spreadsheet" --> LibreOffice["convert_office_document()"]
    LibreOffice --> CmdLibre["LibreOffice (soffice) --headless"]
    
    Branch -- "Images" --> InternalRaster["Internal Rasterization (image-rs)"]
    InternalRaster --> PDFWriter["PDF Generation (DCT/Flate)"]
    
    Branch -- "SVG" --> Resvg["resvg/tiny-skia"]
    Resvg --> PDFWriter
    
    Branch -- "EPS/AI" --> Ghostscript["Ghostscript (gs)"]
    Ghostscript --> OutputPDF["Normalized PDF (Temp Dir)"]
    
    CmdLibre --> OutputPDF
    PDFWriter --> OutputPDF
    OutputPDF --> Return["PdfInputGuard (RAII)"]
```
Sources: [crates/liteparse/src/conversion.rs:104-140](), [crates/liteparse/src/conversion.rs:162-213](), [crates/liteparse/src/conversion.rs:445-480]()

## File Type Detection and Validation

LiteParse identifies file types to determine if conversion is necessary. It prioritizes magic byte detection over file extensions to ensure robustness against incorrectly named files.

### Detection Mechanisms
*   **Magic Byte Detection**: The `file-format` crate is used in `guess_extension_from_data` to identify file signatures from raw bytes, including ZIP-based office containers [crates/liteparse/src/conversion.rs:423-435]().
*   **Extension Filtering**: `is_supported_extension` checks if a file extension belongs to the known sets for Office (`OFFICE_EXTENSIONS`), Presentations, Spreadsheets, or Images [crates/liteparse/src/conversion.rs:142-156]().
*   **Text-Only Rejection**: Plain-text formats (`.txt`, `.md`, `.log`) are explicitly identified by `is_text_only_extension` [crates/liteparse/src/conversion.rs:73-75](). These are rejected during operations like `screenshot` because they lack a fixed visual layout [crates/liteparse/src/conversion.rs:77-81]().

Sources: [crates/liteparse/src/conversion.rs:18-32](), [crates/liteparse/src/conversion.rs:142-156](), [crates/liteparse/src/conversion.rs:423-435]()

## Internal Image-to-PDF Rasterization

For common image formats, LiteParse performs internal conversion to PDF without external dependencies like ImageMagick, using the `image` and `resvg` crates.

### Rasterization Logic
*   **DPI and MediaBox**: The system attempts to extract DPI from metadata (PNG `pHYs` or JPEG `JFIF`). If missing, it defaults to 72 DPI. The `MediaBox` is calculated based on pixel dimensions divided by the resolved DPI [crates/liteparse/src/conversion.rs:445-470]().
*   **Transparency**: PNG transparency is handled via `SMask` (Soft Mask) dictionaries in the generated PDF [crates/liteparse/src/conversion.rs:475-480]().
*   **Encoding**: Images are embedded using `DCTDecode` (JPEG) or `FlateDecode` (PNG/lossless) to preserve quality and minimize file size [crates/liteparse/src/conversion.rs:470-475]().
*   **SVG Support**: SVGs are rendered using `resvg` and `tiny-skia` into a `Pixmap` before being wrapped in a PDF container [crates/liteparse/src/conversion.rs:482-500]().

Sources: [crates/liteparse/src/conversion.rs:445-500](), [crates/liteparse/Cargo.toml:48-49]()

## External Tool Integration

Conversion for complex formats (like `.docx` or `.eps`) relies on specialized external binaries. LiteParse includes cross-platform logic to locate and execute these binaries.

### Tool Discovery (`resolve_command_path`)
The `resolve_command_path` function handles platform-specific command resolution [crates/liteparse/src/conversion.rs:528-562]():
*   **Windows**: Uses PowerShell's `Get-Command` to find executables and handles the `is_windows_system_convert` guard to avoid conflicts with the system's `convert.exe` [crates/liteparse/src/conversion.rs:538-553]().
*   **Unix**: Uses the `which` command [crates/liteparse/src/conversion.rs:555-559]().

### Tool-Specific Implementations
| Tool | Function | Logic |
| :--- | :--- | :--- |
| **LibreOffice** | `convert_office_document` | Uses `soffice` or `libreoffice` in `--headless` mode with a unique `-env:UserInstallation` profile to support concurrent conversion [crates/liteparse/src/conversion.rs:258-298](). |
| **Ghostscript** | `convert_svg_eps_to_pdf` | Invokes `gs` (Unix) or `gswin64c` (Windows) for vector formats like EPS and AI [crates/liteparse/src/conversion.rs:365-385](). |

Sources: [crates/liteparse/src/conversion.rs:258-298](), [crates/liteparse/src/conversion.rs:365-385](), [crates/liteparse/src/conversion.rs:528-562]()

## Implementation Details

### Concurrency and Sanitization
To ensure stability in multi-threaded environments:
1.  **Unique Profiles**: LibreOffice is invoked with a temporary `UserInstallation` path to prevent lock-file collisions between parallel `lit` processes [crates/liteparse/src/conversion.rs:287-290]().
2.  **Filename Sanitization**: After conversion, `find_pdf_in_dir` identifies the output file. Since LibreOffice may change filenames (e.g., spaces to underscores), this helper scans the temp directory for the resulting `.pdf` [crates/liteparse/src/conversion.rs:318-333]().

### Lifecycle and Resource Management (RAII)
LiteParse uses the `PdfInputGuard` struct for automatic resource cleanup [crates/liteparse/src/conversion.rs:86-89]().
*   **RAII Pattern**: The guard holds a `Vec<TempDir>`. When the guard is dropped at the end of the `parse_input` or `screenshot` scope, the underlying `tempfile::TempDir` is deleted, removing all conversion artifacts [crates/liteparse/src/conversion.rs:91-98]().
*   **WASM Constraints**: Most conversion logic is unavailable in WASM because the browser environment lacks access to system binaries and local filesystem for `tempfile` [crates/liteparse/src/conversion.rs:51-56]().

Title: Conversion Layer Code Entities
```mermaid
classDiagram
    class LiteParse {
        +parse_input(input: PdfInput)
    }
    class Conversion {
        +resolve_pdf_input()
        +convert_to_pdf()
        +convert_office_document()
        +internal_image_to_pdf()
    }
    class PdfInputGuard {
        -temps: Vec~TempDir~
        +is_converted() bool
    }
    class ResolvedCommand {
        +command: String
        +resolved_path: String
        +args: Vec~String~
    }
    
    LiteParse ..> Conversion : calls resolve_pdf_input
    Conversion ..> PdfInputGuard : creates for cleanup
    Conversion ..> ResolvedCommand : uses for execution
    PdfInputGuard ..> TempDir : owns for RAII
```
Sources: [crates/liteparse/src/conversion.rs:36-40](), [crates/liteparse/src/conversion.rs:86-98](), [crates/liteparse/src/conversion.rs:104-108](), [crates/liteparse/src/conversion.rs:162-165]()

Sources: [crates/liteparse/src/conversion.rs:86-98](), [crates/liteparse/src/conversion.rs:104-140](), [crates/liteparse/src/conversion.rs:258-298](), [crates/liteparse/src/conversion.rs:318-333](), [crates/liteparse/src/conversion.rs:445-500](), [crates/liteparse/src/conversion.rs:528-562]()

---

# Page: Language Bindings and Interfaces

# Language Bindings and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse-napi/Cargo.toml](crates/liteparse-napi/Cargo.toml)
- [crates/liteparse-python/Cargo.toml](crates/liteparse-python/Cargo.toml)
- [packages/node/package.json](packages/node/package.json)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)

</details>



LiteParse provides four primary user-facing interfaces: a Rust library API, a standalone CLI (`lit`), and high-level bindings for Node.js, Python, and WebAssembly. While the core logic resides in the Rust `liteparse` crate, these interfaces allow LiteParse to be integrated into diverse technical stacks, from browser-based viewers to Python-driven AI pipelines.

### Interface Architecture

The following diagram illustrates how the different language bindings interface with the core Rust engine and its subsystems.

**Interface Architecture and Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        CLI_CMD["'lit parse document.pdf --ocr'"]
        RUST_CODE["'LiteParse::new(config).parse(input)'"]
        JS_CODE["'await lp.parse(buffer)'"]
        PY_CODE["'lp.parse_bytes(data)'"]
        WASM_CODE["'lp.parse(uint8Array)'"]
    end

    subgraph "Code Entity Space (Interfaces)"
        CLI["crates/liteparse/src/main.rs (Clap CLI)"]
        RUST_LIB["crates/liteparse/src/lib.rs (LiteParse Struct)"]
        NAPI["crates/liteparse-napi/src/lib.rs (napi-rs)"]
        PYO3["crates/liteparse-python/src/lib.rs (PyO3)"]
        WASM["crates/liteparse-wasm/src/lib.rs (wasm-bindgen)"]
    end

    subgraph "Core Execution"
        ENGINE["LiteParse::parse()"]
        CONFIG["LiteParseConfig"]
    end

    CLI_CMD --> CLI
    RUST_CODE --> RUST_LIB
    JS_CODE --> NAPI
    PY_CODE --> PYO3
    WASM_CODE --> WASM
    
    CLI --> ENGINE
    RUST_LIB --> ENGINE
    NAPI --> ENGINE
    PYO3 --> ENGINE
    WASM --> ENGINE
    ENGINE --> CONFIG
```
**Sources:** [crates/liteparse/src/lib.rs:1-50](), [crates/liteparse-napi/src/lib.rs:1-30](), [crates/liteparse-python/src/lib.rs:1-40](), [crates/liteparse-wasm/src/lib.rs:1-35]()

---

## CLI Reference (`lit`)

The `lit` CLI is the primary entry point for terminal-based document processing. It is built using the `Clap` derive macro in Rust and provides a high-performance interface for batch processing and manual extraction.

*   **`lit parse`**: Extracts text or JSON from a document. Supports flags for OCR configuration (`--ocr-language`, `--ocr-server-url`), page targeting (`--target-pages`), and layout preservation (`--preserve-small-text`).
*   **`lit screenshot`**: Renders document pages to PNG files at a specified DPI.
*   **`lit batch-parse`**: Recursively scans directories and processes files using a single `LiteParse` instance to minimize initialization overhead.
*   **Dev Commands**: Hidden commands like `extract` and `image-bounds` are available for debugging the internal extraction and rendering stages.

For a complete reference of all flags and commands, see [CLI Reference (`lit`)](#7.1).

**Sources:** [crates/liteparse/src/main.rs:11-150]()

---

## Rust Library API

The `liteparse` crate is the foundational library for the entire ecosystem. It provides the programmatic `LiteParse` struct and the `LiteParseConfig` used to drive the parsing pipeline.

*   **`LiteParse` Struct**: The main entry point. It manages the lifecycle of the PDFium environment and OCR engines.
*   **`parse_input()`**: Accepts a `PdfInput` enum (either a file path or raw bytes) and returns a `ParseResult`.
*   **`with_ocr_engine()`**: Allows developers to inject custom OCR implementations that satisfy the `OcrEngine` trait.
*   **Search**: Includes utility functions like `search_items` for finding specific text fragments within the parsed `TextItem` results.

For implementation details and integration patterns, see [Rust Library API](#7.2).

**Sources:** [crates/liteparse/src/lib.rs:24-56]()

---

## Node.js Bindings (`@llamaindex/liteparse`)

The Node.js bindings are built using `napi-rs`, providing near-native performance for JavaScript and TypeScript applications. The package uses a tiered dependency structure with platform-specific binaries.

*   **`LiteParse` Class**: A JavaScript wrapper around the Rust struct defined in `crates/liteparse-napi/src/lib.rs`, supporting asynchronous `parse()` and `screenshot()` methods.
*   **TypeScript Definitions**: The package includes a `native.d.ts` generated during the build process, complemented by a handwritten `lib.ts` for a cleaner developer experience.
*   **Native Binaries**: Distributed as platform-specific `optionalDependencies` (e.g., `@llamaindex/liteparse-darwin-arm64`) in the `package.json` to ensure the correct `pdfium` and `liteparse` binaries are loaded for the target OS/Architecture.

For installation and TypeScript usage, see [Node.js Bindings (@llamaindex/liteparse)](#7.3).

**Sources:** [crates/liteparse-napi/Cargo.toml:1-25](), [packages/node/package.json:1-92]()

---

## Python Bindings (`liteparse`)

The Python library provides a seamless interface for the Python data science ecosystem, utilizing `PyO3` and `maturin` for the underlying Rust integration.

*   **`PyLiteParseConfig`**: A Python class that maps directly to the Rust configuration struct, defined in `crates/liteparse-python/src/lib.rs`.
*   **Async Support**: Uses a `tokio` runtime internally to handle asynchronous parsing tasks, allowing Python users to use `await lp.parse()`.
*   **Wheel Distribution**: The package is built using `maturin` and is distributed as a self-contained wheel containing the necessary `libpdfium` shared libraries (`.so`, `.dylib`, or `.dll`) for Windows, macOS, and Linux.
*   **CLI Entrypoint**: The package provides a `lit` command via `project.scripts` in `pyproject.toml`.

For details on the Python API and build pipeline, see [Python Bindings (liteparse)](#7.4).

**Sources:** [crates/liteparse-python/Cargo.toml:1-27](), [packages/python/pyproject.toml:1-62]()

---

## WebAssembly Bindings (`@llamaindex/liteparse-wasm`)

The WASM bindings allow LiteParse to run in the browser or other WASM environments using `wasm-bindgen`.

*   **`LiteParse` WASM Class**: Optimized for memory-constrained environments, exported from `crates/liteparse-wasm/src/lib.rs`.
*   **OCR Bridge**: Since Tesseract and HTTP clients are restricted in WASM, the binding provides a mechanism to bridge to a JavaScript-side OCR engine via a `recognize()` callback.
*   **WASI Stubs**: Includes `wasi_stubs.rs` to handle filesystem and environment constraints inherent to the WASM runtime.

For browser implementation details, see [WebAssembly Bindings (@llamaindex/liteparse-wasm)](#7.5).

**Sources:** [crates/liteparse-wasm/Cargo.toml:1-28]()

---

### Data Flow Mapping

This diagram shows how data flows from the high-level language bindings into the shared Rust processing logic.

```mermaid
sequenceDiagram
    participant User
    participant Binding as Language Binding (Node/Py/WASM)
    participant Rust as LiteParse Rust Core
    participant PDFium as PDFium Engine
    participant OCR as OCR Subsystem

    User->>Binding: parse(input, config)
    Binding->>Rust: LiteParse::new(config).parse(input)
    Rust->>PDFium: Load Document & Extract Text
    PDFium-->>Rust: Raw Text Segments
    alt OCR Triggered
        Rust->>PDFium: Render Page Bitmap
        PDFium-->>Rust: Bitmap Data
        Rust->>OCR: recognize(bitmap)
        OCR-->>Rust: OCR Text Items
    end
    Rust->>Rust: Grid Projection & Layout Analysis
    Rust-->>Binding: ParseResult (Rust Struct)
    Binding-->>User: Language-Specific Object (JS/Py/WASM)
```
**Sources:** [crates/liteparse/src/parser.rs:87-175](), [crates/liteparse-napi/src/lib.rs:19-25](), [crates/liteparse-python/src/lib.rs:22-27]()

---

# Page: CLI Reference (`lit`)

# CLI Reference (`lit`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse-python/src/cli.rs](crates/liteparse-python/src/cli.rs)
- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [docs/src/content/docs/liteparse/cli-reference.md](docs/src/content/docs/liteparse/cli-reference.md)
- [docs/src/content/docs/liteparse/guides/parsing-urls.md](docs/src/content/docs/liteparse/guides/parsing-urls.md)
- [packages/node/src/cli.ts](packages/node/src/cli.ts)

</details>



The LiteParse CLI, invoked via the `lit` command, provides a high-performance interface for document parsing, batch processing, and screenshot generation. Built using the Rust `clap` crate (and mirrored in Node.js using `commander`), it serves as the primary entry point for users to interact with the underlying `LiteParse` engine.

### Purpose and Scope
The CLI is designed to bridge the gap between complex document structures (PDF, DOCX, XLSX, etc.) and clean, spatially-aware text or structured JSON. It handles configuration merging, file system operations, and orchestration of the parsing pipeline, including OCR and format conversion [crates/liteparse/src/main.rs:20-38]().

---

## Command: `lit parse`

The `parse` command is the core utility for extracting data from a single document. It supports a wide array of options to tune the extraction quality and performance.

### Usage
```bash
lit parse [options] <file>
```

### Options Reference

| Option | Description | Default |
| :--- | :--- | :--- |
| `-o, --output <file>` | Write output to a specific file instead of `stdout`. | `stdout` |
| `--format <format>` | Output format: `json`, `text`, or `markdown`. | `text` |
| `--ocr-server-url <url>`| URL for an external HTTP OCR server. | Tesseract (local) |
| `--ocr-server-header <h>`| Extra header for OCR server requests, "Name: Value" (repeatable). | None |
| `--no-ocr` | Completely disables the OCR subsystem. | OCR enabled |
| `--ocr-language <lang>` | Tesseract-style language code (e.g. `eng`, `fra`). | `eng` |
| `--tessdata-path <path>`| Path to `tessdata` directory (overrides `TESSDATA_PREFIX`). | None |
| `--num-workers <n>` | Number of parallel OCR workers. | `CPU cores - 1` |
| `--max-pages <n>` | Stop parsing after `n` pages. | `1000` |
| `--target-pages <p>` | Specific pages/ranges to parse (e.g., `"1-5,10"`). | All pages |
| `--continue-on-page-error`| Continue after page-level errors and report them in JSON. | False |
| `--dpi <dpi>` | Resolution for rendering pages during OCR. | `150` |
| `--preserve-small-text`| Prevents filtering of very small text. | Disabled |
| `--password <pass>` | Password for encrypted/protected documents. | None |
| `-q, --quiet` | Suppresses progress logging. | False |

### Extraction Options
These flags enable specific metadata extraction, often adding significant overhead to the JSON output.

| Option | Adds to JSON |
| :--- | :--- |
| `--image-mode <mode>` | How to surface images in markdown: `off`, `placeholder`, `embed`. |
| `--extract-images` | Extract embedded raster image bytes and metadata. |
| `--image-output-dir <dir>`| Directory to write embedded images to disk. |
| `--no-links` | Disable hyperlink extraction in markdown. |
| `--keep-headers-footers` | Retain repeated page chrome in markdown output. |
| `--extract-annotations` | Include PDF annotations (links, comments). |
| `--extract-form-fields` | Include AcroForm widget fields and values. |
| `--extract-structure-tree`| Include the tagged-PDF logical structure tree. |
| `--extract-blocks` | Include classified layout blocks (headings, tables, etc.). |
| `--extract-content-bounds`| Include the union bounding box of all page content. |
| `--extract-document-metadata`| Include document-level metadata (Creator, Producer). |
| `--complexity` | Include per-page complexity signals and layout stats. |

**Sources:** [crates/liteparse/src/main.rs:41-173](), [docs/src/content/docs/liteparse/cli-reference.md:26-62]()

---

## Command: `lit batch-parse`

The `batch-parse` command enables efficient processing of entire directories. It reuses a single `LiteParse` instance across all files to minimize initialization overhead.

### Usage
```bash
lit batch-parse [options] <input-dir> <output-dir>
```

### Batch-Specific Options
*   **`--recursive`**: Walk subdirectories of the input directory [crates/liteparse/src/main.rs:223-224]().
*   **`--extension <ext>`**: Filter files by extension (e.g., `--extension .pdf`) [crates/liteparse/src/main.rs:227-228]().

**Sources:** [crates/liteparse/src/main.rs:202-243](), [docs/src/content/docs/liteparse/cli-reference.md:110-143]()

---

## Command: `lit screenshot`

Generates high-quality images of document pages using the native PDFium rendering engine.

### Usage
```bash
lit screenshot [options] <file>
```

**Sources:** [crates/liteparse/src/main.rs:176-199](), [docs/src/content/docs/liteparse/cli-reference.md:158-166]()

---

## Command: `lit is-complex`

Checks if a document requires OCR or advanced parsing based on complexity heuristics (e.g., scanned pages, garbled fonts, or dense vector text).

### Usage
```bash
lit is-complex [options] <file>
```

**Sources:** [crates/liteparse/src/main.rs:246-267](), [crates/liteparse/src/ocr_merge.rs:56-83]()

---

## Hidden Developer Commands

*   **`lit extract`**: Extracts raw `TextItem` objects without grid projection [crates/liteparse/src/main.rs:32-34]().
*   **`lit image-bounds`**: Extracts bounding boxes of embedded images [crates/liteparse/src/main.rs:35-37]().

---

## Technical Architecture and Data Flow

### CLI to Code Entity Mapping
This diagram illustrates how CLI commands and options map to internal Rust structs and methods.

**CLI Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Space (crates/liteparse/src/main.rs)"
        LIT["lit parse/batch-parse"]
        PC["ParseCommand Args"]
        BPC["BatchParseCommand Args"]
    end

    subgraph "Code Entity Space"
        LP["LiteParse Struct (crates/liteparse/src/parser.rs)"]
        CFG["LiteParseConfig (crates/liteparse/src/config.rs)"]
        PB["ParseBatch (crates/liteparse/src/parser.rs)"]
        PS["ParseSession (crates/liteparse/src/parser.rs)"]
    end

    LIT -->|instantiates| LP
    PC -->|maps to| CFG
    BPC -->|maps to| CFG
    LP -->|uses| CFG
    LP -->|creates| PS
    LP -->|creates| PB
```
**Sources:** [crates/liteparse/src/main.rs:17-38](), [crates/liteparse/src/parser.rs:47-73]()

### Execution Pipeline
**CLI Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.rs"
    participant Core as "parser.rs"
    participant Conv as "conversion/mod.rs"
    participant OcrMerge as "ocr_merge.rs"

    User->>CLI: lit parse document.pdf
    CLI->>Core: LiteParse::new(config)
    CLI->>Core: lp.parse(PdfInput::Path)
    Core->>Conv: convert_to_pdf(input)
    Core->>OcrMerge: calculate_page_complexity()
    OcrMerge-->>Core: PageComplexityStats
    Core->>Core: extract + OCR (if needed)
    Core-->>CLI: ParseResult
    CLI->>User: stdout (JSON/Text/Markdown)
```
**Sources:** [crates/liteparse/src/main.rs:201-239](), [crates/liteparse/src/parser.rs:135-180](), [crates/liteparse/src/ocr_merge.rs:144-147]()

---

## Implementation Details

### Batch Efficiency
The `lit batch-parse` command uses `LiteParse::open_batch_session()` to reuse the underlying PDFium environment and OCR engine across multiple files, avoiding the high cost of re-initializing Tesseract or worker pools for every document [crates/liteparse/src/parser.rs:245-255]().

### Complexity Detection
The `lit is-complex` command and the `--complexity` flag utilize `calculate_page_complexity` to detect `ComplexityReason` flags like `Scanned`, `Garbled`, or `VectorText` [crates/liteparse/src/ocr_merge.rs:56-83]().

**Sources:** [crates/liteparse/src/main.rs:246-267](), [crates/liteparse/src/ocr_merge.rs:144-147]()

---

# Page: Rust Library API

# Rust Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/error.rs](crates/liteparse/src/error.rs)
- [crates/liteparse/src/lib.rs](crates/liteparse/src/lib.rs)
- [crates/liteparse/src/parser.rs](crates/liteparse/src/parser.rs)
- [crates/liteparse/src/search.rs](crates/liteparse/src/search.rs)

</details>



The `liteparse` crate is the core Rust library providing a programmatic interface for high-fidelity document parsing. It orchestrates spatial text extraction, OCR, and PDF rendering, serving as the foundation for the Node.js, Python, and WASM bindings.

## The LiteParse Struct

The `LiteParse` struct is the main orchestrator of the parsing pipeline. It is defined in [crates/liteparse/src/parser.rs:219-226]().

### Constructor and Configuration

The `LiteParse` instance is initialized with a `LiteParseConfig` object, which defines the behavior of the extraction and OCR engines.

| Field | Type | Description |
| :--- | :--- | :--- |
| `ocr_enabled` | `bool` | Whether to run OCR on text-sparse pages or images [crates/liteparse/src/config.rs:21](). |
| `ocr_language` | `String` | Language code for OCR (e.g., "eng") [crates/liteparse/src/config.rs:20](). |
| `ocr_server_url` | `Option<String>` | URL for external HTTP OCR servers [crates/liteparse/src/config.rs:22](). |
| `dpi` | `f32` | Resolution for rendering pages during OCR/screenshots [crates/liteparse/src/config.rs:29](). |
| `output_format` | `OutputFormat` | Enum for `Json`, `Text`, or `Markdown` serialization [crates/liteparse/src/config.rs:30](). |
| `num_workers` | `usize` | Number of concurrent OCR workers [crates/liteparse/src/config.rs:33](). |

**Sources:** [crates/liteparse/src/parser.rs:229-234](), [crates/liteparse/src/config.rs:13-74]()

### Key Methods

#### `new(config: LiteParseConfig) -> Self`
Initializes the orchestrator with the specified configuration and attempts to wire a default glyph resolver from the environment [crates/liteparse/src/parser.rs:229-242]().

#### `parse(&self, input: &str) -> Result<ParseResult, LiteParseError>`
Parses a document from a file path. It automatically handles non-PDF files by invoking the conversion layer (LibreOffice/ImageMagick) [crates/liteparse/src/parser.rs:260-262](). This method is not available on `wasm32`.

#### `parse_input(&self, input: PdfInput) -> Result<ParseResult, LiteParseError>`
The internal core parsing method that accepts a `PdfInput` enum. It executes the full pipeline: conversion, extraction, OCR rendering, OCR execution, and grid projection [crates/liteparse/src/parser.rs:268-385]().

#### `with_ocr_engine(mut self, engine: Arc<dyn OcrEngine>) -> Self`
Allows manual injection of a custom OCR engine. This is the primary mechanism for plugging in OCR in environments like WASM [crates/liteparse/src/parser.rs:245-248]().

#### `open_batch_session(&self) -> ParseSession`
Creates a `ParseSession` for stateful batch processing, allowing the reuse of the underlying PDFium library instance across multiple documents for better performance [crates/liteparse/src/parser.rs:394-396]().

#### `screenshot(&self, input: PdfInput) -> Result<Vec<ScreenshotResult>, LiteParseError>`
Renders specific pages of a document into RGBA image buffers [crates/liteparse/src/parser.rs:404-432]().

**Sources:** [crates/liteparse/src/parser.rs:229-432]()

## Core Data Structures

### ParseResult
The final output of a parsing operation, containing aggregated text, structured page data, document metadata, and XFA packets [crates/liteparse/src/parser.rs:22-62]().

### ParsedPage and TextItem
A `ParsedPage` represents a single document page with its dimensions, projected text items, and layout information [crates/liteparse/src/types.rs:460-482]().
A `TextItem` contains the text content and its precise bounding box in PDF points (72 DPI, top-left origin), along with font metadata and confidence scores [crates/liteparse/src/types.rs:288-344]().

### WordBox
Detailed bounding box information for individual words within a `TextItem`, used when `emit_word_boxes` is enabled [crates/liteparse/src/types.rs:279-286]().

### PdfInput
An enum used to pass data into the parser, supporting both filesystem paths (`Path`) and in-memory byte buffers (`Bytes`) [crates/liteparse/src/types.rs:100-104]().

**Sources:** [crates/liteparse/src/types.rs:100-482](), [crates/liteparse/src/parser.rs:22-62]()

## Library Architecture and Data Flow

The following diagrams illustrate how the `LiteParse` struct bridges high-level API calls to internal processing modules.

### Internal Orchestration Flow
Title: "LiteParse Internal Pipeline"
```mermaid
graph TD
    User["User Code"] -- "LiteParse::new(config)" --> LP["LiteParse Struct [parser.rs]"]
    LP -- "parse_input(PdfInput)" --> Pipeline["Processing Pipeline"]
    
    subgraph Pipeline ["Pipeline Execution [parser.rs]"]
        Conv["resolve_pdf_input [conversion.rs]"]
        Extract["extract_pages_from_input [extract.rs]"]
        OCR_R["render_pages_for_ocr [render.rs]"]
        OCR_E["ocr_and_merge_rendered [ocr_merge.rs]"]
        Grid["project_pages_to_grid [projection.rs]"]
        Markdown["classify_document [markdown_layout.rs]"]
    end

    Pipeline -- "Returns" --> PR["ParseResult [parser.rs]"]
```
**Sources:** [crates/liteparse/src/parser.rs:268-385](), [crates/liteparse/src/conversion.rs:90-126](), [crates/liteparse/src/lib.rs:8-56]()

### Document Entity Mapping
This diagram shows how physical PDF elements are transformed into Rust types.

Title: "PDF Entity to Rust Type Mapping"
```mermaid
graph LR
    subgraph PDF_Space ["PDF Document Space"]
        Char["Character/Glyph"]
        Img["Image/Bitmap"]
        Rect["BBox (Points)"]
        Meta["/Info Dictionary"]
    end

    subgraph Rust_Space ["Rust Entity Space [types.rs]"]
        TI["TextItem struct"]
        WB["WordBox struct"]
        PP["ParsedPage struct"]
        DM["DocumentMetadata struct"]
        PR["ParseResult struct"]
    end

    Char --> TI
    Rect --> TI
    TI --> WB
    Meta --> DM
    TI & Img --> PP
    PP & DM --> PR
```
**Sources:** [crates/liteparse/src/types.rs:288-344](), [crates/liteparse/src/types.rs:460-482](), [crates/liteparse/src/parser.rs:22-62]()

## Integration Patterns

### Custom OCR Injection
Developers can implement the `OcrEngine` trait to provide custom OCR logic, such as using a cloud provider not natively supported.

```rust
use liteparse::ocr::{OcrEngine, OcrOptions, OcrResult};
use std::sync::Arc;

struct MyCustomOCR;
impl OcrEngine for MyCustomOCR {
    fn name(&self) -> &str { "CustomOCR" }
    // ... implementation of recognize()
}

let config = LiteParseConfig::default();
let parser = LiteParse::new(config).with_ocr_engine(Arc::new(MyCustomOCR));
```
**Sources:** [crates/liteparse/src/parser.rs:245-248](), [crates/liteparse/src/ocr/mod.rs]()

### Text Search
The `search_items` function allows for spatial text searching across `TextItem` slices, handling multi-item phrases and returning merged bounding boxes [crates/liteparse/src/search.rs:14-114]().

```rust
use liteparse::{search_items, SearchOptions};

let options = SearchOptions {
    phrase: "Target Text".to_string(),
    case_sensitive: false,
};
let matches = search_items(&parsed_page.text_items, &options);
```
**Sources:** [crates/liteparse/src/search.rs:4-114]()

### Batch Processing
For high-throughput applications, `ParseSession` and `ParseBatch` allow processing multiple documents or large documents in chunks while maintaining a single PDFium instance [crates/liteparse/src/parser.rs:456-556]().

**Sources:** [crates/liteparse/src/parser.rs:456-556]()

## Public Exports

The following symbols are re-exported from the crate root [crates/liteparse/src/lib.rs:8-15]():

- **Core**: `LiteParse`, `LiteParseConfig`, `OutputFormat`, `DEFAULT_PAGE_BATCH_SIZE`
- **Results**: `ParseResult`, `ScreenshotResult`, `ParseSession`, `ParseBatch`
- **Entities**: `ParsedPage`, `TextItem`, `WordBox`, `DocumentMetadata`
- **Utilities**: `search_items`, `SearchOptions`, `LiteParseError`, `GlyphResolver`, `FontDbResolver`

**Sources:** [crates/liteparse/src/lib.rs:8-15]()

---

# Page: Node.js Bindings (@llamaindex/liteparse)

# Node.js Bindings (@llamaindex/liteparse)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse-napi/src/lib.rs](crates/liteparse-napi/src/lib.rs)
- [crates/liteparse-napi/src/types.rs](crates/liteparse-napi/src/types.rs)
- [crates/liteparse-python/src/cli.rs](crates/liteparse-python/src/cli.rs)
- [packages/node/README.md](packages/node/README.md)
- [packages/node/native.d.ts](packages/node/native.d.ts)
- [packages/node/src/cli.ts](packages/node/src/cli.ts)
- [packages/node/src/lib.ts](packages/node/src/lib.ts)
- [packages/node/src/native.ts](packages/node/src/native.ts)
- [packages/python/README.md](packages/python/README.md)

</details>



The Node.js bindings for LiteParse provide a high-performance bridge between the Rust core engine and the JavaScript ecosystem. Built using `napi-rs`, these bindings allow Node.js applications to perform spatial text extraction, OCR, and document rendering at native speeds without leaving the Node.js runtime.

## Architecture Overview

The Node.js integration consists of three distinct layers:
1.  **Rust NAPI Layer (`crates/liteparse-napi`)**: Exposes the Rust `LiteParse` struct and types to Node.js via NAPI-RS.
2.  **TypeScript Wrapper (`packages/node/src/lib.ts`)**: Provides a clean, idiomatic TypeScript API with type safety and automatic buffer handling.
3.  **Dynamic Binary Loader (`packages/node/src/native.ts`)**: Handles the loading of platform-specific native binaries (`.node` files) based on the host architecture.

### Data Flow and Entity Mapping

The following diagram illustrates how requests flow from TypeScript through the NAPI layer into the Rust core engine.

Title: Node.js to Rust Request Flow
```mermaid
graph TD
    subgraph "TypeScript Space [packages/node/src/lib.ts]"
        TS_LP["LiteParse Class"]
        TS_Config["LiteParseConfig"]
        TS_Result["ParseResult"]
    end

    subgraph "NAPI-RS Bridge [crates/liteparse-napi/src/lib.rs]"
        JS_LP["LiteParse Struct (NAPI)"]
        JS_Config["JsLiteParseConfig"]
        JS_Result["JsParseResult"]
    end

    subgraph "Rust Core [crates/liteparse/src/parser.rs]"
        R_LP["LiteParse Engine"]
        R_Config["LiteParseConfig"]
        R_Result["ParseResult"]
    end

    TS_LP -- "new(config)" --> JS_LP
    JS_LP -- "into_rust()" --> R_LP
    TS_LP -- "parse(input)" --> JS_LP
    JS_LP -- "parse_input()" --> R_LP
    R_LP -- "Return Result" --> JS_Result
    JS_Result -- "to_js()" --> TS_Result
```
**Sources:** [packages/node/src/lib.ts:16-122](), [crates/liteparse-napi/src/lib.rs:11-30](), [crates/liteparse-napi/src/lib.rs:33-49]()

## The NAPI Bridge (`crates/liteparse-napi`)

The bridge is implemented in Rust and uses the `#[napi]` attribute to generate C-compatible bindings that Node.js can consume.

### LiteParse Class (Rust side)
The `LiteParse` struct in the NAPI crate wraps the core engine [crates/liteparse-napi/src/lib.rs:12-16]().
- **Constructor**: Accepts an optional `JsLiteParseConfig`, which is converted to the internal Rust `LiteParseConfig` via `into_rust()` [crates/liteparse-napi/src/lib.rs:22-30]().
- **parse()**: Takes an `Either<String, Buffer>` (Path or Bytes) and returns a `Promise<JsParseResult>`. It utilizes `inner.parse_input()` [crates/liteparse-napi/src/lib.rs:33-49]().
- **open_batch_session()**: Opens a document for bounded-memory batch parsing, returning a `ParseSession` [crates/liteparse-napi/src/lib.rs:59-86]().
- **is_complex()**: A cheap pre-OCR check returning complexity signals like text coverage and images [crates/liteparse-napi/src/lib.rs:106-125]().
- **screenshot()**: Renders pages into PNG buffers, supporting automatic conversion for non-PDF files [crates/liteparse-napi/src/lib.rs:131-165]().

### Type Mappings
The bridge defines several `Js` prefixed structs in `crates/liteparse-napi/src/types.rs` that map to JavaScript objects via the `#[napi(object)]` attribute:
- `JsLiteParseConfig`: Maps Node-side configuration to the Rust engine [crates/liteparse-napi/src/types.rs:18-122]().
- `JsTextItem`: Represents spatial text with coordinates, font metadata, and optional word-level boxes [crates/liteparse-napi/src/types.rs:166-198]().
- `JsParseResult`: The container for `totalPages`, `pages`, `images`, and document metadata [crates/liteparse-napi/src/types.rs:262-275]().

**Sources:** [crates/liteparse-napi/src/lib.rs:12-172](), [crates/liteparse-napi/src/types.rs:1-275]()

## TypeScript Wrapper (`packages/node/src/lib.ts`)

The TypeScript layer provides the public API, mapping camelCase properties to the snake_case expectations of the native binary [packages/node/src/lib.ts:23-122]().

### Public Interfaces

| Interface | Key Fields | Purpose |
| :--- | :--- | :--- |
| `LiteParseConfig` | `ocrEnabled`, `ocrLanguage`, `dpi`, `numWorkers` | Engine configuration and OCR tuning [packages/node/src/lib.ts:23-122](). |
| `TextItem` | `text`, `x`, `y`, `width`, `height`, `confidence` | Individual spatial text elements [packages/node/src/lib.ts:147-198](). |
| `ParseResult` | `pages`, `text`, `images`, `docMeta` | The full structured output [packages/node/src/lib.ts:262-275](). |
| `ScreenshotResult` | `pageNum`, `imageBuffer`, `rects` | PNG rendering and detected visual rects [packages/node/src/lib.ts:268-275](). |

### Bounded-Memory Batching
The `parseBatches` method uses `open_batch_session` to iterate through large documents without loading all pages into memory at once [packages/node/README.md:41-60]().

### Native Binary Loading (`packages/node/src/native.ts`)
LiteParse uses a "platform package" pattern. The `native.ts` file defines the `LiteParseNative` interface and handles the dynamic loading of the `.node` binary from platform-specific optional dependencies like `@llamaindex/liteparse-linux-x64-gnu` [packages/node/src/native.ts:1-13]().

**Sources:** [packages/node/src/lib.ts:1-275](), [packages/node/src/native.ts:1-285]()

## Build and Distribution Pipeline

The Node.js package requires both the compiled Rust binary and the PDFium shared library.

### The NAPI Build Pipeline
The build process uses `napi-rs` to generate platform-specific binaries. The `native.d.ts` file is auto-generated by NAPI-RS during this process [packages/node/native.d.ts:1-4]().

### PDFium Bundling
The `scripts/copy-pdfium.sh` script is used to bundle the required PDFium shared libraries (`pdfium.dll`, `libpdfium.so`, or `libpdfium.dylib`) into the final package distribution.

Title: Build and Distribution Entity Mapping
```mermaid
graph LR
    subgraph "Build Artifacts"
        RS_BIN["liteparse.node"]
        PDF_LIB["libpdfium.so / pdfium.dll"]
        TS_DIST["dist/*.js"]
    end

    subgraph "NPM Package [@llamaindex/liteparse]"
        PKG_JSON["package.json"]
        PKG_FILES["files: ['dist', '*.node', '*.so', ...]"]
    end

    RS_BIN --> PKG_FILES
    PDF_LIB --> PKG_FILES
    TS_DIST --> PKG_FILES
    PKG_FILES -- "Published to" --> NPM["NPM Registry"]
```
**Sources:** [packages/node/src/native.ts:1-13](), [packages/node/native.d.ts:1-200]()

## CLI Wrapper (`packages/node/src/cli.ts`)

The package includes a CLI wrapper exposed via the `liteparse` command [packages/node/src/cli.ts:10]().
- **resolveInput()**: Handles input from file paths or `stdin` (using `-`) [packages/node/src/cli.ts:20-33]().
- **parse command**: Supports all core engine flags including `--format`, `--ocr-language`, and `--extract-images` [packages/node/src/cli.ts:53-121]().
- **Configuration**: Can load settings from a JSON file via `--config <file>` [packages/node/src/cli.ts:111]().

**Sources:** [packages/node/src/cli.ts:1-121](), [packages/node/README.md:164-177]()

---

# Page: Python Bindings (liteparse)

# Python Bindings (liteparse)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse-python/src/lib.rs](crates/liteparse-python/src/lib.rs)
- [packages/node/README.md](packages/node/README.md)
- [packages/python/.gitignore](packages/python/.gitignore)
- [packages/python/README.md](packages/python/README.md)
- [packages/python/liteparse/__init__.py](packages/python/liteparse/__init__.py)
- [packages/python/liteparse/cli.py](packages/python/liteparse/cli.py)
- [packages/python/liteparse/parser.py](packages/python/liteparse/parser.py)
- [packages/python/liteparse/types.py](packages/python/liteparse/types.py)

</details>



The `liteparse` Python package provides high-performance native bindings for the LiteParse document parsing engine. The implementation uses **PyO3** and **maturin** to bridge Python directly to the Rust core, enabling in-process parsing with minimal overhead and full access to spatial text extraction, OCR, and layout analysis.

## Architecture and Build Pipeline

The Python bindings are implemented as a native extension module. The Rust bridge is defined in `crates/liteparse-python`, while the Python-side wrapper and types reside in `packages/python`.

### The Maturin Build System
LiteParse uses `maturin` to manage the compilation of Rust code into a Python-compatible shared library (`_liteparse`).
*   **Module Name**: The native extension is exposed as `liteparse._liteparse` [crates/liteparse-python/src/lib.rs:885-885]().
*   **PDFium Injection**: Since PDFium is a dynamic dependency, the build pipeline includes a custom script `scripts/copy-pdfium.sh` that injects the appropriate platform-specific library (`.so`, `.dylib`, or `.dll`) directly into the Python wheel to ensure the library is self-contained.

### Data Flow: Python to Rust
The communication between Python and Rust is handled via `PyO3` class definitions (`pyclass`). The Python wrapper `LiteParse` [packages/python/liteparse/parser.py:270-270]() instantiates the native `_NativeLiteParse` [crates/liteparse-python/src/lib.rs:567-567]().

**Diagram: Native Binding Flow**
```mermaid
graph TD
    subgraph "Python User Space"
        A["LiteParse(config)"] --> B["liteparse.parser.LiteParse"]
        B --> C["_NativeLiteParse (Rust)"]
    end

    subgraph "Rust Extension (crates/liteparse-python)"
        C --> D["tokio::runtime::Runtime"]
        D --> E["liteparse::parser::LiteParse (Core)"]
        E --> F["PDFium / OCR Engines"]
    end

    subgraph "Result Conversion"
        F --> G["liteparse::types::ParseResult (Rust Struct)"]
        G --> H["PyParseResult (PyO3 Wrapper)"]
        H --> I["liteparse.types.ParseResult (Python Dataclass)"]
    end
```
Sources: [crates/liteparse-python/src/lib.rs:567-580](), [packages/python/liteparse/parser.py:270-350](), [packages/python/liteparse/parser.py:158-268]()

## Core Implementation (Rust)

The file `crates/liteparse-python/src/lib.rs` defines the `pyclass` wrappers that expose Rust functionality to Python.

### Async Execution via Tokio
Because the core LiteParse engine is asynchronous, the Python binding maintains a `tokio::runtime::Runtime` instance [crates/liteparse-python/src/lib.rs:570-570](). When a Python method like `parse()` is called, the binding uses `runtime.block_on()` to execute the underlying Rust future synchronously for the Python caller while releasing the Global Interpreter Lock (GIL) via `py.allow_threads()` to avoid blocking other Python threads [crates/liteparse-python/src/lib.rs:645-645]().

### Type Mapping
| Rust Core Type | PyO3 Wrapper Class | Python Dataclass |
| :--- | :--- | :--- |
| `TextItem` | `PyTextItem` [crates/liteparse-python/src/lib.rs:54-54]() | `TextItem` [packages/python/liteparse/types.py:21-21]() |
| `ParsedPage` | `PyParsedPage` [crates/liteparse-python/src/lib.rs:343-343]() | `ParsedPage` [packages/python/liteparse/types.py:170-170]() |
| `ParseResult` | `PyParseResult` [crates/liteparse-python/src/lib.rs:480-480]() | `ParseResult` [packages/python/liteparse/types.py:238-238]() |
| `ScreenshotResult` | `PyScreenshotResult` [crates/liteparse-python/src/lib.rs:551-551]() | `ScreenshotResult` [packages/python/liteparse/types.py:327-327]() |
| `LiteParseConfig` | `PyLiteParseConfig` [crates/liteparse-python/src/lib.rs:730-730]() | `LiteParseConfig` [packages/python/liteparse/types.py:339-339]() |

## Python Wrapper (`LiteParse` Class)

The `LiteParse` class in `packages/python/liteparse/parser.py` provides the user-facing API. It wraps the native `_NativeLiteParse` object and converts raw native results into Pythonic dataclasses using helper functions like `_convert_native_result` [packages/python/liteparse/parser.py:158-158]().

### Key Methods
*   **`__init__(...)`**: Accepts configuration parameters and initializes the native engine [packages/python/liteparse/parser.py:271-350]().
*   **`parse(file_data)`**: Handles file paths or raw `bytes`. It delegates to `_native.parse()` or `_native.parse_bytes()` [packages/python/liteparse/parser.py:352-376]().
*   **`parse_batches(file_data, batch_size)`**: Provides a generator that yields `ParseBatch` objects for memory-efficient processing of large documents [packages/python/liteparse/parser.py:392-420]().
*   **`is_complex(file_data)`**: A cheap pass to check if a document requires OCR or heavy processing [packages/python/liteparse/parser.py:448-472]().
*   **`screenshot(file_data, ...)`**: Generates PNG screenshots for specified pages [packages/python/liteparse/parser.py:422-446]().

### CLI Entrypoint
The package includes a CLI entrypoint named `lit` [packages/python/liteparse/cli.py:8-15](). This invokes `run_cli` in the Rust crate, which uses `clap` to parse arguments and execute the parser [crates/liteparse-python/src/cli.rs:11-11]().

## Entity Mapping

**Diagram: Entity Association**
```mermaid
classDiagram
    class LiteParse {
        <<Python>>
        -_native: _NativeLiteParse
        +parse(file_data) ParseResult
        +parse_batches(file_data) Iterator[ParseBatch]
        +is_complex(file_data) List[PageComplexityStats]
    }

    class _NativeLiteParse {
        <<Rust/PyO3>>
        -inner: liteparse::parser::LiteParse
        -runtime: tokio::runtime::Runtime
        +parse(path) PyParseResult
        +parse_bytes(data) PyParseResult
        +open_batch_session(input) _ParseSession
    }

    class _ParseSession {
        <<Rust/PyO3>>
        -session: liteparse::parser::ParseSession
        +next_batch(size) PyParseBatch
    }

    class PyParseResult {
        <<Rust/PyO3>>
        +pages: Vec[PyParsedPage]
        +text: String
    }

    LiteParse --> _NativeLiteParse : "delegates to"
    _NativeLiteParse --> _ParseSession : "creates for batches"
    LiteParse ..> ParseResult : "returns dataclass"
```
Sources: [packages/python/liteparse/parser.py:270-350](), [crates/liteparse-python/src/lib.rs:567-728](), [crates/liteparse-python/src/lib.rs:855-883](), [packages/python/liteparse/types.py:238-266]()

## Complex Data Extraction

The Python bindings support the full suite of LiteParse extraction features:
*   **Tagged PDF Structure**: Exposed via `StructureTree` and `StructureTreeElement` [packages/python/liteparse/types.py:148-168]().
*   **AcroForms**: Field metadata and values are mapped to `FormField` dataclasses [packages/python/liteparse/types.py:121-142]().
*   **Vector Graphics**: Extracted shapes and lines are provided in `VectorGraphics` [packages/python/liteparse/types.py:301-325]().
*   **Layout Blocks**: Classified Markdown-ready blocks (headings, tables, lists) are exposed as `LayoutBlock` [packages/python/liteparse/types.py:75-106]().

Sources: [packages/python/liteparse/parser.py:51-123](), [crates/liteparse-python/src/lib.rs:177-245]()

---

# Page: WebAssembly Bindings (@llamaindex/liteparse-wasm)

# WebAssembly Bindings (@llamaindex/liteparse-wasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [crates/liteparse-wasm/Cargo.toml](crates/liteparse-wasm/Cargo.toml)
- [crates/liteparse-wasm/build.rs](crates/liteparse-wasm/build.rs)
- [crates/liteparse-wasm/src/lib.rs](crates/liteparse-wasm/src/lib.rs)
- [crates/liteparse-wasm/src/wasi_stubs.rs](crates/liteparse-wasm/src/wasi_stubs.rs)
- [packages/wasm/package.json](packages/wasm/package.json)
- [packages/wasm/scripts/patch-wasi-imports.js](packages/wasm/scripts/patch-wasi-imports.js)
- [wasm-demo-site/index.html](wasm-demo-site/index.html)

</details>



The `@llamaindex/liteparse-wasm` package provides a WebAssembly (WASM) build of the LiteParse engine, enabling high-performance, spatial PDF text extraction directly in web browsers and edge runtimes (like Cloudflare Workers). It is built using `wasm-bindgen` and wraps the core Rust `liteparse` crate with a JavaScript-friendly API.

## Architecture and Implementation

The WASM binding is implemented in `crates/liteparse-wasm/src/lib.rs`. It provides a `LiteParse` class that handles document loading and parsing without requiring a filesystem.

### WASM-Specific Constraints
Due to the sandboxed nature of the WebAssembly environment:
- **No Filesystem Access**: The engine cannot read files from paths. It operates exclusively on `Uint8Array` (bytes) passed from the JS side via the `PdfInput::Bytes` variant [crates/liteparse-wasm/src/lib.rs:567-569]().
- **No Native OCR**: The Tesseract and HTTP-based OCR engines used in native builds are unavailable because they rely on `std::process` or network sockets. OCR is supported via a JS-side bridge where the user provides an object with a `recognize` method [crates/liteparse-wasm/src/lib.rs:222-265]().
- **Static Linking**: PDFium is statically linked as `libpdfium.a` into the WASM binary, facilitated by `liteparse-pdfium-sys` [crates/liteparse-wasm/Cargo.toml:28-29]().

**Diagram: WASM Data Flow**
```mermaid
graph TD
    subgraph "JavaScript Space"
        A["File/Blob"] --> B["Uint8Array"]
        B --> C["LiteParse.parse(bytes)"]
        K["ocrEngine.recognize()"]
    end

    subgraph "WASM Space (Rust)"
        C --> D["JsLiteParseConfig"]
        D --> E["LiteParse (Rust Core)"]
        E --> F["PDFium (Static libpdfium.a)"]
        F --> G["Text Extraction"]
        G --> H["JsOcrEngine Bridge"]
        H -- "Reflect::get / Function::call" --> K
        K -- "Return Promise<CoreOcrResult>" --> H
    end

    subgraph "Output"
        G --> I["ParseResult (JSON/Text/MD)"]
        H --> I
        I --> J["JS Promise Result"]
    end
```
Sources: [crates/liteparse-wasm/src/lib.rs:155-175](), [crates/liteparse-wasm/src/lib.rs:222-265](), [crates/liteparse-wasm/Cargo.toml:28-29]()

## Key Classes and Interfaces

### `LiteParse` (WASM Class)
The primary entry point exposed to JavaScript.
- **`constructor(config: LiteParseConfig)`**: Initializes the engine. The `LiteParseConfig` struct uses `Tsify` to generate TypeScript definitions and `serde` to handle the conversion from camelCase JS objects to snake_case Rust fields [crates/liteparse-wasm/src/lib.rs:41-112]().
- **`parse(input: Uint8Array)`**: An async method that converts the JS buffer into a `PdfInput::Bytes` and executes the core `liteparse` pipeline [crates/liteparse-wasm/src/lib.rs:563-585]().
- **`screenshot(input: Uint8Array)`**: Renders PDF pages into images (as `Uint8Array` PNGs) within the browser sandbox [crates/liteparse-wasm/src/lib.rs:598-618]().

### JS-Side OCR Bridge
The `JsOcrEngine` struct implements the Rust `OcrEngine` trait. It holds a `JsValue` (the JS object) and uses `wasm_bindgen_futures::JsFuture` to await the results of the JS `recognize` function [crates/liteparse-wasm/src/lib.rs:222-230]().

**Diagram: Entity Mapping (JS to Rust)**
```mermaid
classDiagram
    class LiteParseConfig {
        +ocrLanguage: string
        +ocrEnabled: boolean
        +ocrEngine: Object
        +outputFormat: string
    }
    class JsOcrEngine {
        +inner: JsValue
        +recognize(image, options)
    }
    class LiteParse {
        +parse(Uint8Array) Promise
        +screenshot(Uint8Array) Promise
    }

    LiteParse ..> LiteParseConfig : "Initialized with"
    LiteParseConfig "1" -- "1" JsOcrEngine : "Bridges to"
```
Sources: [crates/liteparse-wasm/src/lib.rs:41-44](), [crates/liteparse-wasm/src/lib.rs:222-230](), [crates/liteparse-wasm/src/lib.rs:536-545]()

## Build Pipeline and Post-Processing

The WASM build uses `wasm-pack` but requires specific post-processing to handle WASI (WebAssembly System Interface) imports that are not natively supported by browsers.

### `patch-wasi-imports.js`
Standard `wasi-libc` (used by PDFium) generates imports for `wasi_snapshot_preview1`. The `patch-wasi-imports.js` script injects JS stubs for these syscalls (e.g., `fd_write` for logging, `clock_time_get`, `environ_get`) directly into the generated `pkg/liteparse_wasm.js` glue code [packages/wasm/scripts/patch-wasi-imports.js:29-91](). It also handles the `__c_longjmp` tag required for C-style exception handling [packages/wasm/scripts/patch-wasi-imports.js:93-97]().

### `wasi_stubs.rs`
For symbols that must be resolved at the Rust link time (in the `env` namespace), `crates/liteparse-wasm/src/wasi_stubs.rs` provides implementations for `pthread_mutex` functions and `getpid` [crates/liteparse-wasm/src/wasi_stubs.rs:12-35](). It also contains fallback stubs for `__wasm_setjmp` and `__wasm_longjmp` if the linked PDFium build does not provide a standalone `libsetjmp.a` [crates/liteparse-wasm/src/wasi_stubs.rs:57-100]().

### Build Targets
The `package.json` defines three distinct `wasm-pack` targets to support different JS environments:
- `npm run build`: `--target web` (ES modules for browsers) [packages/wasm/package.json:22-22]().
- `npm run build:bundler`: `--target bundler` (for Vite/Webpack) [packages/wasm/package.json:23-23]().
- `npm run build:nodejs`: `--target nodejs` (CommonJS for Node.js) [packages/wasm/package.json:24-24]().

Sources: [packages/wasm/package.json:21-27](), [packages/wasm/scripts/patch-wasi-imports.js:2-11](), [crates/liteparse-wasm/src/wasi_stubs.rs:1-7](), [crates/liteparse-wasm/build.rs:20-36]()

## Browser Demo Site
A live demo is located in `wasm-demo-site/`. It demonstrates:
- Drag-and-drop PDF handling using `FileReader` to produce a `Uint8Array` [wasm-demo-site/index.html:100-138]().
- Asynchronous initialization of the WASM module [wasm-demo-site/index.html:437-440]().
- Displaying spatial extraction results and screenshots directly in the DOM [wasm-demo-site/index.html:193-211]().

The demo is automatically deployed to GitHub Pages via the `pages.yml` workflow [.github/workflows/pages.yml:1-34]().

Sources: [wasm-demo-site/index.html:1-440](), [.github/workflows/pages.yml:1-34]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/tests/integration_test.rs](crates/liteparse/tests/integration_test.rs)
- [packages/python/tests/__init__.py](packages/python/tests/__init__.py)
- [packages/python/tests/conftest.py](packages/python/tests/conftest.py)
- [packages/python/tests/test_batch_e2e.py](packages/python/tests/test_batch_e2e.py)
- [packages/python/tests/test_parse_e2e.py](packages/python/tests/test_parse_e2e.py)
- [packages/python/tests/test_screenshot_e2e.py](packages/python/tests/test_screenshot_e2e.py)
- [packages/python/uv.lock](packages/python/uv.lock)

</details>



LiteParse employs a multi-layered testing and quality assurance strategy to ensure parsing accuracy, performance stability, and regression prevention across its Rust core, multi-language bindings, and OCR subsystems. The strategy spans from low-level Rust unit tests to high-level LLM-based evaluations.

### Testing Ecosystem Overview

The LiteParse quality pipeline is divided into three primary tiers:

1.  **Unit and Integration Testing**: Rust-based tests for core logic (grid projection, coordinate math) and system integration tests involving file conversion and OCR.
2.  **E2E Regression Testing**: A "Gold Standard" baseline system that compares current parser output against known good outputs stored in a HuggingFace dataset (`llamaindex/liteparse_cicd_data`).
3.  **Evaluation Framework**: A Python-based toolkit (`dataset_eval_utils`) for benchmarking LiteParse against other industry parsers and using LLMs to judge extraction quality.

The following diagram illustrates how testing entities interact with the codebase:

**Testing Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "Testing_Space"
        CARGO_TEST["Cargo Test Runner"]
        PYTEST["Pytest (packages/python/tests)"]
        GH_ACTIONS["GitHub Actions (ci.yml)"]
        HF_DATASET["HF: llamaindex/liteparse_cicd_data"]
    end

    subgraph "Code_Entity_Space"
        INT_TESTS["crates/liteparse/tests/integration_test.rs"]
        PY_E2E["packages/python/tests/test_parse_e2e.py"]
        E2E_SCRIPTS["scripts/compare-outputs.sh"]
        EVAL_UTILS["dataset_eval_utils/evaluation.py"]
    end

    subgraph "System_Under_Test"
        LP_STRUCT["LiteParse Struct (crates/liteparse/src/parser.rs)"]
        CONV_LAYER["conversion.rs"]
        OCR_ENGINES["ocr/tesseract.rs"]
    end

    CARGO_TEST --> INT_TESTS
    PYTEST --> PY_E2E
    INT_TESTS --> LP_STRUCT
    INT_TESTS --> CONV_LAYER
    PY_E2E --> LP_STRUCT
    GH_ACTIONS --> E2E_SCRIPTS
    E2E_SCRIPTS --> HF_DATASET
    EVAL_UTILS --> LP_STRUCT
```
Sources: [crates/liteparse/tests/integration_test.rs:1-184](), [packages/python/tests/test_parse_e2e.py:1-176]()

---

### 8.1 Unit and Integration Tests
LiteParse uses the native Rust test runner for unit tests and a dedicated integration suite. Because the parser relies on heavy external dependencies (Tesseract, PDFium, LibreOffice), integration tests are often gated by the `SKIP_INTEGRATION_TESTS` environment variable [crates/liteparse/tests/integration_test.rs:13-18]().

Key areas covered include:
*   **Format Conversion**: `test_convert_data_to_pdf_integration` validates that images (e.g., `receipt.png`) are correctly converted to PDF via internal logic or external tools [crates/liteparse/tests/integration_test.rs:83-98]().
*   **Input Handling**: Verifying `PdfInput::Bytes` and `PdfInput::Path` workflows [crates/liteparse/tests/integration_test.rs:102-121]().
*   **Screenshot Engine**: `test_screenshot_pdf_integration` ensures PDFium-based rendering produces valid image buffers [crates/liteparse/tests/integration_test.rs:32-40]().
*   **Batch Processing**: `test_batch_parse_matches_whole_document` ensures that `open_batch_session` results match standard parsing [crates/liteparse/tests/integration_test.rs:146-184]().
*   **Python E2E**: A `pytest` suite in `packages/python/tests/` validates that the PyO3 bindings correctly map Rust structures to Python dataclasses like `ParseResult` and `TextItem` [packages/python/tests/test_parse_e2e.py:20-38]().

For details, see [Unit and Integration Tests](#8.1).

### 8.2 E2E Regression Testing and Dataset Management
To prevent regressions in layout reconstruction, LiteParse uses a HuggingFace-backed regression suite. Every PR triggers a workflow that parses a standard set of documents and compares the results to a "baseline."

*   **Comparison Logic**: `scripts/compare-outputs.sh` and `scripts/compare-dataset.sh` detect structural and text-content diffs between the current build and the baseline.
*   **Dataset Lifecycle**: Includes scripts for creating (`create-dataset.sh`), uploading (`upload-dataset.sh`), and synchronizing the test fixtures.
*   **Gatekeeping**: GitHub Actions (via `e2e-output.yml`) use PR labels like `output-changed` and `output-approved` to manage merges when parsing logic updates alter the baseline.

For details, see [E2E Regression Testing and Dataset Management](#8.2).

### 8.3 Evaluation Framework (dataset_eval_utils)
The evaluation framework is a specialized Python toolkit located in `dataset_eval_utils/`. It provides a higher-level "Ground Truth" comparison using LLMs.

| CLI Command | Purpose |
| :--- | :--- |
| `lp-process` | Generates ground truth from documents using Claude Vision via `processing.py`. |
| `lp-evaluate` | Uses an LLM judge to score parser output against ground truth, calculating pass rates. |
| `lp-benchmark` | Compares LiteParse latency and accuracy against `pymupdf`, `pypdf`, and `markitdown`. |

The framework abstracts parsers into a `ParserProvider` base class, allowing the evaluation of different OCR strategies and provider implementations.

For details, see [Evaluation Framework (dataset_eval_utils)](#8.3).

---

### CI/CD Integration
All tests are integrated into the GitHub Actions pipeline. The `ci.yml` workflow ensures that every push and pull request passes linting, formatting, and unit tests across Ubuntu, macOS, and Windows.

**CI Pipeline Flow**
```mermaid
graph LR
    START["Trigger: Push/PR"] --> LINT["cargo fmt / clippy"]
    LINT --> BUILD["cargo build"]
    BUILD --> TEST["cargo test (Rust)"]
    TEST --> PY_TEST["pytest (Python Bindings)"]
    PY_TEST --> E2E["E2E Regression (e2e-output.yml)"]
    E2E --> SUCCESS["Merge Ready"]
```
Sources: [crates/liteparse/tests/integration_test.rs:10-26](), [packages/python/tests/test_parse_e2e.py:1-57]()

**Test Fixture Mapping**
| Fixture Path | Format | Usage |
| :--- | :--- | :--- |
| `integration_tests_data/sample.pdf` | PDF | Basic parsing and screenshot tests [crates/liteparse/tests/integration_test.rs:35]() |
| `integration_tests_data/receipt.png` | PNG | OCR and Image-to-PDF conversion tests [crates/liteparse/tests/integration_test.rs:21]() |
| `integration_tests_data/filled_acroform.pdf` | PDF | Batching and page selection tests [crates/liteparse/tests/integration_test.rs:133]() |

Sources: [crates/liteparse/tests/integration_test.rs:21-152](), [packages/python/tests/conftest.py:24-45]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/tests/integration_test.rs](crates/liteparse/tests/integration_test.rs)
- [integration_tests_data/annotation_text.pdf](integration_tests_data/annotation_text.pdf)
- [integration_tests_data/receipt.png](integration_tests_data/receipt.png)
- [integration_tests_data/sample.pdf](integration_tests_data/sample.pdf)
- [integration_tests_data/sample3.doc](integration_tests_data/sample3.doc)
- [packages/node/tests/exports.test.mjs](packages/node/tests/exports.test.mjs)
- [packages/python/tests/__init__.py](packages/python/tests/__init__.py)
- [packages/python/tests/conftest.py](packages/python/tests/conftest.py)
- [packages/python/tests/test_batch_e2e.py](packages/python/tests/test_batch_e2e.py)
- [packages/python/tests/test_parse_e2e.py](packages/python/tests/test_parse_e2e.py)
- [packages/python/tests/test_screenshot_e2e.py](packages/python/tests/test_screenshot_e2e.py)
- [packages/python/uv.lock](packages/python/uv.lock)

</details>



LiteParse employs a multi-layered testing strategy encompassing Rust unit and integration tests, and a Python-based end-to-end (E2E) pytest suite. These tests ensure the reliability of the core parsing engine, format conversion logic, and language bindings.

## Rust Test Suite

The Rust codebase contains both unit tests embedded within functional modules and standalone integration tests.

### Integration Tests
Integration tests are located in `crates/liteparse/tests/integration_test.rs` [crates/liteparse/tests/integration_test.rs:1-225](). These tests validate the interaction between the `LiteParse` engine and external dependencies like PDFium and LibreOffice.

Key test cases include:
*   **Screenshot Integration**: `test_screenshot_image_integration` [crates/liteparse/tests/integration_test.rs:12-28]() and `test_screenshot_pdf_integration` [crates/liteparse/tests/integration_test.rs:32-40]() verify that the `screenshot()` method correctly renders documents into byte buffers.
*   **Screenshot Extraction**: `test_parse_can_return_screenshots` [crates/liteparse/tests/integration_test.rs:44-65]() validates the `extract_screenshots` config flag, ensuring PNG bytes are returned within the `ParseResult`.
*   **Format Conversion**: `test_convert_data_to_pdf_integration` [crates/liteparse/tests/integration_test.rs:83-98]() checks the `convert_data_to_pdf` logic, ensuring non-PDF formats (like images) are successfully transformed into temporary PDF files for parsing.
*   **Input Handling**: `test_parse_bytes_image_integration` [crates/liteparse/tests/integration_test.rs:102-121]() validates the `PdfInput::Bytes` [crates/liteparse/tests/integration_test.rs:114-114]() variant for images.
*   **Batch and Selection Logic**: `test_total_pages_precedes_target_page_filtering` [crates/liteparse/tests/integration_test.rs:125-140]() and `test_batch_parse_matches_whole_document` [crates/liteparse/tests/integration_test.rs:146-184]() verify that `target_pages`, `max_pages`, and batch sessions correctly slice document content without altering individual page results.

### The Integration Test Gate
Due to the heavy dependencies required for integration tests (LibreOffice, Tesseract, PDFium), they are gated by the `SKIP_INTEGRATION_TESTS` environment variable [crates/liteparse/tests/integration_test.rs:13-18](). If set to `"yes"`, these tests are bypassed to allow for faster local development cycles in environments without the full toolchain.

### Serial Execution
Tests that interact with global resources or external CLI tools (like LibreOffice) are decorated with the `#[serial]` attribute from the `serial_test` crate [crates/liteparse/tests/integration_test.rs:11-11](). This prevents race conditions during concurrent PDF conversions or shared library initialization.

Sources: [crates/liteparse/tests/integration_test.rs:1-225]()

## Python E2E Test Suite

The Python bindings are tested using `pytest` in `packages/python/tests/`. These tests serve as end-to-end validations of the `LiteParse` Python wrapper and its communication with the underlying Rust core.

### Test Fixtures and Configuration
Shared fixtures are defined in `conftest.py` [packages/python/tests/conftest.py:1-45]():
*   `parser`: Provides a `LiteParse` instance that automatically detects the local CLI binary [packages/python/tests/conftest.py:15-18]().
*   `invoice_pdf`: Resolves a standard test document from the `test-docs/` directory [packages/python/tests/conftest.py:22-27]().

### Parsing and Screenshot Validation
*   **`test_parse_e2e.py`**: Validates that `ParseResult` objects contain correct Python types (e.g., `ParsedPage`, `TextItem`) [packages/python/tests/test_parse_e2e.py:62-73]() and verifies async support via `parse_async()` [packages/python/tests/test_parse_e2e.py:46-49](). It also tests `precise_bounding_box` forwarding [packages/python/tests/test_parse_e2e.py:95-103]().
*   **`test_screenshot_e2e.py`**: Ensures the `screenshot()` method correctly forwards options like `image_format` (PNG/JPG) [packages/python/tests/test_screenshot_e2e.py:47-56]() and `load_bytes` [packages/python/tests/test_screenshot_e2e.py:73-83]().
*   **`test_batch_e2e.py`**: Tests the recursive directory parsing capabilities and output file generation using `batch_parse` [packages/python/tests/test_batch_e2e.py:23-31]().

Sources: [packages/python/tests/test_parse_e2e.py:1-176](), [packages/python/tests/test_screenshot_e2e.py:1-102](), [packages/python/tests/test_batch_e2e.py:1-88](), [packages/python/tests/conftest.py:1-45]()

## Node.js Export Tests
The Node.js package includes specialized tests in `packages/node/tests/exports.test.mjs` [packages/node/tests/exports.test.mjs:1-157]() to ensure the dual ESM/CJS build functions correctly across different module resolution strategies. These tests verify:
*   `package.json` export maps [packages/node/tests/exports.test.mjs:32-48]().
*   Loading the native `.node` binary from unrelated working directories [packages/node/tests/exports.test.mjs:108-145]().
*   Output parity between ESM `import` and CJS `require` [packages/node/tests/exports.test.mjs:147-157]().

Sources: [packages/node/tests/exports.test.mjs:1-157]()

## Code-to-Entity Mapping Diagrams

The following diagram maps the logical test categories to the specific code entities and files that implement them.

"Test Infrastructure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        INT["Integration Testing"]
        E2E["End-to-End Testing"]
        UNIT["Unit Testing"]
    end

    subgraph "Code Entity Space (Rust)"
        R_INT["integration_test.rs"]
        R_JSON["output/json.rs"]
        R_TEXT["output/text.rs"]
        R_CONV["conversion.rs"]
    end

    subgraph "Code Entity Space (Python)"
        P_PARSE["test_parse_e2e.py"]
        P_SS["test_screenshot_e2e.py"]
        P_BATCH["test_batch_e2e.py"]
    end

    subgraph "Code Entity Space (Node)"
        N_EXP["exports.test.mjs"]
    end

    INT --> R_INT
    UNIT --> R_JSON & R_TEXT
    E2E --> P_PARSE & P_SS & P_BATCH & N_EXP

    R_INT -.-> R_CONV
    P_PARSE -.-> P_SS
```
Sources: [crates/liteparse/tests/integration_test.rs:1-8](), [packages/python/tests/test_parse_e2e.py:7-14](), [packages/python/tests/test_screenshot_e2e.py:8-13](), [packages/node/tests/exports.test.mjs:17-21]()

## Parser Data Flow in Tests

This diagram illustrates how data flows through the system during a typical integration test involving format conversion.

"Data Flow: Image-to-PDF Conversion Test"
```mermaid
sequenceDiagram
    participant T as integration_test.rs
    participant C as conversion.rs
    participant LP as LiteParse Engine
    participant FS as integration_tests_data/

    T->>FS: Read "receipt.png"
    FS-->>T: raw_bytes
    T->>C: convert_data_to_pdf(raw_bytes)
    Note over C: Detects PNG via magic bytes
    C->>C: Invoke ImageMagick/LibreOffice
    C-->>T: (PdfInputGuard, temp_pdf_path)
    T->>LP: parse_input(PdfInput::Bytes)
    LP-->>T: ParseResult
    T->>T: assert_eq!(pages.len(), 1)
```
Sources: [crates/liteparse/tests/integration_test.rs:102-121](), [crates/liteparse/tests/integration_test.rs:83-98]()

## Test Fixtures

Test data is centralized in the `integration_tests_data/` directory. This ensures consistency across different language bindings and test suites.

| File | Purpose | Used In |
| :--- | :--- | :--- |
| `sample.pdf` | Standard single-page PDF with native text [integration_tests_data/sample.pdf:1-5]() | `test_screenshot_pdf_integration` |
| `receipt.png` | Image for OCR and conversion testing [integration_tests_data/receipt.png:1-3]() | `test_screenshot_image_integration` |
| `sample3.doc` | Legacy Word document for LibreOffice validation [integration_tests_data/sample3.doc:1-4]() | `test_convert_data_to_pdf_integration` |
| `annotation_text.pdf` | PDF with text only in annotation appearance streams [integration_tests_data/annotation_text.pdf:1-28]() | `test_parse_annotations` |

Sources: [crates/liteparse/tests/integration_test.rs:21-21](), [crates/liteparse/tests/integration_test.rs:35-35](), [crates/liteparse/tests/integration_test.rs:90-90](), [packages/python/tests/conftest.py:22-27]()

---

# Page: E2E Regression Testing and Dataset Management

# E2E Regression Testing and Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-output.yml](.github/workflows/e2e-output.yml)
- [scripts/compare-dataset.sh](scripts/compare-dataset.sh)
- [scripts/compare-outputs.sh](scripts/compare-outputs.sh)
- [scripts/create-dataset.sh](scripts/create-dataset.sh)
- [scripts/upload-dataset.sh](scripts/upload-dataset.sh)

</details>



LiteParse employs a HuggingFace-backed baseline system for end-to-end (E2E) regression testing. This system ensures that changes to the core parsing logic, grid projection, or layout reconstruction are intentionally reviewed if they alter the final text or JSON output.

## System Overview

The regression testing suite compares the current execution of the `lit` CLI against a "Golden Dataset" stored on HuggingFace. The system is designed to be deterministic by disabling OCR during comparison runs.

### Core Components and Data Flow

The following diagram illustrates the relationship between the Bash scripts, the Rust binary, and the remote dataset storage.

**Dataset Management Architecture**
```mermaid
graph TD
    subgraph "Local Code Entity Space"
        A["create-dataset.sh"] -- "invokes" --> LIT["lit parse --format json --no-ocr"]
        LIT -- "generates" --> B["metadata.jsonl"]
        C["compare-dataset.sh"] -- "reads" --> B
        C -- "invokes" --> LIT
        E["upload-dataset.sh"] -- "calls" --> A
        F["compare-outputs.sh"] -- "wraps" --> C
    end

    subgraph "Natural Language & Remote Space"
        G["HuggingFace Repo (llamaindex/liteparse_cicd_data)"]
        H["Document Files (.pdf, .docx, .png)"]
    end

    E -- "hf upload" --> G
    G -- "hf download" --> H
    H -- "input to" --> LIT
    B -- "contains" --> I["JSON Objects"]
```
Sources: [scripts/create-dataset.sh:1-40](), [scripts/compare-dataset.sh:1-24](), [scripts/upload-dataset.sh:1-21]()

---

## Dataset Schema and Management

### Metadata Structure
The system represents each page of a document as a JSON object in a `.jsonl` file. This structure allows for granular comparison at the page level.

| Field | Type | Description |
| :--- | :--- | :--- |
| `file_name` | `string` | Relative path to the source document in the `data/` directory. |
| `document` | `string` | The original filename. |
| `page` | `number` | The specific page number (1-indexed, or 0 for errors). |
| `output_text` | `string` | The plain text output of the parser for that page. |
| `output_json` | `object` | The full structured JSON result for that page. |

Sources: [scripts/create-dataset.sh:82-87](), [scripts/create-dataset.sh:95-102]()

### create-dataset.sh
This script generates the baseline. It iterates through a source directory, invokes the `lit` binary with `--no-ocr`, and writes the results to `metadata.jsonl`.
*   **Deterministic Configuration**: It explicitly uses `--no-ocr` to prevent non-deterministic OCR results from breaking tests [scripts/create-dataset.sh:75-75]().
*   **Error Handling**: If a file fails to parse, it records an entry with `error: true` in the `output_json` to track regression in file support [scripts/create-dataset.sh:110-115]().

---

## Comparison Logic

### compare-dataset.sh
The comparison engine loads the expected `metadata.jsonl` and runs the current `lit` version against the same source files.

#### Normalization Strategy
The script applies different normalization rules based on the file type to handle minor rendering variations:
*   **PDF Documents**: Trims leading and trailing whitespace [scripts/compare-dataset.sh:102-104]().
*   **Non-PDF Documents**: Collapses all whitespace runs to a single space, trims lines, and removes empty lines to account for LibreOffice/ImageMagick conversion variances [scripts/compare-dataset.sh:106-108]().

#### Diff Detection
If a change is detected, the script generates a unified-style diff showing the first 50 lines of differences between the expected and actual text [scripts/compare-dataset.sh:111-126]().

#### Exit Codes
*   `0`: No changes detected [scripts/compare-dataset.sh:162-164]().
*   `1`: Changes detected (requires manual PR approval) [scripts/compare-dataset.sh:167-179]().
*   `2`: Execution error (e.g., missing binary or metadata) [scripts/compare-dataset.sh:21-35]().

Sources: [scripts/compare-dataset.sh:101-126](), [scripts/compare-dataset.sh:7-10]()

---

## CI/CD and PR Gatekeeping

The regression testing is integrated into GitHub Actions via `.github/workflows/e2e-output.yml`.

**CI/CD Workflow Logic**
```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant GHA as GHA: compare-outputs
    participant HF as HuggingFace Hub
    participant L as Label System

    PR->>GHA: Trigger on Push/Sync
    GHA->>HF: Download baseline dataset
    GHA->>GHA: Run scripts/compare-outputs.sh
    alt Changes Detected (Exit 1)
        GHA->>L: Add "output-changed" label
        GHA->>PR: Fail check (Requires "output-approved")
    else No Changes (Exit 0)
        GHA->>PR: Pass check
    end
```
Sources: [.github/workflows/e2e-output.yml:15-96](), [scripts/compare-outputs.sh:1-28]()

### PR Gatekeeping Labels
1.  **`output-changed`**: Automatically applied by the workflow if `compare-outputs.sh` reports changes [.github/workflows/e2e-output.yml:60-70]().
2.  **`output-approved`**: A manual label that must be applied by a maintainer after reviewing the `comparison-results` artifact. The workflow checks for this label using `github.rest.issues.listLabelsOnIssue` [.github/workflows/e2e-output.yml:72-85]().

### Dataset Promotion (upload-dataset.sh)
When a PR is merged into `main` and output changes were approved, the `upload-dataset` job runs. It uses `upload-dataset.sh` to:
1.  Regenerate the `metadata.jsonl` using the new code [scripts/upload-dataset.sh:38-40]().
2.  Upload the updated dataset and documents to HuggingFace using the `hf` CLI [scripts/upload-dataset.sh:42-45]().

Sources: [.github/workflows/e2e-output.yml:99-148](), [scripts/upload-dataset.sh:1-49]()

---

## Technical Data Flow: CI to Binary

The following diagram maps the GitHub Actions workflow steps to the specific script functions and the `lit` CLI execution.

**Workflow to Code Entity Mapping**
```mermaid
graph LR
    subgraph "GHA: E2E Output Validation"
        STEP1["Download from HuggingFace"]
        STEP2["Compare outputs"]
        STEP3["Upload comparison results"]
    end

    subgraph "Scripts & Binary"
        SH1["compare-outputs.sh"]
        SH2["compare-dataset.sh"]
        BIN["target/release/lit"]
    end

    STEP2 --> SH1
    SH1 -- "executes" --> SH2
    SH2 -- "calls" --> BIN
    BIN -- "arg: --format json" --> BIN
    BIN -- "arg: --no-ocr" --> BIN
```
Sources: [.github/workflows/e2e-output.yml:42-52](), [scripts/compare-outputs.sh:10-13](), [scripts/compare-dataset.sh:75-77]()

---

# Page: Evaluation Framework (dataset_eval_utils)

# Evaluation Framework (dataset_eval_utils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset_eval_utils/README.md](dataset_eval_utils/README.md)
- [dataset_eval_utils/pyproject.toml](dataset_eval_utils/pyproject.toml)
- [dataset_eval_utils/src/liteparse_eval/__init__.py](dataset_eval_utils/src/liteparse_eval/__init__.py)
- [dataset_eval_utils/src/liteparse_eval/benchmark.py](dataset_eval_utils/src/liteparse_eval/benchmark.py)
- [dataset_eval_utils/src/liteparse_eval/evaluation.py](dataset_eval_utils/src/liteparse_eval/evaluation.py)
- [dataset_eval_utils/src/liteparse_eval/processing.py](dataset_eval_utils/src/liteparse_eval/processing.py)
- [dataset_eval_utils/src/liteparse_eval/providers/__init__.py](dataset_eval_utils/src/liteparse_eval/providers/__init__.py)
- [dataset_eval_utils/src/liteparse_eval/providers/llm/__init__.py](dataset_eval_utils/src/liteparse_eval/providers/llm/__init__.py)
- [dataset_eval_utils/src/liteparse_eval/providers/llm/anthropic.py](dataset_eval_utils/src/liteparse_eval/providers/llm/anthropic.py)
- [dataset_eval_utils/src/liteparse_eval/providers/llm/base.py](dataset_eval_utils/src/liteparse_eval/providers/llm/base.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/__init__.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/__init__.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/liteparse.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/liteparse.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/opendataloader.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/opendataloader.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/pdftotext.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/pdftotext.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_md.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_md.py)
- [dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_text.py](dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_text.py)

</details>



The `liteparse-eval` toolkit is a Python-based suite designed to measure the quality, latency, and accuracy of PDF parsing engines. It provides a standardized pipeline for generating ground truth data using vision-capable LLMs, evaluating parser accuracy through QA-based semantic checks, and benchmarking performance against industry-standard providers.

## Core Components

The framework is organized into three primary CLI utilities and a provider abstraction layer.

| Tool | Function | Key Code Entities |
| :--- | :--- | :--- |
| **lp-process** | Ground truth generation via Claude Vision | `liteparse_eval.processing` |
| **lp-evaluate** | QA-based accuracy evaluation with LLM judge | `liteparse_eval.evaluation.Benchmark` |
| **lp-benchmark** | Latency and throughput profiling | `liteparse_eval.benchmark.run_benchmark` |
| **Providers** | Unified interface for multiple parsers/LLMs | `ParserProvider`, `LLMProvider` |

Sources: [dataset_eval_utils/pyproject.toml:20-23](), [dataset_eval_utils/README.md:28-80]()

---

## Provider Abstraction Layer

To ensure fair comparison, the framework uses an abstraction layer that wraps different parsing engines and LLMs into a common interface.

### Parser Providers
The `ParserProvider` base class defines a standard `extract_text(file_path)` method [dataset_eval_utils/src/liteparse_eval/providers/parsers/base.py:1-22](). Supported implementations include:
*   **LiteparseProvider**: Invokes the `LiteParse` Python class for extraction [dataset_eval_utils/src/liteparse_eval/providers/parsers/liteparse.py:9-51]().
*   **PyMuPDFProvider**: Uses `fitz` for extraction [dataset_eval_utils/src/liteparse_eval/benchmark.py:39]().
*   **PyPDFProvider**: Uses the `pypdf` library [dataset_eval_utils/src/liteparse_eval/benchmark.py:42]().
*   **MarkItDownProvider**: Uses Microsoft's `markitdown` [dataset_eval_utils/src/liteparse_eval/benchmark.py:43]().
*   **PdftotextProvider**: Uses the `pdftotext` library [dataset_eval_utils/src/liteparse_eval/benchmark.py:44]().
*   **OpenDataLoaderProvider**: Wraps `opendataloader-pdf` which requires Java 11+ [dataset_eval_utils/src/liteparse_eval/providers/parsers/opendataloader.py:9-38]().
*   **PyMuPDF4LLM**: Provided in both `PyMuPDF4LLMMarkdownProvider` and `PyMuPDF4LLMTextProvider` variants [dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_md.py:8-21](), [dataset_eval_utils/src/liteparse_eval/providers/parsers/pymupdf4llm_text.py:8-21]().

### LLM Providers
The `LLMProvider` interface [dataset_eval_utils/src/liteparse_eval/providers/llm/base.py:22-51]() facilitates two roles:
1.  **Answering**: Generating answers based on extracted text using `answer_question()` [dataset_eval_utils/src/liteparse_eval/providers/llm/anthropic.py:23-41]().
2.  **Judging**: Evaluating if a predicted answer matches the ground truth using `evaluate_answer()` [dataset_eval_utils/src/liteparse_eval/providers/llm/anthropic.py:43-74]().

The `AnthropicProvider` is the default implementation, utilizing models like `claude-sonnet-4-5-20250929` [dataset_eval_utils/src/liteparse_eval/providers/llm/anthropic.py:11-21]().

Sources: [dataset_eval_utils/src/liteparse_eval/providers/parsers/liteparse.py:9-51](), [dataset_eval_utils/src/liteparse_eval/evaluation.py:106-122](), [dataset_eval_utils/src/liteparse_eval/providers/parsers/opendataloader.py:9-38]()

---

## Data Flow: QA Evaluation Pipeline

The evaluation pipeline measures how well a parser preserves the semantic information of a document using a "Question-Answering" proxy.

### System Architecture Diagram
The following diagram illustrates the flow from a raw PDF to a final evaluation report.

```mermaid
graph TD
    subgraph "Natural Language Space"
        GT_JSON["Ground Truth (QA Pairs)"]
        JUDGE_PROMPT["JUDGE_PROMPT"]
        FINAL_REPORT["HTML Report"]
    end

    subgraph "Code Entity Space"
        PDF["Source PDF"] --> LP_EVAL["lp-evaluate (evaluation.py)"]
        LP_EVAL --> PROVIDER["ParserProvider.extract_text()"]
        PROVIDER --> EXTRACTED_TEXT["Extracted Text String"]
        
        EXTRACTED_TEXT --> LLM_RUNNER["Benchmark.run_qa_eval()"]
        GT_JSON --> LLM_RUNNER
        
        LLM_RUNNER --> ANS_GEN["LLMProvider.answer_question()"]
        ANS_GEN --> PREDICTED_ANS["predicted_answer"]
        
        PREDICTED_ANS --> JUDGE["LLMProvider.evaluate_answer()"]
        JUDGE --> PASS_FAIL["llm_judge_pass (bool)"]
        
        PASS_FAIL --> AGGREGATOR["QAEvalResult"]
        AGGREGATOR --> REPORT_GEN["report.py"]
        REPORT_GEN --> FINAL_REPORT
    end
```
Sources: [dataset_eval_utils/src/liteparse_eval/evaluation.py:124-195](), [dataset_eval_utils/src/liteparse_eval/providers/llm/base.py:5-19]()

---

## Ground Truth Generation (lp-process)

The `lp-process` tool uses Claude's vision capabilities to generate high-quality ground truth data from PDF screenshots or images.

### Processing Workflow
1.  **PDF to Image**: `pdf_to_images()` uses `LiteParse.screenshot()` to render PDF pages at a specific DPI [dataset_eval_utils/src/liteparse_eval/processing.py:36-51]().
2.  **Vision Analysis**: `analyze_image_with_claude()` sends base64-encoded images to Anthropic's structured outputs API using the `betas=["structured-outputs-2025-11-13"]` flag [dataset_eval_utils/src/liteparse_eval/processing.py:80-135]().
3.  **Schema Enforcement**: The `PageAnnotation` Pydantic model ensures the LLM generates structured data including `document_type`, `layout_complexity`, and `qa_pairs` [dataset_eval_utils/src/liteparse_eval/processing.py:21-34]().

Sources: [dataset_eval_utils/src/liteparse_eval/processing.py:36-135]()

---

## Benchmarking Implementation

The `lp-benchmark` tool focuses on latency profiling across multiple providers.

### Performance Tracking
The `run_benchmark` function performs the following lifecycle for each provider:
1.  **Warmup**: Executes a configurable number of `warmup_runs` to prime caches [dataset_eval_utils/src/liteparse_eval/benchmark.py:206-214]().
2.  **Timing**: Uses `time.perf_counter()` in `time_extraction()` to record high-precision latency [dataset_eval_utils/src/liteparse_eval/benchmark.py:67-72]().
3.  **Aggregation**: Calculates `TOTAL`, `AVG/doc`, and `MS/PAGE` metrics per provider, formatted into a terminal table via `format_table()` [dataset_eval_utils/src/liteparse_eval/benchmark.py:75-163]().

### Benchmark Entity Mapping
```mermaid
graph LR
    subgraph "Execution Management"
        BM_MAIN["main()"]
        BM_RUNNER["run_benchmark()"]
    end

    subgraph "Resource Monitors"
        PC["time.perf_counter()"]
        LEN["len(text)"]
        PAGE_COUNT["count_pages()"]
    end

    subgraph "Data Structures"
        RES_MAP["results (dict)"]
        OUT_JSON["output (JSON)"]
    end

    BM_MAIN --> BM_RUNNER
    BM_RUNNER --> PC
    BM_RUNNER --> LEN
    BM_RUNNER --> PAGE_COUNT
    PC --> RES_MAP
    LEN --> RES_MAP
    PAGE_COUNT --> RES_MAP
    RES_MAP --> OUT_JSON
```
Sources: [dataset_eval_utils/src/liteparse_eval/benchmark.py:57-72](), [dataset_eval_utils/src/liteparse_eval/benchmark.py:166-231]()

---

## Metrics and Results

The evaluation results are aggregated into a `QAEvalResult` dataclass [dataset_eval_utils/src/liteparse_eval/evaluation.py:93-101]().

| Metric | Calculation | Source |
| :--- | :--- | :--- |
| **Pass Rate** | `judge_passes / total` | [dataset_eval_utils/src/liteparse_eval/evaluation.py:185]() |
| **LLM Latency** | `LatencyMetrics` (avg, min, max, stddev) | [dataset_eval_utils/src/liteparse_eval/evaluation.py:32-81]() |
| **Parse Latency** | Seconds elapsed during `provider.extract_text()` | [dataset_eval_utils/src/liteparse_eval/evaluation.py:154-157]() |

Sources: [dataset_eval_utils/src/liteparse_eval/evaluation.py:31-101]()

---

# Page: Infrastructure and DevOps

# Infrastructure and DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-node.yml](.github/workflows/ci-node.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/ci-wasm.yml](.github/workflows/ci-wasm.yml)
- [.github/workflows/release-crates.yml](.github/workflows/release-crates.yml)
- [.github/workflows/release-node.yml](.github/workflows/release-node.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-wasm.yml](.github/workflows/release-wasm.yml)
- [scripts/build-musl-node.sh](scripts/build-musl-node.sh)

</details>



This section provides an overview of the LiteParse infrastructure, covering the automated pipelines that ensure code quality, manage package versioning, and distribute the software across Rust, Node.js, Python, WASM, and Docker. The system relies on GitHub Actions for Continuous Integration (CI) and Continuous Deployment (CD), utilizing cross-compilation toolchains and specialized scripts to bundle native dependencies like PDFium.

## CI/CD Pipeline Overview

The LiteParse development lifecycle is governed by two primary workflow categories: quality gates (CI) and distribution (CD).

### Continuous Integration (CI)
The CI suite validates every push and pull request to the `main` branch across Linux, macOS, and Windows. It enforces strict standards for code style, functional correctness, and cross-platform compatibility.

*   **Rust Validation**: Runs `cargo fmt` and `cargo clippy` to ensure code quality [.github/workflows/ci.yml:14-39]().
*   **Cross-Platform Testing**: Executes `cargo test` on Ubuntu, macOS, and Windows runners [.github/workflows/ci.yml:41-75]().
*   **Binding CI**: Specialized workflows (`ci-node.yml`, `ci-python.yml`, `ci-wasm.yml`) validate the language-specific wrappers and their native module builds [.github/workflows/ci-node.yml:1-216](), [.github/workflows/ci-python.yml:1-200](), [.github/workflows/ci-wasm.yml:1-125]().
*   **Docker Verification**: Ensures that both the base `Dockerfile` and the `full.Dockerfile` (including LibreOffice/ImageMagick) build successfully [.github/workflows/ci.yml:84-92]().

### Release and Distribution
Distribution is automated via `workflow_dispatch` triggers for each target ecosystem. These workflows handle version validation, tiered compilation (e.g., publishing `liteparse-pdfium-sys` before `liteparse`), and the injection of shared libraries (`pdfium.dll`, `libpdfium.so`) into final packages.

For details on the Rust crate hierarchy and CLI artifacts, see [Rust Crates and CLI Release Pipeline](#9.1).
For details on NPM, PyPI, and WASM distribution, see [Node.js and Python Release Pipelines](#9.2).
For details on E2E validation and documentation, see [CI Workflows and Documentation](#9.3).

**Sources:**
- [.github/workflows/ci.yml:1-92]()
- [.github/workflows/release-crates.yml:1-200]()
- [.github/workflows/release-python.yml:1-200]()
- [.github/workflows/release-node.yml:1-220]()

## System Orchestration Diagram

The following diagram illustrates how the various GitHub Actions workflows interact with the multi-language workspace and external registries.

**CI/CD Workflow Interaction**
```mermaid
graph TD
  subgraph "GitHub Repository"
    [Push/PR] --> CI_WF["ci.yml"]
    [Manual Trigger] --> REL_RUST["release-crates.yml"]
    [Manual Trigger] --> REL_PY["release-python.yml"]
    [Manual Trigger] --> REL_NODE["release-node.yml"]
    [Manual Trigger] --> REL_WASM["release-wasm.yml"]
  end

  subgraph "Verification (ci.yml)"
    CI_WF --> FMT["cargo fmt"]
    CI_WF --> CLIP["cargo clippy"]
    CI_WF --> TEST["cargo test (Win/Mac/Lin)"]
    CI_WF --> DOCKER["docker build"]
  end

  subgraph "Distribution"
    REL_RUST -- "cargo publish" --> CRATES["crates.io"]
    REL_RUST -- "release" --> GITHUB["GitHub Releases (CLI)"]
    REL_PY -- "maturin" --> PYPI["PyPI"]
    REL_NODE -- "napi" --> NPM["NPM Registry"]
    REL_WASM -- "wasm-pack" --> NPM_WASM["NPM (@liteparse-wasm)"]
  end
```
**Sources:**
- [.github/workflows/ci.yml:1-92]()
- [.github/workflows/release-crates.yml:57-73]()
- [.github/workflows/release-python.yml:121-126]()
- [.github/workflows/release-node.yml:130-157]()
- [.github/workflows/release-wasm.yml:68-70]()

## Release Matrix

LiteParse is distributed through multiple channels, requiring specific build tools and native dependency handling.

| Channel | Tooling | Native Handling |
| :--- | :--- | :--- |
| **Crates.io** | `cargo` | Tiered: `liteparse-pdfium-sys` → `liteparse-pdfium` → `liteparse` [.github/workflows/release-crates.yml:59-70](). |
| **CLI** | `cargo build` | Cross-compiled for x86_64 and ARM64; glibc container builds for Linux compatibility [.github/workflows/release-crates.yml:146-158](). |
| **PyPI** | `maturin` | `scripts/copy-pdfium.sh` and `zipfile` injection into `.whl` ZIP archives [.github/workflows/ci-python.yml:124-187](). |
| **NPM** | `napi-rs` | Platform-specific packages (e.g., `linux-x64-musl`) bundle `.node` and library dependencies via `ldd` discovery [.github/workflows/release-node.yml:42-85](), [scripts/build-musl-node.sh:31-58](). |
| **WASM** | `wasm-pack` | Static linking of `libpdfium.a` and post-processing for WASI/browser compatibility [.github/workflows/release-wasm.yml:68-70](). |

## Workflow-to-Code Mapping

This diagram maps the high-level DevOps processes to the specific files and scripts responsible for their execution, bridging the gap between CI/CD logic and the codebase.

**Infrastructure Mapping**
```mermaid
graph LR
  subgraph "Logic & Scripts"
    COPY_SH["packages/python/scripts/download-pdfium.sh"]
    MUSL_SH["scripts/build-musl-node.sh"]
    SMOKE_SH["scripts/smoke-test-musl-node.sh"]
  end

  subgraph "GitHub Actions Entities"
    REL_PY_JOB["release-python.yml"]
    CI_NODE_JOB["ci-node.yml"]
  end

  REL_PY_JOB -->|stages pdfium| COPY_SH
  CI_NODE_JOB -->|builds musl| MUSL_SH
  CI_NODE_JOB -->|validates musl| SMOKE_SH

  subgraph "Code Entities"
    MUSL_SH -->|invokes| NAPI_BIN["napi build"]
    NAPI_BIN -->|targets| NAPI_CRATE["crates/liteparse-napi"]
    SMOKE_SH -->|runs| NPM_TEST["npm test"]
  end
```
**Sources:**
- [.github/workflows/release-python.yml:109-117]()
- [.github/workflows/ci-node.yml:107-119]()
- [.github/workflows/ci-node.yml:208-216]()
- [scripts/build-musl-node.sh:23]()

---

### Sub-Pages
*   **[Rust Crates and CLI Release Pipeline](#9.1)**: Detailed look at crate publication order, version validation against `crates/liteparse/Cargo.toml`, and cross-compilation for ARM64.
*   **[Node.js and Python Release Pipelines](#9.2)**: Deep dive into `napi-rs` and `maturin` builds, including musl/Alpine support, glibc container strategies, and manual injection of PDFium shared libraries.
*   **[CI Workflows and Documentation](#9.3)**: Overview of the multi-platform CI matrix, browser-based WASM testing via Playwright, and documentation generation/syncing.

---

# Page: Rust Crates and CLI Release Pipeline

# Rust Crates and CLI Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-wasm.yml](.github/workflows/ci-wasm.yml)
- [.github/workflows/release-crates.yml](.github/workflows/release-crates.yml)
- [.github/workflows/release-wasm.yml](.github/workflows/release-wasm.yml)
- [Makefile](Makefile)
- [scripts/build-glibc-cli.sh](scripts/build-glibc-cli.sh)
- [scripts/build-glibc-node.sh](scripts/build-glibc-node.sh)
- [scripts/bump-version.py](scripts/bump-version.py)

</details>



The Rust release pipeline manages the lifecycle of the core `liteparse` crates and the standalone `lit` CLI. This pipeline ensures version consistency across the workspace, enforces a tiered publication order to satisfy crate dependencies, and provides cross-compiled binaries for major operating systems and architectures.

## Pipeline Architecture

The release process is driven by the `release-crates.yml` workflow. Unlike the automated CI tests in `ci.yml`, the release workflow is triggered manually via `workflow_dispatch` to allow for controlled deployment [.github/workflows/release-crates.yml:3-13]().

### Release Sequence and Data Flow

The workflow follows a strict dependency graph. Because `liteparse` depends on `liteparse-pdfium`, which in turn depends on `liteparse-pdfium-sys`, the crates must be published to crates.io in a specific order. The pipeline also handles the complexities of bundling `pdfium` dynamic libraries alongside the `lit` binary [.github/workflows/release-crates.yml:166-185]().

**Crate Publication and Artifact Flow**
```mermaid
graph TD
    subgraph "Validation & Versioning"
        Start["workflow_dispatch(version)"]
        Validate["validate-job"]
        CargoToml["crates/liteparse/Cargo.toml"]
    end

    subgraph "Publication Order"
        Sys["liteparse-pdfium-sys"]
        Wrapper["liteparse-pdfium"]
        Core["liteparse"]
    end

    subgraph "CLI Build Matrix"
        LinuxX64["x86_64-unknown-linux-gnu (glibc-container)"]
        LinuxArm["aarch64-unknown-linux-gnu (glibc-container)"]
        MacArm["aarch64-apple-darwin"]
        WinX64["x86_64-pc-windows-msvc"]
    end

    Start --> Validate
    CargoToml --> Validate
    Validate --> Sys
    Sys --> Wrapper
    Wrapper --> Core
    Core --> LinuxX64
    Core --> LinuxArm
    Core --> MacArm
    Core --> WinX64
    
    LinuxX64 --> GHRelease["GitHub Release (crates-vX.Y.Z)"]
    LinuxArm --> GHRelease
    MacArm --> GHRelease
    WinX64 --> GHRelease
```
Sources: [.github/workflows/release-crates.yml:23-106](), [.github/workflows/release-crates.yml:200-210]()

## Version Validation and Synchronization

The pipeline begins with a validation step to ensure the version string provided in the GitHub Actions input matches the hardcoded version in the source code [.github/workflows/release-crates.yml:23-35]().

*   **Source of Truth**: The `version` field in `crates/liteparse/Cargo.toml` is the authoritative version for the entire Rust workspace [.github/workflows/release-crates.yml:29-30]().
*   **Automation**: The `scripts/bump-version.py` utility is used locally by developers to synchronize this version across `liteparse-napi`, `liteparse-python`, `liteparse-wasm`, and their respective `package.json` or `pyproject.toml` files [scripts/bump-version.py:135-162](). It specifically handles PEP 440 conversion for Python [scripts/bump-version.py:71-75]().

## Tiered Crate Publication

The `publish-crates` job implements a `publish_if_new` shell function to handle idempotent releases [.github/workflows/release-crates.yml:59-67]().

1.  **liteparse-pdfium-sys**: The low-level FFI bindings.
2.  **liteparse-pdfium**: The safe Rust wrapper.
3.  **liteparse**: The core parsing engine and CLI.

The `publish_if_new` guard checks the current version against the crates.io registry using `cargo search` before attempting a `cargo publish` [.github/workflows/release-crates.yml:62-65](). This prevents workflow failures if a specific crate version has already been uploaded.

Sources: [.github/workflows/release-crates.yml:57-72]()

## Multi-Platform CLI Compilation

The `build-binaries` job uses a matrix to produce optimized release artifacts [.github/workflows/release-crates.yml:76-106]().

### GLIBC Compatibility Strategy
For Linux targets, the pipeline uses `scripts/build-glibc-cli.sh` executed inside a `node:20-bullseye` container [.github/workflows/release-crates.yml:146-158](). This ensures the resulting `lit` binary is linked against an older `glibc` (2.31), widening compatibility for environments like AWS Lambda (Amazon Linux 2023) which use `glibc` 2.34 [scripts/build-glibc-cli.sh:4-12]().

### Target Matrix and Features

| Target | OS | Environment | Artifact |
| :--- | :--- | :--- | :--- |
| `x86_64-unknown-linux-gnu` | Ubuntu | Bullseye Container | `lit-linux-x64` |
| `aarch64-unknown-linux-gnu` | Ubuntu | Bullseye Container | `lit-linux-arm64` |
| `aarch64-apple-darwin` | macOS | Native | `lit-darwin-arm64` |
| `x86_64-pc-windows-msvc` | Windows | Native (Ninja) | `lit-windows-x64` |

### Staging and Bundling
The pipeline does not just ship the binary; it bundles the necessary `pdfium` shared library.
*   **Unix**: Uses `packages/node/scripts/copy-pdfium.sh` to locate and copy `libpdfium.so` or `libpdfium.dylib` into the staging directory [.github/workflows/release-crates.yml:166-166]().
*   **Windows**: Searches the `pdfium-rs` cache in `LOCALAPPDATA` to find `pdfium.dll` [.github/workflows/release-crates.yml:174-185]().

### Build Helpers
The workspace includes a `Makefile` to standardize development tasks [Makefile:1-31]().
*   `make build`: Standard local build [Makefile:29-31]().
*   `make lint-strict`: Runs clippy with `-D warnings` to ensure release quality [Makefile:9-11]().

Sources: [.github/workflows/release-crates.yml:74-185](), [scripts/build-glibc-cli.sh:1-58](), [Makefile:1-31]()

## Release Artifacts and Tagging

Upon successful publication and compilation, the `github-release` job finalizes the process [.github/workflows/release-crates.yml:200-210]().

1.  **Git Tagging**: A tag formatted as `crates-vX.Y.Z` is created.
2.  **Asset Packaging**: Binaries and their associated `pdfium` libraries are compressed into `.tar.gz` archives [.github/workflows/release-crates.yml:191-192]().
3.  **GitHub Release**: A formal release is created with generated release notes, hosting the compiled CLI tools as downloadable assets.

**Code Entity Space: Release Workflow Mapping**
```mermaid
graph LR
    subgraph "Action: release-crates.yml"
        Validate["job: validate"]
        Publish["job: publish-crates"]
        Build["job: build-binaries"]
        GlibcScript["scripts/build-glibc-cli.sh"]
    end

    subgraph "Rust Entities"
        LP["crate: liteparse"]
        LPS["crate: liteparse-pdfium-sys"]
        CLI["bin: lit (crates/liteparse/src/main.rs)"]
    end

    Validate -->|"Checks version in"| LP
    Publish -->|"Publishes"| LPS
    Publish -->|"Publishes"| LP
    Build -->|"Invokes"| GlibcScript
    GlibcScript -->|"Compiles"| CLI
```
Sources: [.github/workflows/release-crates.yml:1-210](), [scripts/build-glibc-cli.sh:47-53](), [scripts/bump-version.py:135-143]()

---

# Page: Node.js and Python Release Pipelines

# Node.js and Python Release Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-node.yml](.github/workflows/ci-node.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/release-node.yml](.github/workflows/release-node.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [packages/node/package-lock.json](packages/node/package-lock.json)
- [packages/node/scripts/clean-dist.mjs](packages/node/scripts/clean-dist.mjs)
- [packages/node/tsconfig.json](packages/node/tsconfig.json)
- [packages/node/tsup.config.ts](packages/node/tsup.config.ts)
- [scripts/build-musl-node.sh](scripts/build-musl-node.sh)
- [scripts/build-musl-py.sh](scripts/build-musl-py.sh)
- [scripts/smoke-test-musl-node.sh](scripts/smoke-test-musl-node.sh)

</details>



This page describes the automated release pipelines for the Node.js (NAPI-RS), Python (PyO3/Maturin), and WebAssembly (wasm-bindgen) bindings. These pipelines manage multi-platform compilation, the injection of native PDFium shared libraries into distribution artifacts, and publication to NPM and PyPI.

## Node.js Release Pipeline (`release-node.yml`)

The Node.js release workflow automates the cross-compilation of native modules for multiple architectures and bundles the required PDFium binaries (`.dll`, `.so`, `.dylib`) into the final platform-specific packages.

### Platform Package Pattern
LiteParse follows the standard NAPI-RS pattern where the main package `@llamaindex/liteparse` depends on optional platform-specific packages [packages/node/package-lock.json:27-35]():
*   `darwin-arm64`: Apple Silicon macOS [ .github/workflows/release-node.yml:48-48 ]().
*   `darwin-x64`: Intel macOS [ .github/workflows/release-node.yml:53-53 ]().
*   `linux-x64-gnu`: x86_64 Linux (glibc) [ .github/workflows/release-node.yml:58-58 ]().
*   `linux-arm64-gnu`: ARM64 Linux (glibc) [ .github/workflows/release-node.yml:66-66 ]().
*   `linux-x64-musl`: x86_64 Alpine/Musl Linux [ .github/workflows/release-node.yml:72-72 ]().
*   `win32-x64-msvc`: x86_64 Windows [ .github/workflows/release-node.yml:78-78 ]().
*   `win32-arm64-msvc`: ARM64 Windows [ .github/workflows/release-node.yml:83-83 ]().

### Musl and glibc Container Builds
To ensure compatibility with environments like AWS Lambda (Amazon Linux 2023) or Alpine Linux, LiteParse uses specialized container builds:
*   **glibc Container**: Built in `node:20-bullseye` using `scripts/build-glibc-node.sh` to target older glibc versions (<= 2.34) [ .github/workflows/release-node.yml:60-62 ](), [ .github/workflows/release-node.yml:132-143 ]().
*   **Musl Build**: Executed via `scripts/build-musl-node.sh` inside a `node:20-alpine` container [ .github/workflows/release-node.yml:145-156 ](). This script disables `crt-static` via `RUSTFLAGS="-C target-feature=-crt-static"` because NAPI modules must be dynamically linked against libc [scripts/build-musl-node.sh:22-23](). It also uses `ldd` to discover and bundle non-system runtime dependencies like `libc++.so.1` and `libunwind.so.1` next to the `.node` binary [scripts/build-musl-node.sh:31-58]().

### Build and Injection Flow
1.  **Native Build**: `napi build` compiles the Rust code in `crates/liteparse-napi` into `.node` binaries [ .github/workflows/release-node.yml:130-130 ]().
2.  **PDFium Injection**: The workflow uses `scripts/copy-pdfium.sh` to locate the PDFium shared library (either from `target/` or `~/.cache/pdfium-rs`) and copies it into the package root [ .github/workflows/release-node.yml:158-161 ]().
3.  **TypeScript Compilation**: Source files in `packages/node/src` are compiled to `dist/` using `tsup` for dual ESM/CJS support [packages/node/tsup.config.ts:16-33](), [ .github/workflows/release-node.yml:183-183 ]().
4.  **Sequential Publishing**: The workflow publishes platform-specific packages first, followed by the base wrapper package with provenance [ .github/workflows/release-node.yml:256-276 ]().

**Node.js Build and Artifact Data Flow**
```mermaid
graph TD
    subgraph "Rust Workspace"
        NAPI_CRATE["crates/liteparse-napi"]
        PDFIUM_CACHE["~/.cache/pdfium-rs"]
    end

    subgraph "Node.js Package"
        PKG_JSON["packages/node/package.json"]
        TS_SRC["packages/node/src/*.ts"]
        BIN_DEST["packages/node/*.node"]
        LIB_DEST["packages/node/libpdfium.so"]
    end

    NAPI_CRATE -->|"napi build"| BIN_DEST
    PDFIUM_CACHE -->|"copy-pdfium.sh"| LIB_DEST
    TS_SRC -->|"tsup"| DIST["packages/node/dist/"]
    
    BIN_DEST & LIB_DEST & PKG_JSON & DIST -->|"npm publish"| NPM["NPM Registry"]
```
Sources: [ .github/workflows/release-node.yml:130-183 ](), [ scripts/build-musl-node.sh:1-62 ](), [ packages/node/tsup.config.ts:1-33 ]()

---

## Python Release Pipeline (`release-python.yml`)

The Python pipeline produces "manylinux" and "musllinux" compatible wheels using `maturin`. A critical step is the injection of PDFium shared libraries into the `.whl` ZIP archives.

### Wheel Assembly Process
1.  **Maturin Build**: Compiles `crates/liteparse-python` and generates wheels in `packages/python/dist` [ .github/workflows/release-python.yml:121-126 ]().
2.  **Musl Python Build**: Uses `scripts/build-musl-py.sh` in a `python:3.12-alpine` container [ .github/workflows/release-python.yml:136-151 ](). Similar to Node, it uses `ldd` to bundle `libc++` runtime libraries into the wheel's `liteparse/` directory to avoid missing symbol errors on stock Alpine images [scripts/build-musl-py.sh:78-101]().
3.  **Library Injection**: For glibc/Windows/macOS, `scripts/download-pdfium.sh` stages the library in `packages/python/liteparse/` before the build [ .github/workflows/release-python.yml:109-117 ](). If manual injection is needed, a Python script appends the library to the `.whl` ZIP [ .github/workflows/ci-python.yml:139-155 ]().
4.  **Smoke Testing**: Before publication, the workflow installs the wheel and runs a test script parsing `apple-10k-2024.pdf` [ .github/workflows/release-python.yml:218-232 ]().
5.  **PyPI Publication**: Uses `pypa/gh-action-pypi-publish` to upload verified wheels [ .github/workflows/release-python.yml:281-285 ]().

**Python Code Entity Space**
```mermaid
graph LR
    subgraph "Build Phase"
        Maturin["PyO3/maturin-action"]
        CopyScript["scripts/copy-pdfium.sh"]
        MuslScript["scripts/build-musl-py.sh"]
    end

    subgraph "Artifact Phase"
        WHL["liteparse-X.Y.Z.whl (ZIP)"]
        SO["libpdfium.so"]
        LIBCXX["libc++.so.1"]
    end

    subgraph "Verification"
        SmokeTest["python -c 'from liteparse import LiteParse'"]
        PDF["apple-10k-2024.pdf"]
    end

    Maturin --> WHL
    CopyScript --> SO
    MuslScript --> LIBCXX
    SO & LIBCXX -->|"zipfile.write()"| WHL
    WHL --> SmokeTest
    PDF --> SmokeTest
```
Sources: [ .github/workflows/release-python.yml:109-151 ](), [ scripts/build-musl-py.sh:1-123 ](), [ .github/workflows/ci-python.yml:139-155 ]()

---

## WebAssembly Release Pipeline (`release-wasm.yml`)

The WASM pipeline targets browser and edge environments using `wasm-pack`.

### Build and Patching Lifecycle
1.  **wasm-pack**: Compiles `crates/liteparse-wasm` for the `web`, `bundler`, and `nodejs` targets [ .github/workflows/release-wasm.yml:54-70 ]().
2.  **JS Patching**: `packages/wasm/scripts/patch-wasi-imports.js` post-processes the generated glue code to redirect WASI syscalls (like `fd_write`) to JS-side stubs, enabling execution in environments without native WASI support [ .github/workflows/release-wasm.yml:72-76 ]().
3.  **Publication**: Publishes to NPM under the `@llamaindex/liteparse-wasm` scope [ .github/workflows/release-wasm.yml:102-108 ]().

Sources: [ .github/workflows/release-wasm.yml:54-108 ]()

---

## Summary of Release Artifacts

| Environment | Tooling | Artifact Type | PDFium Linkage |
| :--- | :--- | :--- | :--- |
| **Node.js** | `napi-rs` | `.node` + `.so/.dll` | Dynamic (Bundled in package) |
| **Python** | `maturin` | `.whl` (Wheel) | Dynamic (Injected into ZIP) |
| **WASM** | `wasm-pack` | `.wasm` + `.js` | Static (`libpdfium.a`) |

Sources: [ .github/workflows/release-node.yml:188-196 ](), [ .github/workflows/release-python.yml:156-161 ](), [ .github/workflows/release-wasm.yml:68-76 ]()

---

# Page: CI Workflows and Documentation

# CI Workflows and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-output.yml](.github/workflows/e2e-output.yml)
- [.github/workflows/ocr_servers.yml](.github/workflows/ocr_servers.yml)
- [.github/workflows/release-docker.yml](.github/workflows/release-docker.yml)
- [.github/workflows/sync-docs.yml](.github/workflows/sync-docs.yml)
- [Dockerfile](Dockerfile)
- [README.zh-CN.md](README.zh-CN.md)
- [docs.config.mjs](docs.config.mjs)
- [full.Dockerfile](full.Dockerfile)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)
- [scripts/strip-impls-from-api-docs.py](scripts/strip-impls-from-api-docs.py)
- [scripts/sync-docs-to-developer-hub.sh](scripts/sync-docs-to-developer-hub.sh)

</details>



This page details the automated infrastructure governing code quality, cross-platform testing, containerization, and documentation deployment for LiteParse. The system utilizes GitHub Actions to manage a multi-language workspace (Rust, Node.js, Python, WASM) and a specialized synchronization pipeline for the developer documentation hub.

## Continuous Integration (CI) Workflows

LiteParse employs several specialized CI workflows to validate the core Rust engine and its various language bindings.

### Core Rust CI (`ci.yml`)
The primary CI pipeline ensures the integrity of the Rust workspace across different operating systems and verifies Docker builds [.github/workflows/ci.yml:1-112]().

*   **Code Quality**: Executes `cargo fmt --all -- --check` [.github/workflows/ci.yml:19]() and `cargo clippy --all-targets` [.github/workflows/ci.yml:38]() to enforce style and prevent common errors.
*   **Cross-Platform Testing**: Runs `cargo test` across a matrix of `ubuntu-latest`, `macos-latest`, `macos-26-intel`, `windows-latest`, and `windows-11-arm` [.github/workflows/ci.yml:43-75]().
*   **CLI Smoke Test**: Verifies the `lit` CLI functionality by running the binary with `--version` and a basic `parse` command on a sample PDF [.github/workflows/ci.yml:77-81]().
*   **OCR Runtime Test**: Specifically exercises the runtime `tessdata` download path by wiping local Tesseract caches and running a parse on `long_tiny_text.pdf`, validating that the output exceeds a minimum byte threshold [.github/workflows/ci.yml:83-102]().
*   **Docker Verification**: Validates the buildability of both the minimal `Dockerfile` [.github/workflows/ci.yml:110]() and the comprehensive `full.Dockerfile` [.github/workflows/ci.yml:112]().

### E2E Output Validation (`e2e-output.yml`)
This workflow performs regression testing by comparing current parser output against a baseline dataset hosted on HuggingFace [.github/workflows/e2e-output.yml:1-148]().

*   **Comparison**: Uses `scripts/compare-outputs.sh` to detect diffs against the `llamaindex/liteparse_cicd_data` dataset [.github/workflows/e2e-output.yml:47-51]().
*   **Gatekeeping**: If changes are detected in a PR, the `output-changed` label is applied [.github/workflows/e2e-output.yml:61-70](). The workflow fails unless an `output-approved` label is manually added by a maintainer [.github/workflows/e2e-output.yml:83-96]().
*   **Dataset Update**: On pushes to `main` with changed outputs, `scripts/upload-dataset.sh` pushes the new baselines back to HuggingFace [.github/workflows/e2e-output.yml:140-148]().

### Docker Container Architecture
LiteParse provides two Docker configurations to balance image size and feature completeness:

| Feature | `Dockerfile` (Minimal) | `full.Dockerfile` (Complete) |
| :--- | :--- | :--- |
| **Base Image** | `debian:bookworm-slim` [Dockerfile:19]() | `debian:bookworm-slim` [full.Dockerfile:19]() |
| **OCR Support** | Tesseract 5 [Dockerfile:22-24]() | Tesseract 5 [full.Dockerfile:22-24]() |
| **Conversion Tools** | None | LibreOffice [full.Dockerfile:26]() |
| **Runtime Env** | `LD_LIBRARY_PATH` for PDFium [Dockerfile:33]() | `LD_LIBRARY_PATH` for PDFium [full.Dockerfile:35]() |

### Binding-Specific CI
*   **Binding CI**: Workflows (e.g., `ci-node.yml`, `ci-python.yml`, `ci-wasm.yml`) handle binding-specific build requirements like `napi build`, `maturin`, or `wasm-pack`.
*   **OCR Server Validation**: `ocr_servers.yml` validates external OCR server implementations for `paddleocr` and `easyocr` using `uv run pytest` [.github/workflows/ocr_servers.yml:7-45]().

### CI Pipeline Logic
```mermaid
graph TD
    ["Push / PR"] --> ["ci.yml"]
    ["Push / PR"] --> ["e2e-output.yml"]
    ["Push / PR"] --> ["ocr_servers.yml"]
    
    subgraph "Core CI (ci.yml)"
        ["Cargo Check"] --> ["fmt / clippy"]
        ["Matrix Test"] --> ["OS Matrix (Ubuntu/macOS/Win)"]
        ["Docker Build"] --> ["Dockerfile / full.Dockerfile"]
    end
    
    subgraph "Regression (e2e-output.yml)"
        ["HF Download"] --> ["compare-outputs.sh"]
        ["compare-outputs.sh"] -- "Diff Detected" --> ["Label: output-changed"]
        ["Label: output-approved"] -- "Required" --> ["Pass Gate"]
    end

    ["fmt / clippy"] -.-> ["crates/liteparse/"]
    ["compare-outputs.sh"] -.-> ["llamaindex/liteparse_cicd_data"]
```
**Sources:** [.github/workflows/ci.yml:1-112](), [.github/workflows/e2e-output.yml:1-148](), [.github/workflows/ocr_servers.yml:1-45](), [Dockerfile:1-37](), [full.Dockerfile:1-38]()

---

## Documentation Synchronization

LiteParse documentation is authored within the repository but served via the centralized `run-llama/developers` hub. The `sync-docs.yml` workflow automates the generation of API references and the mirroring of Markdown content.

### API Documentation Generation
The API reference is generated from Rust source code using `rustdoc` and processed into a clean Markdown format.

1.  **Rustdoc Generation**: `scripts/generate-api-docs.sh` invokes `cargo +nightly rustdoc` with the `--output-format json` flag [scripts/generate-api-docs.sh:13]().
2.  **Markdown Conversion**: The JSON output is converted to Markdown via `rustdoc-md` [scripts/generate-api-docs.sh:15]().
3.  **Post-Processing**: `scripts/strip-impls-from-api-docs.py` cleans the output by:
    *   Removing verbose implementation and trait implementation sections [scripts/strip-impls-from-api-docs.py:15-18]().
    *   Stripping redundant re-exports and module grouping headers [scripts/strip-impls-from-api-docs.py:24-37]().
    *   Promoting struct/enum/function headings to higher levels for better sidebar navigation [scripts/strip-impls-from-api-docs.py:47-50]().
4.  **Frontmatter**: Starlight-compatible frontmatter is prepended to the final `api.md` [scripts/generate-api-docs.sh:19-26]().

### Developer Hub Sync Workflow
The `Sync Docs to Developer Hub` workflow triggers on pushes to `main` that modify the `docs/` directory [.github/workflows/sync-docs.yml:1-49]().

1.  **Environment Setup**: Installs the `uv` Python tool and the Rust nightly toolchain [.github/workflows/sync-docs.yml:15-22]().
2.  **Sync Phase**: Executes `scripts/sync-docs-to-developer-hub.sh`. This script uses `rsync` to mirror the local `docs/src/content/docs/liteparse` directory to the checked-out `developer-hub` repository [scripts/sync-docs-to-developer-hub.sh:1-27](). It specifically includes `.md`, `.mdx`, `.yml`, and various image formats [scripts/sync-docs-to-developer-hub.sh:17-23]().
3.  **Deployment**: The workflow commits the changes to the `run-llama/developers` repository with a reference to the source commit SHA [.github/workflows/sync-docs.yml:47-49]().

### Documentation Data Flow
```mermaid
graph LR
    subgraph "liteparse Repo"
        ["crates/liteparse/src/"] -- "cargo rustdoc" --> ["liteparse.json"]
        ["docs/src/content/docs/liteparse/"] -- "Manual Docs" --> ["Markdown Files"]
    end

    subgraph "Processing Pipeline"
        ["liteparse.json"] -- "rustdoc-md" --> ["README.md (Temp)"]
        ["README.md (Temp)"] -- "strip-impls-from-api-docs.py" --> ["api.md"]
    end

    subgraph "developer-hub Repo"
        ["DEST: src/content/docs/liteparse/"]
    end

    ["api.md"] -- "rsync" --> ["DEST: src/content/docs/liteparse/"]
    ["Markdown Files"] -- "rsync" --> ["DEST: src/content/docs/liteparse/"]
```
**Sources:** [.github/workflows/sync-docs.yml:1-49](), [scripts/generate-api-docs.sh:1-33](), [scripts/strip-impls-from-api-docs.py:1-68](), [scripts/sync-docs-to-developer-hub.sh:1-27]()

---

## Starlight Configuration

### Starlight Integration
The `docs.config.mjs` file defines how the LiteParse section is integrated into the Starlight-based documentation site:
*   **Section Metadata**: Sets the section ID to `liteparse` and the display label to `LiteParse` [docs.config.mjs:2-3]().
*   **Sidebar**: Configures the sidebar to `autogenerate` based on the directory structure, with the section collapsed by default [docs.config.mjs:7-10]().

**Sources:** [docs.config.mjs:1-11]()

---

# Page: Glossary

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