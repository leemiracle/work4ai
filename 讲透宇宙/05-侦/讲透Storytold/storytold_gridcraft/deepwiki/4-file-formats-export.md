<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 4 File Formats & Export · fetched 2026-11-16 -->

# File Formats & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/xlsx/src/lib.rs](crates/xlsx/src/lib.rs)
- [crates/xlsx/src/pivot.rs](crates/xlsx/src/pivot.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of GridCraft's file formats, round-tripping subsystems, and export capabilities. GridCraft implements a clean-room parser and writer for Office Open XML SpreadsheetML (`.xlsx`/`.xlsm`) packages and CSV files, bounded for memory safety and WebAssembly compatibility [crates/xlsx/src/lib.rs:1-12](). Additionally, it includes a self-contained PDF generation engine and a layout toolkit for charts and sparklines.

For fine-grained technical details, implementation mechanics, and test corpora, refer to the child pages:
- [XLSX Reader/Writer](#4.1)
- [PDF Export & Chart Rendering](#4.2)

---

## 4.1 XLSX & CSV Interoperability

GridCraft interacts with external spreadsheet ecosystems by providing package-level parsing and serialization that operates entirely on byte slices without relying on direct file system access [crates/xlsx/src/lib.rs:1-5](). The crate `crates/xlsx` exposes format sniffing [crates/xlsx/src/lib.rs:100-117](), lenient error recovery reporting (`ReadReport`) [crates/xlsx/src/lib.rs:50-62](), and domain-specific translation for complex OOXML structures such as PivotTables [crates/xlsx/src/pivot.rs:1-13], styles [crates/xlsx/src/lib.rs:22](), and embedded drawings [crates/xlsx/src/lib.rs:15]().

```
Title: File Format Pipeline and Code Entities

graph TD
    BytesIn["User Byte Slice"] --> Sniff["sniff() [crates/xlsx/src/lib.rs:100-117]"]
    Sniff -->|PK Zip Header| ReadXlsx["read_xlsx() [crates/xlsx/src/lib.rs:65-67]"]
    Sniff -->|Text Content| ReadCsv["read_csv() [crates/xlsx/src/lib.rs:34]"]
    ReadXlsx --> Workbook["Workbook Model [crates/model]"]
    Workbook --> WriteXlsx["write_xlsx() [crates/xlsx/src/lib.rs:70-72]"]
    WriteXlsx --> ErrHandling["IoError [crates/xlsx/src/lib.rs:37-47]"]
```
Sources: `crates/xlsx/src/lib.rs:34-117`

For details on package structures, cell caching, and pivot tables, see [XLSX Reader/Writer](#4.1).

---

## 4.2 Document Export & Chart Rendering

GridCraft features a self-contained PDF 1.7 writer (`crates/pdf`) that supports standard 14 PostScript fonts, text width metrics [crates/pdf/src/lib.rs:147-150](), character encoding translation, and vector primitives without external dependencies [crates/pdf/src/lib.rs:1-10](). Alongside document export, the charting subsystem (`crates/chart`) handles toolkit-agnostic chart layouts, axis scale computations, and sparkline rendering.

```
Title: PDF Metrics and Text Rendering Entities

graph TD
    RawText["String Input"] --> TextWidth["text_width() [crates/pdf/src/lib.rs:147-150]"]
    TextWidth --> FontTarget["Font [crates/pdf/src/lib.rs:22-37]"]
    FontTarget --> CharWidth["char_width() [crates/pdf/src/lib.rs:120-144]"]
    RawText --> Encoding["win_ansi() [crates/pdf/src/lib.rs:153-189]"]
    Encoding --> PdfStream["PDF Output Stream"]
```
Sources: `crates/pdf/src/lib.rs:22-189`

For details on PDF layout calculations and chart coordinate mapping, see [PDF Export & Chart Rendering](#4.2).

---

