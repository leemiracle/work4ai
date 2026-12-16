# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/convert.py](bench/convert.py)
- [examples/convert.mjs](examples/convert.mjs)
- [examples/convert.rs](examples/convert.rs)
- [node/README.md](node/README.md)
- [node/cli.js](node/cli.js)
- [node/test.mjs](node/test.mjs)
- [python/README.md](python/README.md)

</details>



The `anydoc` library provides a high-performance pipeline for converting a wide variety of office document formats into clean, structured GitHub-Flavored Markdown (GFM). It is designed for speed (median conversion < 5ms) and consistency across formats by utilizing a shared intermediate document model [README.md:149-154](). This section covers installation, core API functions (`to_markdown`, `to_markdown_bytes`, `to_document`), format detection, the command-line interface (`node/cli.js`), example scripts (`examples/`), and language-specific quick-starts for Rust, Node.js, and Python [README.md:1-134]().

---

## 1. The Three Public API Functions and Data Flow

The codebase exposes three core conversion and inspection entry points across its FFI and native interfaces, mapping high-level user actions into Rust core routines:

1.  `to_markdown`: High-level convenience function that reads a file path from disk, invokes format resolution, parses the contents into an intermediate model, and renders GFM text [README.md:122-123]().
2.  `to_markdown_bytes`: Accepts raw byte slices (`&[u8]` or `Buffer`) and an optional format hint, executing in-memory parsing and serialization [README.md:125-126]().
3.  `to_document`: Stops short of final Markdown rendering, producing the structured intermediate `Document` model complete with embedded assets (images, binary objects) [README.md:131-132]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Disk["Convert Disk File to Markdown"]
        NL_Mem["Convert In-Memory Bytes"]
        NL_Model["Inspect Document Model & Assets"]
    end

    subgraph "Code Entity Space (Rust Core API)"
        Fn_ToMarkdown["anydoc::to_markdown()"]
        Fn_ToMarkdownBytes["anydoc::to_markdown_bytes()"]
        Fn_ToDocument["anydoc::to_document()"]
        Fn_Detect["Format::from_bytes() / Format::from_path()"]
        Fn_Parse["formats::parse()"]
        Fn_Render["document_to_markdown()"]
    end

    NL_Disk --> Fn_ToMarkdown
    NL_Mem --> Fn_ToMarkdownBytes
    NL_Model --> Fn_ToDocument

    Fn_ToMarkdown --> Fn_Detect
    Fn_ToMarkdownBytes --> Fn_Detect
    Fn_Detect --> Fn_Parse
    Fn_ToDocument --> Fn_Parse
    Fn_Parse --> Fn_Render
```
Sources: [README.md:122-133](), [examples/convert.rs:61-91]()

---

## 2. Format Detection Mechanism

`anydoc` prioritizes content-based signature detection over file extensions to maintain robustness against mislabeled files [README.md:153-153]().

*   **Signature Detection**: `Format::from_bytes` (Rust) or `format_from_bytes` (Bindings) inspects the byte stream for known magic numbers and container structures, such as the PDF header (`%PDF-`), RTF open group (`{\rtf`), OLE compound-file signatures, or ZIP package mimetypes (`[Content_Types].xml`) [node/README.md:104-106](), [python/README.md:87-89]().
*   **Extension Fallback**: For signature-less text formats like CSV, or when bytes are ambiguous, `Format::from_path` or `format_from_extension` resolves the format from file extensions [node/README.md:104-106](), [python/README.md:87-89]().
*   **CSV Specifics**: Because CSV files lack internal byte signatures, detection returns `None` unless an extension or explicit format parameter (e.g., `Format::Csv` or `format: 'csv'`) is provided [README.md:56-57](), [node/README.md:106-107]().

Sources: [README.md:53-57](), [node/README.md:104-112](), [python/README.md:87-95]()

---

## 3. Language Quick-Start Snippets

### Rust

Add `anydoc` to your `Cargo.toml` dependencies [README.md:117-119]():
```bash
cargo add anydoc
```

Use the crate directly in synchronous code [README.md:121-133]():
```rust
// From a file path:
let markdown = anydoc::to_markdown("report.docx")?;

// From bytes, with the format detected from the content:
let markdown = anydoc::to_markdown_bytes(&bytes, None)?;

// Or name it, which signature-less formats (CSV) need:
let markdown = anydoc::to_markdown_bytes(&bytes, anydoc::Format::Csv)?;

// Or stop at the document model, which also carries embedded assets:
let document = anydoc::to_document(&bytes, None)?;
```
Sources: [README.md:117-133]()

### Node.js

Install the package via npm [README.md:40-42]():
```bash
npm install @firecrawl/anydoc
```

Import and invoke the async bindings [README.md:44-61]():
```js
import { toDocument, toMarkdown, toMarkdownBytes } from '@firecrawl/anydoc';

// From a file path:
const markdown = await toMarkdown('report.docx');

// From bytes, with the format detected from the content:
const fromBytes = await toMarkdownBytes(bytes);

// Or name it, which signature-less formats (CSV) need:
const fromCsv = await toMarkdownBytes(bytes, 'csv');

// Or stop at the document model, which also carries embedded assets:
const document = await toDocument(bytes);
```
Sources: [README.md:40-61](), [node/README.md:43-56]()

### Python

Install the package via pip [README.md:67-69]():
```bash
pip install firecrawl-anydoc
```

Import `anydoc` and execute conversions [README.md:71-88]():
```python
import anydoc

# From a file path:
markdown = anydoc.to_markdown("report.docx")

# From bytes, with the format detected from the content:
markdown = anydoc.to_markdown_bytes(data)

# Or name it, which signature-less formats (CSV) need:
markdown = anydoc.to_markdown_bytes(data, "csv")

# Or stop at the document model, which also carries embedded assets:
document = anydoc.to_document(data)
```
Sources: [README.md:67-88](), [python/README.md:31-45]()

---

## 4. The CLI (`node/cli.js`) and Example Scripts

### Node CLI (`node/cli.js`)

The Node package includes a command-line interface script (`node/cli.js`) executed via `npx @firecrawl/anydoc` or globally installed binaries [README.md:27-36](), [node/cli.js:1-2](). It parses argument flags and routes streams accordingly:

```bash
npx @firecrawl/anydoc report.docx               # Markdown to stdout
npx @firecrawl/anydoc slides.pptx -o slides.md  # or to a file
npx @firecrawl/anydoc - --format csv < data.csv # read stdin
npx @firecrawl/anydoc scan.pdf --ocr hosted     # scanned pages via Firecrawl Parse
```
Sources: [README.md:27-34](), [node/cli.js:8-55]()

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_Run["Execute CLI Command"]
    end

    subgraph "Code Entity Space (node/cli.js)"
        ParseArgs["parseArgs(argv)"]
        ReadStdin["readStdin()"]
        FormatRes["formatFromExtension()"]
        ToMarkdown["toMarkdown() / toMarkdownBytes()"]
        WriteOut["process.stdout.write() / writeFile()"]
    end

    CLI_Run --> ParseArgs
    ParseArgs --> ReadStdin
    ParseArgs --> FormatRes
    FormatRes --> ToMarkdown
    ReadStdin --> ToMarkdown
    ToMarkdown --> WriteOut
```
Sources: [node/cli.js:69-202]()

The CLI uses strict exit codes to communicate status [node/cli.js:43-48]():
*   `0`: Success [node/cli.js:44-44]()
*   `1`: Conversion or I/O failure [node/cli.js:45-45]()
*   `2`: Usage error (unknown option, missing input) [node/cli.js:46-46]()
*   `3`: PDF pages require OCR (maps from `needsOcr`) [node/cli.js:47-47]()

### Example Scripts (`examples/`)

The repository includes standalone example runners in `examples/` that demonstrate CLI argument parsing, timing, asset extraction, and error handling in both Rust (`examples/convert.rs`) and Node.js (`examples/convert.mjs`) [examples/convert.rs:1-109](), [examples/convert.mjs:1-88]().

For instance, `examples/convert.rs` reads input files, times the conversion loop, writes Markdown outputs, and iterates through `document.assets` to dump extracted binary objects to disk [examples/convert.rs:61-103]().

Sources: [examples/convert.rs:1-109](), [examples/convert.mjs:1-88]()

---

## 5. Summary of Public APIs

| Function | Input Type | Output Type | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `to_markdown` | File Path (`&str` / `Path` / `string`) | `String` | Simplest disk-to-text conversion. |
| `to_markdown_bytes` | Raw Bytes (`&[u8]` / `Buffer`) + Optional Format | `String` | Best for in-memory buffers and streams. |
| `to_document` | Raw Bytes + Optional Format | `Document` Model | Required for asset, image, and metadata extraction. |
| `format_from_bytes` | Raw Bytes | `Format` / `string` / `null` | Content-based format identification. |

Sources: [README.md:45-61](), [README.md:122-133](), [node/README.md:43-56](), [python/README.md:31-45]()

---

# Page: Supported Formats

# Supported Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [src/formats/detect.rs](src/formats/detect.rs)
- [src/formats/doc/lists.rs](src/formats/doc/lists.rs)
- [src/formats/doc/sprm.rs](src/formats/doc/sprm.rs)
- [src/formats/epub/mod.rs](src/formats/epub/mod.rs)
- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/package/path.rs](src/package/path.rs)
- [src/render/markdown/anchors.rs](src/render/markdown/anchors.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



This page provides a technical reference for all input formats supported by `anydoc`. It details the detection mechanisms used to identify files, the mapping of extensions to internal formats, and specific implementation nuances for various document types.

Sources: [src/lib.rs:1-145](), [src/formats/detect.rs:1-137]()

---

## Supported Formats Reference

`anydoc` supports a wide range of document, presentation, and spreadsheet formats. While many formats share parsers (e.g., `.docx` and `.docm`), they are grouped into logical `Format` variants [src/lib.rs:26-59]().

| Format Variant | Common Extensions | Detection Mechanism | Parser Implementation |
| :--- | :--- | :--- | :--- |
| `Doc` | `.doc` | OLE Magic + `WordDocument` stream | `src/formats/doc/` |
| `Docx` | `.docx`, `.docm` | ZIP + OPC Content Types | `src/formats/docx/` |
| `Odt` | `.odt` | ZIP + `mimetype` part | `src/formats/odf/` |
| `Pdf` | `.pdf` | `%PDF-` header (first 1024 bytes) | `pdf-inspector` (External) |
| `Ppt` | `.ppt`, `.pps`, `.pot` | OLE Magic + `PowerPoint Document` | `src/formats/ppt/` |
| `Pptx` | `.pptx`, `.pptm`, `.ppsx`, `.ppsm` | ZIP + OPC Content Types | `src/formats/pptx/` |
| `Rtf` | `.rtf` | `{\rtf` signature | `src/formats/rtf/` |
| `Epub` | `.epub` | ZIP + `mimetype` part | `src/formats/epub/` |
| `Excel` | `.xlsx`, `.xls`, `.xlsb`, `.xlsm` | ZIP/OLE + calamine detection | `src/formats/sheet/` |
| `Ods` | `.ods` | ZIP + `mimetype` part | `src/formats/odf/` |
| `Odp` | `.odp` | ZIP + `mimetype` part | `src/formats/odf/` |
| `Csv` | `.csv` | **Extension Fallback Only** | `src/formats/csv/` |

Sources: [src/lib.rs:26-59](), [src/lib.rs:73-89](), [src/formats/detect.rs:34-48](), [src/formats/mod.rs:19-38]()

---

## Detection Mechanism

`anydoc` implements a multi-tiered detection strategy in `src/formats/detect.rs` to ensure robust identification even when file extensions are missing or incorrect.

### 1. Magic Bytes (Signatures)
The first 1024 bytes of a file are inspected for well-known signatures:
*   **RTF:** Checks if the file `starts_with(b"{\\rtf")` [src/formats/detect.rs:35-37]().
*   **OLE (Legacy Binary):** Checks for the OLE2 magic bytes `[0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]` [src/formats/detect.rs:38-40]().
*   **ZIP (Modern Packages):** Checks for the local file header `PK\x03\x04` [src/formats/detect.rs:41-43]().
*   **PDF:** Searches for `%PDF-` within the first 1024 bytes using a sliding window [src/formats/detect.rs:44-46]().

### 2. Deep Container Inspection
If a container format (ZIP or OLE) is detected, `anydoc` probes the internal structure:
*   **OLE Probing:** Iterates through the root storage streams. Presence of `WordDocument` indicates `Format::Doc`, `PowerPoint Document` indicates `Format::Ppt`, and `Workbook` or `Book` indicates `Format::Excel` [src/formats/detect.rs:53-72]().
*   **ZIP Probing:** 
    *   **Mimetype:** Checks the `mimetype` part (used by ODF and EPUB) [src/formats/detect.rs:78-81]().
    *   **OPC (Open Packaging Conventions):** Resolves the `officeDocument` relationship in `_rels/.rels` and checks the `[Content_Types].xml` for the main part's media type [src/formats/detect.rs:83-94]().
    *   **Root Element Authority:** If content types are generic, it inspects the main part's root XML element (e.g., `w:document`) [src/formats/detect.rs:98-102]().
    *   **Structure Fallback:** If relationships are missing, it checks for conventional paths like `word/document.xml` or `xl/workbook.bin` [src/formats/detect.rs:109-118]().

### 3. Extension Fallback
For signature-less formats like **CSV**, or when content-based detection returns `None`, `anydoc` falls back to the file extension via `Format::from_extension` or `Format::from_path` [src/lib.rs:73-96](), [src/lib.rs:101-111]().

Sources: [src/formats/detect.rs:1-137](), [src/lib.rs:60-96](), [tests/snapshots.rs:81-115]()

---

## Data Flow: Format to Markdown

The following diagram illustrates how an input file moves from raw bytes through detection to the final Markdown output.

### Format Detection and Parsing Pipeline
```mermaid
graph TD
    subgraph "Input Processing"
        A["Bytes"] --> B["Format::from_bytes"]
        B -- "None" --> C["Format::from_path / Extension"]
        B -- "Some(Format)" --> D["resolve_format"]
        C --> D
    end

    subgraph "Code Entity Space"
        D --> E["formats::parse"]
        E --> F["docx::parse"]
        E --> G["sheet::parse"]
        E --> H["rtf::parse"]
        E -- "..." --> I["..."]
        
        J["pdf::to_markdown"]
    end

    D -- "Format::Pdf" --> J
    D -- "Other Formats" --> E
    
    F --> K["model::Document"]
    G --> K
    H --> K
    
    K --> L["render::markdown::document_to_markdown"]
    L --> M["Final GFM Output"]
    J --> M
```
Sources: [src/lib.rs:100-144](), [src/formats/mod.rs:19-38](), [src/render/markdown/mod.rs:1-20]()

---

## Format Specific Caveats

### PDF Direct Conversion
The `Format::Pdf` variant is unique. Unlike other formats that parse into an intermediate `model::Document` structure, PDF conversion via `pdf-inspector` produces Markdown directly [src/lib.rs:34-37]().
*   `to_document` will return `ConvertError::Unsupported` for PDFs [src/formats/mod.rs:34-37]().
*   Scanned pages requiring OCR trigger `ConvertError::NeedsOcr` which includes specific page indices [src/lib.rs:35-37](), [tests/snapshots.rs:119-128]().

### CSV Parsing
CSV files carry no signature and must be named explicitly or detected via extension [src/lib.rs:56-58]().
*   **Delimiter Sniffing:** Trial-parses candidates to determine field consistency.
*   **Encoding Detection:** Detects BOM (UTF-16LE/BE, UTF-8), falling back appropriately if validation fails.
*   **Header Resolution:** Guesses if the first row is a header based on data shape.

### EPUB Handling
EPUBs are parsed by concatenating XHTML chapters in spine order [src/formats/epub/mod.rs:1-2]().
*   **Anchor Scoping:** To prevent ID collisions, anchors are scoped to their chapter path [src/formats/epub/mod.rs:94-96]().
*   **Asset Extraction:** Images and other media are collected into an `AssetSink` and returned in the `Document::assets` field [src/formats/epub/mod.rs:71-104]().

### RTF-in-DOC Heuristic
It is common for RTF files to be mislabeled with a `.doc` extension. The `formats::parse` function includes a specific heuristic: if the format is `Format::Doc` but the bytes start with `{\rtf`, it redirects to the `rtf::parse` frontend [src/formats/mod.rs:28-29]().

Sources: [src/formats/epub/mod.rs:1-105](), [src/formats/mod.rs:28-37](), [tests/snapshots.rs:119-128]()

---

## System Mapping: Formats to Implementation

This diagram bridges the conceptual "Input Formats" to the specific Rust modules and classes that handle them.

### Input to Core Module Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        DOCX["Word (DOCX)"]
        XLSX["Excel (XLSX/XLS/XLSB)"]
        EPUB["E-Books (EPUB)"]
        BINARY["Legacy Office (DOC/PPT)"]
        CSV["Text Tables (CSV)"]
    end

    subgraph "Code Entity Space"
        DOCX --> MOD_DOCX["src/formats/docx/mod.rs"]
        XLSX --> MOD_SHEET["src/formats/sheet/mod.rs"]
        EPUB --> MOD_EPUB["src/formats/epub/mod.rs"]
        BINARY --> MOD_DOC["src/formats/doc/mod.rs"]
        CSV --> MOD_CSV["src/formats/csv.rs"]
        
        MOD_DOCX --> PKG["package::Package"]
        MOD_EPUB --> PKG
        
        MOD_DOC --> CFB["cfb::CompoundFile"]
        MOD_CSV --> CSV_READER["csv::ReaderBuilder"]
    end
```
Sources: [src/formats/mod.rs:1-13](), [src/formats/epub/mod.rs:14-25](), [src/formats/doc/mod.rs:1-10]()

---

# Page: Core Architecture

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

# Page: Format Detection

# Format Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/detect.rs](src/formats/detect.rs)
- [src/formats/doc/lists.rs](src/formats/doc/lists.rs)
- [src/formats/doc/sprm.rs](src/formats/doc/sprm.rs)
- [src/formats/epub/mod.rs](src/formats/epub/mod.rs)
- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/package/path.rs](src/package/path.rs)
- [src/render/markdown/anchors.rs](src/render/markdown/anchors.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



## Purpose and Scope

The `anydoc` format detection subsystem identifies input file types by inspecting byte signatures, magic numbers, and container structures rather than relying on heuristics or document content parsing. This logic is implemented primarily in `src/formats/detect.rs` and exposed through `Format::from_bytes` [src/lib.rs:67-69](). 

Detection is non-failing: unrecognized or signature-less inputs yield `None`, delegating fallback behavior to file extensions or frontend-specific error handlers [src/formats/detect.rs:19-21]().

Sources: [src/formats/detect.rs:1-22](), [src/lib.rs:23-70]()

## Detection Flow

The entry point for content-based detection is `Format::from_bytes`, which invokes `detect::from_bytes` [src/lib.rs:67-69](). The detector checks container signatures in a strict evaluation order:

1. **RTF Signature**: Checks if the byte stream starts with the `{\rtf` open group [src/formats/detect.rs:35-37]().
2. **OLE Compound Files**: Identifies legacy binary formats via the OLE magic number `[0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]` [src/formats/detect.rs:38-40]().
3. **ZIP Packages**: Identifies OPC (DOCX, PPTX, XLSX), ODF (ODT, ODS, ODP), and EPUB packages starting with `PK\x03\x04` [src/formats/detect.rs:41-43]().
4. **PDF Header**: Checks for the `%PDF-` string within the first 1024 bytes [src/formats/detect.rs:44-46]().

### Title: Byte Signature Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["RawFileBytes"]
    end

    subgraph "Code Entity Space: src/formats/detect.rs"
        from_bytes["from_bytes()"]
        detect_ole["detect_ole()"]
        detect_zip["detect_zip()"]
        
        RTF_Sig{"StartsWithRTF"}
        OLE_Sig{"StartsWithOLE"}
        ZIP_Sig{"StartsWithZIP"}
        PDF_Sig{"ContainsPDFHeader"}
    end

    Input --> from_bytes
    from_bytes --> RTF_Sig
    RTF_Sig -- "Yes" --> Format_Rtf["Format::Rtf"]
    RTF_Sig -- "No" --> OLE_Sig
    OLE_Sig -- "Yes" --> detect_ole
    OLE_Sig -- "No" --> ZIP_Sig
    ZIP_Sig -- "Yes" --> detect_zip
    ZIP_Sig -- "No" --> PDF_Sig
    PDF_Sig -- "Yes" --> Format_Pdf["Format::Pdf"]
    PDF_Sig -- "No" --> None["None"]
```
Sources: [src/formats/detect.rs:34-48](), [src/lib.rs:27-59]()

## OLE Compound File Probing

When `detect_ole` encounters the OLE magic number, it uses the `cfb` crate via `cfb::CompoundFile::open` to inspect the root storage for format-mandated streams [src/formats/detect.rs:53-54]().

| Stream Name | Resulting Format | Specification |
| :--- | :--- | :--- |
| `WordDocument` | `Format::Doc` | [MS-DOC] |
| `PowerPoint Document` | `Format::Ppt` | [MS-PPT] |
| `Workbook` or `Book` | `Format::Excel` | [MS-XLS] |

Stream name comparisons are performed case-insensitively to accommodate vendor variations [src/formats/detect.rs:55-66](). If an `EncryptedPackage` stream is present, `detect_ole` returns `None` so that the frontend can subsequently report `ConvertError::Encrypted` [src/formats/detect.rs:50-52]().

Sources: [src/formats/detect.rs:29-30](), [src/formats/detect.rs:53-72]()

## ZIP and OPC Resolution

For ZIP-based containers, `detect_zip` executes a multi-layered identification strategy:

1. **Mimetype Part (ODF/EPUB)**: Checks for a root `mimetype` part and maps its trimmed string content using `mimetype_format` [src/formats/detect.rs:78-81]().
2. **OPC Relationships (OOXML)**: Reads `_rels/.rels` via `read_rels`, locates the `officeDocument` relationship, and resolves its target path [src/formats/detect.rs:85-88]().
3. **Content Type Resolution**: Looks up the target part's content type in `[Content_Types].xml` using `content_type_of` (checking `Override` rules first, then `Default` extension mappings) [src/formats/detect.rs:89-91](), [src/formats/detect.rs:151-164]().
4. **Root Element Authority**: If content types are stale or generic, the detector parses the main part XML and inspects its root element via `root_element_format` [src/formats/detect.rs:95-102]().
5. **Fallback Paths and Manifests**: Falls back to conventional path checks (e.g., `word/document.xml`), ODF `META-INF/manifest.xml` parsing, or `META-INF/container.xml` presence [src/formats/detect.rs:108-135]().

### Title: OPC and ZIP Resolution Logic
```mermaid
graph TD
    subgraph "Code Entity Space: src/formats/detect.rs"
        detect_zip["detect_zip()"]
        opt_part["pkg.optional_part()"]
        read_rels["read_rels()"]
        ct_lookup["content_type_of()"]
        root_elem["root_element_format()"]
        opc_path["opc_format_by_path()"]
        
        MimeExists{"MimetypePart"}
        RelExists{"OfficeDocRel"}
        CTExists{"ContentTypeFound"}
        TreeExists{"MainPartXML"}
    end

    detect_zip --> opt_part
    opt_part --> MimeExists
    MimeExists -- "Yes" --> FormatMime["mimetype_format()"]
    MimeExists -- "No" --> read_rels
    read_rels --> RelExists
    RelExists -- "Yes" --> ct_lookup
    ct_lookup --> CTExists
    CTExists -- "Yes" --> FormatOPC["opc_format()"]
    CTExists -- "No" --> TreeExists
    TreeExists -- "Yes" --> root_elem
    TreeExists -- "No" --> opc_path
    RelExists -- "No" --> PathFallback["ConventionalPaths"]
```
Sources: [src/formats/detect.rs:74-137](), [src/package/path.rs:20-64]()

## Extension Fallback and Mislabeled Formats

Signature-less formats like **CSV** cannot be identified from byte content and return `None` from `from_bytes` [src/formats/detect.rs:18-19](). For these formats, `to_markdown` falls back to `Format::from_extension` or `Format::from_path` [src/lib.rs:101-104]().

`Format::from_extension` performs case-insensitive matching across known extensions (e.g., mapping `.docm` to `Format::Docx` and `.xlsb` to `Format::Excel`) [src/lib.rs:73-89](). Additionally, `src/formats/mod.rs` includes a heuristic for RTF files mislabeled with a `.doc` extension, inspecting the byte stream for `{\rtf` before invoking the binary DOC parser [src/formats/mod.rs:28-31]().

Sources: [src/lib.rs:71-96](), [src/lib.rs:98-111](), [src/formats/mod.rs:19-38]()

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/asset.rs](src/model/asset.rs)
- [src/model/block.rs](src/model/block.rs)
- [src/model/inline.rs](src/model/inline.rs)
- [src/model/link.rs](src/model/link.rs)
- [src/model/list.rs](src/model/list.rs)
- [src/model/mod.rs](src/model/mod.rs)
- [src/model/style.rs](src/model/style.rs)
- [src/model/table.rs](src/model/table.rs)

</details>



The Document Model is the central intermediate representation (IR) within `anydoc`. It serves as the single source of truth that decouples source format parsing from target rendering [src/model/mod.rs:3-6](). Every format parser (e.g., DOCX, RTF, ODF) populates this model, and the Markdown renderer consumes it to produce the final output.

The model is designed to be **information-preserving** and **self-contained**. It resolves complex source-specific logic—such as style inheritance cascades, list numbering, and internal reference mapping—into a flat, fully-resolved structure [src/model/mod.rs:3-6]().

## System Architecture: Model Data Flow

The following diagram illustrates how the `Document` model bridges the gap between raw file formats and the rendered output.

### From Format to Model to Markdown
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        DOCX["Word Document (.docx)"]
        RTF["Rich Text (.rtf)"]
        XLSX["Spreadsheet (.xlsx)"]
    end

    subgraph "Code Entity Space (src/model/)"
        Document["struct Document"]
        Block["enum Block"]
        Inline["enum Inline"]
        Asset["struct Asset"]
        
        Document -->|contains| Block
        Document -->|contains| Asset
        Block -->|contains| Inline
        Block -->|nests| Block
    end

    subgraph "Output Space"
        GFM["GitHub Flavored Markdown"]
    end

    DOCX -->|Parsed by Ctx| Document
    RTF -->|Parsed| Document
    XLSX -->|Calamine| Document
    
    Document -->|Consumed by| Renderer["Markdown Renderer"]
    Renderer --> GFM
```
**Sources:** [src/model/mod.rs:29-38](), [src/model/block.rs:5-36](), [src/model/inline.rs:5-39]()

## The Document Container

The `Document` struct is the root of the model. It aggregates the body content, supplementary notes, and binary assets [src/model/mod.rs:29-38]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `blocks` | `Vec<Block>` | The main body content in reading order. |
| `notes` | `Vec<Note>` | Footnotes and endnotes, referenced by `Inline::NoteRef` [src/model/mod.rs:40-49](). |
| `assets` | `Vec<Asset>` | Binary data (images, etc.) stored to keep the document self-contained [src/model/asset.rs:8-18](). |

**Sources:** [src/model/mod.rs:29-58](), [src/model/asset.rs:8-18]()

## Block-Level Elements

The `Block` enum represents structural components that occupy their own vertical space [src/model/block.rs:5-36]().

*   **Heading**: Includes a `level` (1-based) and an optional `AnchorId` for internal linking [src/model/block.rs:7-18]().
*   **Paragraph**: A collection of `Inline` elements [src/model/block.rs:20]().
*   **List**: A resolved list structure containing `ListItem`s [src/model/block.rs:21-22]().
*   **Table**: A 2D grid of `CellSlot`s [src/model/block.rs:23-24]().
*   **BlockQuote**: Nests other `Block` elements [src/model/block.rs:25-26]().
*   **CodeBlock**: Contains literal text and an optional language hint [src/model/block.rs:28-33]().
*   **Math**: A displayed LaTeX formula without delimiters [src/model/block.rs:36-37]().
*   **Rule**: A horizontal rule [src/model/block.rs:35]().

**Sources:** [src/model/block.rs:1-38]()

## Inline Elements and Styling

`Inline` elements represent the content within blocks, such as text spans, links, and images [src/model/inline.rs:5-39]().

### Character Styling
Styles are represented by the `Style` struct, which contains boolean flags for common formatting. These are **fully resolved**; the model does not support style inheritance or deltas [src/model/style.rs:1-14]().

```mermaid
classDiagram
    class Style {
        +bool bold
        +bool italic
        +bool strike
        +bool code
    }
    class Inline {
        <<enumeration>>
        Text(String, Style)
        Link(Vec~Inline~, LinkTarget)
        Image(String, ImageSource)
        Anchor(AnchorId)
        NoteRef(String)
        LineBreak
        Math(String)
        Checkbox(bool)
    }
    Inline ..> Style : uses
```
**Sources:** [src/model/style.rs:4-14](), [src/model/inline.rs:5-39]()

## Tables and Grid Resolution

Tables in `anydoc` use a canonical grid system. Every logical position in the grid is occupied by a `CellSlot` [src/model/table.rs:11-19]().

*   **`CellSlot::Origin(Cell)`**: The top-left position of a cell, containing content and span data [src/model/table.rs:34-36]().
*   **`CellSlot::Covered`**: A marker for positions swallowed by a `row_span` or `col_span`, pointing back to the `Origin` [src/model/table.rs:39-44]().

### GridBuilder Invariant
The `GridBuilder` enforces an "exactly-once" invariant: spans register their covered positions, and later placements skip them [src/model/table.rs:111-114](). It also enforces a `MAX_EXPANSION` limit to prevent malicious documents from causing memory exhaustion through massive table spans [src/model/table.rs:172-177]().

**Sources:** [src/model/table.rs:1-177](), [src/package/limits.rs]()

## Lists and Numbering

Lists are resolved by frontends before entering the model. The `List` struct contains the `MarkerKind` and the `start` ordinal [src/model/list.rs:95-103]().

| MarkerKind | Example Output |
| :--- | :--- |
| `Bullet` | `-` |
| `Decimal` | `1.`, `2.` |
| `LowerAlpha` | `a.`, `b.`, `aa.` |
| `LowerRoman` | `i.`, `ii.`, `iv.` |

**Sources:** [src/model/list.rs:4-18](), [src/model/list.rs:129-137]()

## Assets and Links

Binary assets (like images) are stored in `Document::assets` [src/model/mod.rs:37]().
*   **`Asset`**: Contains the raw `bytes`, `media_type` (MIME), and `origin_part` (provenance) [src/model/asset.rs:8-18]().
*   **`LinkTarget`**: Can be `External` (URL), `Relative`, or an `Anchor` (internal ID) [src/model/link.rs:9-17]().
*   **`ImageSource`**: Points to an `AssetId`, an external URL, or is marked `Unavailable` if the data is missing [src/model/link.rs:31-40]().

**Sources:** [src/model/asset.rs:1-18](), [src/model/link.rs:1-40]()

---

# Page: GFM Renderer

# GFM Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/odf/text.rs](src/formats/odf/text.rs)
- [src/render/markdown/escape.rs](src/render/markdown/escape.rs)
- [src/render/markdown/inline.rs](src/render/markdown/inline.rs)
- [src/render/markdown/mod.rs](src/render/markdown/mod.rs)
- [src/render/markdown/table.rs](src/render/markdown/table.rs)
- [src/render/markdown/tests.rs](src/render/markdown/tests.rs)
- [src/shared/html.rs](src/shared/html.rs)

</details>



The GFM (GitHub-Flavored Markdown) Renderer is the final serialization stage of the `anydoc` pipeline, implemented under `src/render/markdown/`. It transforms the intermediate `Document` model into valid, clean, and readable GitHub-Flavored Markdown. The subsystem handles block structures, inline styling, normalization, delimiter pairing, context-sensitive escaping, table formatting, footnote numbering, and anchor generation.

## Serialization Pipeline

The rendering process starts with `document_to_markdown()`, which initializes a shared render context `Ctx` containing footnote numbers and resolved anchors, then serializes document blocks and appends deferred footnote definitions [src/render/markdown/mod.rs:40-68]().

### Core Rendering Logic
1. **Context Initialization**: `document_to_markdown()` invokes `number_notes()` to establish footnote order and `resolve_anchors()` to map anchors, wrapping them in `Ctx` [src/render/markdown/mod.rs:41]().
2. **Block Iteration**: `Document.blocks` are processed sequentially via `render_block()`, filtering out empty outputs [src/render/markdown/mod.rs:42]().
3. **Footnote Appending**: Referenced and valid notes are sorted by their assigned numbers and appended at the document footer using standard `[^num]: body` syntax with indented continuation lines [src/render/markdown/mod.rs:43-68]().
4. **Final Join**: Rendered blocks and footnotes are joined by double newlines [src/render/markdown/mod.rs:69-73]().

### System Entity Mapping: Model to Markdown
The following diagram illustrates how abstract document entities map to code structures in `src/model/` and their corresponding GFM output format.

**Entity Transformation Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Heading["Section Heading"]
        NL_Para["Text Paragraph"]
        NL_Table["Data Grid"]
        NL_List["Ordered/Unordered List"]
    end

    subgraph "CodeEntitySpace"
        M_Block_H["Block::Heading"]
        M_Block_P["Block::Paragraph"]
        M_Block_T["Block::Table"]
        M_Block_L["Block::List"]
        M_Inline["Inline::Text"]
    end

    subgraph "GFMOutputSpace"
        GFM_H["\"# Prefix + Slug\""]
        GFM_P["\"Escaped Plaintext\""]
        GFM_T["\"Pipe-delimited Table\""]
        GFM_L["\"- or 1. Markers\""]
    end

    NL_Heading --> M_Block_H
    NL_Para --> M_Block_P
    NL_Table --> M_Block_T
    NL_List --> M_Block_L

    M_Block_H -- "render_block()" --> GFM_H
    M_Block_P -- "render_block()" --> GFM_P
    M_Block_T -- "render_table()" --> GFM_T
    M_Block_L -- "render_list()" --> GFM_L
    M_Inline -- "render_inlines()" --> GFM_P
```
Sources: [src/render/markdown/mod.rs:160-184](), [src/render/markdown/table.rs:15-74](), [src/render/markdown/inline.rs:87-148]()

---

## Block Rendering

Blocks represent structural subdivisions of a document, such as headings, paragraphs, lists, tables, code blocks, and blockquotes [src/render/markdown/mod.rs:160-184]().

### Tables and Pipe Formatting
Markdown tables are rendered via `render_table()` [src/render/markdown/table.rs:15-74](). Because GFM lacks native cell spanning (`rowspan`/`colspan`), `anydoc` maps merged cells over a canonical grid:
- **Grid Invariant**: The renderer iterates through `Table.grid`. `CellSlot::Covered` slots render as blank cells to maintain row lengths without duplicating columns [src/render/markdown/table.rs:22-36]().
- **Cell Flattening**: `render_cell()` flattens arbitrary block sequences inside a cell into a single line, joining nested lines with `<br>` while discarding outer padding [src/render/markdown/table.rs:87-101]().
- **Header Synthesis**: GFM tables require a delimiter row (`| --- |`). If a table lacks an explicit header row (`header_rows == 0`), an empty header row is synthesized above the data separator [src/render/markdown/table.rs:59-68]().

### List Handling
Lists are formatted via `render_list()`, supporting both bulleted and ordered formats:
- **Markers**: `MarkerKind` generates standard list identifiers (e.g., `-`, `1.`), while items with explicit `marker_label` fields (such as letters or roman numerals) use sanitized custom labels [src/render/markdown/table.rs:126-138]().
- **Nesting**: Sub-blocks inside list items are indented to preserve hierarchy.

Sources: [src/render/markdown/table.rs:15-74](), [src/render/markdown/table.rs:87-182](), [src/render/markdown/mod.rs:160-184]()

---

## Inline Rendering and Escaping

Inline runs handle text styling, links, images, anchors, footnotes, math spans, and line breaks.

### Normalization
Before rendering inline collections, `normalize()` performs single-pass optimization [src/render/markdown/inline.rs:29-85]():
- Drops empty inline runs and whitespace-only styled runs [src/render/markdown/inline.rs:34-37]().
- Merges adjacent runs sharing identical formatting styles [src/render/markdown/inline.rs:38-43]().
- Bridges styled runs split only by whitespace (e.g., `**a** **b**` becomes `**a b**`) [src/render/markdown/inline.rs:45-61]().

### Context-Sensitive Escaping
`escape_text()` minimizes unnecessary backslash escaping by analyzing character contexts and potential GFM syntax interpretation [src/render/markdown/escape.rs:141-240]():
- **Paired Syntax**: Delimiters like `*`, `_`, `~`, `` ` ``, and `$` are escaped only if a valid closing partner exists within the line or run [src/render/markdown/escape.rs:183-195]().
- **Intraword Underscores**: Underscores flanked by alphanumeric characters on both sides are left unescaped to prevent breaking `snake_case` identifiers [src/render/markdown/escape.rs:127-138]().
- **Line-Start Triggers**: Characters that trigger block-level parsing (such as `-`, `1.`, or `#`) are escaped only when positioned at the beginning of an output line [src/render/markdown/escape.rs:196-206]().

Sources: [src/render/markdown/inline.rs:29-85](), [src/render/markdown/escape.rs:141-240]()

---

## Delimiter Pairing and Backtick Fence Logic

To ensure correct Markdown syntax generation across run boundaries, the renderer tracks active delimiters and calculates code span fences.

### Delimiter Pairing Across Seams
The `Delims` structure tracks active pairable characters (`*`, `_`, `~`, `` ` ``, `]`, `$`) across inline run seams [src/render/markdown/escape.rs:38-85](). When an inline run terminates, trailing delimiter sets are analyzed to determine if a delimiter in the current run can pair with a matching character in subsequent adjacent runs [src/render/markdown/inline.rs:93-114]().

### Backtick Fence Calculation
For code spans and code blocks, `backtick_fence()` determines the minimal number of backticks required for the enclosing fence [src/render/markdown/escape.rs:277-300]():
- Scans the content for consecutive backtick runs, computing the maximum run length `n`.
- Returns a fence string consisting of `n + 1` backticks.
- Adds padding spaces if the content starts or ends with a backtick character.

Sources: [src/render/markdown/escape.rs:38-85](), [src/render/markdown/escape.rs:277-300](), [src/render/markdown/inline.rs:92-118]()

---

## Anchor and Link Resolution

Internal references and document navigation are coordinated through anchor resolution and mapping.

### Anchor Resolution Flow
```mermaid
sequenceDiagram
    participant D as Document
    participant AM as AnchorMap (anchors.rs)
    participant R as Renderer (mod.rs)

    D->>AM: resolve_anchors(doc)
    Note over AM: Pass 1: Headings claim GFM slugs via slugify()
    Note over AM: Pass 2: Inline anchors get sanitized HTML IDs
    AM-->>R: Ctx { anchors }
    R->>R: render_inlines()
    alt LinkTarget::Anchor(id)
        R->>AM: anchors.fragment(id)
        AM-->>R: #slug or #html-id
    end
```
Sources: [src/render/markdown/anchors.rs:37-79](), [src/render/markdown/inline.rs:158-161]()

### Slug Generation and HTML Anchors
- **Heading Slugs**: `slugify()` converts heading text into lowercased, hyphen-separated GFM-compatible anchor identifiers [src/render/markdown/anchors.rs:163-178]().
- **Inline Anchors**: Non-heading anchor targets emit explicit HTML anchor tags `<a id="html_id"></a>`, which are generated only when validated by the `AnchorMap` [src/render/markdown/inline.rs:127-131]().

Sources: [src/render/markdown/anchors.rs:1-180](), [src/render/markdown/inline.rs:127-131](), [src/render/markdown/mod.rs:35-42]()

---

# Page: Package and Shared Utilities

# Package and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [src/formats/csv.rs](src/formats/csv.rs)
- [src/formats/odf/mod.rs](src/formats/odf/mod.rs)
- [src/formats/sheet/controls.rs](src/formats/sheet/controls.rs)
- [src/package/archive.rs](src/package/archive.rs)
- [src/package/xml.rs](src/package/xml.rs)
- [src/shared/blockstyle.rs](src/shared/blockstyle.rs)
- [src/shared/drawingml.rs](src/shared/drawingml.rs)
- [src/shared/header.rs](src/shared/header.rs)
- [src/shared/list.rs](src/shared/list.rs)
- [src/shared/mod.rs](src/shared/mod.rs)
- [src/shared/officeart.rs](src/shared/officeart.rs)
- [tests/header_collision.rs](tests/header_collision.rs)

</details>



This module provides the foundational infrastructure for accessing document containers and shared logic for processing text, styles, assets, headers, tables, and complex objects (like charts or drawings) across multiple file formats.

## 1. Package Module (`src/package/`)

The `package` module handles low-level access to document archives, primarily ZIP-based Open Packaging Convention (OPC) containers used by OOXML (DOCX, PPTX, XLSX), ODF (ODT, ODS, ODP), and EPUB.

### 1.1 Archive Access and Resource Limits
The `Package` struct provides cached, limit-aware access to archive entries. It prevents "ZIP bomb" attacks and excessive memory consumption by enforcing strict decompression caps.

- **Decompression Limits**: Access is governed by `MAX_ENTRY_BYTES` (per-file cap), `MAX_TOTAL_BYTES` (global archive budget), and `MAX_ENTRY_COUNT` [src/package/archive.rs:26-31]().
- **Caching**: Parts are stored in a `HashMap<String, Rc<[u8]>>`. Repeated references to the same part (e.g., a shared image) are served from the cache, charging the decompression budget only once [src/package/archive.rs:14-20](). Buffers are shared via `Rc`, so cache hits never copy bytes [src/package/archive.rs:17-18]().
- **Recovery Policy**: `optional_part` and `optional_xml_part` log warnings for corrupt or missing non-essential components while allowing conversion to proceed, whereas `required_part` triggers a fatal `ConvertError` [src/package/archive.rs:98-131]().
- **OLE Probing**: If a ZIP-open fails on OOXML input, `probe_ole` checks for OLE compound file magic bytes to detect encrypted packages or mislabeled legacy binary formats [src/package/archive.rs:144-158]().

Sources: [src/package/archive.rs:11-33](), [src/package/archive.rs:39-90](), [src/package/archive.rs:98-158]()

### 1.2 OPC Relationships and Path Resolution
Open Packaging Convention (OPC) documents use `.rels` files to define connections between parts.

- **Relationship Discovery**: The relationship parser processes relationship XML into collections of `Relationship` entries, each containing an identifier, type, and target [src/formats/sheet/controls.rs:47-54]().
- **Path Resolution**: Target paths in relationships are often relative. The `src/package/path.rs` utility resolves these against a base part path to find the absolute location within the ZIP [src/formats/sheet/controls.rs:51-53]().

Sources: [src/formats/sheet/controls.rs:43-63]()

### 1.3 XML Parsing
Anydoc uses a custom namespace-aware DOM built on `quick-xml`.

- **Namespace Awareness**: The `Element` struct provides methods like `is(ns, local)`, `find(ns, local)`, and `attr(ns, local)` to navigate XML while respecting document namespaces [src/package/xml.rs:77-80](), [src/package/xml.rs:88-90]().
- **Leniency**: `Element::attr` allows a fallback to unqualified attributes for the same vocabulary, as producers often vary in their strictness [src/package/xml.rs:82-90]().
- **Memory Safety**: The parser enforces depth and node caps defined in `src/package/limits.rs` to prevent recursion-based resource exhaustion [src/package/xml.rs:4-7]().

Sources: [src/package/xml.rs:1-80](), [src/package/xml.rs:82-120]()

## 2. Shared Utilities (`src/shared/`)

The `shared` module contains cross-format logic for normalizing data and handling complex document structures like DrawingML, VML, nested lists, and header rows [src/shared/mod.rs:1-22]().

### 2.1 Text Normalization and Binary Helpers
Text extracted from various formats often contains layout-only characters or inconsistent whitespace.

- **`clean_text`**: Strips control characters, soft hyphens (`\u{ad}`), and zero-width spaces (`\u{200b}`), while converting non-breaking spaces (`\u{a0}`) to regular spaces [src/formats/csv.rs:14]().
- **`collapse_ws`**: Collapses multiple whitespace characters into a single space [src/formats/sheet/controls.rs:12]().
- **Binary Utilities**: `src/shared/binary.rs` provides endian-aware binary decoding primitives for legacy binary format streams.

Sources: [src/formats/csv.rs:14](), [src/formats/sheet/controls.rs:12](), [src/shared/binary.rs:1-10]()

### 2.2 List and Numbering Assembly
Lists are often stored as flat sequences of paragraphs with metadata. `src/shared/list.rs` provides the `flush_list` logic used to group these into hierarchical `Block::List` structures.

- **`ListKey`**: Identity of a list at a specific level, combining a stable instance ID (like DOCX `numId`) and a `MarkerKind` [src/shared/list.rs:14-20]().
- **Nesting Resolution**: `build_lists` folds a flat run of `ListEntry` items into nested structures, splitting runs if the identity changes or if an ordered sequence is non-contiguous (a restart) [src/shared/list.rs:48-74]().

Sources: [src/shared/list.rs:1-44](), [src/shared/list.rs:48-114]()

### 2.3 Header Row Detection
For grids whose format designates no explicit header row (such as CSV and spreadsheets), `src/shared/header.rs` dynamically evaluates whether the first row acts as a column label [src/shared/header.rs:1-8]().

- **Type Consistency**: The header resolution algorithm inspects the distribution of column types (numbers, dates, booleans vs text) across a sample of body rows (`SAMPLE_ROWS`) [src/shared/header.rs:10-21]().
- **Collision Protection**: Ensures that body cells repeating a column's label text do not falsely invalidate a valid header row [src/shared/header.rs:96-140]().

Sources: [src/shared/header.rs:1-146]()

### 2.4 DrawingML, VML, and OfficeArt
Rich objects shared across Office formats are handled in specialized shared modules.

- **DrawingML**: `src/shared/drawingml.rs` extracts text from charts (titles, axis titles, and cached data series) and SmartArt diagrams [src/shared/drawingml.rs:9-12](), [src/shared/drawingml.rs:73-75]().
- **VML Checkboxes**: `src/shared/sheet/controls.rs` parses legacy VML drawing parts to extract form control checkboxes and their captions, anchoring them to specific grid cells [src/formats/sheet/controls.rs:43-63]().
- **OfficeArt (MS-ODRAW)**: `src/shared/officeart.rs` handles blip (image) extraction for legacy binary formats (DOC/PPT), including support for deflate-compressed metafiles (EMF/WMF) [src/shared/officeart.rs:32-72]().

Sources: [src/shared/drawingml.rs:1-103](), [src/formats/sheet/controls.rs:43-98](), [src/shared/officeart.rs:1-132]()

## 3. Implementation Diagrams

### 3.1 Archive Part Loading and XML Parsing Flow
This diagram shows how the system moves from a raw byte stream to a structured XML element while enforcing safety limits.

Title: "Archive Part Loading and XML Parsing"
```mermaid
graph TD
    subgraph "Archive_Space [src/package/archive.rs]"
        BYTES["&[u8] Raw Bytes"] --> OPEN["Package::open"]
        OPEN --> ZIP["zip::ZipArchive"]
        ZIP --> PART["Package::part"]
        
        subgraph "Safety_Checks"
            PART --> LIMIT_E["MAX_ENTRY_BYTES"]
            PART --> LIMIT_T["MAX_TOTAL_BYTES"]
        end
        
        PART --> CACHE{"In Cache?"}
        CACHE -- "Yes" --> RC["Rc<[u8]>"]
        CACHE -- "No" --> DECOMP["Decompress & Charge Budget"]
        DECOMP --> RC
    end

    subgraph "XML_Space [src/package/xml.rs]"
        RC --> PARSE["parse_xml"]
        PARSE --> TREE["Element"]
    end

    TREE --> FORMATS["Format Parsers"]
```
Sources: [src/package/archive.rs:11-20](), [src/package/archive.rs:39-90](), [src/package/archive.rs:119-131]()

### 3.2 List Assembly Data Flow
This diagram associates specific code entities involved in transforming flat paragraphs into nested list blocks.

Title: "List Assembly Entity Mapping"
```mermaid
graph LR
    subgraph "Input_Entities [src/shared/list.rs]"
        LE["ListEntry"]
        LK["ListKey"]
        LE --> |contains| LK
    end

    subgraph "Processing_Logic [src/shared/list.rs]"
        BUILD["build_lists"]
        FLUSH["flush_list"]
        FLUSH --> BUILD
        BUILD --> SPLIT{"Identity Change or Restart?"}
    end

    subgraph "Output_Model [src/model/mod.rs]"
        BLIST["Block"]
        LITEM["ListItem"]
        BLIST --> |contains| LITEM
    end

    LE --> FLUSH
    SPLIT -- "Yes" --> NEW_LIST["New Block::List"]
    SPLIT -- "No" --> ADD_ITEM["Add to ListItem"]
    NEW_LIST --> BLIST
    ADD_ITEM --> LITEM
```
Sources: [src/shared/list.rs:14-34](), [src/shared/list.rs:38-43](), [src/shared/list.rs:48-85]()

## 4. Summary of Key Shared Functions

| Function | File Path | Purpose |
| :--- | :--- | :--- |
| `Package::open` | `src/package/archive.rs` | Initializes ZIP archive with entry count limits [src/package/archive.rs:23-33](). |
| `Package::part` | `src/package/archive.rs` | Fetches de-duplicated bytes from archive with budget tracking [src/package/archive.rs:39-44](). |
| `clean_text` | `src/shared/text.rs` | Normalizes text, handles NBSP, and strips layout-only invisibles [src/shared/text.rs:7-26](). |
| `Element::is` | `src/package/xml.rs` | Namespace-aware element name comparison [src/package/xml.rs:78-80](). |
| `chart_blocks` | `src/shared/drawingml.rs` | Converts DrawingML chart data into Model Tables/Paragraphs [src/shared/drawingml.rs:11-12](). |
| `flush_list` | `src/shared/list.rs` | Assembles flat list paragraphs into hierarchical model structures [src/shared/list.rs:38-43](). |
| `decode_blip` | `src/shared/officeart.rs` | Decodes MS-ODRAW picture records, handling decompression [src/shared/officeart.rs:32-37](). |
| `resolve_header_rows` | `src/shared/header.rs` | Determines table header presence based on column typing [src/shared/header.rs:39-42](). |

Sources: [src/package/archive.rs:23-33](), [src/package/archive.rs:39-44](), [src/package/xml.rs:78-80](), [src/shared/drawingml.rs:11-12](), [src/shared/header.rs:39-42](), [src/shared/list.rs:38-43](), [src/shared/officeart.rs:32-37]()

---

# Page: Math Conversion (OMML, MathML, TeX)

# Math Conversion (OMML, MathML, TeX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/shared/math/mathml.rs](src/shared/math/mathml.rs)
- [src/shared/math/mod.rs](src/shared/math/mod.rs)
- [src/shared/math/omml.rs](src/shared/math/omml.rs)
- [src/shared/math/tests.rs](src/shared/math/tests.rs)
- [src/shared/math/tex.rs](src/shared/math/tex.rs)
- [tests/snapshots/snapshots__docx__handmade-math.docx.snap](tests/snapshots/snapshots__docx__handmade-math.docx.snap)
- [tests/snapshots/snapshots__rtf__handmade-math.rtf.snap](tests/snapshots/snapshots__rtf__handmade-math.rtf.snap)

</details>



## Purpose and Scope

This page provides a deep technical dive into `src/shared/math/`, the subsystem responsible for translating mathematical markup from various document formats into standard LaTeX expressions. The subsystem handles Office Open XML Math (OMML), Presentation MathML, and RTF math destinations, normalizing them via a centralized `Tex` emitter (`src/shared/math/tex.rs`) into intermediate model nodes such as `Inline::Math` and `Block::Math`.

Sources: `[src/shared/math/mod.rs:1-30](), [src/shared/math/omml.rs:1-15]()`

---

## Math Conversion Pipeline

The following diagram bridges the natural language space of document file formats to the code entity space within the codebase, illustrating how incoming XML/RTF structures flow into the math converters and the `Tex` emitter.

```mermaid
graph TD
    InputFormats["Document Formats (docx, pptx, rtf, odt, epub)"] --> FormatParsers["Format Parsers (src/formats/)"]
    FormatParsers --> OmmlModule["OMML Parser (src/shared/math/omml.rs)"]
    FormatParsers --> MathmlModule["MathML Parser (src/shared/math/mathml.rs)"]
    OmmlModule --> OmathToTex["omath_to_tex()"]
    MathmlModule --> MathmlToTex["mathml_to_tex()"]
    OmathToTex --> TexBuffer["Tex Accumulator (src/shared/math/tex.rs)"]
    MathmlToTex --> TexBuffer
    TexBuffer --> DocumentModel["Document Model (src/model/) Inline::Math / Block::Math"]
```

Sources: `[src/shared/math/mod.rs:1-12](), [src/shared/math/omml.rs:9-15](), [src/shared/math/mathml.rs:9-14]()`

---

## OMML Converter (OOXML Math)

The OMML converter (`src/shared/math/omml.rs`) processes Office Math Markup Language elements found in WordprocessingML (`docx`), PresentationML (`pptx`), and RTF math destinations (`rtf`). RTF math destinations mirror OMML element-for-element, where attributes arrive as element text (`{\mtype lin}`) and run text sits directly in the run.

### Key Functions and Data Flow
- `omath_to_tex(omath: &Element) -> String`: Converts a single `m:oMath` element into a LaTeX string without outer delimiters [src/shared/math/omml.rs:9-14]().
- `omath_para_to_tex(para: &Element) -> Vec<String>`: Extracts equations from an `m:oMathPara`, yielding one LaTeX string per `m:oMath` line [src/shared/math/omml.rs:16-25]().
- `run(r: &Element, tex: &Tex, mode: Mode)`: Handles text runs (`m:r`), evaluating font properties (`m:rPr`), normal text overrides (`m:nor`), and function names (`m:fName`) [src/shared/math/omml.rs:171-190]().

OMML structures map directly to LaTeX math commands:
- Fractions (`m:f`) map to `\frac{num}{den}` [src/shared/math/omml.rs:54-54]()
- Superscripts (`m:sSup`) and subscripts (`m:sSub`, `m:sSubSup`) map to `^` and `_` operators [src/shared/math/omml.rs:55-71]()
- Radicals (`m:rad`) map to `\sqrt[deg]{e}` [src/shared/math/omml.rs:79-88]()
- n-ary operators (`m:nary`) map to symbols like `\sum` with lower/upper limits [src/shared/math/omml.rs:90-90]()

Sources: `[src/shared/math/omml.rs:1-118]()`

---

## MathML Converter

The MathML converter (`src/shared/math/mathml.rs`) translates Presentation MathML trees (used in EPUB chapters and OpenDocument formula objects) into LaTeX source.

### Key Functions and Semantics Handling
- `mathml_to_tex(math: &Element) -> String`: Iterates through child nodes of a `math` element to build the LaTeX representation [src/shared/math/mathml.rs:8-13]().
- `mathml_is_display(math: &Element) -> bool`: Checks the `display` attribute of a `math` element to determine if block-level layout is requested (`display="block"`) [src/shared/math/mathml.rs:15-18]().
- **Semantics Annotation Support**: When a `<semantics>` wrapper contains an explicit TeX annotation (`<annotation encoding="application/x-tex">`), it is preferred verbatim over reconverting the presentation tree [src/shared/math/mathml.rs:50-59]().

Token elements (`mi`, `mn`, `mo`, `mtext`, `ms`, `mspace`) and layout schemata (`mfrac`, `msqrt`, `mroot`, `msup`, `msub`, `mtable`) are mapped to corresponding LaTeX constructs.

Sources: `[src/shared/math/mathml.rs:1-100]()`

---

## The TeX Emitter (`src/shared/math/tex.rs`)

The `Tex` struct (`src/shared/math/tex.rs`) acts as an accumulator for LaTeX source generation, handling spacing rules, group delimiters, and symbol substitutions.

### Buffer Management and Control Word Spacing
When appending control words (e.g., `\alpha`, `\left`), LaTeX requires whitespace or delimiters before subsequent alphabetic characters so the parser does not misinterpret the control word name. The `Tex` struct tracks this via `after_macro`:

```mermaid
graph TD
    PushAction["Push String or Macro to Tex"] --> CheckMacro{"after_macro is true AND first char is ascii alphabetic?"}
    CheckMacro -->|Yes| InsertSpace["Insert Space ' ' into Buffer"]
    CheckMacro -->|No| AppendDirect["Append Directly"]
    InsertSpace --> UpdateState["Update out string and set after_macro = ends_with_control_word()"]
    AppendDirect --> UpdateState
```

Sources: `[src/shared/math/tex.rs:5-49]()`

### Font Variants and Escaping
- `push_math_text(&mut self, text: &str)`: Folds styled mathematical alphanumerics back to base letters inside matching font commands (`\mathbf`, `\mathit`, `\mathbb`, etc.) [src/shared/math/tex.rs:85-114]().
- `push_math_char(&mut self, c: char)`: Escapes special LaTeX characters (`{`, `}`, `$`, `%`, `&`, `#`, `_`) and maps Unicode math symbols via `symbol(c)` [src/shared/math/tex.rs:116-139]().
- `push_text_mode(&mut self, text: &str)`: Emits literal text blocks inside formulas via `\text{...}` [src/shared/math/tex.rs:141-160]().

Sources: `[src/shared/math/tex.rs:1-174]()`

---

## Inline vs. Display Spans and Dollar-Sign Escaping

The conversion engine distinguishes between inline math spans (`$ ... $`) and display math blocks (`$$ ... $$`).

### Conversion and Escaping Flow
```mermaid
graph TD
    DocumentContent["Document Content Stream"] --> ParseMathElements["Parse OMML / MathML / RTF Math"]
    ParseMathElements --> ClassifySpan{{"Equation Context"}}
    ClassifySpan -->|Single Line / Inline Context| InlineSpan["Inline::Math -> Wrapped in $...$"]
    ClassifySpan -->|Paragraph / Block Context| DisplaySpan["Block::Math -> Wrapped in $$...$$"]
    DocumentContent --> NormalText["Normal Text Stream"]
    NormalText --> DollarCheck{{"Contains '$' (e.g. $5 or $6)"}}
    DollarCheck -->|Currency / Literal| PassThrough["Preserve Literal Dollar Signs without Math Parsing"]
```

Sources: `[tests/snapshots/snapshots__docx__handmade-math.docx.snap:1-15](), [tests/snapshots/snapshots__rtf__handmade-math.rtf.snap:1-15]()`

---

## Math Fixtures and Snapshots

Regression testing for math conversion relies on handmade fixtures across multiple formats (`docx`, `rtf`, `odt`, `pptx`, `epub`). Snapshots verify that fractions, square roots, summation ranges, greek characters, and normal currency text (e.g., `A price of $5 or $6 is not math.`) are correctly distinguished and rendered.

Sources: `[tests/snapshots/snapshots__docx__handmade-math.docx.snap:1-15](), [tests/snapshots/snapshots__rtf__handmade-math.rtf.snap:1-15]()`

---

# Page: Format Parsers

# Format Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/docx/content.rs](src/formats/docx/content.rs)
- [src/formats/docx/mod.rs](src/formats/docx/mod.rs)
- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/shared/text.rs](src/shared/text.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



The `src/formats/` directory contains the core logic for translating various file formats into the internal `Document` model. Each parser is responsible for handling format-specific idiosyncrasies—such as ZIP package relationships, OLE compound file streams, or complex XML schemas—and mapping them to a unified set of blocks and inlines.

## Overview

All parsing logic is coordinated by the `formats::parse` function [src/formats/mod.rs:19-38](), which dispatches raw bytes to the appropriate module based on the detected `Format`. Most parsers return a `model::Document`, which is then passed to the renderer to produce Markdown.

The following diagram illustrates how the `Format` enum maps to specific parser modules and their primary external dependencies, bridging high-level format categories to concrete codebase entities.

### Parser Mapping and Dependencies
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Word["Word Documents"]
        Slides["Presentations"]
        Sheets["Spreadsheets"]
        EBooks["E-Books"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        F_PARSE["parse() src/formats/mod.rs"]
        
        M_DOCX["docx::parse src/formats/docx/mod.rs"]
        M_PPTX["pptx::parse src/formats/pptx/mod.rs"]
        M_SHEET["sheet::parse src/formats/sheet/mod.rs"]
        M_ODF["odf::parse src/formats/odf/mod.rs"]
        M_LEGACY["doc/ppt::parse src/formats/doc/mod.rs"]
        M_PDF["pdf::to_markdown src/formats/pdf/mod.rs"]
    end

    subgraph "ExternalDependencies"
        D_QUICKXML["quick-xml"]
        D_CALAMINE["calamine"]
        D_CFB["cfb (OLE2)"]
        D_PDFI["pdf-inspector"]
    end

    Word --> F_PARSE
    Slides --> F_PARSE
    Sheets --> F_PARSE
    EBooks --> F_PARSE

    F_PARSE --> M_DOCX
    F_PARSE --> M_PPTX
    F_PARSE --> M_SHEET
    F_PARSE --> M_ODF
    F_PARSE --> M_LEGACY
    F_PARSE --> M_PDF

    M_DOCX --> D_QUICKXML
    M_PPTX --> D_QUICKXML
    M_ODF --> D_QUICKXML
    M_SHEET --> D_CALAMINE
    M_LEGACY --> D_CFB
    M_PDF --> D_PDFI
```
Sources: [src/formats/mod.rs:1-38](), [src/lib.rs:26-59]()

## Parser Families

### OOXML Parsers (DOCX, PPTX, XLSX)
These parsers handle the modern Office Open XML standards. They rely heavily on the `package` module to navigate ZIP-compressed XML files and resolve Open Packaging Convention (OPC) relationships [src/formats/docx/mod.rs:27-37]().
*   **DOCX**: Implements complex style chain resolution via `styles::Styles` and list numbering via `numbering::Counters` [src/formats/docx/mod.rs:41-50]().
*   **PPTX**: Extracts text and assets from slide layouts and shapes.
*   **XLSX/XLSB**: Utilizes the `calamine` crate within `sheet::parse` to iterate through sheets and cells [src/formats/mod.rs:21]().

For details, see [OOXML Parsers (DOCX, PPTX, XLSX)](#3.1).

Sources: [src/formats/docx/mod.rs:20-50](), [src/formats/mod.rs:19-25]()

### Legacy Binary Parsers (DOC, PPT, XLS)
These parsers handle the legacy pre-2007 "97-2003" formats. They operate on the Compound File Binary (CFB) format to navigate internal streams.
*   **DOC/PPT**: Extracts text and basic structure from binary streams [src/formats/mod.rs:30-31]().
*   **RTF Heuristic**: The `parse` function includes a specific check for RTF content mislabeled with a `.doc` extension by checking for the `{\rtf` signature [src/formats/mod.rs:28-29]().

For details, see [Legacy Binary Parsers (DOC, PPT, XLS)](#3.2).

Sources: [src/formats/mod.rs:28-31]()

### OpenDocument and Other Parsers
This group includes standard-based formats and simple text formats.
*   **ODF**: Handles `.odt`, `.ods`, and `.odp` via shared XML-based logic in `odf::parse` [src/formats/mod.rs:24]().
*   **EPUB**: Parses the OEBPS structure and XHTML content [src/formats/mod.rs:26]().
*   **CSV**: Uses the `csv` crate; requires explicit format naming as it carries no signature [src/lib.rs:56-58]().
*   **PDF**: A special case that bypasses the `Document` model entirely, using `pdf-inspector` to generate Markdown directly [src/lib.rs:122-125]().

For details, see [OpenDocument and Other Parsers](#3.3).

Sources: [src/formats/mod.rs:22-27](), [src/lib.rs:56-58](), [src/lib.rs:122-125]()

## The Parsing Pipeline

The `to_document` and `to_markdown_bytes` functions in `src/lib.rs` serve as the entry points for all parsing operations, bridging external API calls to internal module execution paths.

### Conversion Flow
```mermaid
sequenceDiagram
    participant API as "Public API src/lib.rs"
    participant DET as "detect::from_bytes src/formats/detect.rs"
    participant MOD as "formats::parse src/formats/mod.rs"
    participant SPEC as "Format-Specific Parser"
    participant DOC as "model::Document src/model/mod.rs"

    API->>DET: "bytes"
    DET-->>API: "Format"
    API->>MOD: "parse(bytes, Format)"
    MOD->>SPEC: "parse(bytes)"
    SPEC->>DOC: "New(Block/Inline)"
    DOC-->>SPEC: "Document"
    SPEC-->>MOD: "Result<Document, ConvertError>"
    MOD-->>API: "Result<Document, ConvertError>"
```
Sources: [src/lib.rs:115-139](), [src/formats/mod.rs:19-38]()

## Key Implementation Details

| Format | Parser Entry Point | Dependency | Model Mapping |
| :--- | :--- | :--- | :--- |
| **DOCX** | `docx::parse` | `quick-xml` | Full Block/Inline mapping |
| **PPTX** | `pptx::parse` | `quick-xml` | Slide-to-Block mapping |
| **Excel** | `sheet::parse` | `calamine` | Table-centric model |
| **Legacy** | `doc::parse` / `ppt::parse` | `cfb` | Stream extraction |
| **PDF** | `pdf::to_markdown` | `pdf-inspector` | **Direct to Markdown** |
| **CSV** | `csv::parse` | `csv` | Single Table model |

Sources: [src/formats/mod.rs:20-37](), [src/lib.rs:122-125](), [src/formats/docx/content.rs:131-137]()

---

# Page: OOXML Parsers (DOCX, PPTX, XLSX)

# OOXML Parsers (DOCX, PPTX, XLSX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/docx/content.rs](src/formats/docx/content.rs)
- [src/formats/docx/mod.rs](src/formats/docx/mod.rs)
- [src/formats/docx/styles.rs](src/formats/docx/styles.rs)
- [src/formats/odf/styles.rs](src/formats/odf/styles.rs)
- [src/formats/odf/table.rs](src/formats/odf/table.rs)
- [src/formats/pptx/mod.rs](src/formats/pptx/mod.rs)
- [src/formats/rtf/table.rs](src/formats/rtf/table.rs)
- [src/formats/rtf/tables.rs](src/formats/rtf/tables.rs)
- [src/formats/sheet/mod.rs](src/formats/sheet/mod.rs)
- [src/formats/sheet/numfmt.rs](src/formats/sheet/numfmt.rs)
- [src/formats/sheet/xls.rs](src/formats/sheet/xls.rs)
- [src/formats/sheet/xlsb.rs](src/formats/sheet/xlsb.rs)
- [src/formats/sheet/xlsx.rs](src/formats/sheet/xlsx.rs)
- [src/shared/text.rs](src/shared/text.rs)

</details>



The OOXML (Office Open XML) parsers handle modern Microsoft Office formats based on the Open Packaging Convention (OPC). These parsers follow a structured pipeline: extracting parts from a ZIP container, resolving style and numbering models, and walking the XML or binary record trees to populate the `anydoc` intermediate `Document` model.

---

## Core Concepts and Shared Infrastructure

All OOXML parsers utilize a common set of utilities for package navigation, OPC relationship resolution, and resource management via the `src/package/` and `src/shared/` modules.

### The `Ctx` (Context) Object
The `Ctx` struct is the primary vehicle for state management during the parsing of WordprocessingML (`.docx`) and PresentationML (`.pptx`). It encapsulates document-wide dependencies scoped to specific package parts.
*   **`pkg`**: A shared reference to the `Package` container for accessing internal ZIP parts [src/formats/docx/content.rs:40-48]().
*   **`rels`**: The `Relationships` collection specific to the current part being parsed [src/formats/docx/content.rs:40-48]().
*   **`styles` & `numbering`**: Resolved models for property inheritance and list logic [src/formats/docx/content.rs:40-48]().
*   **`counters`**: State tracking for active list item numbering [src/formats/docx/content.rs:40-48]().
*   **`assets`**: An `AssetSink` instance for collecting embedded media and drawings [src/formats/docx/content.rs:40-48]().

### Style Chain Resolution
OOXML formats use a hierarchical style system. The `Styles` model [src/formats/docx/mod.rs:41-42]() parses the `styles.xml` part to resolve property inheritance. Paragraph and character properties cascade from built-in or custom definitions, allowing parsers to determine block containers and heading levels [src/formats/docx/content.rs:200-205]().

### DrawingML and VML Asset Extraction
Assets (images, charts, diagrams) are handled via `AssetSink`. When the parser encounters drawing elements (such as `w:drawing` or `a:blip`), it resolves the relationship ID (`rId`) via the current part's `.rels` file to find the internal path and extracts the raw bytes into the `Document.assets` collection [src/formats/docx/content.rs:68-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["OOXML Package (.docx / .pptx)"]
        Output["Document Model & AssetSink"]
    end

    subgraph "Code Entity Space"
        PkgOpen["Package::open()"]
        ReadRels["read_rels()"]
        StylesParse["styles::Styles::parse_opt()"]
        CtxStruct["content::Ctx"]
        AssetSink["AssetSink::add()"]
    end

    Input --> PkgOpen
    PkgOpen --> ReadRels
    ReadRels --> StylesParse
    StylesParse --> CtxStruct
    CtxStruct --> AssetSink
    AssetSink --> Output
```

**Sources:** [src/formats/docx/mod.rs:1-107](), [src/formats/docx/content.rs:40-85]()

---

## WordprocessingML (DOCX)

The DOCX parser maps the `w:body` of a document into `Block` and `Inline` elements.

### Block and Inline Walking
The `content::parse_blocks` function iterates through the XML hierarchy, handling:
*   **Paragraphs (`w:p`)**: Parsed into `ParaKind` (Heading, ListItem, Styled, or Plain) and pieces of `Inline` runs or nested block attachments [src/formats/docx/content.rs:87-130]().
*   **Tables (`w:tbl`)**: Handled by table parsing functions utilizing `GridBuilder` for merge resolution [src/formats/docx/content.rs:165-168]().
*   **Content Controls (`w:sdt`)**: Recursively parsed to extract nested content [src/formats/docx/content.rs:169-173]().

### Numbering and List Assembly
Lists are not stored as contiguous block structures in OOXML but as individual paragraphs bearing `w:numPr` properties. The `Counters` state tracks indentation levels and sequence indices [src/formats/docx/numbering.rs:17-17](). The parser uses `flush_list` [src/shared/list.rs:16-16]() to group consecutive list-item paragraphs into unified `Block::List` instances in the final document model [src/formats/docx/content.rs:112-122]().

**Sources:** [src/formats/docx/mod.rs:20-107](), [src/formats/docx/content.rs:87-137](), [src/shared/list.rs:16-16]()

---

## PresentationML (PPTX)

The presentation parser extracts slides in `sldIdLst` order, implementing a comprehensive text cascade (slide properties -> slide layout -> slide master placeholder / `txStyles` -> presentation defaults) [src/formats/pptx/mod.rs:1-5](). Speaker notes are included via a fixed policy, rendered as block quotes following each slide's content [src/formats/pptx/mod.rs:1-5]().

**Sources:** [src/formats/pptx/mod.rs:1-107]()

---

## SpreadsheetML (XLSX, XLSB, XLS)

Spreadsheet parsing supports modern XML-based `xlsx`, binary `xlsb`, and legacy OLE-based `xls`. All three containers share a unified grid assembly engine and number format implementation.

### The `xlsb` Binary Record Stream
Unlike XML-based sheets, `.xlsb` files store worksheet data as binary record streams conforming to MS-XLSB specifications [src/formats/sheet/xlsb.rs:1-6](). The reader uses specialized binary helpers (`Records` and `Fields`) to iterate through record types (such as `BRT_ROW_HDR`, `BRT_CELL_REAL`, `BRT_CELL_ST`, `BRT_SST_ITEM`) while enforcing strict resource limits [src/formats/sheet/xlsb.rs:23-44]().

### The Number Format Engine (`numfmt`)
Spreadsheets store raw numeric values alongside format codes (e.g., `#,##0.00`). The `numfmt` engine parses these format strings into structured sections to correctly render numbers, percentages, currencies, and dates [src/formats/sheet/numfmt.rs:1-10]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawBytes["Binary/XML Workbook Data"]
        RenderedCells["Formatted Cell Values"]
    end

    subgraph "Code Entity Space"
        SheetParse["sheet::parse()"]
        ContainerClass["classify()"]
        XlsbParse["xlsb::parse()"]
        RecordsIter["Records::next()"]
        NumFmtParse["NumberFormat::parse()"]
        GridBuild["GridBuilder"]
    end

    RawBytes --> SheetParse
    SheetParse --> ContainerClass
    ContainerClass -->|Binary| XlsbParse
    XlsbParse --> RecordsIter
    RecordsIter --> NumFmtParse
    NumFmtParse --> GridBuild
    GridBuild --> RenderedCells
```

**Sources:** [src/formats/sheet/mod.rs:1-44](), [src/formats/sheet/xlsx.rs:28-99](), [src/formats/sheet/xlsb.rs:45-162](), [src/formats/sheet/numfmt.rs:1-50]()

---

## Shared Table and Text Logic

### GridBuilder Invariants
The `GridBuilder` (shared across DOCX, XLSX, and ODF parsers) ensures that resulting `Table` models form perfect rectangular grids. It enforces:
*   **Expansion Budgets**: Hard limits on slot counts and duplicated text bytes during repeat expansion to prevent resource exhaustion attacks [src/formats/odf/table.rs:102-125]().
*   **Header Resolution**: Automatic detection of header rows based on document markup or formatting metadata [src/shared/header.rs:15-15]().

### Text Normalization
The `clean_text` utility is applied to all extracted text runs across parsers [src/shared/text.rs:7-27](). It normalizes whitespace, strips soft hyphens and control characters, while preserving zero-width joiners (`ZWJ`) and non-joiners (`ZWNJ`) required for complex script shaping [src/shared/text.rs:7-27]().

| Feature | DOCX (WordprocessingML) | PPTX (PresentationML) | XLSX / XLSB (SpreadsheetML) |
| :--- | :--- | :--- | :--- |
| **Main Part** | `word/document.xml` | `ppt/presentation.xml` | `xl/workbook.xml` / `xl/workbook.bin` |
| **Content Model** | Rich blocks (`w:p`, `w:tbl`) | Slide shape tree (`spTree`) | Cells and grid slots |
| **Merge Handling** | `w:gridSpan` / `w:vMerge` | N/A | `mergeCells` range list via `GridBuilder` |
| **Hidden Elements** | Omitted or filtered | Omitted | Hidden sheets and rows are skipped [src/formats/sheet/xlsx.rs:57-59]() |

**Sources:** [src/shared/text.rs:1-27](), [src/formats/odf/table.rs:1-179](), [src/formats/sheet/xlsx.rs:57-59]()

---

# Page: Legacy Binary Parsers (DOC, PPT, XLS)

# Legacy Binary Parsers (DOC, PPT, XLS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/doc/mod.rs](src/formats/doc/mod.rs)
- [src/formats/doc/stsh.rs](src/formats/doc/stsh.rs)
- [src/formats/ppt/mod.rs](src/formats/ppt/mod.rs)
- [src/formats/sheet/xls.rs](src/formats/sheet/xls.rs)
- [src/formats/sheet/xlsb.rs](src/formats/sheet/xlsb.rs)
- [src/formats/sheet/xlsx.rs](src/formats/sheet/xlsx.rs)
- [src/shared/binary.rs](src/shared/binary.rs)
- [tests/snapshots/snapshots__ods__sheet.ods.snap](tests/snapshots/snapshots__ods__sheet.ods.snap)
- [tests/snapshots/snapshots__xls__sheet.xls.snap](tests/snapshots/snapshots__xls__sheet.xls.snap)
- [tests/snapshots/snapshots__xlsb__handmade-sheet.xlsb.snap](tests/snapshots/snapshots__xlsb__handmade-sheet.xlsb.snap)
- [tests/snapshots/snapshots__xlsx__sheet.xlsx.snap](tests/snapshots/snapshots__xlsx__sheet.xlsx.snap)

</details>



This page describes the parsers for legacy Microsoft Office binary formats (versions 97-2003). Unlike modern OOXML formats which are ZIP-based XML packages, these formats utilize the **Compound File Binary (CFB)** format, also known as OLE2. The `anydoc` engine provides specialized in-house parsers for Word (`.doc`), PowerPoint (`.ppt`), and Excel (`.xls`) that navigate these structured binary streams to populate the [Document Model](2.2-Document-Model).

Sources: [src/formats/doc/mod.rs:1-5](), [src/formats/ppt/mod.rs:1-7](), [src/formats/sheet/xls.rs:1-7]()

## Overview of OLE2 / Compound File Binary and Shared Helpers

Legacy Office files are structured as a file system within a file. The `cfb` crate is used to navigate this hierarchy of storages and streams, facilitated by shared binary helper utilities in `src/shared/binary.rs` [src/shared/binary.rs:1-3]()

### Key Components & Helpers
*   **Root Storage**: The entry point of the OLE2 container, opened via `cfb::CompoundFile::open` [src/shared/binary.rs:27-28]().
*   **Streams**: Named byte sequences containing specific data (e.g., `WordDocument`, `PowerPoint Document`, `Workbook`).
*   **`read_ole_stream`**: Reads a named stream while enforcing a hard cap (`limits::MAX_ENTRY_BYTES`) to prevent memory exhaustion from corrupt sector chains [src/shared/binary.rs:24-46]().
*   **Integer Readers**: Little-endian `get_u16` and `get_u32` routines with bounds checking [src/shared/binary.rs:9-17]().

Sources: [src/shared/binary.rs:1-47]()

## Parser Dispatch and Heuristics

The `anydoc` core identifies these formats during the [Format Detection](2.1-Format-Detection) phase. 

### Parser Mapping
| Format | Stream Name(s) | Parser Module |
| :--- | :--- | :--- |
| **DOC** | `WordDocument`, `0Table`/`1Table`, `Data` | `src/formats/doc/` [src/formats/doc/mod.rs:36-48]() |
| **PPT** | `PowerPoint Document`, `Current User`, `Pictures` | `src/formats/ppt/` [src/formats/ppt/mod.rs:31-32]() |
| **XLS** | `Workbook`, `Book` | `src/formats/sheet/xls.rs` [src/formats/sheet/xls.rs:90-103]() |

Sources: [src/formats/doc/mod.rs:36-48](), [src/formats/ppt/mod.rs:31-32](), [src/formats/sheet/xls.rs:90-103]()

## Implementation Details

### Word 97-2003 (.doc)
The DOC parser implements published resolution algorithms for the File Information Block (FIB), Piece Table, and style chains [src/formats/doc/mod.rs:1-5]().

*   **Piece Table**: Text is stored via a piece table (`parse_clx`) mapping character positions (CP) to file character (FC) offsets in the `WordDocument` or `Data` streams, processing `Prm` (Property Modifier) structures [src/formats/doc/mod.rs:59-63]().
*   **Styles (STSH)**: The style sheet (`stsh::parse`) parses `STD` records from the table stream, resolving `istdBase` inheritance chains into effective character (`CHP`) and paragraph (`PAP`) properties [src/formats/doc/stsh.rs:1-3]().
*   **Formatting**: Character (`CHPX`) and Paragraph (`PAPX`) properties are stored in `FKP` (Formatted Disk Page) structures within the table stream [src/formats/doc/mod.rs:76-77]().
*   **Lists**: Legacy numbering and lists are resolved via `PlfLst` and `PlfLfo` tables (`src/formats/doc/lists.rs`) [src/formats/doc/mod.rs:79]().

Sources: [src/formats/doc/mod.rs:1-129](), [src/formats/doc/stsh.rs:1-92]()

### PowerPoint 97-2003 (.ppt)
The PPT parser navigates the `PowerPoint Document` stream using a record-based container architecture [src/formats/ppt/mod.rs:1-7]().

*   **Persist Directory**: Resolves the `UserEditAtom` chain to discover slide containers via the persist object directory [src/formats/ppt/mod.rs:138-176]().
*   **Text Extraction**: Extracts text from `TextHeaderAtom` paired with `TextCharsAtom` (UTF-16) or `TextBytesAtom` (ANSI), applying `StyleTextPropAtom` and master style defaults (`TxMasterStyleAtom`) [src/formats/ppt/mod.rs:2-4]().
*   **Recovery Path**: If the persist directory is corrupt or missing, an explicit fallback scanner processes records in raw stream order [src/formats/ppt/mod.rs:38-46]().
*   **Assets**: Embedded pictures are extracted from the `Pictures` stream via `OfficeArt` BLIP record decoders [src/formats/ppt/mod.rs:57-90]().

Sources: [src/formats/ppt/mod.rs:1-90]()

### Excel Binary Workbooks (.xls)
Excel binary parsing is handled by the in-house BIFF reader in `src/formats/sheet/xls.rs` [src/formats/sheet/xls.rs:1-6]().

*   **BIFF Support**: Targets BIFF8 while gracefully degrading on BIFF5/BIFF7 byte-string record layouts [src/formats/sheet/xls.rs:2-4]().
*   **Stream Navigation**: Opens the `Workbook` or `Book` OLE2 stream case-insensitively and parses global records (`BOF`, `BOUNDSHEET`, `SST`, `FORMAT`, `XF`) [src/formats/sheet/xls.rs:56-61,90-103]().
*   **Grid & Formatting Alignment**: Cell values and number formats utilize the same engine and grid table builders as the SpreadsheetML (`xlsx`) reader, ensuring identical markdown rendering for `.xls` and `.xlsx` files [src/formats/sheet/xls.rs:1-6,55-86]().

Sources: [src/formats/sheet/xls.rs:1-103]()

## Code Entity Space Mapping

The following diagrams illustrate how high-level format concepts map to specific code entities within the codebase.

### Data Flow: OLE2 Container to Document Model
This diagram shows the transition from raw OLE2 bytes to internal document blocks across format modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Legacy Binary File (.doc, .ppt, .xls)"]
    end

    subgraph "Code Entity Space (src/shared/binary.rs)"
        CFB["cfb::CompoundFile::open"]
        ReadStream["read_ole_stream"]
    end

    subgraph "Parser Modules (src/formats/)"
        DOC["doc::parse"]
        PPT["ppt::parse"]
        XLS["sheet::xls::parse"]
        
        STSH["doc::stsh::parse"]
        Extractor["ppt::Extractor"]
    end

    Input --> CFB
    CFB --> DOC
    CFB --> PPT
    CFB --> XLS

    DOC --> ReadStream
    ReadStream -- "WordDocument" --> DOC
    ReadStream -- "Table Stream" --> STSH
    
    PPT --> ReadStream
    ReadStream -- "PowerPoint Document" --> Extractor
    ReadStream -- "Pictures" --> PPT
    
    DOC --> Model["model::Document"]
    PPT --> Model
    XLS --> Model
```
Sources: [src/formats/doc/mod.rs:31-79](), [src/formats/ppt/mod.rs:27-52](), [src/formats/sheet/xls.rs:55-86](), [src/shared/binary.rs:27-47]()

### Logic: DOC Piece Table and Formatting Assembly
This diagram details how the DOC parser constructs blocks from fragmented OLE streams and style sheets.

```mermaid
graph TD
    subgraph "Code Entity Space (src/formats/doc/)"
        Assembler["doc::Assembler"]
        PieceTable["doc::parse_clx"]
        FkpRuns["doc::parse_fkps"]
        StyleSheet["doc::stsh::Stylesheet"]
    end

    PieceTable -->|"Vec<Piece>"| Assembler
    FkpRuns -->|"CHPX / PAPX Runs"| Assembler
    StyleSheet -->|"Resolved Styles"| Assembler
    
    Assembler -->|"build_blocks()"| Blocks["Vec<model::Block>"]
    Blocks --> Document["model::Document"]
```
Sources: [src/formats/doc/mod.rs:104-129](), [src/formats/doc/stsh.rs:50-92]()

## Summary of Key Functions and Utilities

| Function | File | Description |
| :--- | :--- | :--- |
| `read_ole_stream` | [src/shared/binary.rs:27-47]() | Reads named OLE2 streams with `MAX_ENTRY_BYTES` resource limits. |
| `doc::parse` | [src/formats/doc/mod.rs:31-129]() | Orchestrates DOC parsing: FIB, Piece Table, FKPs, and Styles. |
| `stsh::parse` | [src/formats/doc/stsh.rs:50-92]() | Parses the Style Sheet Table (STSH) and resolves inheritance. |
| `ppt::parse` | [src/formats/ppt/mod.rs:27-52]() | Entry point for PPT; handles persist directory and recovery mode. |
| `xls::parse` | [src/formats/sheet/xls.rs:55-86]() | Entry point for binary Excel workbooks via BIFF record streams. |
| `get_u16` / `get_u32` | [src/shared/binary.rs:9-17]() | Checked little-endian integer readers for binary container parsing. |

Sources: [src/formats/doc/mod.rs:1-129](), [src/formats/ppt/mod.rs:1-90](), [src/formats/sheet/xls.rs:1-86](), [src/shared/binary.rs:1-58]()

---

# Page: OpenDocument and Other Parsers

# OpenDocument and Other Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/csv.rs](src/formats/csv.rs)
- [src/formats/detect.rs](src/formats/detect.rs)
- [src/formats/doc/lists.rs](src/formats/doc/lists.rs)
- [src/formats/doc/sprm.rs](src/formats/doc/sprm.rs)
- [src/formats/epub/mod.rs](src/formats/epub/mod.rs)
- [src/formats/odf/mod.rs](src/formats/odf/mod.rs)
- [src/formats/odf/text.rs](src/formats/odf/text.rs)
- [src/formats/pdf.rs](src/formats/pdf.rs)
- [src/formats/rtf/lexer.rs](src/formats/rtf/lexer.rs)
- [src/formats/rtf/mod.rs](src/formats/rtf/mod.rs)
- [src/formats/sheet/controls.rs](src/formats/sheet/controls.rs)
- [src/package/path.rs](src/package/path.rs)
- [src/package/xml.rs](src/package/xml.rs)
- [src/render/markdown/anchors.rs](src/render/markdown/anchors.rs)
- [src/render/markdown/mod.rs](src/render/markdown/mod.rs)
- [src/shared/header.rs](src/shared/header.rs)
- [src/shared/html.rs](src/shared/html.rs)
- [src/shared/mod.rs](src/shared/mod.rs)
- [tests/fixtures/rtf/handmade-cocoa.rtf](tests/fixtures/rtf/handmade-cocoa.rtf)
- [tests/header_collision.rs](tests/header_collision.rs)
- [tests/snapshots/snapshots__rtf__handmade-cocoa.rtf.snap](tests/snapshots/snapshots__rtf__handmade-cocoa.rtf.snap)

</details>



This section covers the implementation details for the OpenDocument Format (ODF) family, legacy Rich Text Format (RTF), EPUB, CSV, and the specialized PDF conversion path. While most of these parsers map directly to the intermediate `Document` model, the PDF parser follows a unique bypass route.

## Parser Dispatch and Data Flow

All parsers are orchestrated by the `parse` function in `src/formats/mod.rs`. This function receives the raw bytes and the detected `Format` enum, then dispatches to the specific module.

### The PDF Bypass
Unlike other formats, PDF does not use the `Document` model. It leverages the `pdf-inspector` library to emit Markdown directly.
*   `to_markdown_bytes` checks for `Format::Pdf` and routes directly to `formats::pdf::to_markdown` [src/lib.rs:115-138]().
*   `to_document` explicitly returns a `ConvertError::Unsupported` for PDFs because no intermediate model is generated [src/formats/mod.rs:19-38]().

### RTF Heuristic
The system includes a specific recovery for RTF files mislabeled with a `.doc` extension, a common occurrence in legacy document corpuses [src/formats/mod.rs:19-38]().

### Code Entity Mapping: Parser Dispatch
The following diagram shows how the top-level API maps to internal parser functions.

"Parser Dispatch Architecture"
```mermaid
graph TD
    subgraph "PublicAPI(src/lib.rs)"
        TO_MD["to_markdown_bytes"]
        TO_DOC["to_document"]
    end

    subgraph "DispatchLogic(src/formats/mod.rs)"
        PARSE_FN["parse(bytes,format)"]
    end

    subgraph "FormatParsers"
        ODF["odf::parse(odt,ods,odp)"]
        RTF["rtf::parse(rtf)"]
        EPUB["epub::parse(epub)"]
        CSV["csv::parse(csv)"]
        PDF["pdf::to_markdown(pdf)"]
    end

    TO_MD -->|Pdf| PDF
    TO_MD -->|Other| TO_DOC
    TO_DOC --> PARSE_FN
    
    PARSE_FN -->|Odt/Ods/Odp| ODF
    PARSE_FN -->|Rtf| RTF
    PARSE_FN -->|Epub| EPUB
    PARSE_FN -->|Csv| CSV
```
Sources: [src/lib.rs:115-138](), [src/formats/mod.rs:19-38]()

---

## OpenDocument Format (ODF)
**Implementation:** `src/formats/odf/`  
**Formats:** `.odt` (Text), `.ods` (Spreadsheet), `.odp` (Presentation)

The ODF parser handles the XML-based OpenDocument standards. It uses a `Ctx` (Context) object to track styles, package access, and numbering state [src/formats/odf/text.rs:20-50]().

*   **Text (ODT):** `parse_container` walks the XML tree, mapping `text:p` and `text:h` elements to `Block::Paragraph` and `Block::Heading` [src/formats/odf/text.rs:52-135](). It uses `StyledRun` to group consecutive paragraphs sharing the same style [src/formats/odf/text.rs:52-60]().
*   **Spreadsheet (ODS):** Processes spreadsheet sheets via `office:spreadsheet` and `table:table` nodes [src/formats/odf/mod.rs:41-44]().
*   **Presentation (ODP):** `parse_presentation` extracts slide pages, walker shapes (`draw:g`, `draw:frame`), collapses title frames into slide headings, and extracts speaker notes as block quotes [src/formats/odf/mod.rs:71-175]().
*   **Lists:** `parse_list` handles ordered and unordered lists, supporting complex ODF features like `text:continue-numbering` and `text:continue-list` (via `xml:id`) [src/formats/odf/text.rs:142-173]().
*   **Tables:** ODF tables are processed by `parse_table` in `src/formats/odf/table.rs` [src/formats/odf/text.rs:130-134]().
*   **Styles:** The `OdfStyles` struct resolves the style hierarchy, including block styles and list level definitions [src/formats/odf/text.rs:20-50]().

Sources: [src/formats/odf/mod.rs:15-175](), [src/formats/odf/text.rs:1-173]()

---

## Rich Text Format (RTF)
**Implementation:** `src/formats/rtf/`  
**Formats:** `.rtf`

The RTF parser uses a position-explicit `Lexer` feeding a state machine [src/formats/rtf/mod.rs:1-36]().

### Lexing and Groups
The `Lexer` identifies `Token::Open` (`{`), `Token::Close` (`}`), `Token::Word` (e.g., `\b`), and `Token::Bin` (for raw binary payloads like images) [src/formats/rtf/lexer.rs:5-21](). Binary payloads are consumed by length to prevent malformed groups from corrupting the state [src/formats/rtf/lexer.rs:100-106]().

### Parser State
The `Parser` maintains a `CharState` stack that tracks formatting (bold, italic, font), table depth (`itap`), and list levels (`ilvl`) [src/formats/rtf/mod.rs:64-103]().

### Key Components
*   **Text Decoding:** `TextDecoder` manages code-page bytes, `\uN` Unicode escapes, and surrogate pairs [src/formats/rtf/mod.rs:177-210]().
*   **Numbering:** The `Counters` struct manages per-instance list counters with restart-on-shallower semantics [src/formats/rtf/mod.rs:118-173]().
*   **Destination Groups:** `destination_groups` extracts content from specific RTF destinations like `\listtable` or `\fonttbl` [src/formats/rtf/lexer.rs:114-151]().

Sources: [src/formats/rtf/mod.rs:25-210](), [src/formats/rtf/lexer.rs:1-151]()

---

## CSV Parser
**Implementation:** `src/formats/csv.rs`  
**Formats:** `.csv`, `.tsv`, `.psv`

The CSV parser handles signature-less plain-text data through sniffing, trial parsing, and header collision safeguards.

### Delimiter Sniffing
`sniff_delimiter` trial-parses the leading records using candidates `,`, `;`, `\t`, and `|` [src/formats/csv.rs:76-111](). It scores them by modal field count consistency and record width [src/formats/csv.rs:88-107]().

### Encoding Detection
The `decode` function detects encoding in the following order [src/formats/csv.rs:51-72]():
1.  **UTF-16 BOM:** `0xFF 0xFE` (LE) or `0xFE 0xFF` (BE).
2.  **UTF-8 BOM:** `0xEF 0xBB 0xBF`.
3.  **UTF-8 Validation:** Via `std::str::from_utf8`.
4.  **Fallback:** `WINDOWS_1252`.

### Header Collision Resolution
CSV and other header-less grid formats use `resolve_header_rows` in `src/shared/header.rs` to determine if the first row labels the columns [src/shared/header.rs:1-46](). It guards against header collisions where a body cell repeats its own column's label [src/shared/header.rs:96-131]() (tested extensively in `tests/header_collision.rs`).

Sources: [src/formats/csv.rs:1-153](), [src/shared/header.rs:1-146](), [tests/header_collision.rs:1-178]()

---

## EPUB Parser
**Implementation:** `src/formats/epub/`  
**Formats:** `.epub`

The EPUB parser concatenates XHTML chapters into a single `Document`.

### Logic Flow
1.  **OPF Discovery:** Locates the Rootfile in `META-INF/container.xml` [src/formats/epub/mod.rs:17-25]().
2.  **Spine Resolution:** Parses the OPF manifest and spine to determine reading order [src/formats/epub/mod.rs:35-69]().
3.  **HTML Conversion:** Iterates through spine paths, using `crate::shared::html::to_blocks` to convert XHTML to the document model [src/formats/epub/mod.rs:74-98]().
4.  **Anchor Scoping:** Internal links are resolved using `ChapterCtx` to ensure fragments map to stable internal `AnchorId`s [src/formats/epub/mod.rs:150-178]().

### CSS Handling
`chapter_stylesheet` extracts linked stylesheets and `<style>` blocks, caching them across chapters to improve performance [src/formats/epub/mod.rs:109-148]().

Sources: [src/formats/epub/mod.rs:14-178]()

---

## Code Entity Mapping: Data Extraction
The following diagram illustrates how different formats map their internal structures to the shared `Document` model.

"Format-to-Model Mapping"
```mermaid
graph LR
    subgraph "SourceEntities"
        RTF_PAR["rtf::Parser\\par"]
        ODF_P["odf::text text:p"]
        CSV_REC["csv::parse Record"]
        EPUB_HTML["epub::parse XHTML"]
    end

    subgraph "CoreModel(src/model/)"
        BLOCK_P["Block::Paragraph"]
        BLOCK_T["Block::Table"]
        INLINE_T["Inline::Text"]
    end

    RTF_PAR --> BLOCK_P
    ODF_P --> BLOCK_P
    CSV_REC --> BLOCK_T
    EPUB_HTML --> BLOCK_P
    
    BLOCK_P --> INLINE_T
    BLOCK_T --> INLINE_T
```
Sources: [src/formats/rtf/mod.rs:11-16](), [src/formats/odf/text.rs:95-105](), [src/formats/csv.rs:37-46](), [src/shared/html.rs:10-18]()

---

## Summary Table of Implementation Details

| Format | Parser Module | Detection | Model Mapping |
| :--- | :--- | :--- | :--- |
| **ODF** | `src/formats/odf/` | `mimetype` part | XML tree walk to `Block` |
| **RTF** | `src/formats/rtf/` | `{\rtf` signature | Lexer state machine to `Block` |
| **EPUB** | `src/formats/epub/` | `mimetype` part | HTML spine to `Block` |
| **CSV** | `src/formats/csv.rs` | Extension fallback | Sniffed delimiter to `Table` |
| **PDF** | `src/formats/pdf.rs` | `%PDF-` signature | **Bypasses model** (direct MD) |

Sources: [src/formats/detect.rs:34-48](), [src/lib.rs:115-138](), [src/formats/mod.rs:19-38]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [node/src/lib.rs](node/src/lib.rs)
- [python/anydoc/_anydoc.pyi](python/anydoc/_anydoc.pyi)
- [python/src/lib.rs](python/src/lib.rs)
- [wasm/src/document.rs](wasm/src/document.rs)
- [wasm/src/typescript.rs](wasm/src/typescript.rs)

</details>



The `anydoc` core is implemented in Rust to provide high-performance, memory-safe document parsing. To make this functionality accessible to the broader ecosystem, `anydoc` provides official bindings for **Node.js**, **Python**, and **WebAssembly**. These bindings use Foreign Function Interface (FFI) and specialized toolchains to bridge the Rust core with target runtimes while maintaining the performance characteristics of the underlying engine [Cargo.toml:1-12]().

### High-Level Architecture

The bindings wrap the core `anydoc` crate and expose three primary conversion functions: `to_markdown`, `to_markdown_bytes`, and `to_document` [python/src/lib.rs:166-196](), [node/src/lib.rs:100-136](). The bindings are designed to be "invisible," ensuring that heavy computation does not block the host language's execution model.

| Feature | Node.js Implementation | Python Implementation | WebAssembly Implementation |
| :--- | :--- | :--- | :--- |
| **FFI Bridge** | `napi-rs` | `PyO3` | `wasm-bindgen` |
| **Concurrency** | `libuv` thread pool | GIL release via `py.detach()` | Single-threaded (Sync) |
| **Distribution** | Pre-built binaries via npm | Wheels via PyPI (Maturin) | npm package (@firecrawl/anydoc-wasm) |
| **Data Transfer** | Native FFI / Serde | Native FFI | `serde-wasm-bindgen` |

### FFI Mapping Overview

The following diagram illustrates how the language-specific wrappers interact with the Rust core entities.

**Binding Translation Layer**
```mermaid
graph LR
    subgraph "Node.js (N-API)"
        N_API["toMarkdown()"]
        N_DOC["Document Object"]
    end

    subgraph "Python (PyO3)"
        P_API["to_markdown()"]
        P_DOC["Document Class"]
    end

    subgraph "Rust Core"
        R_CORE["anydoc::to_markdown"]
        R_MODEL["anydoc::model::Document"]
    end

    N_API -->|"napi::bindgen_prelude::AsyncTask"| R_CORE
    P_API -->|"py.detach()"| R_CORE
    R_MODEL -->|"Serialize"| N_DOC
    R_MODEL -->|"PyClass"| P_DOC
```
Sources: [node/src/lib.rs:101-103](), [python/src/lib.rs:166-168](), [wasm/src/document.rs:9-15]()

---

### Node.js Binding (@firecrawl/anydoc)

The Node.js binding is built using `napi-rs`. It targets modern Node.js environments and provides a fully asynchronous API. By offloading document conversion to the `libuv` thread pool via `AsyncTask`, `anydoc` ensures that the Node.js event loop remains responsive even when processing large documents [node/src/lib.rs:101-136]().

**Key Characteristics:**
- **Async Execution:** Methods return Promises and execute in background threads via the `Task` trait [node/src/lib.rs:188-200]().
- **Error Handling:** Maps Rust `ConvertError` to JavaScript `Error` objects with a specific `code` property (e.g., `'needsOcr'`, `'resourceLimit'`) [node/src/lib.rs:148-180]().
- **Platform Coverage:** Distributed as platform-specific binary packages using the `@napi-rs/cli` toolchain.

For details, see [Node.js Binding (@firecrawl/anydoc)](#4.1).

---

### Python Binding (firecrawl-anydoc)

The Python binding is implemented using `PyO3` and managed via `maturin`. It allows Python developers to import `anydoc` as a native module. A critical feature is the explicit release of the Global Interpreter Lock (GIL) using `py.detach()`, allowing true parallel execution in multi-threaded Python applications [python/src/lib.rs:167-177]().

**Key Characteristics:**
- **GIL Management:** Uses `py.detach(|| ...)` to ensure Rust code runs independently of the Python lock.
- **Exception Hierarchy:** Maps Rust's `ConvertError` to a Python `ConvertError` base class and specific subclasses like `UnsupportedError` and `NeedsOcrError` [python/src/lib.rs:11-65]().
- **Type Stubs:** Provides a `.pyi` file for full IDE autocomplete and static type checking [python/anydoc/_anydoc.pyi:1-107]().

For details, see [Python Binding (firecrawl-anydoc)](#4.2).

---

### WebAssembly Binding (@firecrawl/anydoc-wasm)

The WebAssembly binding uses `wasm-bindgen` and `serde-wasm-bindgen` to enable document conversion directly in the browser or other WASM runtimes. Unlike the other bindings, it does not support PDF conversion (as `pdf-inspector` requires native OS features) but provides full support for Office and OpenDocument formats [wasm/src/typescript.rs:18-33]().

**Key Characteristics:**
- **Serialization:** Uses `serde-wasm-bindgen` to convert the Rust `Document` model into plain JavaScript objects [wasm/src/document.rs:1-15]().
- **TypeScript Sections:** Includes a `typescript_custom_section` to provide accurate type definitions for the serialized JS objects [wasm/src/typescript.rs:10-241]().

For details, see [WebAssembly Binding (@firecrawl/anydoc-wasm)](#4.3).

---

### Data Flow and Entity Mapping

The bindings act as a pass-through for the core logic, ensuring that the same `Document` model is used regardless of the entry point.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Rust)"
        RC["anydoc::to_document"]
        RM["anydoc::model::Document"]
        RE["anydoc::ConvertError"]
    end

    subgraph "Language Bindings"
        JS_M["wasm/src/typescript.rs: interface Document"]
        PY_M["python/anydoc/_anydoc.pyi: class Document"]
        NODE_E["node/src/lib.rs: enum Format"]
    end

    RC --> RM
    RM -.->|"serde / wasm-bindgen"| JS_M
    RM -.->|"PyO3 / pyclass"| PY_M
    RE -->|"Failure::capture"| JS_ERR["JavaScript Error (code)"]
    RE -->|"convert_error"| PY_ERR["anydoc.ConvertError"]
```
Sources: [node/src/lib.rs:16-33](), [python/src/lib.rs:106-139](), [wasm/src/typescript.rs:44-52]()

---

# Page: Node.js Binding (@firecrawl/anydoc)

# Node.js Binding (@firecrawl/anydoc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/releases/v0.2.1.md](.github/releases/v0.2.1.md)
- [.github/releases/v0.2.2.md](.github/releases/v0.2.2.md)
- [node/.gitignore](node/.gitignore)
- [node/Cargo.toml](node/Cargo.toml)
- [node/README.md](node/README.md)
- [node/anydoc.d.ts](node/anydoc.d.ts)
- [node/anydoc.js](node/anydoc.js)
- [node/build.rs](node/build.rs)
- [node/cli.js](node/cli.js)
- [node/dts-header.d.ts](node/dts-header.d.ts)
- [node/index.d.ts](node/index.d.ts)
- [node/index.js](node/index.js)
- [node/package-lock.json](node/package-lock.json)
- [node/package.json](node/package.json)
- [node/src/document.rs](node/src/document.rs)
- [node/test.mjs](node/test.mjs)
- [python/src/document.rs](python/src/document.rs)
- [skills/convert-documents-to-markdown/SKILL.md](skills/convert-documents-to-markdown/SKILL.md)

</details>



The `@firecrawl/anydoc` package provides high-performance Node.js bindings for the `anydoc` Rust library, allowing developers to convert various document formats (Word, Excel, PowerPoint, PDF, RTF, EPUB, ODT, CSV) into GitHub-Flavored Markdown or a structured JSON document model [node/package.json:2-4](), [node/README.md:6-8](). Built using `napi-rs`, the bindings delegate heavy file parsing and rendering tasks to the `libuv` thread pool, ensuring that the Node.js event loop remains unblocked during extensive document processing operations [node/package.json:41-54](), [node/README.md:8-8]().

## Architecture and Data Flow

The package relies on a JavaScript wrapper (`node/anydoc.js`) that sits on top of the auto-generated native binary loader (`node/index.js`) [node/package.json:25-33](), [node/anydoc.js:1-6](). When a document conversion request is made, the execution moves from JavaScript through NAPI-RS into Rust tasks running on background threads. If a PDF contains scanned pages requiring OCR, the wrapper intercepts the `needsOcr` error and optionally routes the file to the hosted Firecrawl Parse API [node/anydoc.js:19-27](), [node/anydoc.js:47-49]().

"Data Flow: JS to Rust Core with Hosted OCR Fallback"
```mermaid
graph TD
    subgraph "JavaScript Space [node/anydoc.js]"
        JS_CALL["toMarkdown(path, options) [node/anydoc.js:19-27]()"] --> WRAPPER["anydoc.js wrapper [node/anydoc.js:1-6]()"]
        WRAPPER -- "1. Try Native" --> NAPI_BINDING["index.js [node/index.js:63-70]()"]
        WRAPPER -- "2. On needsOcr Error" --> HOSTED["parseHosted() [node/anydoc.js:53-76]()"]
    end

    subgraph "NAPI-RS / libuv Space"
        NAPI_BINDING --> ASYNC_TASK["AsyncTask [node/package.json:41-54]()"]
        ASYNC_TASK -- "Schedule" --> LIBUV["libuv Thread Pool [node/README.md:8-8]()"]
        LIBUV -- "Execute" --> RUST_COMPUTE["Task::compute()"]
    end

    subgraph "Rust Core [anydoc]"
        RUST_COMPUTE -- "Calls" --> CORE_MD["anydoc::to_markdown"]
        CORE_MD -- "Result::Err(NeedsOcr)" --> RUST_COMPUTE
    end

    subgraph "External API"
        HOSTED -- "POST /v2/parse" --> FIRECRAWL["Firecrawl Parse API [node/anydoc.js:55-65]()"]
        FIRECRAWL -- "Markdown" --> HOSTED
    end

    RUST_COMPUTE -- "Reject with needsOcr" --> WRAPPER
    HOSTED -- "Resolve" --> JS_RESULT["Markdown String [node/anydoc.js:73-75]()"]
```
Sources: [node/package.json:41-54](), [node/anydoc.js:17-37](), [node/index.js:63-70]()

## TypeScript Interfaces and Enums

TypeScript declarations ship with the package via `node/index.d.ts`, `node/anydoc.d.ts`, and `node/dts-header.d.ts` [node/package.json:26-34](), [node/index.d.ts:1-3](), [node/anydoc.d.ts:1-23]()`. The `Format` enum maps input extensions to parsers [node/index.d.ts:116-135](), while structured outputs conform to the `Document`, `Block`, and `Inline` interfaces [node/index.d.ts:51-67](), [node/index.d.ts:101-109](), [node/index.d.ts:171-191]().

| Format Variant | Description |
| :--- | :--- |
| `doc` | Legacy Word 97-2003 binary format [node/index.d.ts:117-117]() |
| `docx` | WordprocessingML package (includes `.docm`) [node/index.d.ts:118-118]() |
| `odt` | OpenDocument Text [node/index.d.ts:119-119]() |
| `pdf` | Portable Document Format (direct-to-markdown via `pdf-inspector`) [node/index.d.ts:120-126]() |
| `ppt` / `pptx` | PresentationML and legacy binary presentations [node/index.d.ts:127-128]() |
| `rtf` | Rich Text Format [node/index.d.ts:129-129]() |
| `epub` | EPUB electronic publications [node/index.d.ts:130-130]() |
| `xlsx` / `ods` / `csv` | Spreadsheets and delimiter-separated values [node/index.d.ts:131-134]() |

"Code Entity Space: Document Model Mapping"
```mermaid
classDiagram
    class Document {
        +Block[] blocks [node/index.d.ts:102-102]()
        +Note[] notes [node/index.d.ts:107-107]()
        +Asset[] assets [node/index.d.ts:108-108]()
    }
    class Block {
        +BlockKind kind [node/index.d.ts:52-52]()
        +number level [node/index.d.ts:54-54]()
        +string anchor [node/index.d.ts:56-56]()
        +Inline[] content [node/index.d.ts:58-58]()
        +List list [node/index.d.ts:59-59]()
        +Table table [node/index.d.ts:60-60]()
    }
    class Inline {
        +InlineKind kind [node/index.d.ts:172-172]()
        +string text [node/index.d.ts:174-174]()
        +Style style [node/index.d.ts:176-176]()
        +ImageSource source [node/index.d.ts:184-184]()
        +string noteId [node/index.d.ts:188-188]()
    }
    class Asset {
        +number id [node/index.d.ts:43-43]()
        +string mediaType [node/index.d.ts:45-45]()
        +Buffer data [node/index.d.ts:48-48]()
    }

    Document "1" *-- "many" Block : contains
    Block "1" *-- "many" Inline : contains
    Document "1" *-- "many" Asset : contains
```
Sources: [node/index.d.ts:41-109](), [node/index.d.ts:171-191]()

## Core Functions and Async Task Wrappers

The public API exports core utility and conversion functions exposed via NAPI-RS async tasks:
- `formatFromBytes(bytes)`: Synchronously inspects magic bytes (PDF headers, OLE signatures, ZIP content types) [node/index.d.ts:141-143]().
- `formatFromExtension(extension)`: Maps file extensions (with or without leading dots) to a `Format` enum [node/index.d.ts:145-146]().
- `formatFromPath(path)`: Resolves format based on a file path extension [node/index.d.ts:148-149]().
- `toMarkdown(path, options?)`: Asynchronously reads a document file from disk and renders GFM markdown [node/anydoc.d.ts:33-33]().
- `toMarkdownBytes(bytes, format?, options?)`: Asynchronously parses raw buffer bytes in memory [node/anydoc.d.ts:42-46]().
- `toDocument(bytes, format?)`: Parses an input buffer directly into the structured `Document` model [node/test.mjs:47-48]().

Sources: [node/index.d.ts:141-149](), [node/anydoc.d.ts:33-46](), [node/test.mjs:47-54]()

## Platform Binary Distribution and Loader (`index.js`)

Platform-specific binaries are resolved dynamically through `node/index.js` [node/index.js:63-70](). The loader checks `process.platform` and `process.arch`, falling back across pre-compiled packages or local `.node` files defined in `package.json` [node/package.json:41-54](), [node/index.js:70-177]().

"Code Entity Space: Platform Binary Loader Resolution"
```mermaid
graph TD
    subgraph "Loader Engine [node/index.js]"
        START["require('./index.js') [node/index.js:6-6]()"] --> CHECK_ENV["Check NAPI_RS_NATIVE_LIBRARY_PATH [node/index.js:64-69]()"]
        CHECK_ENV --> PLATFORM_CHECK{"process.platform [node/index.js:70-176]()"}
        PLATFORM_CHECK -- "linux" --> MUSL_CHECK["isMusl() [node/index.js:10-22]()"]
        PLATFORM_CHECK -- "win32" --> WIN_ARCH["Check process.arch & shlib_suffix [node/index.js:106-140]()"]
        PLATFORM_CHECK -- "darwin" --> MAC_ARCH["Load darwin binary [node/index.js:176-177]()"]
        
        MUSL_CHECK -->|FileSystem/Report/ChildProcess| LOAD_MUSL["Load .musl.node or .gnu.node"]
        WIN_ARCH --> LOAD_WIN["Load win32-x64-msvc / gnu .node"]
        MAC_ARCH --> LOAD_MAC["Load darwin-x64 or arm64 .node"]
    end

    subgraph "WASI Fallback"
        LOAD_MUSL -.-> WASI["@emnapi/runtime / WASI Threads [node/package-lock.json:21-57]()"]
    end
```
Sources: [node/index.js:10-177](), [node/package-lock.json:21-57](), [node/package.json:41-54]()

## CLI Interface (`cli.js`)

The package includes a command-line interface executable registered as `anydoc` [node/package.json:27-29](), [node/cli.js:1-55](). It handles reading from files or standard input (`-`), applying format overrides, and exiting with descriptive status codes [node/cli.js:10-48]().

| Exit Code | Meaning |
| :--- | :--- |
| `0` | Success [node/cli.js:44-44]() |
| `1` | Conversion failure (unsupported, malformed, IO error) [node/cli.js:45-45]() |
| `2` | Usage error (unknown option, missing input) [node/cli.js:46-46]() |
| `3` | PDF pages require OCR (scanned/image-only) [node/cli.js:47-47]() |

Sources: [node/cli.js:1-204](), [node/package.json:27-29]()

## Hosted OCR Integration (`anydoc.js`)

When a PDF contains scanned pages, local parsing rejects with `needsOcr` [node/index.d.ts:11-15](). Setting `ocr: 'hosted'` in conversion options enables automatic forwarding to the Firecrawl Parse API [node/anydoc.js:19-27](), [node/anydoc.d.ts:5-12]().

- **Authentication:** Automatically reads `FIRECRAWL_API_KEY` environment variable or the `apiKey` option [node/anydoc.js:54-61]().
- **Parse Modes:** Configurable via `parseMode` (`'auto'`, `'fast'`, or `'ocr'`) [node/anydoc.js:11-12](), [node/anydoc.d.ts:13-18]().
- **Error Propagation:** Non-200 responses or authentication failures reject with a `hosted` error code [node/anydoc.js:70-97]().

Sources: [node/anydoc.js:13-97](), [node/anydoc.d.ts:1-23]()

## Node Tests (`test.mjs`)

The Node test suite (`node/test.mjs`) runs via `node --test` and covers format detection, async round-trips, asset extraction, error code assertions, and HTTP stubbing for hosted OCR integration [node/package.json:60-60](), [node/test.mjs:1-160]()`.

Sources: [node/test.mjs:1-274](), [node/package.json:60-60]()

---

# Page: Python Binding (firecrawl-anydoc)

# Python Binding (firecrawl-anydoc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/convert.py](examples/convert.py)
- [node/src/document.rs](node/src/document.rs)
- [node/src/lib.rs](node/src/lib.rs)
- [python/Cargo.toml](python/Cargo.toml)
- [python/anydoc/__init__.py](python/anydoc/__init__.py)
- [python/anydoc/_anydoc.pyi](python/anydoc/_anydoc.pyi)
- [python/anydoc/py.typed](python/anydoc/py.typed)
- [python/pyproject.toml](python/pyproject.toml)
- [python/src/document.rs](python/src/document.rs)
- [python/src/lib.rs](python/src/lib.rs)
- [python/tests/test_anydoc.py](python/tests/test_anydoc.py)
- [tests/snapshots/snapshots__pdf__text.pdf.snap](tests/snapshots/snapshots__pdf__text.pdf.snap)
- [wasm/src/document.rs](wasm/src/document.rs)
- [wasm/src/typescript.rs](wasm/src/typescript.rs)

</details>



## Purpose and Scope

The Python binding for `anydoc`, published as `firecrawl-anydoc` and imported as `anydoc` [python/pyproject.toml:1-30](), exposes the high-performance Rust core to Python applications via **PyO3** [python/Cargo.toml:15-19](). It provides seamless document conversion to GitHub-Flavored Markdown (`to_markdown`, `to_markdown_bytes`) and structured parsing into a rich document model (`to_document`) [python/anydoc/__init__.py:64-110](), [python/anydoc/_anydoc.pyi:64-80](). The architecture handles multi-threading safely by releasing the Global Interpreter Lock (GIL) during heavy CPU-bound parsing operations [python/src/lib.rs:166-178](), and includes Python-level wrappers for hosted OCR fallback via the Firecrawl Parse API [python/anydoc/__init__.py:48-155]().

Sources: [python/Cargo.toml:1-19](), [python/pyproject.toml:1-30](), [python/anydoc/__init__.py:1-155](), [python/anydoc/_anydoc.pyi:1-80](), [python/src/lib.rs:166-178]()

---

## Package Structure and Configuration

The distribution is built as a hybrid package where the native core is implemented in Rust (`_anydoc`) and wrapped by a high-level Python package (`anydoc`) [python/anydoc/__init__.py:12-40]().

### Build and Distribution Setup
- **Maturin**: The build system uses `maturin` to compile the Rust workspace extension into Python wheels [python/pyproject.toml:1-30]().
- **Stable ABI**: The extension is pinned to the stable Python ABI (`abi3-py310`), meaning a single compiled wheel per target platform supports all CPython versions from 3.10 upwards [python/Cargo.toml:17-19]().
- **Type Stubs**: Hand-written type stub files (`_anydoc.pyi`) ensure complete IDE auto-completion and static analysis compatibility [python/anydoc/_anydoc.pyi:1-222]().

### Key Files and Modules

| File Path | Description |
| :--- | :--- |
| `python/Cargo.toml` | Cargo package specification, `cdylib` target, and `pyo3` stable ABI feature flags [python/Cargo.toml:1-19]() |
| `python/pyproject.toml` | Maturin build backend configuration, metadata, and dependencies [python/pyproject.toml:1-30]() |
| `python/src/lib.rs` | Main PyO3 entry point, exception definitions, GIL detachment logic, and format bindings [python/src/lib.rs:1-178]() |
| `python/src/document.rs` | Mapping code translating Rust `anydoc::model` trees into frozen Python classes [python/src/document.rs:1-224]() |
| `python/anydoc/__init__.py` | Python package initialization, `Format`/`Ocr`/`ParseMode` literals, and hosted OCR fallback [python/anydoc/__init__.py:1-155]() |
| `python/anydoc/_anydoc.pyi` | Type stub declarations mirroring the native module API and document model classes [python/anydoc/_anydoc.pyi:1-222]() |
| `python/tests/test_anydoc.py` | Unit test suite covering format detection, error hierarchies, and hosted OCR stubs [python/tests/test_anydoc.py:1-153]() |

Sources: [python/Cargo.toml:1-19](), [python/pyproject.toml:1-30](), [python/src/lib.rs:1-178](), [python/src/document.rs:1-224](), [python/anydoc/__init__.py:1-155](), [python/anydoc/_anydoc.pyi:1-222](), [python/tests/test_anydoc.py:1-153]()

---

## Implementation Details and GIL Management

### GIL Release via `py.detach()`
To prevent blocking other Python threads during CPU-intensive document parsing and markdown rendering, native functions wrap their core invocations using `py.detach()` [python/src/lib.rs:166-178](). This safely releases the Python Global Interpreter Lock before handing execution over to the Rust `anydoc` library.

### Exception Hierarchy and Error Mapping
Rust `ConvertError` variants are mapped to specific Python exception subclasses derived from `ConvertError` via `convert_error()` [python/src/lib.rs:106-139]():
- `ConvertError`: Base exception for all unrecoverable parsing failures [python/src/lib.rs:11-18]().
- `UnsupportedError`: Raised when a format cannot be recognized or handled [python/src/lib.rs:20-25]().
- `NeedsOcrError`: Carries `pages` (1-indexed list) and `page_count` when encountering scanned/image-only PDFs [python/src/lib.rs:29-34]().
- `MalformedError`: Raised for structurally corrupt files, exposing an optional `part` string [python/src/lib.rs:38-43]().
- `EncryptedError`: Raised when password protection blocks access [python/src/lib.rs:47-50]().
- `ResourceLimitError`: Raised when safety thresholds (e.g., `max_entry_bytes`) are exceeded [python/src/lib.rs:54-58]().
- `MissingPartError`: Raised when mandatory package streams are absent [python/src/lib.rs:62-65]().
- Standard `OSError` is raised directly for underlying file I/O failures [python/src/lib.rs:108]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PythonCall["UserPythonScript"]
    end

    subgraph "CodeEntitySpace"
        PythonInit["anydoc.to_markdown() python/anydoc/__init__.py:64"]
        NativeModule["_anydoc.to_markdown() python/src/lib.rs:166"]
        DetachGIL["py.detach() python/src/lib.rs:167"]
        RustCore["anydoc::to_markdown() src/lib.rs"]
        ErrorHandler["convert_error() python/src/lib.rs:106"]
        PythonExceptions["ConvertError Subclasses python/src/lib.rs:11"]
    end

    PythonCall --> PythonInit
    PythonInit --> NativeModule
    NativeModule --> DetachGIL
    DetachGIL --> RustCore
    RustCore -- "Result::Err" --> ErrorHandler
    ErrorHandler --> PythonExceptions
    PythonExceptions --> PythonCall
```
Sources: [python/src/lib.rs:11-139](), [python/src/lib.rs:166-178](), [python/anydoc/__init__.py:64-88]()

---

## Document Model Mapping

When invoking `to_document()`, the Rust `anydoc::model` types are converted eagerly into frozen, immutable Python object trees defined in `python/src/document.rs` [python/src/document.rs:1-13]().

### Core Model Classes
- **`Document`**: The root container holding lists of `blocks`, `notes`, and `assets` [python/src/document.rs:13-22]().
- **`Block`**: Represents block-level elements (`heading`, `paragraph`, `list`, `table`, `block_quote`, `code_block`, `rule`, `math`), carrying optional attributes like `level`, `anchor`, `content`, `text`, or `lang` [python/src/document.rs:24-87]().
- **`Inline`**: Represents inline elements (`text`, `link`, `image`, `anchor`, `note_ref`, `line_break`, `math`, `checkbox`), with rich style attribution [python/src/document.rs:90-156]().
- **`Style`**: Resolved character formatting attributes (`bold`, `italic`, `strike`, `code`) [python/src/document.rs:158-171]().
- **`Asset`**: Embedded binary attachments carrying raw bytes (`data`), MIME type (`media_type`), and provenance (`origin_part`) [python/src/document.rs:216-224]().

### Model Entity Mapping Diagram

```mermaid
classDiagram
    class RustModelBlock {
        +Heading { level, anchor, content }
        +Paragraph(content)
        +List(inner)
        +Table(inner)
    }
    class PythonBindingBlock {
        +kind: str
        +level: Option~u8~
        +anchor: Option~String~
        +content: Option~PyList~
        +list: Option~Py~List~~
        +table: Option~Py~Table~~
    }
    class RustModelInline {
        +Text { text, style }
        +Link { content, target }
        +Image { alt, source }
    }
    class PythonBindingInline {
        +kind: str
        +text: Option~String~
        +style: Option~Py~Style~~
        +target: Option~Py~LinkTarget~~
        +source: Option~Py~ImageSource~~
    }

    RustModelBlock --> PythonBindingBlock : "mapped by block() python/src/document.rs:61"
    RustModelInline --> PythonBindingInline : "mapped by inline() python/src/document.rs:131"
```
Sources: [python/src/document.rs:1-224](), [python/anydoc/_anydoc.pyi:82-195]()

---

## API Reference and Hosted OCR Integration

### Format Detection and Conversion Functions
The binding and Python package expose explicit entry points for format resolution and conversion:
- `format_from_bytes(data)`: Inspects magic bytes and container signatures [python/src/lib.rs:145-148](), [python/anydoc/_anydoc.pyi:51-56]().
- `format_from_extension(ext)`: Resolves format from file extensions [python/src/lib.rs:150-154](), [python/anydoc/_anydoc.pyi:58-60]().
- `format_from_path(path)`: Resolves format from path objects [python/src/lib.rs:156-160](), [python/anydoc/_anydoc.pyi:62-63]().
- `to_markdown(path, *, ocr, parse_mode, api_key, api_url)`: Converts file paths [python/anydoc/__init__.py:64-87]().
- `to_markdown_bytes(data, format, *, ocr, parse_mode, api_key, api_url)`: Converts in-memory buffers [python/anydoc/__init__.py:90-110]().
- `to_document(data, format)`: Parses buffers into the Python `Document` model [python/anydoc/_anydoc.pyi:74-80]().

### Hosted OCR Fallback (`_parse_hosted`)
When `ocr="hosted"` is specified and a `NeedsOcrError` is raised by the local PDF parser, `anydoc` transparently forwards the document to the Firecrawl Parse API (`/v2/parse`) [python/anydoc/__init__.py:48-87](). Authentication relies on the `FIRECRAWL_API_KEY` environment variable or explicit parameters, supporting configurable `parse_mode` settings (`auto`, `fast`, `ocr`) [python/anydoc/__init__.py:54-79](). Failures during this process raise `HostedError` [python/anydoc/__init__.py:60-62]().

Sources: [python/src/lib.rs:145-178](), [python/anydoc/__init__.py:48-155](), [python/anydoc/_anydoc.pyi:51-80]()

---

## Testing Suite

The Python test suite (`python/tests/test_anydoc.py`) validates the extension using `unittest` [python/tests/test_anydoc.py:1-8](). Key test cases verify:
- Format detection across binary signatures and extensions [python/tests/test_anydoc.py:104-112]().
- Correct exception propagation and attribute population (`MalformedError.part`, `NeedsOcrError.pages`, `ResourceLimitError.limit`) [python/tests/test_anydoc.py:113-143]().
- Document model traversal (`Document`, `Block`, `Inline`, `Asset` verification) [python/tests/test_anydoc.py:89-103]().
- Hosted OCR HTTP stub behavior and `parse_mode` handling [python/tests/test_anydoc.py:27-70](), [python/tests/test_anydoc.py:144-153]().

Sources: [python/tests/test_anydoc.py:1-153]()

---

# Page: WebAssembly Binding (@firecrawl/anydoc-wasm)

# WebAssembly Binding (@firecrawl/anydoc-wasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/releases/v0.2.4.md](.github/releases/v0.2.4.md)
- [node/src/lib.rs](node/src/lib.rs)
- [python/anydoc/_anydoc.pyi](python/anydoc/_anydoc.pyi)
- [python/src/lib.rs](python/src/lib.rs)
- [wasm/Cargo.toml](wasm/Cargo.toml)
- [wasm/README.md](wasm/README.md)
- [wasm/src/document.rs](wasm/src/document.rs)
- [wasm/src/lib.rs](wasm/src/lib.rs)
- [wasm/src/typescript.rs](wasm/src/typescript.rs)
- [wasm/test.mjs](wasm/test.mjs)
- [wasm/www/index.html](wasm/www/index.html)

</details>



The `@firecrawl/anydoc-wasm` package provides WebAssembly (WASM) bindings for the `anydoc` core library, enabling high-performance document-to-markdown conversion directly in the browser or in Node.js environments where native FFI is restricted [wasm/Cargo.toml:1-11](), [wasm/README.md:1-5](). It mirrors the core Rust API but operates exclusively on in-memory byte buffers, as WASM lacks direct filesystem access [wasm/src/lib.rs:1-5]().

Sources: [wasm/Cargo.toml:1-11](), [wasm/README.md:1-5](), [wasm/src/lib.rs:1-5]()

## Architecture and Data Flow

The WASM binding acts as a thin wrapper around the `anydoc` Rust crate. It uses `wasm-bindgen` to generate the JavaScript glue code and `serde-wasm-bindgen` for efficient data transfer between the Rust document model and JavaScript objects [wasm/Cargo.toml:22-28](), [wasm/src/lib.rs:115-120]().

### System Mapping: JS to Rust Entities

The following diagram maps the public JavaScript API surface to the underlying Rust implementation within the `anydoc-wasm` crate and core library.

**API Bridge Diagram**
```mermaid
graph LR
    subgraph "JavaScript (Browser/Node)"
        JS_TMB["toMarkdownBytes(bytes, format?)"]
        JS_TD["toDocument(bytes, format?)"]
        JS_FFB["formatFromBytes(bytes)"]
        JS_FFE["formatFromExtension(ext)"]
    end

    subgraph "Rust (anydoc-wasm)"
        R_TMB["to_markdown_bytes()"]
        R_TD["to_document()"]
        R_FFB["format_from_bytes()"]
        R_FFE["format_from_extension()"]
        R_CE["convert_error()"]
    end

    subgraph "Rust Core (anydoc)"
        C_TMB["anydoc::to_markdown_bytes"]
        C_TD["anydoc::to_document"]
        C_DET["anydoc::Format::from_bytes"]
    end

    JS_TMB --> R_TMB
    JS_TD --> R_TD
    JS_FFB --> R_FFB
    JS_FFE --> R_FFE

    R_TMB --> C_TMB
    R_TD --> C_TD
    R_FFB --> C_DET
    
    R_TMB -.-> R_CE
    R_TD -.-> R_CE
```
Sources: [wasm/src/lib.rs:80-120](), [wasm/src/lib.rs:125-140]()

## Key Functions and Implementation

### Format Handling
The `Format` enum in the WASM binding [wasm/src/lib.rs:16-35]() is mapped to the core `anydoc::Format` enum. It covers supported document formats including `Doc`, `Docx`, `Odt`, `Pdf`, `Ppt`, `Pptx`, `Rtf`, `Epub`, `Xlsx`, `Ods`, `Odp`, and `Csv` [wasm/src/lib.rs:16-35]().

*   **`formatFromBytes`**: Probes byte signatures (such as PDF headers or OLE magic bytes) to identify the format [wasm/src/lib.rs:80-83]().
*   **`formatFromExtension`**: Maps a file extension string to a `Format` variant [wasm/src/lib.rs:86-89]().
*   **`formatFromPath`**: Resolves format based on a path or file name extension [wasm/src/lib.rs:92-95]().

Sources: [wasm/src/lib.rs:16-95]()

### Conversion Logic
*   **`toMarkdownBytes`**: Takes a `Uint8Array` of document bytes and an optional `Format`, returning a `String` containing the rendered GFM [wasm/src/lib.rs:102-105]().
*   **`toDocument`**: Parses an in-memory document into the structured JavaScript object model via `serde-wasm-bindgen` [wasm/src/lib.rs:114-120](). PDFs are unsupported for `toDocument` because PDF extraction targets direct Markdown rendering via `pdf-inspector` [wasm/src/lib.rs:110-112]().

Sources: [wasm/src/lib.rs:102-120]()

### Error Handling
When a conversion fails, the binding throws a JavaScript `Error` object via `convert_error` [wasm/src/lib.rs:125-140](). It attaches a `code` property corresponding to `ConvertError::code()` [wasm/src/lib.rs:131](), letting callers handle cases like `unsupported`, `malformed`, `encrypted`, `resourceLimit`, `missingPart`, or `needsOcr` [wasm/README.md:54-62](), [wasm/src/typescript.rs:18-34]().

For `needsOcr` errors (encountered when converting scanned or image-only PDFs), the error object carries additional properties:
*   `pages`: An array of 1-indexed page numbers requiring OCR [wasm/src/lib.rs:132-136]().
*   `pageCount`: The total page count of the document [wasm/src/lib.rs:137]().

Sources: [wasm/src/lib.rs:125-140](), [wasm/README.md:37-64](), [wasm/src/typescript.rs:18-42]()

## Document Model Mirroring and Serde Serialization

Because WebAssembly cannot directly share memory object references with the JavaScript runtime without crossing the FFI boundary, `anydoc-wasm` defines mirroring Rust structures in `wasm/src/document.rs` decorated with `#[derive(Serialize)]` [wasm/src/document.rs:8-15](). 

These structures (`Document`, `Block`, `Inline`, `Style`, `LinkTarget`, `ImageSource`, `List`, `ListItem`, `Table`, `CellSlot`, `Cell`, `Note`, `Asset`) use `serde-wasm-bindgen` to serialize Rust models into clean JavaScript objects with camelCase field naming [wasm/src/document.rs:1-212](). Hand-written TypeScript definitions in `wasm/src/typescript.rs` provide complete type safety for consumers in TypeScript environments [wasm/src/typescript.rs:1-241]().

Sources: [wasm/src/document.rs:1-212](), [wasm/src/typescript.rs:1-241]()

## Build Configuration and Optimization

The package is built using `wasm-pack` with the `--target web` flag [wasm/README.md:68]().

### Wasm-opt Flags
To ensure high performance and WebAssembly feature compatibility, optimization flags are configured in `Cargo.toml`. These flags enable `bulk-memory` operations and `nontrapping-float-to-int` conversions during the `wasm-opt` pass [wasm/Cargo.toml:19-20]().

### Package Structure
The build generates:
1.  `anydoc_wasm_bg.wasm`: The compiled WebAssembly binary module.
2.  `anydoc_wasm.js`: ESM glue code generated by `wasm-bindgen`.
3.  `anydoc_wasm.d.ts`: TypeScript declarations.

Sources: [wasm/Cargo.toml:1-28](), [wasm/README.md:65-73]()

## Live Demo (`wasm/www/`)

The repository includes a fully static demo web application located under `wasm/www/` [wasm/README.md:74-83](). 

**Demo Data Flow**
```mermaid
graph TD
    User["User Interface (index.html)"]
    File["File Input (bytes)"]
    
    subgraph "Browser Runtime"
        WASM_INIT["init() / initSync()"]
        WASM_CORE["@firecrawl/anydoc-wasm"]
        MD_RENDER["Markdown Preview"]
    end

    User -->|Upload| File
    File -->|Uint8Array| WASM_CORE
    WASM_INIT --> WASM_CORE
    WASM_CORE -->|String| MD_RENDER
    MD_RENDER -->|Display| User
```
Sources: [wasm/www/index.html:1-15](), [wasm/README.md:74-83]()

The demo is deployed via GitHub Pages and uses the compiled WebAssembly bundle [wasm/README.md:79-83](). Synchronous execution occurs on the calling thread [wasm/README.md:35](); CPU-intensive conversions of very large documents should run inside a Web Worker to maintain UI responsiveness [wasm/README.md:35]().

Sources: [wasm/README.md:74-83](), [wasm/www/index.html:1-15]()

## Testing

The WebAssembly binding includes a test suite in `wasm/test.mjs` executed via Node.js test runner [wasm/test.mjs:1-94](). It validates:
*   Synchronous module initialization via `initSync` [wasm/test.mjs:19]().
*   Format detection covering bytes, extensions, and paths [wasm/test.mjs:62-70]().
*   Markdown conversions across formats like DOCX, CSV, and PDF [wasm/test.mjs:28-43]().
*   Document model generation via `toDocument`, including binary extraction of embedded assets as `Uint8Array` instances [wasm/test.mjs:45-60]().
*   Error code propagation for malformed payloads, encrypted files, and OCR-dependent PDFs (`needsOcr`) [wasm/test.mjs:73-94]().

Sources: [wasm/test.mjs:1-94]()

---

# Page: Error Handling and Safety

# Error Handling and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/error.rs](src/error.rs)
- [src/package/limits.rs](src/package/limits.rs)

</details>



This page provides a high-level overview of how `anydoc` ensures robustness, security, and predictable error management when processing untrusted document inputs across all supported formats. The system follows a fail-fast philosophy for safety constraints while gracefully recovering from minor producer quirks.

For detailed information on specific subsystems, see the child pages:
- For resource caps, decompression budgets, and hardening fixtures, see [Resource Limits and Hardening](#5.1).
- For scanned PDF handling, page range reporting, and hosted OCR fallback, see [OCR and Hosted Fallback](#5.2).

## The ConvertError Model

When conversion is impossible due to unreadable inputs, encryption, or security violations, `anydoc` halts the pipeline and returns a structured [`ConvertError`](src/error.rs:14-52)() enum. Each variant provides machine-readable error codes used by bindings (`error.code`), alongside descriptive messages.

| Variant | Description | FFI Error Code |
| :--- | :--- | :--- |
| [`ConvertError::Unsupported`](src/error.rs:16-16)() | The input format is unknown or lacks a parser implementation. | `unsupported` |
| [`ConvertError::NeedsOcr`](src/error.rs:20-25)() | PDF pages are scanned or image-only and require OCR processing. | `needsOcr` |
| [`ConvertError::Malformed`](src/error.rs:28-33)() | The document structure is corrupt or unusable, with an optional part name. | `malformed` |
| [`ConvertError::Encrypted`](src/error.rs:35-35)() | The document is password-protected or encrypted. | `encrypted` |
| [`ConvertError::ResourceLimit`](src/error.rs:39-44)() | A fixed safety budget (decompression, XML depth, node count) was exceeded. | `resourceLimit` |
| [`ConvertError::MissingPart`](src/error.rs:46-49)() | A mandatory archive part or stream is absent. | `missingPart` |
| [`ConvertError::Io`](src/error.rs:51-51)() | Low-level system or file read errors. | `io` |

The [`is_fatal()`]() method on [`ConvertError`]() distinguishes between errors that can be swallowed during optional part recovery and those that must immediately halt the pipeline, with [`ResourceLimit`]() always classified as fatal `[src/error.rs:120-125]()`.

Sources: [src/error.rs:1-125]()

---

## Fixed Resource Limits and Hardening

To protect host applications against denial-of-service vectors such as ZIP bombs, XML entity expansion attacks ("billion laughs"), and memory exhaustion, `anydoc` enforces non-configurable limits defined in [`src/package/limits.rs`](src/package/limits.rs:1-44)(). Because real-world documents operate well below these thresholds, these caps provide strict security guarantees without impacting valid documents.

For a comprehensive breakdown of archive caps, XML depth restrictions, spreadsheet grid slots, and the abuse test suites, see [Resource Limits and Hardening](#5.1).

"Safety Enforcement Flow"
```mermaid
graph TD
    subgraph "src/package/limits.rs"
        L1["MAX_ENTRY_BYTES"]
        L2["MAX_XML_DEPTH"]
        L3["MAX_ASSET_TOTAL_BYTES"]
    end

    subgraph "src/error.rs"
        CE["ConvertError::ResourceLimit"]
        FATAL["is_fatal() == true"]
    end

    subgraph "Parser Implementation"
        P1["Archive Extraction"]
        P2["XML Walk"]
        P3["Asset Accumulation"]
    end

    P1 -- "Exceeds 128MB" --> CE
    P2 -- "Depth > 256" --> CE
    P3 -- "Total > 128MB" --> CE
    
    CE --> FATAL
    L1 -.-> P1
    L2 -.-> P2
    L3 -.-> P3
```
Sources: [src/package/limits.rs:1-44](), [src/error.rs:120-125]()

---

## Recovery Policy and Panic Safety

`anydoc` separates terminal safety violations from benign producer non-compliance. While resource limits and missing mandatory parts trigger an immediate conversion failure, optional parts and minor malformations are logged and skipped to maximize successful extractions.

For details on OCR fallback workflows, scanned page detection, and hosted integrations, see [OCR and Hosted Fallback](#5.2).

"Parser Recovery and Error Propagation"
```mermaid
graph TD
    subgraph "src/error.rs"
        ERR["ConvertError"]
        IS_FATAL["is_fatal()"]
    end

    subgraph "src/formats/mod.rs"
        PARSE["parse()"]
    end

    subgraph "Recovery Policy"
        REC["Recover/Log"]
        SKIP["Skip Optional"]
        FAIL["Terminal Error"]
    end

    PARSE --> ERR
    ERR --> IS_FATAL
    IS_FATAL -- "true (ResourceLimit)" --> FAIL
    IS_FATAL -- "false (Malformed/Missing)" --> BRANCH{"Is Part Required?"}
    BRANCH -- "Yes" --> FAIL
    BRANCH -- "No" --> REC
    REC --> SKIP
```
Sources: [src/error.rs:96-125](), [src/formats/mod.rs:1-38]()

---

# Page: Resource Limits and Hardening

# Resource Limits and Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [src/formats/odf/mod.rs](src/formats/odf/mod.rs)
- [src/formats/sheet/controls.rs](src/formats/sheet/controls.rs)
- [src/package/archive.rs](src/package/archive.rs)
- [src/package/limits.rs](src/package/limits.rs)
- [src/package/xml.rs](src/package/xml.rs)

</details>



This page details the security hardening and resource constraint mechanisms implemented in `src/package/limits.rs` and `src/package/archive.rs` [src/package/limits.rs:1-45, src/package/archive.rs:1-159](). It covers decompression ratios, byte caps, XML depth and node limits, spreadsheet grid and expansion bounds, asset memory budgets, and how malformed or abusive inputs are handled.

---

## 1. Fixed Resource Caps (`src/package/limits.rs`)

`src/package/limits.rs` defines a suite of hard safety caps applied uniformly to all document parsing operations [src/package/limits.rs:1-8](). These limits are fixed and non-configurable; valid real-world documents operate orders of magnitude below these thresholds, while pathological or malicious inputs are terminated immediately.

| Constant Name | Value | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| `MAX_ENTRY_BYTES` | 128 MiB | Maximum decompressed size of a single archive entry | [src/package/limits.rs:9-10]() |
| `MAX_TOTAL_BYTES` | 512 MiB | Maximum cumulative decompressed bytes read from one archive | [src/package/limits.rs:12-13]() |
| `MAX_ENTRY_COUNT` | 100,000 | Maximum number of entries in a single ZIP archive | [src/package/limits.rs:15-16]() |
| `MAX_XML_DEPTH` | 256 | Maximum nesting depth of XML elements | [src/package/limits.rs:18-19]() |
| `MAX_XML_NODES` | 2,000,000 | Maximum number of XML nodes (elements + text runs) per part | [src/package/limits.rs:21-24]() |
| `MAX_GRID_SLOTS` | 4,000,000 | Maximum grid positions materialized by a spreadsheet table | [src/package/limits.rs:26-27]() |
| `MAX_EXPANSION` | 4,000,000 | Maximum content-bearing cells produced by repeat expansion | [src/package/limits.rs:29-30]() |
| `MAX_EXPANSION_TEXT_BYTES` | 64 MiB | Maximum duplicated text bytes produced by repeat expansion | [src/package/limits.rs:32-35]() |
| `MAX_ASSET_TOTAL_BYTES` | 128 MiB | Maximum total bytes of embedded assets retained in a `Document` | [src/package/limits.rs:37-38]() |
| `MAX_RECORD_DEPTH` | 64 | Maximum nesting depth of binary record containers (legacy PPT) | [src/package/limits.rs:40-41]() |
| `MAX_RECORDS` | 16,000,000 | Maximum total binary records visited in a legacy record stream | [src/package/limits.rs:43-44]() |

Sources: `src/package/limits.rs:1-45`

---

## 2. Archive Decompression and ZIP Bomb Defenses (`src/package/archive.rs`)

The `Package` struct encapsulates ZIP-based document formats (OOXML, ODF, EPUB) [src/package/archive.rs:10-20](). It protects against decompression bombs and excessive resource consumption through multi-stage validation.

### Entry Count and Size Validation
When a package is opened via `Package::open`, the total number of entries is validated against `limits::MAX_ENTRY_COUNT` [src/package/archive.rs:23-31](). If the entry count is exceeded, `ConvertError::ResourceLimit` is returned [src/package/archive.rs:26-31]().

When individual parts are read via `Package::part`, the declared size is checked against `limits::MAX_ENTRY_BYTES` [src/package/archive.rs:39-60](). To guard against malicious archives that falsify header sizes, data is read through a hard-capped reader limited by the minimum of `limits::MAX_ENTRY_BYTES` and the remaining whole-archive budget (`limits::MAX_TOTAL_BYTES`) [src/package/archive.rs:61-85]().

```mermaid
title "ArchiveOpeningAndDecompression"
graph TD
    A["Package::open(bytes)"] --> B["zip::ZipArchive::new"]
    B --> C{"zip.len() > limits::MAX_ENTRY_COUNT"}
    C -- Yes --> D["Err(ConvertError::ResourceLimit)"]
    C -- No --> E["Package struct initialized"]
    
    F["Package::part(name)"] --> G["zip.by_name(name)"]
    G --> H{"file.size() > limits::MAX_ENTRY_BYTES"}
    H -- Yes --> I["Err(ConvertError::ResourceLimit)"]
    H -- No --> J["Read via .take(cap + 1)"]
    J --> K{"read > cap"}
    K -- Yes --> L["Err(ConvertError::ResourceLimit)"]
    K -- No --> M["Update total_read & Cache entry"]
```
Sources: `src/package/archive.rs:23-90`, `src/package/limits.rs:9-16`

### Caching and Memory Reuse
Decompressed parts are stored in a hash map using normalized names (`Package::cache`) [src/package/archive.rs:14-19](). Repeated references retrieve shared buffers (`Rc<[u8]>`) from the cache without re-decompressing or re-charging the `MAX_TOTAL_BYTES` budget, preventing false positives on valid documents that reference a single shared part many times [src/package/archive.rs:14-19, 41-44]().

Sources: `src/package/archive.rs:10-90`

---

## 3. XML DOM and Structural Limits (`src/package/xml.rs`)

XML parsing utilizes `quick-xml::NsReader` within `src/package/xml.rs` [src/package/xml.rs:1-11](). Structural hardening is enforced at the parser level:

* **Nesting Depth**: Checked continuously during DOM construction to ensure elements do not exceed `limits::MAX_XML_DEPTH` [src/package/xml.rs:4-5, 18-19]().
* **Node Budgets**: Total nodes (elements and text runs) are capped by `limits::MAX_XML_NODES` to bound memory consumption per part [src/package/xml.rs:4-5, 21-24]().
* **Iterative Traversal**: Tree methods such as `Element::descendant_nodes` use iterative stacks rather than recursive function calls, preventing call stack overflow on deep DOM structures [src/package/xml.rs:132-136]().

```mermaid
title "XmlParsingAndDOMSafety"
graph TD
    A["parse_xml(bytes)"] --> B["quick-xml::NsReader"]
    B --> C["Token Event Loop"]
    C --> D{"Depth > limits::MAX_XML_DEPTH?"}
    D -- Yes --> E["Err(ConvertError::ResourceLimit)"]
    D -- No --> F{"Node Count > limits::MAX_XML_NODES?"}
    F -- Yes --> E
    F -- No --> G["Build Element/Node DOM"]
    G --> H["Element::descendant_nodes"]
    H --> I["Iterative Stack Traversal"]
    I --> J["Safe DOM Inspection"]
```
Sources: `src/package/xml.rs:1-136`, `src/package/limits.rs:18-24`

---

## 4. Spreadsheet Grid Expansion and Asset Budgets

In addition to ZIP and XML limits, format-specific parsers enforce strict bounds on tabular expansion and embedded payloads:

* **Grid Slots**: Spreadsheet parsers limit materialized grid slots to `limits::MAX_GRID_SLOTS` (4 million slots) [src/package/limits.rs:26-27]().
* **Repeat Expansion**: Row/column repeat expansions are capped by `limits::MAX_EXPANSION` (4 million cells) and `limits::MAX_EXPANSION_TEXT_BYTES` (64 MiB of duplicated text per document) [src/package/limits.rs:29-35]().
* **Asset Budgets**: Embedded assets (images, binary objects) retained in the intermediate `Document` model are bounded globally by `limits::MAX_ASSET_TOTAL_BYTES` (128 MiB) [src/package/limits.rs:37-38]().

Sources: `src/package/limits.rs:26-38`, `src/formats/sheet/controls.rs:1-108`

---

## 5. Abuse and Malformed Fixture Corpora

The test suite includes dedicated test fixtures under `tests/fixtures/abuse/` and `tests/fixtures/malformed/` to verify that resource limits and error paths function correctly.

* **Abuse Fixtures**: Designed to trigger resource limit violations (e.g., zip bombs, recursive XML entities, deep nesting). Parsers are required to return `ConvertError::ResourceLimit` without panicking or exhausting system memory.
* **Malformed Fixtures**: Designed to test parser resilience against truncated archives, missing required parts, and corrupt XML. Parsers either recover gracefully or return structured `ConvertError` variants (`Malformed`, `MissingPart`).

Sources: `src/package/archive.rs:23-138`, `src/package/limits.rs:1-45`

---

# Page: OCR and Hosted Fallback

# OCR and Hosted Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/releases/v0.2.4.md](.github/releases/v0.2.4.md)
- [src/formats/pdf.rs](src/formats/pdf.rs)
- [tests/fixtures/pdf/handmade-scanned.pdf](tests/fixtures/pdf/handmade-scanned.pdf)
- [tests/snapshots/snapshots__pdf__handmade-scanned.pdf.snap](tests/snapshots/snapshots__pdf__handmade-scanned.pdf.snap)
- [wasm/Cargo.toml](wasm/Cargo.toml)

</details>



## Purpose and Scope
This page details how `anydoc` identifies scanned or image-only PDFs that lack a navigable text layer, surfaces page-range errors via `ConvertError::NeedsOcr`, and provides an opt-in hosted OCR fallback using the Firecrawl Parse API. It covers internal checks, error structures, API parameters (`ocr: 'hosted'`, `FIRECRAWL_API_KEY`), `HostedError`, and binding-specific surfaces across Rust, Node.js, Python, and the CLI.

---

## 1. Scanned Document Detection and `NeedsOcr`

When processing documents, standard text-based parsers extract embedded character streams. For PDFs, `anydoc` delegates directly to `pdf-inspector` to classify document structures and extract Markdown [src/formats/pdf.rs:1-10](). 

If a PDF contains pages with raster images or lack of selectable text, `pdf-inspector` flags these pages. Rather than silently dropping missing pages or failing the entire extraction blindly, `anydoc` intercepts this condition and yields a targeted error containing the exact zero-indexed or one-indexed page identifiers [src/formats/pdf.rs:16-26]().

### Implementation in `src/formats/pdf.rs`

The primary entry point `to_markdown` inspects memory buffers, checks `pages_needing_ocr`, and executes secondary extraction verification before emitting `ConvertError::NeedsOcr` [src/formats/pdf.rs:14-26]():

```rust
pub fn to_markdown(bytes: &[u8]) -> Result<String, ConvertError> {
    let result = pdf_inspector::process_pdf_mem(bytes).map_err(map_error)?;
    if !result.pages_needing_ocr.is_empty() {
        let flagged: Vec<u32> = result.pages_needing_ocr.iter().map(|page| page - 1).collect();
        let pages = pdf_inspector::extract_pages_markdown_mem(bytes, Some(&flagged))
            .map_err(map_error)?
            .pages_needing_ocr;
        if !pages.is_empty() {
            return Err(ConvertError::NeedsOcr { pages, page_count: result.page_count });
        }
    }
    // ...
}
```

Sources: [src/formats/pdf.rs:1-52](), [.github/releases/v0.2.4.md:1-11]()

### Diagram: PDF OCR Detection Pipeline

```mermaid
graph TD
    Start["to_markdown(bytes)"] --> Inspect["pdf_inspector::process_pdf_mem(bytes)"]
    Inspect --> Check{"result.pages_needing_ocr.is_empty()?"}
    Check -- Yes --> ExtractText["Extract Markdown / Check Encoding"]
    Check -- No --> Flagged["Map Zero-Indexed pages"]
    Flagged --> ReExtract["pdf_inspector::extract_pages_markdown_mem(bytes, flagged)"]
    ReExtract --> FinalCheck{"pages.is_empty()?"}
    FinalCheck -- Yes --> ExtractText
    FinalCheck -- No --> EmitError["Err(ConvertError::NeedsOcr{pages, page_count})"]

    style Start fill:none,stroke:#000,stroke-width:1px
    style Inspect fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style EmitError fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/formats/pdf.rs:14-26]()

---

## 2. Opt-In Hosted OCR via Firecrawl Parse API

By default, `anydoc` performs local-only conversion without executing external network requests or running local OCR binaries [.github/releases/v0.2.4.md:12-15](). 

When a PDF fails locally due to missing text layers (`NeedsOcr`), users can opt-in to hosted OCR by specifying the option `ocr: 'hosted'` (or `ocr="hosted"` in Python / `--ocr hosted` in the CLI) [.github/releases/v0.2.4.md:12-15]().

### Configuration and Environment Parameters
* **`ocr: 'hosted'`**: Instructs the converter to route the offending document payload to the external Firecrawl Parse service [.github/releases/v0.2.4.md:12-15]().
* **`FIRECRAWL_API_KEY`**: Optional environment variable. When supplied, authenticates requests against the Firecrawl Parse API to elevate throughput limits and account thresholds [.github/releases/v0.2.4.md:12-15](). Unauthenticated requests function under default public rate constraints.
* **`parse-mode`**: Controls how the hosted endpoint parses the incoming asset stream alongside OCR results [.github/releases/v0.2.4.md:12-15]().

If the remote request or hosted conversion process encounters an unrecoverable OCR exception, it surfaces as a `HostedError` [ фигур / .github/releases/v0.2.4.md:12-15]().

Sources: [.github/releases/v0.2.4.md:1-24]()

### Diagram: Hosted Fallback Routing Architecture

```mermaid
graph TD
    Client["Client Application"] --> Call["toMarkdown(file, {ocr: 'hosted'})"]
    Call --> LocalParse["anydoc::to_markdown()"]
    LocalParse -- "Success" --> ReturnMD["Return Markdown String"]
    LocalParse -- "Err(NeedsOcr)" --> CheckOpt{"ocr == 'hosted'?"}
    CheckOpt -- "No" --> PropagateErr["Throw ConvertError::NeedsOcr"]
    CheckOpt -- "Yes" --> FirecrawlAPI["Firecrawl Parse API (FIRECRAWL_API_KEY)"]
    FirecrawlAPI -- "Success" --> ReturnRemoteMD["Return OCR-Parsed Markdown"]
    FirecrawlAPI -- "Failure" --> ThrowHosted["Throw HostedError"]

    style Client fill:none,stroke:#000,stroke-width:1px
    style Call fill:none,stroke:#000,stroke-width:1px
    style LocalParse fill:none,stroke:#000,stroke-width:1px
    style FirecrawlAPI fill:none,stroke:#000,stroke-width:1px
    style ThrowHosted fill:none,stroke:#000,stroke-width:1px
```

Sources: [.github/releases/v0.2.4.md:12-19]()

---

## 3. Binding Surfaces and CLI Behavior

Each language binding surfaces the `NeedsOcr` and hosted fallback capabilities in idiomatic constructs:

* **Rust**: Returns `ConvertError::NeedsOcr { pages: Vec<u32>, page_count: u32 }` directly within core results [src/formats/pdf.rs:24]().
* **Node.js (@firecrawl/anydoc)**: Exposes `needsOcr` errors with properties `pages` and `pageCount`. Passing `{ ocr: 'hosted' }` triggers the hosted fallback wrapper [.github/releases/v0.2.4.md:5,12-18]().
* **Python (firecrawl-anydoc)**: Surfaces `NeedsOcrError` with `.pages` and `.page_count` attributes, accepting `ocr="hosted"` parameter keyword arguments [.github/releases/v0.2.4.md:5,14]().
* **CLI**: Prints scanning telemetry and returns exit code `3` when pages require OCR intervention. Supplying `--ocr hosted` invokes the remote API path [.github/releases/v0.2.4.md:5,8-14]().

Example CLI invocation output [.github/releases/v0.2.4.md:8-10]():
```bash
$ anydoc scan.pdf
anydoc: pages 2, 5-7 of 12 need OCR
```

Sources: [.github/releases/v0.2.4.md:1-24](), [src/formats/pdf.rs:14-26]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [tests/fixtures/rtf/text.rtf](tests/fixtures/rtf/text.rtf)
- [tests/gen_fixtures.py](tests/gen_fixtures.py)
- [tests/snapshots.rs](tests/snapshots.rs)
- [tests/snapshots/snapshots__rtf__text.rtf.snap](tests/snapshots/snapshots__rtf__text.rtf.snap)

</details>



The `anydoc` testing strategy focuses on ensuring high-fidelity conversion across diverse document formats while maintaining strict safety guarantees against malformed or malicious inputs. The suite is divided into snapshot-based regression testing of a fixture corpus and continuous fuzzing to ensure the "no-panic" contract.

This is a PARENT page. For detailed deep-dives into specific test subsystems, refer to the child pages:
- For snapshot harness details, fixture generation, and outcome annotations, see [Snapshot and Corpus Tests](#6.1).
- For fuzz targets, cargo-fuzz setup, and the panic-safety contract, see [Fuzz Testing](#6.2).

## Testing Strategy Overview

The testing infrastructure bridges the gap between raw document bytes and the [Document Model](#2.2). It ensures that every supported format can be identified, parsed, and rendered to Markdown without crashing, even when the input is malformed.

### Core Testing Components

| Component | Location | Purpose |
| :--- | :--- | :--- |
| **Snapshot Harness** | `tests/snapshots.rs` | Regresses Markdown output and error messages against a known corpus. |
| **Fuzz Targets** | `fuzz/` | Stress-tests parsers with mutated data to find panics or hangs. |
| **Fixture Generator** | `tests/gen_fixtures.py` | Assembles handmade and producer-generated (LibreOffice/Pandoc) files. |
| **Fixture Corpus** | `tests/fixtures/` | A collection of real-world and synthetic documents used for snapshots. |

Sources: [tests/snapshots.rs:1-8](), [tests/gen_fixtures.py:1-9]().

### System Mapping

The following diagram illustrates how the testing infrastructure interacts with the core library entities.

```mermaid
graph TD
    subgraph "Testing Harness"
        SH["tests/snapshots.rs"]
        FT["fuzz/fuzz_targets/"]
        GF["tests/gen_fixtures.py"]
    end

    subgraph "anydoc Core"
        DET["Format::from_bytes"]
        TMD["anydoc::to_markdown"]
        TDC["anydoc::to_document"]
        ERR["ConvertError"]
    end

    GF -->|"populates"| SH
    SH -->|"calls"| DET
    SH -->|"calls"| TMD
    FT -->|"stresses"| TDC
    TMD -->|"returns"| ERR
    
    style SH stroke-width:2px
    style FT stroke-width:2px
```
Sources: [tests/snapshots.rs:18-25](), [tests/snapshots.rs:81-114](), [src/lib.rs:134-139](), [tests/gen_fixtures.py:24-26]().

## Snapshot and Corpus Tests

The primary regression suite is driven by a fixture harness in `tests/snapshots.rs`. It iterates through a corpus of files, converts them to Markdown, and compares the result against stored snapshots using the `insta` crate.

- **Outcome Annotations**: Malformed files use a naming convention (e.g., `name--errors.docx`) to specify if they should recover, skip, ignore, or produce a hard error [tests/snapshots.rs:27-37](), [tests/gen_fixtures.py:7-9]().
- **Strict Validation**: The `STRICT_ANNOTATIONS` flag enforces that files annotated with `--errors` actually return a `ConvertError` rather than succeeding or panicking [tests/snapshots.rs:53-76]().
- **Detection Testing**: The `fixtures_detect_from_content` test verifies that `Format::from_bytes` correctly identifies files based on magic bytes without relying on file extensions for all formats except signature-less CSV [tests/snapshots.rs:81-115]().

For details on managing snapshots, `corpus()` harness mechanics, and fixture generation scripts, see [Snapshot and Corpus Tests](#6.1).

Sources: [tests/snapshots.rs:1-115](), [tests/gen_fixtures.py:1-12]().

## Fuzz Testing

Fuzzing is critical for `anydoc` because it processes complex binary formats (like OLE2 and ZIP) that are prone to memory exhaustion or infinite loops.

- **Panic-Safety Contract**: The fuzzers enforce that the library may return a `Result::Err` but must never panic or hang. The harness captures panics to record them as "PANIC" in snapshots during regression [tests/snapshots.rs:18-25]().
- **Format-Specific Targets**: There are twelve distinct fuzz targets (including `docx`, `rtf`, `doc`, `xlsb`, `numfmt`) to ensure deep coverage of format-specific logic.
- **Resource Protection**: Fuzzing helps validate limits, ensuring that deeply nested XML or massive decompression bombs are caught as typed errors.

For details on running fuzz campaigns, container-wrapping strategies, and target configurations, see [Fuzz Testing](#6.2).

Sources: [tests/snapshots.rs:18-25]().

## Resource Limit and Abuse Testing

A subset of the corpus located in `tests/fixtures/abuse/` is specifically designed to trigger resource limits. These tests ensure that the system remains stable under stress.

- **Exclusion from Sweep**: Abuse fixtures are excluded from the standard baseline snapshot run and are exercised by dedicated tests [tests/snapshots.rs:4-6](), [tests/snapshots.rs:45-48]().
- **Deduplication**: Tests like `repeated_part_references_convert_and_dedupe` verify that repeated references to the same internal part do not duplicate memory usage or bypass decompression budgets [tests/snapshots.rs:162-169]().

### Conversion Flow with Safety Checks

```mermaid
graph LR
    Input["Raw Bytes"] --> Detect["Format::from_bytes"]
    Detect --> Parse["formats::parse"]
    Parse --> Model["model::Document"]
    Model --> Render["document_to_markdown"]
    Render --> Output["Markdown Output"]
    
    Parse -.->|"malformed input"| Rec["Recovery Policy"]
    Rec -.->|"fatal error"| Err["ConvertError"]
```
Sources: [src/lib.rs:116-127](), [src/formats/mod.rs:19-38](), [tests/snapshots.rs:53-68]().

## Integration Tests

Beyond snapshots, specialized integration tests in `tests/snapshots.rs` verify specific data retention requirements:
- **OLE Payloads**: Ensuring OLE objects are retained as assets rather than just their preview images [tests/snapshots.rs:132-158]().
- **PDF Scanned Pages**: Verifying that `ConvertError::NeedsOcr` correctly reports specific page numbers that require OCR [tests/snapshots.rs:119-128]().
- **Binary Extraction**: Verifying that legacy binary formats (DOC) and RTF correctly extract inline pictures into the `Document::assets` collection [tests/snapshots.rs:172-185]().

Sources: [tests/snapshots.rs:1-185](), [src/lib.rs:1-145]().

---

# Page: Snapshot and Corpus Tests

# Snapshot and Corpus Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [tests/fixtures/rtf/text.rtf](tests/fixtures/rtf/text.rtf)
- [tests/gen_fixtures.py](tests/gen_fixtures.py)
- [tests/snapshots.rs](tests/snapshots.rs)
- [tests/snapshots/snapshots__csv__handmade-quoted.csv.snap](tests/snapshots/snapshots__csv__handmade-quoted.csv.snap)
- [tests/snapshots/snapshots__csv__handmade-semicolon.csv.snap](tests/snapshots/snapshots__csv__handmade-semicolon.csv.snap)
- [tests/snapshots/snapshots__csv__handmade-utf16.csv.snap](tests/snapshots/snapshots__csv__handmade-utf16.csv.snap)
- [tests/snapshots/snapshots__csv__sheet.csv.snap](tests/snapshots/snapshots__csv__sheet.csv.snap)
- [tests/snapshots/snapshots__epub__book.epub.snap](tests/snapshots/snapshots__epub__book.epub.snap)
- [tests/snapshots/snapshots__epub__handmade-css-links.epub.snap](tests/snapshots/snapshots__epub__handmade-css-links.epub.snap)
- [tests/snapshots/snapshots__epub__handmade-features.epub.snap](tests/snapshots/snapshots__epub__handmade-features.epub.snap)
- [tests/snapshots/snapshots__ods__sheet.ods.snap](tests/snapshots/snapshots__ods__sheet.ods.snap)
- [tests/snapshots/snapshots__rtf__text.rtf.snap](tests/snapshots/snapshots__rtf__text.rtf.snap)
- [tests/snapshots/snapshots__xls__sheet.xls.snap](tests/snapshots/snapshots__xls__sheet.xls.snap)
- [tests/snapshots/snapshots__xlsb__handmade-sheet.xlsb.snap](tests/snapshots/snapshots__xlsb__handmade-sheet.xlsb.snap)
- [tests/snapshots/snapshots__xlsx__handmade-merged.xlsx.snap](tests/snapshots/snapshots__xlsx__handmade-merged.xlsx.snap)
- [tests/snapshots/snapshots__xlsx__sheet.xlsx.snap](tests/snapshots/snapshots__xlsx__sheet.xlsx.snap)

</details>



The `anydoc` testing strategy relies on a comprehensive fixture corpus and snapshot testing to ensure conversion quality and prevent regressions. The primary test runner is located in `tests/snapshots.rs`, which exercises the core library across a wide variety of file formats and edge cases.

### Overview and Data Flow

The snapshot harness follows a "golden file" pattern: for every fixture in the corpus, the harness generates a Markdown representation (or a terminal error string) and compares it against a stored `.snap` file using the `insta` crate.

#### Conversion Pipeline in Tests
1. **Discovery**: The `corpus()` test function `[tests/snapshots.rs:40-41]()` locates the fixture root using `fixture_root()` `[tests/snapshots.rs:41]()` and recursively walks the directory `[tests/snapshots.rs:43]()`.
2. **Conversion**: Each file is passed to `convert(path)` `[tests/snapshots.rs:18]()`. This function wraps the public `anydoc::to_markdown` call in `std::panic::catch_unwind` `[tests/snapshots.rs:19]()` to ensure that a single parser panic does not abort the entire test suite.
3. **Outcome Mapping**: The result is converted to a string:
   - Successful Markdown output `[tests/snapshots.rs:21]()`.
   - A formatted error string (e.g., `ERROR: Malformed`) `[tests/snapshots.rs:22]()`.
   - A `PANIC` string if the parser crashed `[tests/snapshots.rs:23]()`.
4. **Validation**: The output is checked against the fixture's naming annotations and then compared with `insta::assert_snapshot!` `[tests/snapshots.rs:69]()`.

Sources: `[tests/snapshots.rs:1-71]()`

### Fixture Generation and Naming Conventions

Fixtures are maintained in `tests/fixtures/`. While some are real-world samples, many are generated or modified via `tests/gen_fixtures.py` `[tests/gen_fixtures.py:1-9]`. This script uses LibreOffice and Pandoc to produce "real-producer" files, while `handmade-*` fixtures are assembled for precise edge cases, such as specific OLE2 structures `[tests/gen_fixtures.py:81-88]()` or ZIP-based OOXML packages `[tests/gen_fixtures.py:158-169]()`.

Fixtures that are expected to behave in specific ways (particularly malformed or edge-case files) use a suffix-based naming convention: `name--<outcome>.<ext>`. The `expected_outcome` function `[tests/snapshots.rs:27]()` parses these suffixes.

| Suffix | Intended Behavior | Enforcement Logic |
| :--- | :--- | :--- |
| `--recovers` | The parser encounters an error but recovers to produce partial content. | Must not result in `ERROR` or `PANIC` when `STRICT_ANNOTATIONS` is true `[tests/snapshots.rs:63-65]()`. |
| `--skips` | The parser skips a corrupted section and continues. | Same as `recovers`. |
| `--ignores` | The parser ignores a malformed element entirely. | Same as `recovers`. |
| `--errors` | The file is fundamentally unparseable or violates limits. | Must result in a string starting with `ERROR: ` or `PANIC` `[tests/snapshots.rs:56-58]()`. |

Sources: `[tests/snapshots.rs:6-8]`, `[tests/snapshots.rs:27-37]`, `[tests/snapshots.rs:53-68]`, `[tests/gen_fixtures.py:1-12]()`

### Strict Annotations and Recovery Policy

The `STRICT_ANNOTATIONS` constant `[tests/snapshots.rs:76]()` controls how strictly the harness enforces the mapping between filename suffixes and actual outcomes.

- **During Development**: If `STRICT_ANNOTATIONS` is false, the harness simply records whatever the current parser produces into a snapshot.
- **In Production/CI**: When set to `true`, the harness asserts that any fixture annotated as `recovers`, `skips`, or `ignores` does not return a `ConvertError`. This ensures that "best-effort" parsing remains functional.

Sources: `[tests/snapshots.rs:73-76]()`

### System Mapping: Test Harness to Code Entities

The following diagram bridges the natural language concepts of the test suite to the specific Rust entities in `tests/snapshots.rs`.

**Test Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fixture Corpus"]
        B["Expected Outcome"]
        C["Snapshot Comparison"]
        D["Content Detection"]
    end

    subgraph "Code Entity Space"
        A1["tests/fixtures/"]
        A2["common::walk()"]
        
        B1["expected_outcome()"]
        B2["STRICT_ANNOTATIONS"]
        
        C1["insta::assert_snapshot!()"]
        C2["convert()"]
        
        D1["fixtures_detect_from_content()"]
        D2["anydoc::Format::from_bytes()"]
    end

    A -- "iterated by" --> A2
    A2 -- "stored in" --> A1
    B -- "parsed by" --> B1
    B1 -- "enforced by" --> B2
    C -- "executed via" --> C2
    C2 -- "verified by" --> C1
    D -- "validated by" --> D1
    D1 -- "calls" --> D2
```
Sources: `[tests/snapshots.rs:12]`, `[tests/snapshots.rs:18]`, `[tests/snapshots.rs:27]`, `[tests/snapshots.rs:40]`, `[tests/snapshots.rs:69]`, `[tests/snapshots.rs:76]`, `[tests/snapshots.rs:82]()`

### Resource-Abuse Testing

Fixtures located in the `abuse/` subdirectory are handled differently than the standard corpus.

1. **Exclusion from Corpus Sweep**: The `corpus()` test explicitly skips any path starting with `abuse` `[tests/snapshots.rs:46-48]()`.
2. **Resource Limits**: These fixtures (e.g., decompression bombs, deeply nested XML) are intended to trigger `ConvertError::ResourceLimit`.
3. **Dedicated Testing**: Instead of snapshotting Markdown (which would be empty or a massive file), these are exercised by dedicated tests to ensure the library fails with the correct error type rather than exhausting system memory or CPU `[tests/snapshots.rs:4-5]()`.

Sources: `[tests/snapshots.rs:4-5]`, `[tests/snapshots.rs:46-48]`, `[tests/gen_fixtures.py:8-9]()`

### Content Detection Validation

The `fixtures_detect_from_content` test `[tests/snapshots.rs:82]()` ensures that the `Format::from_bytes` logic works correctly without relying on file extensions.

- It iterates through a hardcoded list of expected formats `[tests/snapshots.rs:84-98]()`.
- It verifies that every file in the corresponding directory is correctly identified by its magic bytes `[tests/snapshots.rs:107-113]()`.
- **Exception**: CSV is explicitly marked as `None` for content detection `[tests/snapshots.rs:98]`, as it lacks a unique binary signature and requires extension-based fallback.

Sources: `[tests/snapshots.rs:81-114]()`

### Snapshot Data Flow

The following diagram illustrates the lifecycle of a fixture from a source file to a verified snapshot.

**Fixture Snapshot Lifecycle**
```mermaid
sequenceDiagram
    participant FS as "File System"
    participant H as "Harness"
    participant P as "Parser"
    participant I as "Insta"

    H->>FS: "walk() directory"
    FS-->>H: "Path (e.g., rtf/text.rtf)"
    H->>P: "convert(path)"
    P-->>H: "Markdown String (output)"
    H->>H: "expected_outcome(path)"
    alt outcome == "errors"
        H->>H: "assert!(output.starts_with('ERROR'))"
    else outcome == "recovers" && STRICT_ANNOTATIONS
        H->>H: "assert!(!output.starts_with('ERROR'))"
    end
    H->>I: "name: 'rtf__text.rtf', output"
    I->>I: "Compare vs .snap file"
```
Sources: `[tests/snapshots.rs:18-25]`, `[tests/snapshots.rs:40-71]()`

### Samples Sweep and Robustness

The codebase includes an ignored test `samples_sweep()` `[tests/snapshots.rs:185]()` designed to run the conversion against a large, external collection of documents (e.g., from a `SAMPLES_ROOT` environment variable). This is used for broad robustness testing during major refactors without committing thousands of proprietary files to the repository.

Sources: `[tests/snapshots.rs:185-207]()`

---

# Page: Fuzz Testing

# Fuzz Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/README.md](fuzz/README.md)
- [fuzz/fuzz_targets/numfmt.rs](fuzz/fuzz_targets/numfmt.rs)
- [fuzz/fuzz_targets/xls.rs](fuzz/fuzz_targets/xls.rs)
- [fuzz/fuzz_targets/xlsb.rs](fuzz/fuzz_targets/xlsb.rs)
- [fuzz/seeds/numfmt/ampm-multibyte](fuzz/seeds/numfmt/ampm-multibyte)
- [fuzz/seeds/numfmt/ampm-token-multibyte](fuzz/seeds/numfmt/ampm-token-multibyte)
- [fuzz/seeds/numfmt/conditions](fuzz/seeds/numfmt/conditions)
- [fuzz/seeds/numfmt/currency](fuzz/seeds/numfmt/currency)
- [fuzz/seeds/xlsb/workbook-bin](fuzz/seeds/xlsb/workbook-bin)
- [fuzz/seeds/xlsx/sheet.xlsx](fuzz/seeds/xlsx/sheet.xlsx)

</details>



The `anydoc` project employs continuous fuzz testing to ensure the robustness and security of its document parsers [fuzz/README.md:1-12](). Located in the `fuzz/` directory, the fuzzing suite targets the library's primary entry points, specifically testing the conversion of arbitrary byte streams into Markdown or the internal `Document` model [fuzz/README.md:1-12]().

## Purpose and Scope

The primary goal of the fuzzing campaign is to verify the **panic-safety contract**: while a conversion may fail with a typed `ConvertError` (e.g., `Malformed`, `Unsupported`, or `ResourceLimit`), it must **never panic, hang, or exhaust system memory** regardless of the input bytes [fuzz/README.md:8-10]().

The suite is built using `cargo-fuzz` and `libFuzzer` [fuzz/Cargo.toml:7-11](), focusing on:
1.  **Format-Specific Robustness**: Ensuring each parser handles corrupted or malicious structures (e.g., ZIP bombs in OOXML, deeply nested XML, or malformed OLE streams).
2.  **Resource Limit Enforcement**: Verifying that the fixed resource limits correctly trigger a `ConvertError` instead of allowing a Denial of Service (DoS).
3.  **Memory Safety**: Leveraging Rust's safety guarantees alongside fuzzing to prevent buffer overflows or use-after-free vulnerabilities during complex binary parsing.

Sources: [fuzz/Cargo.toml:7-11](), [fuzz/README.md:1-12]()

## Fuzz Targets

There are twelve dedicated fuzz targets defined in `fuzz/Cargo.toml` [fuzz/Cargo.toml:16-86](). These targets are designed to exercise specific parsers by providing them with either raw random data or structured data wrapped in valid containers [fuzz/README.md:8-12]().

| Target | Format | Primary Parser / Strategy | Citation |
| :--- | :--- | :--- | :--- |
| `docx` | Word (OOXML) | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:16-21]() |
| `rtf` | RTF | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:22-27]() |
| `doc` | Word (Legacy) | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:28-33]() |
| `ppt` | PowerPoint | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:34-39]() |
| `csv` | CSV | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:40-45]() |
| `odf` | OpenDocument | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:46-51]() |
| `epub` | EPUB | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:52-57]() |
| `xlsx` | Excel (OOXML) | Whole workbook (covers multiple containers) | [fuzz/Cargo.toml:58-63](), [fuzz/README.md:10-12]() |
| `pdf` | PDF | Raw bytes to `to_markdown_bytes` | [fuzz/Cargo.toml:64-69]() |
| `xls` | Excel (Legacy) | **Container Wrapped**: Wraps input in OLE `Workbook` stream | [fuzz/Cargo.toml:70-75](), [fuzz/fuzz_targets/xls.rs:8-22]() |
| `xlsb` | Excel Binary | **Container Wrapped**: Wraps input in OPC package with valid `rels` | [fuzz/Cargo.toml:76-81](), [fuzz/fuzz_targets/xlsb.rs:12-34]() |
| `numfmt` | Format Codes | **Container Wrapped**: Injects code into a minimal `styles.xml` | [fuzz/Cargo.toml:82-86](), [fuzz/fuzz_targets/numfmt.rs:11-47]() |

Sources: [fuzz/Cargo.toml:16-86](), [fuzz/README.md:8-12](), [fuzz/fuzz_targets/xls.rs:8-22](), [fuzz/fuzz_targets/xlsb.rs:12-34](), [fuzz/fuzz_targets/numfmt.rs:11-47]()

## Container-Wrapping Strategy

For formats with high structural overhead, `anydoc` uses a wrapping strategy to ensure the fuzzer spends its mutation budget on the actual parser logic rather than the "container gate" (e.g., OLE or ZIP headers) [fuzz/README.md:8-10]().

### XLS (Legacy Binary)
The `xls` target creates a `cfb::CompoundFile` in memory and writes the fuzzer's mutated data into a stream named `"Workbook"` [fuzz/fuzz_targets/xls.rs:9-19](). This allows the fuzzer to directly manipulate the BIFF record stream without failing compound file validation [fuzz/README.md:8-10]().

### XLSB (Binary OPC)
The `xlsb` target constructs a valid ZIP archive containing standard OPC parts like `[Content_Types].xml` and `_rels/.rels` [fuzz/fuzz_targets/xlsb.rs:13-24](). It specifically injects the fuzzer data into binary worksheet streams, styles, and shared strings [fuzz/fuzz_targets/xlsb.rs:20-23]().

### Numfmt (Number Format Engine)
The `numfmt` target tests the complex SpreadsheetML number format grammar [fuzz/fuzz_targets/numfmt.rs:11-47](). It takes raw data, escapes XML-sensitive characters [fuzz/fuzz_targets/numfmt.rs:13-23](), and embeds it as a `formatCode` attribute within a minimal `styles.xml` part [fuzz/fuzz_targets/numfmt.rs:24-26](). This ensures the underlying parsing engine is reached directly [fuzz/README.md:8-10]().

Title: Fuzz Target to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["libFuzzerEngine"] --> B["FuzzTarget_xlsb"]
    end

    subgraph "ContainerWrapper_fuzz_fuzz_targets"
        B --> C["zip::ZipWriter"]
        C --> D["zip::ZipWriter::start_file_xl_worksheets_sheet1_bin"]
    end

    subgraph "CodeEntitySpace_anydoc"
        D --> E["anydoc::to_markdown_bytes"]
        E --> F["src/formats/detect.rs"]
        F --> G["anydoc::formats::xlsx::XlsbReader"]
        G --> H["src/formats/sheet/numfmt.rs"]
    end

    H --> I{"Result"}
    I -- "Ok(Markdown)" --> J["Success"]
    I -- "Err(ConvertError)" --> K["GracefulFailure"]
    I -- "Panic" --> L["FuzzerReport_CRASH"]
```
Sources: [fuzz/fuzz_targets/xlsb.rs:12-34](), [fuzz/fuzz_targets/numfmt.rs:11-47](), [fuzz/README.md:8-10]()

## Implementation Logic

Each fuzz target follows a standard pattern of invoking the public `to_markdown_bytes` API [fuzz/fuzz_targets/xls.rs:21-21](), `to_markdown_bytes` [fuzz/fuzz_targets/xlsb.rs:33-33](), or `to_markdown_bytes` [fuzz/fuzz_targets/numfmt.rs:46-46](). The `anydoc` library is designed to handle these calls safely by enforcing internal resource limits.

Title: anydoc Fuzzing Architecture
```mermaid
graph LR
    subgraph "ExternalInput"
        INPUT["RawByteStream"]
    end

    subgraph "FuzzHarness_fuzz"
        TARGET["FuzzTarget_numfmt"]
        WRAP["ContainerWrapper_ZIP_OLE"]
        INPUT --> TARGET
        TARGET --> WRAP
    end

    subgraph "anydocCore_src"
        DETECT["detect_format"]
        LIMITS["src/package/limits.rs"]
        PARSER["NumberFormat::parse"]
        
        WRAP --> DETECT
        DETECT --> PARSER
        PARSER --> LIMITS
    end

    PARSER --> ERROR["ConvertError"]
    PARSER --> MD["MarkdownOutput"]
    
    style ERROR stroke-dasharray: 5 5
```
Sources: [fuzz/fuzz_targets/numfmt.rs:11-47](), [fuzz/README.md:1-12]()

## Running Fuzz Campaigns

Fuzzing requires a nightly Rust toolchain and the `cargo-fuzz` package [fuzz/README.md:3-3](). The `fuzz/seeds/` directory contains starting inputs to guide the fuzzer [fuzz/README.md:5-6]().

### Commands

To run a specific target (e.g., `xlsx`):
```bash
cargo +nightly fuzz run xlsx fuzz/corpus/xlsx fuzz/seeds/xlsx
```
Sources: [fuzz/README.md:3-3]()

### Seed Management
*   `fuzz/seeds/`: Holds checked-in starting inputs for the fuzzer [fuzz/README.md:5-5]().
*   `fuzz/corpus/`: The working directory where `libFuzzer` writes new interesting inputs; this directory is not checked into version control [fuzz/README.md:5-6]().
*   **Specialized Seeds**: The `numfmt` target includes specific seeds for testing conditions [fuzz/seeds/numfmt/conditions:1-1](), multibyte characters [fuzz/seeds/numfmt/ampm-multibyte:1-1](), and currency formats [fuzz/seeds/numfmt/currency:1-1]().

Sources: [fuzz/README.md:1-12](), [fuzz/seeds/numfmt/conditions:1-1](), [fuzz/seeds/numfmt/currency:1-1](), [fuzz/seeds/numfmt/ampm-multibyte:1-1]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pip-bootstrap.txt](.github/pip-bootstrap.txt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/check-versions.sh](scripts/check-versions.sh)
- [wasm/LICENSE](wasm/LICENSE)

</details>



The `anydoc` project utilizes GitHub Actions to automate the validation of code changes and the distribution of multi-platform binaries for Rust, Node.js, Python, and WebAssembly. The pipeline ensures that versioning remains synchronized across all language bindings and that performance and safety contracts are maintained before code reaches public registries.

As a parent page, this document provides a high-level overview of the CI/CD architecture. For comprehensive technical details, consult the child pages:
- Continuous Integration: [Continuous Integration](#7.1)
- Multi-Platform Release: [Multi-Platform Release](#7.2)

## Pipeline Overview

The automation infrastructure is split into three primary workflows managed under `.github/workflows/`:
1. **Continuous Integration (`ci.yml`)**: Triggered on every push to `main` and all pull requests [.github/workflows/ci.yml:3-7](), focusing on code formatting, linting via `clippy`, unit testing, and binding integrity.
2. **Release (`release.yml`)**: Triggered by version tags (e.g., `v1.2.3`) [.github/workflows/release.yml:5-7](), executing multi-platform build matrices to produce optimized binaries for npm, PyPI, and crates.io.
3. **Pages (`pages.yml`)**: Triggered on pushes to `main` to build and deploy the WebAssembly-powered demo site [.github/workflows/pages.yml:3-5]().

### Pipeline Logic Flow

The following diagram maps high-level workflow validation stages to the concrete configuration files and script entities governing them.

```mermaid
graph TD
    subgraph "ValidationSpace [ci.yml]"
        A["git push / PR"] --> B["ci.yml"]
        B --> B1["cargo clippy"]
        B --> B2["cargo test --locked"]
        B --> B3["npm test"]
        B --> B4["python unittest"]
        B --> B5["wasm-pack build"]
    end

    subgraph "ReleaseSpace [release.yml]"
        R["git tag v*"] --> S["release.yml"]
        S --> S1["job:gate"]
        S1 -- "sh scripts/check-versions.sh" --> S2["matrix:build-node"]
        S2 --> S3["actions/upload-artifact"]
        S3 --> S4["job:publish-npm"]
    end

    B3 -.->|requires| N1["node/index.js"]
    S1 -.->|validates| C1["Cargo.toml"]
    S1 -.->|validates| C2["python/Cargo.toml"]
    S1 -.->|validates| C3["wasm/Cargo.toml"]
    S1 -.->|validates| C4["node/package.json"]
```
**Sources:** [.github/workflows/ci.yml:1-98](), [.github/workflows/release.yml:1-192](), [scripts/check-versions.sh:1-82]()

---

## Continuous Integration

The continuous integration suite ensures cross-platform and multi-language correctness on every code change. A key invariant enforced by the CI pipeline is that generated FFI bindings in the `node/` directory remain fully up to date with the Rust core API. If a Rust signature change alters the exported types, `cargo clippy`, test execution, or the strict git diff check will fail [.github/workflows/ci.yml:51-58]().

* **Rust Verification**: Runs `cargo fmt` and `cargo clippy` with `-D warnings`, alongside root package `cargo test --locked` [.github/workflows/ci.yml:26-31]().
* **Node.js Bindings**: Installs dependencies via `npm ci`, builds the addon, runs tests, and verifies that `node/index.js` and `node/index.d.ts` have no uncommitted diffs [.github/workflows/ci.yml:45-58]().
* **WebAssembly**: Compiles the `anydoc-wasm` package targeting `wasm32-unknown-unknown` and executes test scripts via `node --test` [.github/workflows/ci.yml:61-81]().
* **Python Bindings**: Sets up a pinned Python environment using `.github/pip-bootstrap.txt`, builds native wheels via `maturin`, and runs `unittest` discovery [.github/workflows/ci.yml:83-99](), [.github/pip-bootstrap.txt:1-3]().

For deep technical details on job configurations, caching strategies, and environment setup, see [Continuous Integration](#7.1).

**Sources:** [.github/workflows/ci.yml:1-99](), [.github/pip-bootstrap.txt:1-3]()

---

## Multi-Platform Release

The release pipeline executes when a version tag matching `v*` is pushed or when dispatched manually [.github/workflows/release.yml:5-10](). It relies heavily on a centralized version verification gate script (`scripts/check-versions.sh`) which guarantees absolute synchronization across multiple packaging manifests before any building or publishing occurs [.github/workflows/release.yml:20-37](), [scripts/check-versions.sh:2-8]().

### Build and Distribution Matrix

Binaries are compiled across a comprehensive OS and architecture matrix:
* **Operating Systems & Targets**: Covers Linux (GNU and musl flavors via Zig and `napi-cross`), macOS (Intel and Apple Silicon), and Windows MSVC [.github/workflows/release.yml:53-79]().
* **Provenance and Publishing**: Uses OIDC token exchange for secure npm provenance attestations and PyPI trusted publishing [.github/workflows/release.yml:161-170]().

```mermaid
graph LR
    subgraph "ReleaseWorkflow [release.yml]"
        M1["job:build-node"]
        M2["job:test-rust"]
        G["job:gate [check-versions.sh]"]
    end

    subgraph "PublishingTargets"
        A1["npm registry [@firecrawl/anydoc]"]
        A2["PyPI registry [firecrawl-anydoc]"]
        A3["crates.io [anydoc]"]
    end

    G --> M1
    G --> M2
    M1 -->|napi artifacts| A1
    G -->|cargo publish| A3
```
**Sources:** [.github/workflows/release.yml:20-192](), [scripts/check-versions.sh:1-82]()

For detailed documentation on artifact assembly, cross-compilation toolchains, idempotency probes, and release notes generation, see [Multi-Platform Release](#7.2).

**Sources:** [.github/workflows/release.yml:1-192](), [scripts/check-versions.sh:1-82]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pip-bootstrap.txt](.github/pip-bootstrap.txt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [rustfmt.toml](rustfmt.toml)
- [scripts/check-versions.sh](scripts/check-versions.sh)
- [wasm/LICENSE](wasm/LICENSE)

</details>



The Continuous Integration (CI) pipeline for `anydoc` ensures code quality, cross-language binding integrity, and version consistency across the Rust core, Node.js, Python, and WebAssembly environments. Orchestration is handled via GitHub Actions workflows defined in `.github/workflows/ci.yml` and `.github/workflows/pages.yml`, utilizing high-performance runners to execute linting, unit testing, binding validation, and documentation/demo deployments.

### CI Pipeline Overview

The core CI process (`.github/workflows/ci.yml`) is divided into four primary concurrent jobs: `rust`, `node`, `wasm`, and `python` [.github/workflows/ci.yml:1-98](). Each job validates its respective target ecosystem while ensuring that the underlying Rust shared library maintains ABI and compilation correctness.

#### Workflow Architecture

The following diagram illustrates the data flow and execution order of the CI pipeline defined in [.github/workflows/ci.yml]().

**CI Job Execution Flow**
```mermaid
graph TD
    subgraph "CI Workflow [.github/workflows/ci.yml]"
        A["Checkout Code"] --> B["Rust Job"]
        A --> C["Node Job"]
        A --> D["Python Job"]
        A --> E["Wasm Job"]

        subgraph "B [Rust Job]"
            B1["cargo fmt --all --check"]
            B2["cargo clippy --workspace"]
            B3["cargo test --locked"]
            B1 --> B2 --> B3
        end

        subgraph "C [Node Job]"
            C1["npm ci"]
            C2["npm run build"]
            C3["npm test"]
            C4["Stale Binding Check: git diff"]
            C1 --> C2 --> C3 --> C4
        end

        subgraph "D [Python Job]"
            D1["pip install maturin"]
            D2["maturin build --release"]
            D3["pip install firecrawl-anydoc"]
            D4["python -m unittest discover"]
            D1 --> D2 --> D3 --> D4
        end

        subgraph "E [Wasm Job]"
            E1["cargo clippy -p anydoc-wasm"]
            E2["wasm-pack build wasm"]
            E3["node --test wasm/test.mjs"]
            E1 --> E2 --> E3
        end
    end
```
**Sources:** [.github/workflows/ci.yml:1-98]()

---

### Rust Validation

The `rust` job focuses on core library health, style enforcement, and comprehensive unit testing.

*   **Linting and Formatting:** Uses `rustfmt` with `cargo fmt --all --check` to enforce consistent style formatting [.github/workflows/ci.yml:26](). Formatting preferences are configured in `rustfmt.toml` where `use_small_heuristics = "Max"` is enabled [rustfmt.toml:1-2](). `clippy` runs via `cargo clippy --workspace --all-targets --all-features -- -D warnings` to treat any lint warning as a build failure [.github/workflows/ci.yml:27]().
*   **Testing Scope:** Executes `cargo test --locked` exclusively on the root package [.github/workflows/ci.yml:31](). Binding crates (`node/` and `python/`) are configured as `cdylib` targets that cannot link test harnesses outside of a Node.js or Python runtime environment; those are validated in their respective jobs [.github/workflows/ci.yml:28-30]().

**Sources:** [.github/workflows/ci.yml:17-32](), [rustfmt.toml:1-2]()

---

### Binding Integrity and Stale Checks

Because `anydoc` provides native bindings for Node.js, Python, and WebAssembly, CI enforces strict synchronization between the Rust core and binding code generation.

#### Node.js Stale Binding Check
The `node` job installs dependencies (`npm ci`), builds the NAPI addon (`npm run build`), and runs tests (`npm test`) inside the `node/` working directory [.github/workflows/ci.yml:45-50](). Crucially, it executes a git diff guard:
```bash
if ! git diff --exit-code -- node/index.js node/index.d.ts; then
  echo "::error::node/index.js or node/index.d.ts is out of date. Run 'npm run build' in node/ and commit the result."
  exit 1
fi
```
This check ensures that any modification to the Rust public interface that affects NAPI wrappers results in committed updates to `node/index.js` and `node/index.d.ts` [.github/workflows/ci.yml:51-58]().

#### WebAssembly (Wasm) Validation
The `wasm` job targets the `wasm32-unknown-unknown` architecture [.github/workflows/ci.yml:67](). It runs `cargo clippy` on the `anydoc-wasm` package, installs `wasm-pack`, builds the package via `wasm-pack build wasm --release --target web --scope firecrawl`, and executes the Node.js test runner against the output: `node --test wasm/test.mjs` [.github/workflows/ci.yml:72-81]().

#### Python Build Validation
The `python` job installs bootstrap dependencies from [.github/pip-bootstrap.txt](), installs `maturin`, builds the release wheel via `maturin build --release --locked --manifest-path python/Cargo.toml --out dist`, installs the wheel locally, and runs the unittest suite via `python -m unittest discover -s python/tests` from the repository root to avoid local path shadowing [.github/workflows/ci.yml:83-99]().

**Sources:** [.github/workflows/ci.yml:33-99](), [.github/pip-bootstrap.txt:1-3]()

---

### Version Synchronization

The `anydoc` project declares its release version across five distinct files. To prevent version drifts and integration mismatches, the `scripts/check-versions.sh` script validates agreement across all locations.

| Location | File Path | Extraction Mechanism / Guard |
| :--- | :--- | :--- |
| **Core Rust** | `Cargo.toml` | `[package].version` via `toml_version()` [scripts/check-versions.sh:37]() |
| **Python Binding** | `python/Cargo.toml` | `[package].version` via `toml_version()` [scripts/check-versions.sh:38]() |
| **Wasm Binding** | `wasm/Cargo.toml` | `[package].version` via `toml_version()` [scripts/check-versions.sh:39]() |
| **Node.js Package** | `node/package.json` | Top-level `.version` via `sed` [scripts/check-versions.sh:42]() |
| **Node.js Guard** | `node/index.js` | Generated version guard substring `!== '<version>'` [scripts/check-versions.sh:46]() |

**Version Verification Flow**
```mermaid
graph TD
    subgraph "Version Gate [scripts/check-versions.sh]"
        F1["Cargo.toml"] --> S1["toml_version()"]
        F2["python/Cargo.toml"] --> S2["toml_version()"]
        F3["wasm/Cargo.toml"] --> S3["toml_version()"]
        F4["node/package.json"] --> S4["sed version match"]
        F5["node/index.js"] --> S5["grep version guard !== '<version>'"]
        
        S1 --> CMP{"All versions match?"}
        S2 --> CMP
        S3 --> CMP
        S4 --> CMP
        S5 --> CMP
        
        CMP -- "No" --> ERR["Report error & exit 1"]
        CMP -- "Yes" --> TCHECK{"Git Tag Provided?"}
        TCHECK -- "Yes" --> VTAG["Verify Tag == v + cargo_version"]
        VTAG --> EXIT0["Print version & exit 0"]
        TCHECK -- "No" --> EXIT0
    end
```

If any of the locations diverge, `scripts/check-versions.sh` prints actionable mismatch diagnostics to `stderr` and exits with status `1` [scripts/check-versions.sh:56-70]().

**Sources:** [scripts/check-versions.sh:1-82]()

---

### GitHub Pages Demo Deployment

In addition to CI checks on pull requests and main branches, the `.github/workflows/pages.yml` workflow manages the live documentation and WebAssembly demo deployment to GitHub Pages [.github/workflows/pages.yml:1-52]().

1.  **Build Stage (`build` job):**
    *   Checks out code, sets up the stable Rust toolchain with `wasm32-unknown-unknown`, and caches cargo dependencies [.github/workflows/pages.yml:22-26]().
    *   Downloads and installs `wasm-pack` [.github/workflows/pages.yml:27-30]().
    *   Compiles the Wasm module targeting web distribution directly into the site static path: `wasm-pack build wasm --release --target web --no-pack --out-dir www/pkg` [.github/workflows/pages.yml:33]().
    *   Assembles the `_site` staging directory by copying `wasm/www/` assets and stripping local git metadata [.github/workflows/pages.yml:34-38]().
    *   Uploads the pages artifact via `actions/upload-pages-artifact@v4` [.github/workflows/pages.yml:39-41]().
2.  **Deploy Stage (`deploy` job):**
    *   Deploys the uploaded artifact to the `github-pages` environment using `actions/deploy-pages@v4` [.github/workflows/pages.yml:43-52]().

**Sources:** [.github/workflows/pages.yml:1-52]()

---

# Page: Multi-Platform Release

# Multi-Platform Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pip-bootstrap.txt](.github/pip-bootstrap.txt)
- [.github/releases/v0.2.3.md](.github/releases/v0.2.3.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [node/package.json](node/package.json)

</details>



The `anydoc` release pipeline is a coordinated multi-stage workflow designed to build, test, and distribute native binaries for Rust, Node.js, and Python across a wide matrix of operating systems and CPU architectures. The process is managed by GitHub Actions and ensures version consistency across all language bindings before publishing to crates.io, npm, and PyPI.

## Release Workflow Architecture

The release process is defined in [.github/workflows/release.yml:1-11](). It is triggered by the push of a version tag (e.g., `v0.1.2`) or via manual dispatch for dry-run testing [.github/workflows/release.yml:6-10]().

### Version Gating and Idempotency
The first stage of any release is the `gate` job [.github/workflows/release.yml:19-37](). It executes `scripts/check-versions.sh` to verify that the version string is identical across five critical locations:
1.  The root `Cargo.toml` [[package].version] [scripts/check-versions.sh:3-3]().
2.  The `python/Cargo.toml` [[package].version] [scripts/check-versions.sh:4-4]().
3.  The `wasm/Cargo.toml` [[package].version] [scripts/check-versions.sh:5-5]().
4.  The `node/package.json` [.version] [scripts/check-versions.sh:6-6]().
5.  The generated version guard in `node/index.js` [scripts/check-versions.sh:7-7]().

If a tag is provided, the script also ensures the tag name matches the internal version (e.g., tag `v1.2.3` for version `1.2.3`) [scripts/check-versions.sh:72-80]().

### The Build Matrix
The pipeline utilizes a parallel matrix to handle diverse platform requirements, including GNU and musl libc variants for Linux, and both Intel and Apple Silicon for macOS.

| Platform | Target Triple | Toolchain / Notes |
| :--- | :--- | :--- |
| **Linux (GNU)** | `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` | `napi-cross` with glibc 2.17 compatibility [.github/workflows/release.yml:63-70](). |
| **Linux (musl)** | `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl` | Cross-compiled using the **Zig** toolchain (v0.14.1) [.github/workflows/release.yml:71-79](). |
| **macOS** | `x86_64-apple-darwin`, `aarch64-apple-darwin` | Built on macOS runners [.github/workflows/release.yml:57-60](). |
| **Windows** | `x86_64-pc-windows-msvc` | Built on Windows 2025 runners [.github/workflows/release.yml:61-62](). |

Sources: [.github/workflows/release.yml:50-80](), [scripts/check-versions.sh:1-82]()

---

## Node.js Release Pipeline

The Node.js release relies on `napi-rs` to produce N-API compatible binary addons (`.node` files).

### Build and Artifact Assembly
1.  **Compilation**: The `build-node` job compiles the Rust code for each target in the matrix using `npm run build` within the `node/` directory [.github/workflows/release.yml:100-101]().
2.  **Artifact Upload**: Resulting `anydoc.*.node` binaries are uploaded as GitHub artifacts [.github/workflows/release.yml:102-106]().
3.  **Cross-Platform Testing**: The `test-node` job downloads these artifacts and runs `npm test` on the actual target platforms, using Docker containers for Linux (GNU/musl) and Rosetta for x64 macOS on ARM runners [.github/workflows/release.yml:108-160]().

### Publishing with Provenance
The `publish-npm` job aggregates all platform-specific binaries. It uses `napi create-npm-dirs` and `npm run artifacts` to structure the sub-packages required for npm's optional dependencies distribution model [.github/workflows/release.yml:182-185](). 

To maintain security, the job runs on `ubuntu-latest` (GitHub-hosted) to satisfy npm's requirement for **provenance attestations**, which are not supported on self-hosted runners [.github/workflows/release.yml:164-169](). Before publishing, a probe checks if the version already exists on the registry to ensure idempotency [.github/workflows/release.yml:186-195]().

Sources: [.github/workflows/release.yml:50-199](), [.github/workflows/ci.yml:33-59]()

---

## Python Release Pipeline

The Python release uses `maturin` to build wheels that bundle the PyO3-based native module.

### Maturin Wheel Construction
The release workflow includes a `build-python` job for multi-arch wheel assembly.
- **Linux**: Built using `manylinux2014` and `musllinux_1_1` images to ensure broad compatibility across distributions.
- **Architecture**: Supports `x86_64` and `aarch64` for both Linux and macOS.
- **CI Check**: In standard CI, `maturin build` is verified against the `python/Cargo.toml` manifest [.github/workflows/ci.yml:94-98]().

### Trusted Publishing
Python packages are published to PyPI using **Trusted Publishing**. This OIDC-based mechanism allows the GitHub Action to authenticate with PyPI without long-lived secrets, provided the workflow filename matches the registered publisher (`release.yml`) [.github/workflows/release.yml:1-3]().

Sources: [.github/workflows/release.yml:1-12](), [.github/workflows/ci.yml:83-98]()

---

## Release Process Flow

The following diagram illustrates the data flow from a git tag to the various package registries.

### Release Workflow Data Flow
```mermaid
graph TD
    "Tag[Git Tag v*]" --> "Gate[gate Job check-versions.sh]"
    "Gate" --> "RustTest[test-rust cargo test]"
    
    subgraph "Parallel Build Matrices"
        "Gate" --> "NodeBuild[build-node napi build]"
        "Gate" --> "PyBuild[build-python maturin build]"
    end

    "NodeBuild" --> "NodeTest[test-node npm test]"
    "NodeTest" --> "NodePub[publish-npm npm publish]"
    
    "PyBuild" --> "PyPub[publish-python PyPI Trusted Publishing]"
    
    "RustTest" --> "CargoPub[publish-crates cargo publish]"

    subgraph "Registries"
        "NodePub" --> "NPM[npm registry @firecrawl/anydoc]"
        "PyPub" --> "PyPI[PyPI firecrawl-anydoc]"
        "CargoPub" --> "Crates[crates.io anydoc]"
    end
```
Sources: [.github/workflows/release.yml:19-201]()

### Entity Mapping: Build Commands to Code Targets
This diagram maps the high-level release commands to the specific configuration files and entities they manipulate.

```mermaid
graph LR
    subgraph "Release Commands"
        "NapiBuild[npm run build]"
        "MaturinBuild[maturin build]"
        "CargoPubCmd[cargo publish]"
    end

    subgraph "Configuration Entities"
        "NapiConfig[node/package.json]"
        "PyConfig[python/Cargo.toml]"
        "RustConfig[Cargo.toml]"
    end

    subgraph "Output Artifacts"
        "NodeAddon[anydoc.*.node]"
        "PyWheel[firecrawl_anydoc-*.whl]"
        "RustCrate[anydoc-*.crate]"
    end

    "NapiBuild" -- "reads" --> "NapiConfig"
    "NapiBuild" -- "produces" --> "NodeAddon"
    
    "MaturinBuild" -- "reads" --> "PyConfig"
    "MaturinBuild" -- "produces" --> "PyWheel"
    
    "CargoPubCmd" -- "reads" --> "RustConfig"
    "CargoPubCmd" -- "produces" --> "RustCrate"
```
Sources: [.github/workflows/release.yml:100-105](), [.github/workflows/ci.yml:47-50](), [.github/workflows/ci.yml:94-95]()

---

## Safety and Idempotency

The release pipeline implements several safety checks to prevent broken or duplicate releases:
- **Stale Binding Check**: In CI, `npm run build` is executed, and any diff in `node/index.js` or `node/index.d.ts` triggers a failure, ensuring the committed bindings always match the Rust source [.github/workflows/ci.yml:51-59]().
- **Lockfile Enforcement**: All `cargo` and `npm` commands use `--locked` or `npm ci` respectively to ensure builds are reproducible and match the checked-in lockfiles [.github/workflows/release.yml:48, 98](), [.github/workflows/ci.yml:31, 45]().
- **Pre-publish Probes**: The npm publishing step checks for the existence of the version before attempting a push using `npm view`, allowing the workflow to be re-run if a single platform's build fails without failing the entire release [.github/workflows/release.yml:186-195]().
- **WASM Verification**: The `wasm` job in CI ensures that `wasm-pack build` succeeds and passes basic execution tests in Node.js before any release can be considered stable [.github/workflows/ci.yml:60-81]().

Sources: [.github/workflows/release.yml:186-195](), [.github/workflows/ci.yml:51-59](), [.github/workflows/ci.yml:60-81]()

---

# Page: Benchmark Harness

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/README.md](bench/README.md)
- [bench/convert.py](bench/convert.py)
- [bench/package-lock.json](bench/package-lock.json)
- [bench/package.json](bench/package.json)
- [examples/convert.mjs](examples/convert.mjs)
- [examples/convert.rs](examples/convert.rs)

</details>



The `bench/` directory contains an automated evaluation suite designed to measure `anydoc` against industry-standard document-to-markdown converters across speed, deterministic structure counts, and semantic quality [bench/README.md:1-5](). This parent page provides a high-level overview of the benchmarking architecture, runner scripts, and report pipeline. 

For comprehensive implementation details, environment setups, and dependency configurations, see [Running Benchmarks](#8.1). For details on ground-truth rendering, automated metrics, and LLM-based judging, see [Quality Metrics and LLM Judging](#8.2).

## Overview of the Benchmark Architecture

The benchmark harness operates on a local corpus (`samples/`) containing office, text, and presentation documents, excluding PDFs which are handled separately [bench/README.md:4-8](). It benchmarks `anydoc` against a robust competitor set including `markitdown`, `pandoc`, `docling`, `unstructured`, `mammoth + turndown`, and `LibreOffice headless` [bench/README.md:14-19]().

The suite is driven by modular Python and Node.js runner scripts located in `bench/` that execute conversions, capture performance timings, compute heuristic metrics, leverage the Anthropic Batches API for LLM judging, and aggregate results into a final Markdown report [bench/README.md:41-46]().

### Benchmark Execution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    S["SamplesCorpus" -->| "ReadDocuments" | C]
    end

    subgraph "CodeEntitySpace"
    C["bench/convert.py"] -->| "SpawnAnydocCLI" | E["examples/convert.rs"]
    C -->| "InvokePythonAPI" | MD["markitdown.MarkItDown"]
    C -->| "InvokePythonAPI" | DL["docling.document_converter.DocumentConverter"]
    C -->| "InvokeNodeScript" | JS["bench/js/mammoth_convert.js"]
    C -->| "HeadlessSubprocess" | LO["soffice --headless"]
    end

    subgraph "ArtifactSpace"
    E & MD & DL & JS & LO -->| "WriteMarkdown" | OUT["bench/out/"]
    end
```
Sources: [bench/README.md:41-49](), [bench/convert.py:43-210](), [examples/convert.rs:75-100]()

---

## Running Benchmarks

The runner scripts in `bench/convert.py` and `bench/js/mammoth_convert.js` handle execution across all competitor tools [bench/convert.py:1-210](), [bench/README.md:53-57](). Speed methodology utilizes warm-run timings, minimum execution latencies across iterations, and internal process measurements to exclude process spawn overhead for in-process library converters while preserving real-world process boundaries for CLI tools like `pandoc` and `LibreOffice` [bench/README.md:51-57]().

For detailed instructions on setting up Python virtual environments (`requirements.txt`, `requirements-heavy.txt`), Node.js dependencies (`package.json`), environment variables (`SOFFICE`, `PANDOC`), and the exact invocation flags for `bench/convert.py`, see [Running Benchmarks](#8.1).

Sources: [bench/README.md:23-57](), [bench/convert.py:1-210]()

---

## Quality Metrics and LLM Judging

To evaluate conversion fidelity beyond raw speed, the harness combines deterministic structural heuristics with semantic LLM evaluation [bench/README.md:58-69](). Deterministic metrics use regex-based structure counting (`bench/metrics.py`) and word-trigram containment to catch dropped content [bench/README.md:58-60](). Semantic evaluation utilizes ground-truth page rasterization (`bench/render_truth.py`) and pairwise blind judging via the Anthropic Message Batches API (`bench/judge.py`) [bench/README.md:61-69](). Finally, `bench/report.py` compiles timings, metrics, and judge verdicts into `bench/out/report.md` [bench/README.md:45-49]().

### Quality Assessment Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    GT["GroundTruthRendering"] -->| "RasterizePages" | PJ["PairwiseJudging"]
    end

    subgraph "CodeEntitySpace"
    R["bench/render_truth.py"] -->| "PyMuPDF fitz" | M["bench/metrics.py"]
    J["bench/judge.py"] -->| "Anthropic Batches API" | B["out/batches.jsonl"]
    RP["bench/report.py"] -->| "AggregateTimings" | REP["out/report.md"]
    end

    subgraph "ArtifactSpace"
    M -->| "StructureCounts" | REP
    J -->| "VerdictJSONL" | REP
    end
```
Sources: [bench/metrics.py:1-40](), [bench/judge.py:1-100](), [bench/report.py:1-150](), [bench/render_truth.py:1-55]()

For deeper details on scoring dimensions, prompt structuring, cost controls, and report generation, see [Quality Metrics and LLM Judging](#8.2).

---

# Page: Running Benchmarks

# Running Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/.gitignore](bench/.gitignore)
- [bench/README.md](bench/README.md)
- [bench/convert.py](bench/convert.py)
- [bench/js/mammoth_convert.js](bench/js/mammoth_convert.js)
- [bench/metrics.py](bench/metrics.py)
- [bench/package-lock.json](bench/package-lock.json)
- [bench/package.json](bench/package.json)
- [bench/requirements-heavy.txt](bench/requirements-heavy.txt)
- [bench/requirements.txt](bench/requirements.txt)
- [examples/convert.mjs](examples/convert.mjs)
- [examples/convert.rs](examples/convert.rs)

</details>



## Purpose and Scope

The benchmark harness located under the `bench/` directory measures the speed and conversion quality of `anydoc` against a curated set of well-known document-to-markdown converters (`bench/README.md:1-5]`). The scope covers text, office, and presentation document formats (with PDFs treated as out-of-scope for the core document suite) (`bench/README.md:3-5]`). This page details the benchmark architecture, dependency layout across Python and Node.js ecosystems, competitor implementations, and the precision timing methodology used to evaluate performance.

Sources: `bench/README.md:1-5]()`

---

## Competitor Set and Dependency Stack

The benchmark suite evaluates `anydoc` against six distinct competitor tools and pipelines across multiple formats (`bench/README.md:10-20]`). Because these tools span Python, Node.js, and external native binaries, the dependency layout is partitioned into lightweight Python dependencies (`bench/requirements.txt:1-5]`), heavy AI/ML-based pipelines (`bench/requirements-heavy.txt:1-3]`), and Node.js modules (`bench/package.json:1-10]`).

### Competitor Matrix

| Tool | Formats Benchmarked | Dependency File / Mechanism |
| :--- | :--- | :--- |
| `markitdown` | `docx`, `xlsx`, `xls`, `epub`, `csv`, `pptx` | `bench/requirements.txt:1-5]()` (`markitdown[all]`) |
| `pandoc` | `docx`, `odt`, `rtf`, `epub`, `csv` | External binary (`pandoc` on `PATH`) |
| `docling` | `docx`, `xlsx`, `csv`, `pptx` | `bench/requirements-heavy.txt:1-3]()` (`docling`) |
| `unstructured` | `doc`, `docx`, `odt`, `rtf`, `epub`, `xls`, `xlsx`, `csv`, `ppt`, `pptx` | `bench/requirements-heavy.txt:1-3]()` (`unstructured[all-docs]`) |
| `mammoth + turndown` | `docx` | `bench/package.json:1-10]()` (`mammoth`, `turndown`) |
| `LibreOffice` | `doc`, `docx`, `odt`, `rtf`, `xls`, `xlsx`, `xlsb`, `ppt`, `pptx`, etc. | External binary (`soffice`) + `pandoc` |

Sources: `bench/README.md:10-20]`, `bench/requirements.txt:1-5]`, `bench/requirements-heavy.txt:1-3]`, `bench/package.json:1-10]()`

---

## Harness Architecture and Orchestration (`bench/convert.py`)

The main entry point for running conversions across the sample corpus is `bench/convert.py`. It iterates over the files in the corpus, executes the designated converters, writes output Markdown into `bench/out/<tool>/<stem>.md`, and records timing rows into `bench/out/timings.jsonl` (`bench/convert.py:1-5]`).

```mermaid
title "Benchmark Orchestration Flow"

graph TD
    subgraph "Natural Language Space"
      A["Corpus Directory samples/"] --> B["Python Harness bench/convert.py"]
    end

    subgraph "Code Entity Space"
      B --> C["convert_anydoc()"]
      B --> D["convert_markitdown()"]
      B --> E["convert_docling()"]
      B --> F["convert_unstructured()"]
      B --> G["convert_pandoc()"]
      B --> H["convert_mammoth()"]
      B --> I["convert_libreoffice()"]

      C --> J["examples/convert.rs"]
      H --> K["bench/js/mammoth_convert.js"]
    end

    subgraph "Output Space"
      C & D & E & F & G & H & I --> L["bench/out/timings.jsonl"]
      C & D & E & F & G & H & I --> M["bench/out/<tool>/<stem>.md"]
    end
```

Sources: `bench/convert.py:1-17]`, `bench/README.md:41-49]()`

---

## Specialized Converter Integrations

### Mammoth + Turndown (`bench/js/mammoth_convert.js`)

Because `mammoth` targets `docx` files and outputs HTML, benchmarking against `mammoth` requires a Node.js helper script (`bench/js/mammoth_convert.js:1-7]`). The script loads `mammoth`, converts the Word document to an HTML string (`bench/js/mammoth_convert.js:26]`), passes it through `TurndownService` configured with GitHub-Flavored Markdown rules (`bench/js/mammoth_convert.js:15-16]`), and measures precise high-resolution execution times via `process.hrtime.bigint()` (`bench/js/mammoth_convert.js:25-28]`).

Sources: `bench/js/mammoth_convert.js:1-37]()`

### Unstructured and LibreOffice Pipelines

- **Unstructured**: Because `partition.auto` can segfault on certain platforms (e.g., Windows), `bench/convert.py` dispatches directly to per-format partitioners (`bench/unstructured.partition.*`) based on file extension (`bench/convert.py:92-124]`). Elements are reassembled into Markdown headers, lists, and tables via `markdownify` (`bench/convert.py:126-141]`).
- **LibreOffice**: Uses `soffice` to convert documents headlessly into intermediate HTML, which is subsequently parsed and converted to GFM via `pandoc` (`bench/convert.py:190-210]`).

Sources: `bench/convert.py:92-141]`, `bench/convert.py:190-210]()`

---

## Speed and Timing Methodology

Timing precision is critical for fair comparisons between in-process Python runtimes and compiled Rust binaries. The benchmarking methodology enforces strict warm-run discipline and internal duration reporting:

```mermaid
title "Timing and Iteration Architecture"

graph TD
    subgraph "Code Entity Space"
      N1["bench/convert.py: timed_loop()"] --> N2["time.perf_counter() Start"]
      N2 --> N3["Execution fn()"]
      N3 --> N4["time.perf_counter() End"]
      N4 --> N5["Calculate min(times) & mean"]

      N6["bench/convert.py: convert_anydoc()"] --> N7["subprocess.run(convert binary)"]
      N7 --> N8["Capture stderr & parse regex"]
      N8 --> N9["re.search(r' in ([\d.]+)ms')"]
      N9 --> N10["Record Reported CLI Duration"]
    end
```

1. **Warm Runs (`--iters`)**: Conversions are executed across a specified number of iterations (`iters`), and the harness records the *minimum* time across warm runs to eliminate cold-start noise such as dynamic library loading and disk cache misses (`bench/README.md:53-57]`, `bench/convert.py:34-41]`).
2. **In-Process vs. Process Spawn**: 
   - Python-based tools (`markitdown`, `docling`, `unstructured`) are timed directly in-process after initial model/library import (`bench/convert.py:71-88]`).
   - `anydoc` measures its own internal processing duration via elapsed time metrics reported directly on `stderr` by the compiled benchmark binary (`examples/convert.rs:75-78]`), excluding process spawn overhead (`bench/convert.py:52-64]`).
   - `pandoc` and LibreOffice timings include full process spawn overhead, reflecting how they are invoked in real-world deployments (`bench/README.md:56-57]`).

Sources: `bench/README.md:51-57]`, `bench/convert.py:34-64]`, `examples/convert.rs:75-78]()`

---

# Page: Quality Metrics and LLM Judging

# Quality Metrics and LLM Judging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/.gitignore](bench/.gitignore)
- [bench/README.md](bench/README.md)
- [bench/js/mammoth_convert.js](bench/js/mammoth_convert.js)
- [bench/judge.py](bench/judge.py)
- [bench/metrics.py](bench/metrics.py)
- [bench/package-lock.json](bench/package-lock.json)
- [bench/package.json](bench/package.json)
- [bench/render_truth.py](bench/render_truth.py)
- [bench/report.py](bench/report.py)

</details>



This page covers section 8.2 of the anydoc benchmark framework: deterministic structure metrics, ground-truth image rendering, LLM-based pairwise judging using the Anthropic Batches API, and the aggregation report pipeline (`bench/metrics.py`, `bench/render_truth.py`, `bench/judge.py`, and `bench/report.py`).

## Purpose and Scope

The benchmark suite evaluates anydoc against established converters (`markitdown`, `pandoc`, `docling`, `unstructured`, `mammoth`, and `LibreOffice`) across speed, deterministic structure counts, and LLM-assessed markdown quality [bench/README.md:1-20](). While execution speed is measured via warm in-process runs or CLI wrappers [bench/README.md:51-57](), quality is quantified through two complementary mechanisms:
1. **Deterministic Metrics (`bench/metrics.py`)**: Counts of markdown structures (headings, table rows, list items, links, footnotes) and word-trigram containment checks against anydoc outputs as a lightweight dropped-content detector [bench/README.md:58-60]().
2. **LLM Judging (`bench/render_truth.py`, `bench/judge.py`, `bench/report.py`)**: Blind pairwise evaluation using `claude-sonnet-5` via the Anthropic Message Batches API, comparing rendered ground-truth page images against competing markdown conversions [bench/README.md:61-69]().

---

## Ground-Truth Rendering (`bench/render_truth.py`)

To judge visual fidelity and structural alignment without text-only bias, `bench/render_truth.py` generates rasterized page images for renderable document types (`doc`, `docx`, `odt`, `rtf`, `xls`, `xlsx`, `xlsb`, `ppt`, `pptx`, etc.) [bench/render_truth.py:17-18]().

### Data Flow and Rendering Pipeline

```mermaid
graph TD
    A["Source Document\n(samples/)"] --> B["LibreOffice headless\n(soffice --convert-to pdf)"]
    B --> C["Temporary PDF\n(tempfile)"]
    C --> D["PyMuPDF (fitz)\nRasterize pages at target DPI"]
    D --> E["Ground Truth Images\n(bench/truth/<stem>/page-NN.png)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [bench/render_truth.py:34-52]()

1. **Format Filtering**: Iterates through files in `samples/` matching renderable extensions [bench/render_truth.py:30-32]().
2. **Headless Conversion**: Invokes LibreOffice (`soffice --headless --convert-to pdf`) inside a temporary directory to compile office documents and presentations into clean intermediate PDFs [bench/render_truth.py:38-41]().
3. **Rasterization**: Uses PyMuPDF (`fitz`) to open the PDF, rendering up to `--max-pages` (default `6`) pages into PNG pixmaps at `--dpi` (default `100`) [bench/render_truth.py:46-50]().
4. **Storage**: Saves outputs into `bench/truth/<stem>/page-NN.png` [bench/render_truth.py:35,50](). EPUB and CSV formats skip this pipeline; EPUB ground truth is extracted as plain text directly from source XHTML files during judging [bench/README.md:61-63]().

---

## Deterministic Quality Metrics (`bench/metrics.py`)

`bench/metrics.py` parses all generated markdown outputs in `out/<tool>/<stem>.md` to extract structural element counts and evaluate word-trigram containment against anydoc [bench/metrics.py:1-6]().

### Structural Regex Extractors
The script relies on regular expressions defined at module scope to count formatting nodes [bench/metrics.py:14-19]():
- **Headings**: `re.compile(r"^#{1,6}\s", re.M)` [bench/metrics.py:14]()
- **Table Rows**: `re.compile(r"^\s*\|.*\|\s*$", re.M)` minus separator rows `re.compile(r"^\s*\|[\s:|-]+\|\s*$", re.M)` [bench/metrics.py:15-16]()
- **List Items**: `re.compile(r"^\s*(?:[-*+]|\d+[.)])\s", re.M)` [bench/metrics.py:17]()
- **Links**: `re.compile(r"\[[^\]]*\]\([^)]+\)")` [bench/metrics.py:18]()
- **Footnotes**: `re.compile(r"^\[\^[^\]]+\]:", re.M)` [bench/metrics.py:19]()

### Trigram Containment Algorithm
To detect missing text content without a reference corpus, `bench/metrics.py` tokenizes markdown into lowercase words and builds word-level trigram sets [bench/metrics.py:22-24]():

```python
def trigrams(text: str) -> set:
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i:i + 3]) for i in range(len(words) - 2)}

def containment(a: set, b: set) -> float:
    return len(a & b) / len(a) if a else 1.0
```
Sources: [bench/metrics.py:22-28]()

For every competitor output, the script computes:
- `anydoc_recall_here`: The proportion of anydoc's trigrams present in the competitor's output [bench/metrics.py:61]().
- `here_recall_anydoc`: The proportion of the competitor's trigrams present in anydoc's output [bench/metrics.py:62]().

The aggregated results are written to `out/metrics.json` [bench/metrics.py:65-66]().

---

## LLM Judging Pipeline (`bench/judge.py`)

`bench/judge.py` manages pairwise evaluations of anydoc against competitors using Anthropic's Message Batches API for cost efficiency (50% batch discount) [bench/README.md:61-69]().

### Judging Architecture and Control Flow

```mermaid
graph TD
    A["bench/judge.py"] --> B["Load .env / ANTHROPIC_API_KEY"]
    B --> C["Build Tasks\n(Pairs: anydoc vs opponent)"]
    C --> D["Check out/batches.jsonl & out/judge.jsonl\n(Resume unjudged pairs)"]
    D --> E{Batch Open?}
    E -- "Yes" --> F["Poll Anthropic Batches API"]
    E -- "No" --> G["Chunk Payloads & Submit New Batch"]
    F --> H["Harvest Completed Results"]
    G --> H
    H --> I["Parse JSON Verdicts (A/B swap check)"]
    I --> J["Journal to out/judge.jsonl"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [bench/judge.py:1-174]()

### Rubric and Prompt Structure
Each document pair is judged twice with A and B positions swapped to eliminate position bias [bench/README.md:61-62](). The prompt instructs the model (`claude-sonnet-5` by default) to score both outputs from `1` to `5` across four dimensions [bench/judge.py:46,60-65]():
1. **completeness**: All source content present as markdown, nothing invented [bench/judge.py:61-62]().
2. **structure**: Headings, lists, and tables match document structure [bench/judge.py:63]()
3. **formatting**: Bold, italic, link, and footnote fidelity [bench/judge.py:64]()
4. **cleanliness**: No artifacts, garbage text, raw HTML, or broken markdown/escaping [bench/judge.py:65]()

```mermaid
classDiagram
    class JudgePayload {
        +string stem
        +string format
        +string opponent
        +string order
        +build_content()
        +parse_verdict()
    }
    class Journal {
        +Path judge_path
        +Path batch_path
        +harvest_batches()
        +submit_batch()
    }
    class VerdictRecord {
        +string winner
        +dict scores
        +string reason
        +float ts
    }
    JudgePayload --> VerdictRecord : produces
    Journal --> VerdictRecord : logs
```
Sources: [bench/judge.py:110-174]()

### Positional Inconsistency and Tie-Breaking
If a document is judged twice with opposing winners due to position bias (e.g., A wins when placed first, but B wins when placed first), the verdict defaults to a `tie` [bench/README.md:64-65](), [bench/report.py:60-63]().

---

## Final Report Generation (`bench/report.py`)

`bench/report.py` aggregates data from `out/timings.jsonl`, `out/metrics.json`, and `out/judge.jsonl` into a unified Markdown report at `out/report.md` [bench/report.py:1-9]().

### Report Sections
1. **Speed**: Tables categorized by format detailing file counts, total megabytes processed, median milliseconds per conversion, and throughput in megabytes per second [bench/report.py:22-37]().
2. **LLM Judge**: Win/loss/tie ratios per format and opponent, omitting positional ties from win-rate calculations [bench/report.py:50-80]().
3. **Coverage, Speed, and Judge Scores**: Macro-averaged scores (0–100 scale derived from 1–5 rubrics) across completeness, structure, formatting, and cleanliness dimensions [bench/report.py:135-171]().

---

## Sources

- [bench/README.md]()
- [bench/package-lock.json]()
- [bench/package.json]()
- [bench/judge.py]()
- [bench/render_truth.py]()
- [bench/report.py]()
- [bench/.gitignore]()
- [bench/js/mammoth_convert.js]()
- [bench/metrics.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [src/error.rs](src/error.rs)
- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/model/inline.rs](src/model/inline.rs)
- [src/model/list.rs](src/model/list.rs)
- [src/model/mod.rs](src/model/mod.rs)
- [tests/snapshots.rs](tests/snapshots.rs)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `anydoc` codebase. It serves as a comprehensive reference linking document processing terminology to concrete Rust types, modules, and functions.

## Core Domain Concepts and Architecture

This section covers internal abstractions used to normalize diverse document structures into a unified format before rendering.

### Document Model & Inlines
*   **Document Model (`Document`, `Block`, `Inline`)**: The core intermediate representation (IR) defined in `src/model/mod.rs` [src/model/mod.rs:29-38]() and `src/model/inline.rs` [src/model/inline.rs:4-39](). It decouples parsing logic from Markdown rendering, ensuring uniform output across all input formats.
*   **InlineWalker**: A shared utility pattern used across format parsers to traverse and flatten run-level text, formatting styles, and inline elements.
*   **CellSlot**: An internal coordinate tracking mechanism used during grid layout and table merge resolution (`src/model/table.rs`) to handle spanned rows and columns.
*   **Norm (`clean_text`, normalization)**: Text cleaning and whitespace normalization routines located in `src/shared/text.rs` that strip control characters, normalize line endings, and sanitize text streams.

**Diagram: Natural Language Space to Code Entity Space - Document Model Traversal**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ParsedDocumentBody"]
        B["TextRunsAndFormatting"]
        C["EmbeddedBinaryAssets"]
    end

    subgraph "CodeEntitySpace"
        D["src::model::Document"]
        E["src::model::Block"]
        F["src::model::Inline"]
        G["src::model::Asset"]
    end

    A -->|"parsed into"| D
    D -->|"contains Vec of"| E
    E -->|"contains Vec of"| F
    D -->|"retains bytes in"| G
```
Sources: [src/model/mod.rs:29-38](), [src/model/block.rs:1-10](), [src/model/inline.rs:4-39](), [src/model/asset.rs:1-10]()

---

### Error Handling & Safety
*   **NeedsOcr**: A variant of `ConvertError` (`src/error.rs`) indicating that a PDF contains scanned or image-only pages that cannot be parsed locally without optical character recognition [src/error.rs:20-25]().
*   **STRICT_ANNOTATIONS**: A configuration constant in snapshot tests (`tests/snapshots.rs`) that enforces strict matching against annotated malformed fixture outcomes (`recovers`, `skips`, `ignores`, `errors`) [tests/snapshots.rs:53-76]().

**Diagram: Natural Language Space to Code Entity Space - Error Propagation**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ScannedPDFPageError"]
        B["CorruptedFileStructure"]
        C["ExceededDecompressionLimit"]
    end

    subgraph "CodeEntitySpace"
        D["src::error::ConvertError::NeedsOcr"]
        E["src::error::ConvertError::Malformed"]
        F["src::error::ConvertError::ResourceLimit"]
    end

    A -->|"surfaced as"| D
    B -->|"surfaced as"| E
    C -->|"surfaced as"| F
```
Sources: [src/error.rs:14-52](), [tests/snapshots.rs:53-76]()

---

## Container Formats and Specifications

*   **GFM (GitHub-Flavored Markdown)**: The target serialization format produced by `src/render/markdown/`, supporting standard Markdown extensions such as task lists, tables, and fenced code blocks [src/render/markdown/mod.rs:1-15]().
*   **OPC (Open Packaging Conventions)**: The ISO/IEC 29500-2 ZIP-based package format used by modern Office documents (`.docx`, `.pptx`, `.xlsx`), handled via `src/package/` [src/package/archive.rs:1-20]().
*   **CFB / OLE2 (Compound File Binary)**: The legacy structured storage format used by pre-2007 Microsoft Office files (`.doc`, `.ppt`, `.xls`), parsed via OLE stream navigation utilities [src/shared/binary.rs:1-20]().

Sources: [src/render/markdown/mod.rs:1-15](), [src/package/archive.rs:1-20](), [src/shared/binary.rs:1-20]()

---

## Parser Jargon and Binary Structures

*   **SPRM (Single Property Modifier)**: Compact binary opcodes utilized within legacy Word (`.doc`) files to specify formatting changes and property modifications (`src/formats/doc/sprm.rs`) [src/formats/doc/sprm.rs:1-15]().
*   **STSH (Style Sheet)**: The style hierarchy and table structure in legacy `.doc` files that defines inheritance chains for paragraph and character styles (`src/formats/doc/stsh.rs`) [src/formats/doc/stsh.rs:1-10]().
*   **OMML (Office Math Markup Language)**: The XML-based mathematical notation used in OOXML documents, converted to LaTeX representations by `src/shared/math/` [src/shared/math/omml.rs:1-15]().
*   **DrawingML / VML / OfficeArt**: Microsoft's vector graphics and drawing formats embedded within Office documents. Parsers extract or normalize these into visual assets or alt-text descriptions via `src/shared/office_art/` [src/shared/office_art.rs:1-20]().
*   **numfmt**: The spreadsheet number-formatting engine (`src/formats/sheet/numfmt.rs`) responsible for parsing and formatting Excel/OpenDocument numeric cell values according to format strings [src/formats/sheet/numfmt.rs:1-15]().

Sources: [src/formats/doc/sprm.rs:1-15](), [src/formats/doc/stsh.rs:1-10](), [src/shared/math/omml.rs:1-15](), [src/shared/office_art.rs:1-20](), [src/formats/sheet/numfmt.rs:1-15]()

---

## Bindings and Ecosystem Terminology

*   **napi-rs**: The framework used to build native Node.js addons in Rust for `@firecrawl/anydoc` (`node/`) [node/README.md:1-10]().
*   **abi3**: The stable CPython ABI feature utilized by PyO3 to build Python wheels (`python/`) that run across multiple Python minor versions without recompilation.
*   **WASI (WebAssembly System Interface)**: The system interface standard allowing the `@firecrawl/anydoc-wasm` package to execute document parsing inside browser environments and non-Node WebAssembly runtimes (`wasm/`) [wasm/README.md:1-10]().
*   **insta snapshot**: The snapshot testing library (`insta`) used in integration and corpus tests (`tests/snapshots.rs`) to capture and verify exact Markdown output strings against reference fixtures [tests/snapshots.rs:1-71]().

Sources: [node/README.md:1-10](), [python/README.md:1-10](), [wasm/README.md:1-10](), [tests/snapshots.rs:1-71]()