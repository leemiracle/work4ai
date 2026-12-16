<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [python/README.md](python/README.md)
- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



`anydoc` is a high-performance Rust library designed to convert a wide variety of document formats—including Word, PowerPoint, Excel, OpenDocument, RTF, EPUB, CSV, and PDF—into clean, LLM-ready GitHub-Flavored Markdown (GFM). It provides a unified pipeline where disparate formats are parsed into a shared intermediate representation before being serialized to Markdown, ensuring consistent output regardless of the source format [README.md:9-11](), [README.md:149-149]().

The project is built for speed, and provides native bindings for Node.js, Python, and WebAssembly that handle asynchronous execution and thread safety [README.md:9-9]().

### Core Functionality

The library exposes three primary entry points for conversion:
*   `to_markdown`: Reads a file from a path and converts it to a Markdown string [src/lib.rs:101-111]().
*   `to_markdown_bytes`: Converts an in-memory byte buffer to a Markdown string [src/lib.rs:116-127]().
*   `to_document`: Parses a document into the structured `Document` model (unsupported for PDF) [src/lib.rs:134-139]().

For installation, usage examples, and language bindings, see [Getting Started](#1.1).

Sources: [README.md:9-11](), [src/lib.rs:101-139]()

### High-Level Architecture

The system architecture follows a "Parse-Model-Render" flow. Input bytes are first identified by the `Format` detection logic [src/lib.rs:67-69](), then passed to a format-specific parser [src/formats/mod.rs:19-38]() which populates the `model::Document`. Finally, the `render::markdown` module serializes this model into GFM [src/lib.rs:19-19]().

#### System Entity Mapping
The following diagram bridges the high-level conversion process to the specific code entities responsible for each stage.

**Diagram: Conversion Pipeline and Code Entities**
```mermaid
graph LR
    subgraph "Input Space"
        "RawBytes"["[u8]"]
        "FilePath"["Path"]
    end

    subgraph "Detection & Routing"
        "FormatDetect"["Format::from_bytes()"]
        "FormatEnum"["enum Format"]
        "ParseRouter"["formats::parse()"]
    end

    subgraph "Format Parsers (src/formats/)"
        "DocxParser"["docx::parse()"]
        "SheetParser"["sheet::parse()"]
        "OdfParser"["odf::parse()"]
        "PdfBypass"["pdf::to_markdown()"]
    end

    subgraph "Internal Model"
        "DocModel"["struct Document"]
    end

    subgraph "Output Space"
        "GfmRender"["document_to_markdown()"]
        "MarkdownOutput"["String (GFM)"]
    end

    "RawBytes" --> "FormatDetect"
    "FilePath" --> "FormatDetect"
    "FormatDetect" --> "FormatEnum"
    "FormatEnum" --> "ParseRouter"
    
    "ParseRouter" --> "DocxParser"
    "ParseRouter" --> "SheetParser"
    "ParseRouter" --> "OdfParser"
    
    "DocxParser" --> "DocModel"
    "SheetParser" --> "DocModel"
    "OdfParser" --> "DocModel"
    
    "DocModel" --> "GfmRender"
    "GfmRender" --> "MarkdownOutput"
    
    "FormatEnum" -- "Format::Pdf" --> "PdfBypass"
    "PdfBypass" --> "MarkdownOutput"
```
Sources: [src/lib.rs:27-59](), [src/lib.rs:67-69](), [src/lib.rs:116-127](), [src/formats/mod.rs:19-38](), [src/lib.rs:19-19]()

### Supported Formats

`anydoc` supports a broad spectrum of office and digital document formats. It uses content-based detection (magic bytes) to identify files, falling back to file extensions only when necessary (e.g., for CSV files which lack a unique signature) [src/lib.rs:67-95]().

| Category | Formats | Code Reference |
| :--- | :--- | :--- |
| **Word** | `.doc`, `.docx`, `.docm` | `Format::Doc`, `Format::Docx` [src/lib.rs:27-31]() |
| **PowerPoint** | `.ppt`, `.pps`, `.pot`, `.pptx`, etc. | `Format::Ppt`, `Format::Pptx` [src/lib.rs:41-44]() |
| **Excel** | `.xls`, `.xlsx`, `.xlsm`, `.xlsb` | `Format::Excel` [src/lib.rs:49-51]() |
| **OpenDocument** | `.odt`, `.ods`, `.odp` | `Format::Odt`, `Format::Ods`, `Format::Odp` [src/lib.rs:52-55]() |
| **Others** | `.rtf`, `.epub`, `.csv`, `.pdf` | `Format::Rtf`, `Format::Epub`, `Format::Csv`, `Format::Pdf` [src/lib.rs:34-58]() |

*Note: PDF conversion is handled via `pdf-inspector` and bypasses the internal document model to emit Markdown directly [src/lib.rs:34-40](), [src/lib.rs:123-125]().*

For comprehensive details on detection logic and format-specific constraints, see [Supported Formats](#1.2).

Sources: [src/lib.rs:27-95](), [src/lib.rs:123-125]()

### Repository Organization

The codebase is organized into a core Rust library with sub-packages for language bindings [Cargo.toml:1-5]():

*   `src/`: The core Rust implementation [src/lib.rs:9-16]().
    *   `model/`: Definitions for the intermediate document representation (`Block`, `Inline`, `Table`) [src/lib.rs:9-9]().
    *   `formats/`: Format-specific parsers and detection logic [src/lib.rs:12-12]().
    *   `render/`: Serializers that turn the model into GFM [src/lib.rs:14-14]().
    *   `package/`: ZIP and OLE container handling [src/lib.rs:13-13]().
    *   `shared/`: Utilities for text normalization and style resolution [src/lib.rs:15-15]().
*   `node/`: Node.js bindings using `napi-rs` [Cargo.toml:2-2]().
*   `python/`: Python bindings using `PyO3` [Cargo.toml:2-2]().
*   `wasm/`: WebAssembly bindings using `wasm-bindgen` [Cargo.toml:2-2]().
*   `fuzz/`: Fuzz testing targets for various formats [Cargo.toml:4-4]().

**Diagram: Logical Component Hierarchy**
```mermaid
graph TD
    subgraph "Public API (src/lib.rs)"
        "API"["to_markdown_bytes()"]
    end

    subgraph "Core Logic"
        "Detect"["formats::detect"]
        "Model"["model::Document"]
        "Render"["render::markdown"]
    end

    subgraph "Parsers (src/formats/)"
        "OOXML"["docx, pptx, sheet"]
        "Legacy"["doc, ppt, rtf"]
        "ODF"["odf (odt, ods, odp)"]
    end

    subgraph "Infrastructure"
        "Pkg"["package::Package"]
        "Shared"["shared::utils"]
    end

    "API" --> "Detect"
    "API" --> "OOXML"
    "API" --> "Legacy"
    "API" --> "ODF"
    
    "OOXML" --> "Pkg"
    "ODF" --> "Pkg"
    
    "OOXML" --> "Model"
    "Legacy" --> "Model"
    "ODF" --> "Model"
    
    "Model" --> "Render"
    "OOXML" --> "Shared"
```
Sources: [src/lib.rs:9-15](), [src/formats/mod.rs:1-13](), [Cargo.toml:1-5]()

---

