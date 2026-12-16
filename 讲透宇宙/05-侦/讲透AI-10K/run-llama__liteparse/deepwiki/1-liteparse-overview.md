<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 1 LiteParse Overview · fetched 2026-11-19 -->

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

