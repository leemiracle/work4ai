<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 7 Import, Export and Interchange · fetched 2026-11-16 -->

# Import, Export and Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/export.rs](crates/engine/src/cmd/export.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/epub/src/lib.rs](crates/epub/src/lib.rs)
- [crates/epub/tests/export_tag_styles.rs](crates/epub/tests/export_tag_styles.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)

</details>



DesignCraft provides robust interchange and publishing pipelines that support round-trip file compatibility with Adobe InDesign via IDML packages [crates/idml/src/import.rs:44-51](), layout output as professional PDFs [crates/engine/src/cmd/export.rs:12-14](), reflowable and fixed-layout EPUBs, HTML documents, PowerPoint presentations [crates/engine/src/cmd/export.rs:15-31](), and rich text imports from external office formats. 

The interchange architecture centers around pure data structures in `designcraft-doc` [crates/doc/src/lib.rs:1-5]() serialized into domain-specific serialization modules and crates (`designcraft-idml`, `designcraft-pdf`, `designcraft-epub`, and `textimport`).

Spread and Document Interchange Architecture
```mermaid
graph TD
    A["InDesign IDML Package"] --> B["designcraft-idml::import_idml()"]
    B --> C["designcraft-doc::Document"]
    C --> D["designcraft-idml::export_idml()"]
    C --> E["designcraft-pdf::export_pdf()"]
    C --> F["designcraft-epub::export_epub()"]
    C --> G["designcraft-engine::export_pptx()"]
    
    subgraph "Natural Language Space"
        H["IDML Package Import & Export"]
        I["Publishing & Digital Output"]
    end
    
    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
        C
    end
```
Sources: `crates/idml/src/import.rs:44-51]`, `crates/idml/src/export.rs:44-46]`, `crates/engine/src/cmd/export.rs:10-36]`

---

## 7.1 IDML Interchange

The IDML subsystem manages package unpacking, safety bounds checking [crates/idml/src/import.rs:143-147](), XML parsing of `designmap.xml` [crates/idml/src/import.rs:81-85](), mapping of spreads, master spreads, stories, typography styles, color swatches [crates/idml/src/import.rs:61-127](), and name table translation [crates/idml/src/names.rs:1-8](). Round-trip fidelity is verified through comprehensive test suites such as `magazine_round_trips_through_idml` [crates/engine/src/tests_idml.rs:25-92]().

For deep technical details on package safety limits, part mappings, and test fixtures, see [IDML Interchange](#7.1).

Sources: `crates/idml/src/import.rs:44-147]`, `crates/idml/src/names.rs:1-8]`, `crates/engine/src/tests_idml.rs:25-92]`

---

## 7.2 PDF Export and Printing

PDF generation is driven by command specifications like `file.exportPdf` [crates/engine/src/cmd/export.rs:12-14]() and `file.printBooklet` [crates/engine/src/cmd/export.rs:23-25](). It handles color spaces, transparency flattening, vector font subsetting, bleed and crop marks, and booklet imposition.

For complete documentation on PDF/X-4 compliance, sheet geometries, and print commands, see [PDF Export and Printing](#7.2).

Sources: `crates/engine/src/cmd/export.rs:10-57]`, `crates/pdf/`

---

## 7.3 EPUB, HTML and PPTX Export

Digital publishing targets include reflowable and fixed-layout EPUB 3 generation [crates/epub/src/lib.rs:1-8](), self-contained HTML exports with inline styles [crates/engine/src/cmd/export.rs:26-28](), and PowerPoint (`PPTX`) presentation generation mapping document pages to editable slides, shapes, and tables [crates/engine/src/cmd/export.rs:29-31]().

For details on reading order resolution, CSS tag mapping [crates/epub/tests/export_tag_styles.rs:1-148](), and export options, see [EPUB, HTML and PPTX Export](#7.3).

Sources: `crates/epub/src/lib.rs:1-8]`, `crates/engine/src/cmd/export.rs:15-34]`, `crates/epub/tests/export_tag_styles.rs:1-148]`

---

## 7.4 Text Import (DOCX, RTF, XLSX, Tagged)

The `textimport` crate provides parsers for external document formats including Microsoft Word (`DOCX`), Rich Text Format (`RTF`), spreadsheets (`XLSX`), and Adobe Tagged Text. It handles hierarchical numbering, XML/DTD schema handling, and text stream conversion into native story structures.

For specifics on parser implementations and native document format mappings, see [Text Import (DOCX, RTF, XLSX, Tagged)](#7.4).

Sources: `crates/engine/src/cmd/export.rs:32-34]`, `crates/doc/src/lib.rs:1-40]`

---

