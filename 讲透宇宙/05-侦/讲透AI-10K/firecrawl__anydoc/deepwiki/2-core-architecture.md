<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/model/inline.rs](src/model/inline.rs)
- [src/model/list.rs](src/model/list.rs)
- [src/model/mod.rs](src/model/mod.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



`anydoc` implements a multi-stage transformation pipeline designed to convert a wide variety of document formats into a unified intermediate model before serializing them to GitHub-Flavored Markdown (GFM). This decoupled architecture allows the engine to support complex document features—like nested tables, style hierarchies, and asset extraction—consistently across formats.

### The Transformation Pipeline

The core logic flows through three distinct phases: **Detection**, **Parsing**, and **Rendering**. While most formats follow this linear path, PDF is a notable exception, bypassing the intermediate model to emit Markdown directly via `pdf-inspector` [src/formats/mod.rs:32-36]().

#### System Data Flow
The following diagram illustrates how bytes are transformed into code entities across the system boundaries.

**Diagram: Parse-to-Render Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        Bytes[""[u8] Bytes""] --> FromBytes[""Format::from_bytes()""]
        Bytes --> FromPath[""Format::from_path()""]
    end

    subgraph "Parser Space (src/formats/)"
        FromBytes -- "Format" --> Parse[""formats::parse()""]
        Parse --> Docx[""docx::parse()""]
        Parse --> Doc[""doc::parse()""]
        Parse --> Sheet[""sheet::parse()""]
        Parse --> Other[""...""]
    end

    subgraph "Model Space (src/model/)"
        Docx & Doc & Sheet & Other --> Document[""struct Document""]
    end

    subgraph "Render Space (src/render/)"
        Document --> ToMarkdown[""document_to_markdown()""]
        ToMarkdown --> Markdown[""String (GFM)""]
    end

    subgraph "Bypass Path"
        FromBytes -- "Format::Pdf" --> PdfMarkdown[""formats::pdf::to_markdown()""]
        PdfMarkdown --> Markdown
    end
```
**Sources:** [src/lib.rs:115-126](), [src/formats/mod.rs:19-38](), [src/lib.rs:26-58]()

---

### Core Modules

The engine is organized into several functional modules that handle specific concerns of the document lifecycle.

| Module | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `formats` | Entry point for detection and format-specific parsing. | `Format`, `formats::parse()` [src/formats/mod.rs:19]() |
| `model` | The "Source of Truth" representation of a document. | `Document`, `Block`, `Inline` [src/lib.rs:9]() |
| `render` | Serialization of the model into specific output formats. | `document_to_markdown` [src/lib.rs:19]() |
| `package` | Low-level container access (ZIP, OLE, XML). | `ZipPackage`, `quick-xml` [src/lib.rs:13]() |
| `shared` | Cross-format logic like HTML parsing and style resolution. | `HtmlParser`, `StyleChain` [src/lib.rs:15]() |

#### Architectural Integration
The diagram below maps the high-level conceptual stages to the specific Rust modules and internal logic used to process them.

**Diagram: Module Interaction Map**
```mermaid
graph LR
    subgraph "Container Layer"
        Package[""src/package/""]
    end

    subgraph "Logic Layer"
        Formats[""src/formats/""]
        Shared[""src/shared/""]
    end

    subgraph "Representation Layer"
        Model[""src/model/""]
    end

    subgraph "Output Layer"
        Render[""src/render/""]
    end

    Package -- "provides XML/Streams to" --> Formats
    Formats -- "uses utils from" --> Shared
    Formats -- "populates" --> Model
    Model -- "is consumed by" --> Render
```
**Sources:** [src/lib.rs:9-15](), [src/formats/mod.rs:1-13]()

---

### 2.1 Format Detection
The engine identifies files primarily by their content signatures (magic bytes) rather than extensions [src/lib.rs:145](). This is handled by `Format::from_bytes`, which probes for PDF headers, RTF groups, OLE magic numbers, and ZIP package mimetypes [src/lib.rs:67-69](). Extension fallback is reserved for signature-less formats like CSV or when a container is unrecognizable [src/lib.rs:104-109]().

For details, see [Format Detection](#2.1).

**Sources:** [src/lib.rs:60-68](), [src/lib.rs:97-109]()

### 2.2 Document Model
The `Document` struct in `src/model/` serves as the intermediate representation [src/lib.rs:137-139](). It abstracts away format-specific quirks into a tree of elements containing text, links, and images [src/model/inline.rs:1-39](), as well as lists [src/model/list.rs:95-103]() and tables. This model allows the renderer to remain agnostic of the source format while retaining embedded `assets` such as OLE payloads [tests/snapshots.rs:133-143]().

For details, see [Document Model](#2.2).

**Sources:** [src/lib.rs:9](), [src/lib.rs:137-139](), [src/model/inline.rs:1-39](), [src/model/list.rs:95-103](), [tests/snapshots.rs:133-143]()

### 2.3 GFM Renderer
The renderer transforms the `Document` model into GitHub-Flavored Markdown via `document_to_markdown` [src/lib.rs:19](). It handles complex serialization tasks such as pipe-table formatting, heading anchor generation, and proper escaping of Markdown special characters. It also manages the numbering of footnotes and the placement of extracted assets.

For details, see [GFM Renderer](#2.3).

**Sources:** [src/lib.rs:19](), [src/lib.rs:125-126]()

### 2.4 Package and Shared Utilities
Parsing modern office formats requires heavy lifting in container management and XML processing. The `package` module provides secure, limit-aware access to ZIP archives and OLE compound files. The `shared` module contains reusable logic for things like `DrawingML` asset extraction and text normalization that appear across multiple formats (e.g., both `.docx` and `.pptx`).

For details, see [Package and Shared Utilities](#2.4).

**Sources:** [src/lib.rs:13-15]()

### 2.5 Math Conversion (OMML, MathML, TeX)
Mathematical formulas embedded within documents—such as OOXML Math (OMML) or MathML in EPUB and ODT—are translated into standard LaTeX expressions and represented as inline or display math nodes (`Inline::Math`) [src/model/inline.rs:35-36]().

For details, see [Math Conversion (OMML, MathML, TeX)](#2.5).

**Sources:** [src/model/inline.rs:35-36]()

---

