<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 7 Language Bindings and Interfaces · fetched 2026-11-19 -->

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

