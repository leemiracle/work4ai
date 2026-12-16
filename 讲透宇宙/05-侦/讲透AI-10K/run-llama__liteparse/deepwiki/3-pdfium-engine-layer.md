<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 3 PDFium Engine Layer · fetched 2026-11-19 -->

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

