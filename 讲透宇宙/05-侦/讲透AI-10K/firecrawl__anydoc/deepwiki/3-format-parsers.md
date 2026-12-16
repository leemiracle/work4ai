<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 3 Format Parsers · fetched 2026-11-19 -->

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

