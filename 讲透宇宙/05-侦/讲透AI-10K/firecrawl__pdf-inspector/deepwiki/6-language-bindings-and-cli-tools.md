<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 6 Language Bindings and CLI Tools · fetched 2026-11-19 -->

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

