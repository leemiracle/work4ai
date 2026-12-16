<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 5 File Formats and Rendering Output · fetched 2026-11-16 -->

# File Formats and Rendering Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/Cargo.toml](crates/doc/Cargo.toml)
- [crates/doc/src/encoding.rs](crates/doc/src/encoding.rs)
- [crates/doc/src/zip_guard.rs](crates/doc/src/zip_guard.rs)
- [crates/docx/src/lib.rs](crates/docx/src/lib.rs)
- [crates/docx/src/package.rs](crates/docx/src/package.rs)
- [crates/formats/src/html.rs](crates/formats/src/html.rs)
- [crates/formats/src/latex.rs](crates/formats/src/latex.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/markdown.rs](crates/formats/src/markdown.rs)
- [crates/formats/src/model.rs](crates/formats/src/model.rs)
- [crates/formats/src/odt.rs](crates/formats/src/odt.rs)
- [crates/formats/src/odt/import.rs](crates/formats/src/odt/import.rs)
- [crates/formats/src/rtf.rs](crates/formats/src/rtf.rs)
- [crates/formats/src/sheet.rs](crates/formats/src/sheet.rs)
- [crates/formats/src/tests.rs](crates/formats/src/tests.rs)

</details>



This page provides an overview of how WordCraft handles document persistence, external file format conversions, rasterization, and vector PDF exports. The system leverages dedicated crates to serialize internal structures into ECMA-376 OOXML (`wordcraft-docx`) [crates/docx/src/lib.rs:1-38](), convert lightweight/legacy representations via `wordcraft-formats` [crates/formats/src/lib.rs:1-81](), handle binary legacy formats, and render or export final pages.

As a parent page, this section offers a high-level architectural view. For deep technical details, refer to the child pages.

---

## 5.1 DOCX Writer

The DOCX writer serializes an in-memory `wordcraft_doc::Document` into a valid Office Open XML (OOXML) package conforming to ECMA-376 / ISO/IEC 29500 WordprocessingML [crates/docx/src/lib.rs:1-38](). The serialization workflow builds an Open Packaging Conventions (OPC) container, manages part relationships (`PartRels`), flattens story structures, serializes fields, tracked revisions, Table of Contents Structured Document Tags (SDTs), embedded media assets, and bibliographies [crates/docx/src/package.rs:18-51]().

For details, see [DOCX Writer](#5.1).

Sources: `crates/docx/src/lib.rs:1-38`, `crates/docx/src/package.rs:18-51` [crates/docx/src/lib.rs:1-38](), [crates/docx/src/package.rs:18-51]()

---

## 5.2 DOCX Reader and XML Utilities

The DOCX reader parses WordprocessingML packages, transforming compressed archives into `wordcraft_doc::Document` structures [crates/docx/src/lib.rs:1-7](). It incorporates robust XML parsing strategies via `quick-xml` coupled with safety constraints on element nesting, decompressed size limits, and zip entry ceilings to prevent panics on malformed files. It also handles password-protected packages, unit conversions, and Flat OPC / Word 2003 XML documents [crates/docx/src/lib.rs:29-55]().

For details, see [DOCX Reader and XML Utilities](#5.2).

Sources: `crates/docx/src/lib.rs:29-55` [crates/docx/src/lib.rs:29-55]()

---

## 5.3 Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)

WordCraft supports bidirectional import and export for a rich set of alternative text and markup formats through the `wordcraft-formats` crate [crates/formats/src/lib.rs:1-81](). Every format maps through a common flow model (`model::Flow`) [crates/formats/src/model.rs:1-4], translating native syntax trees to and from core document abstractions (`Document`) via `model::to_doc` and `model::from_doc` [crates/formats/src/model.rs:1-29]. Spreadsheet files (`.xlsx`, `.xls`, `.ods`) are also parsed as mail-merge recipient lists [crates/formats/src/sheet.rs:1-44].

For details, see [Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)](#5.3).

Sources: `crates/formats/src/lib.rs:1-81`, `crates/formats/src/model.rs:1-29`, `crates/formats/src/sheet.rs:1-44` [crates/formats/src/lib.rs:1-81](), [crates/formats/src/model.rs:1-29](), [crates/formats/src/sheet.rs:1-44]()

---

## 5.4 Raster Rendering and PDF Export

Visual output splits into interactive rasterization and high-fidelity vector distribution. The `wordcraft-render` engine consumes display lists from the layout pipeline, rendering pages into pixel buffers utilizing `vello_cpu`. Concurrently, the vector PDF export pipeline targets high-quality document preservation, tags, glyph mapping, and navigation.

For details, see [Raster Rendering and PDF Export](#5.4).

Sources: `crates/formats/src/lib.rs:35-81` [crates/formats/src/lib.rs:35-81]()

---

## 5.5 Legacy Binary Formats: .doc and Metafiles

WordCraft provides specialized parsers for legacy binary inputs. The `wordcraft-docbin` module reads legacy Word `.doc` files (unpacking the FIB, piece tables, SPRMs, OfficeArt, and styles), while `wordcraft-metafile` parses and renders Windows Metafiles (`.wmf`) and Enhanced Metafiles (`.emf`).

For details, see [Legacy Binary Formats: .doc and Metafiles](#5.5).

Sources: `crates/docx/src/lib.rs:1-38` [crates/docx/src/lib.rs:1-38]()

---

## Architecture and Code Entity Mapping

The following diagrams bridge the natural language concepts of file serialization, format conversions, and rendering backends to their concrete code entities within the workspace.

### Diagram 1: Package Read/Write and Flow Conversions

```mermaid
graph TD
    subgraph "Natural Language Space"
        DocxRead["DOCX Package Reader"]
        DocxWrite["DOCX Package Writer"]
        FormatImport["Alternative Format Importer"]
    end

    subgraph "Code Entity Space"
        ReadFn["wordcraft_docx::read"]
        WriteFn["wordcraft_docx::write"]
        ImportFn["wordcraft_formats::import"]
        ExportFn["wordcraft_formats::export"]
        DocStruct["wordcraft_doc::Document"]
        FlowModel["wordcraft_formats::model::Flow"]
    end

    DocxRead --> ReadFn
    DocxWrite --> WriteFn
    FormatImport --> ImportFn

    ReadFn --> DocStruct
    WriteFn --> DocStruct
    ImportFn --> FlowModel
    FlowModel --> DocStruct
    DocStruct --> ExportFn
```
Sources: `crates/docx/src/lib.rs:33-38`, `crates/formats/src/lib.rs:35-81` [crates/docx/src/lib.rs:33-38](), [crates/formats/src/lib.rs:35-81]()

### Diagram 2: Spreadsheet and Render Operations

```mermaid
graph TD
    subgraph "Natural Language Space"
        SheetReader["Mail-Merge Sheet Reader"]
        PageRasterizer["Rasterizer Engine"]
    end

    subgraph "Code Entity Space"
        SheetExt["wordcraft_formats::sheet::read_rows"]
        SheetDetect["wordcraft_formats::sheet::detect"]
        RenderPage["wordcraft_render::render_page"]
        RenderRegion["wordcraft_render::render_region"]
        DocStruct["wordcraft_doc::Document"]
    end

    SheetReader --> SheetDetect
    SheetReader --> SheetExt
    PageRasterizer --> RenderPage
    PageRasterizer --> RenderRegion
    
    SheetExt --> DocStruct
```
Sources: `crates/formats/src/sheet.rs:96-146` [crates/formats/src/sheet.rs:96-146]()

---

