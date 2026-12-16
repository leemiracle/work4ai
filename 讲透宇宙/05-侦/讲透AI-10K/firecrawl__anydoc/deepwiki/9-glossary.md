<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 9 Glossary · fetched 2026-11-19 -->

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