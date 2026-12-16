<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 5 File Formats: Import and Export · fetched 2026-11-16 -->

# File Formats: Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/fileio/encode.rs](crates/engine/src/cmd/fileio/encode.rs)
- [crates/engine/src/cmd/fileio/export.rs](crates/engine/src/cmd/fileio/export.rs)
- [crates/engine/src/cmd/fileio/mod.rs](crates/engine/src/cmd/fileio/mod.rs)
- [crates/engine/src/cmd/fileio/tests.rs](crates/engine/src/cmd/fileio/tests.rs)
- [crates/engine/src/tests_file.rs](crates/engine/src/tests_file.rs)
- [crates/mcp/src/tests_fileio.rs](crates/mcp/src/tests_fileio.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



The file I/O subsystem governs all data ingestion, serialization, saving, and exporting across desktop, web, CLI, and MCP interfaces in VectorCraft. Centered around `crates/engine/src/cmd/fileio/mod.rs`, the subsystem manages format detection, typed option parsing, atomic writes, and batched export jobs [crates/engine/src/cmd/fileio/mod.rs:1-41]().

---

## Architecture and Format Pipelines

The subsystem translates external file bytes into internal document structures via `document.open` [crates/engine/src/cmd/fileio/mod.rs:77-84]() and serializes or exports active documents via `document.serialize` and `document.export` [crates/engine/src/cmd/fileio/mod.rs:86-93]() and `crates/engine/src/cmd/fileio/export.rs:16-54](). 

### Diagram: Import Pipeline Mapping (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["User Open Request"] --> B["document.open Command"]
    B --> C["load::open (crates/engine/src/cmd/fileio/load.rs)"]
    C --> D["Format Detection (detect)"]
    D --> E["Native VectorCraft File (native_file)"]
    D --> F["SVG Document (import_svg)"]
    D --> G["PDF / AI Document (page_document)"]
    D --> H["Raster Image (raster_image)"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `crates/engine/src/cmd/fileio/mod.rs:42-70`, `crates/engine/src/cmd/fileio/load.rs:1-60`*

### Diagram: Export Pipeline Mapping (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["Export / Serialize Request"] --> B["document.export or document.serialize"]
    B --> C["export::serialize / export (crates/engine/src/cmd/fileio/export.rs)"]
    C --> D["Select Source Document (export_source)"]
    D --> E["Encode All Formats (encode_all)"]
    E --> F["Format Specific Encoders (crates/engine/src/cmd/fileio/encode.rs)"]
    F --> G["Atomic File Writes / Return Base64"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `crates/engine/src/cmd/fileio/export.rs:1-55`, `crates/engine/src/cmd/fileio/encode.rs:1-85`*

---

## 5.1. fileio Command Layer and Export Encoding

The command layer manages native save and load routines, format tables (`FORMATS`), Export for Screens (`document.exportForScreens`), and multi-format serialization. Options are parsed into typed structures like `ArtboardPick` and `RasterOptions` to govern bounds, resolutions, and output scales.

For details, see [fileio Command Layer and Export Encoding](#5.1).

*Sources: `crates/engine/src/cmd/fileio/mod.rs:1-70`, `crates/engine/src/cmd/fileio/encode.rs:20-150`*

---

## 5.2. SVG Import/Export

VectorCraft relies on `vectorcraft-svg` for robust Scalable Vector Graphics workflows. This includes usvg-based import processing, handling CSS styling layers, preserving text fidelity, configuring profiles, and conducting automated roundtrip tests.

For details, see [SVG Import/Export](#5.2).

*Sources: `crates/engine/src/cmd/fileio/load.rs:45-55`, `crates/engine/src/cmd/fileio/svg.rs:1-20`*

---

## 5.3. PDF Subsystem

PDF and Illustrator compatibility (`.pdf`, `.ai`, `.ait`) is implemented via the `krilla` rendering and document engine. The subsystem handles settings, standard profiles, encryption, printer's marks, bleed boxes, layers, and interactive form structures.

For details, see [PDF Subsystem](#5.3).

*Sources: `crates/engine/src/cmd/fileio/pdf.rs:1-30`, `crates/engine/src/cmd/fileio/pdfimport.rs:1-35`*

---

## 5.4. Other Formats: EPS, DXF/CAD, Metafiles, Trace

Interoperability with legacy or specialized vector formats includes PostScript/EPS interpreters, DXF CAD file importers, Windows Metafile (EMF/WMF) scene interpreters, and bitmap trace-to-vector utilities.

For details, see [Other Formats: EPS, DXF/CAD, Metafiles, Trace](#5.4).

*Sources: `crates/engine/src/cmd/fileio/eps.rs:1-20`, `crates/engine/src/cmd/fileio/dxf.rs:1-20`, `crates/engine/src/cmd/fileio/metafile.rs:1-20`*

---

## 5.5. Printing and Prepress

Prepress operations control physical output through print commands, ink separations, color plate generation, overprint attributes, flattener presets for complex transparencies, and professional printer marks.

For details, see [Printing and Prepress](#5.5).

*Sources: `crates/engine/src/cmd/fileio/save.rs:30-65`*

---

