<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 4 Excel Handler (.xlsx) · fetched 2026-11-19 -->

# Excel Handler (.xlsx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)

</details>



The `ExcelHandler` is a comprehensive partial-class system dedicated to reading, writing, and querying Excel SpreadsheetML (`.xlsx`) files. It provides a rich API to traverse workbook structures, mutate sheets, ranges, cells, charts, pivot tables, and other embedded entities while preserving OpenXML schema integrity and Excel behavioral nuances. This handler implements the universal `IDocumentHandler` interface to integrate seamlessly into the OfficeCLI architecture.

## Purpose and Scope

The `ExcelHandler` manages core `.xlsx` features and exposes a path-based API to access or modify individual workbook elements. It splits its implementation across focused file modules:

- **Querying**: `ExcelHandler.Query.cs` and related selector parsers [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140]()
- **Mutations & Additions**: `ExcelHandler.Add.cs`, `ExcelHandler.Set.cs`, and format-specific helpers [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131]()
- **Removals**: `ExcelHandler.Remove.cs` with structural and formula reference shifting [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137]()
- **Utilities**: `ExcelHandler.Helpers.cs` for unit conversions, color mappings, and range expansions [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:1-152]()

As a parent page, this document provides a high-level overview of the subsystem. Detailed technical breakdowns are delegated to dedicated child pages.

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131](), [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:1-152]()

---

## Architecture and Natural-to-Code Entity Mapping

The `ExcelHandler` controls a `SpreadsheetDocument` instance from the OpenXML SDK, mapping spreadsheet semantics into the universal `DocumentNode` tree model. It supports multiple addressing schemes, including DOM-style XPath paths (`/Sheet1/row[1]/cell[1]`), Excel native bang notation (`Sheet1!A1:D10`) via `NormalizeExcelPath` [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:81-82](), and whole-column/row reference expansions (`B:B`, `1:1`) via `TryExpandAxisRef` [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59]().

### Diagram: Excel Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sheet and Cell Paths (e.g. Sheet1!A1)"]
        B["Cell Styles & Formatting"]
        C["Charts, Tables, Drawings"]
        D["Named Ranges and Defined Names"]
        E["Conditional Formatting"]
        F["Data Validation"]
    end

    subgraph "Code Entity Space"
        A1["NormalizeExcelPath() in ExcelHandler.Set.cs"]
        A2["FindWorksheet() in ExcelHandler.Set.cs"]
        B1["ExcelStyleManager (Core/ExcelStyleManager.cs)"]
        C1["DrawingsPart in ExcelHandler.Query.cs / ExcelHandler.Add.cs"]
        C2["ChartHelper (Core/Chart/ChartHelper.cs)"]
        D1["DefinedNames collection in ExcelHandler.Query.cs / ExcelHandler.Add.cs"]
        E1["AddCf() in ExcelHandler.Add.cs"]
        E2["AddDataBar() in ExcelHandler.Add.cs"]
        F1["AddValidation() in ExcelHandler.Add.cs"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    C --> C2
    D --> D1
    E --> E1
    E --> E2
    F --> F1
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-116](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:63-137](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:81-83]()

---

## Subsystems and Child Page Index

The Excel handling subsystem is organized into seven key functional areas covered by child pages:

### 4.1 Reading and Querying Workbooks
Covers `ExcelHandler.Query.cs`, `Query.Cf.cs`, `Query.RowWhere.cs`, `Selector.cs`, and helper partials. Implements `Get()` and `Query()` traversal, bang-notation path normalization, sparse-range cell materialization, Shared String Table (SST) resolution, style extraction, conditional formatting readback, and drawing anchor parsing.
- For details, see [Reading and Querying Workbooks](#4.1).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140]()

### 4.2 Modifying Workbooks: Add and Set
Covers `ExcelHandler.Add.*` and `Set.*` partials for sheets, rows, columns, cells, ranges, charts, tables, slicers, pictures, shapes, conditional formatting, data validation, named ranges, autofilter/sort options, structural shifts, CSV imports, and in-cell rich-value images.
- For details, see [Modifying Workbooks: Add and Set](#4.2).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131](), [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs:1-129]()

### 4.3 Removing Elements and Formula Integrity
Covers `ExcelHandler.Remove.cs` and `SheetShift.cs` for deleting rows, columns, sheets, and objects with index shift propagation. Tracks formula references, handles `#REF!` warnings via `FormulaRefShifter`, and maintains formula cache hygiene.
- For details, see [Removing Elements and Formula Integrity](#4.3).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137]()

### 4.4 Style Management
Covers `ExcelStyleManager` and how cell styles (fonts, fills, borders, alignments, number formats) are stored within the Stylesheet, deduplicated, and applied via `StyleIndex`. Also includes differential formats (DXF) and conditional formatting rule type catalogues.
- For details, see [Style Management](#4.4).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:104-120]()

### 4.5 Excel HTML Preview and Checks
Covers HTML preview generation via `ViewAsHtml()`, grid rendering, `RenderStyleArrays` cell style resolution, chart SVG overlays, shape/picture rendering, overflow/precision checks (`CheckOverflow`, `CheckGeneralPrecision`, `CheckNumericOverflow`), and number formatting via `ExcelDataFormatter`.
- For details, see [Excel HTML Preview and Checks](#4.5).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:65-95]()

### 4.6 Pivot Tables, Slicers, and OLE
Covers the `PivotTableHelper` subsystem (definition, cache, parsing, settings, readback, and rendering), slicer support, and embedded-object handling via `OleHelper`.
- For details, see [Pivot Tables, Slicers, and OLE](#4.6).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:106-136]()

### 4.7 Excel Batch Emitter (dump)
Covers `ExcelBatchEmitter` and `DumpSupport` for serializing an active workbook into replayable batch operations, node/cell/sheet helpers, chart cache preservation, and worksheet bloat filtering.
- For details, see [Excel Batch Emitter (dump)](#4.7).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-73]()

---

## Internal Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Path["Path String"]
        Props["Properties Dict"]
        Norm["NormalizeExcelPath()"]
    end
    subgraph "Dispatch Logic"
        Filter["AttributeFilter.FilterSelector()"]
        Add["ExcelHandler.Add() Switch"]
        Set["ExcelHandler.Set() Switch"]
        Remove["ExcelHandler.Remove() Switch"]
    end
    subgraph "OpenXML Mutation"
        Sheet["WorksheetPart"]
        Style["WorkbookStylesPart"]
        Workbook["WorkbookPart"]
    end

    Path --> Norm
    Norm --> Filter
    Filter --> Set
    Filter --> Remove
    Norm --> Add
    Set --> Sheet
    Set --> Style
    Set --> Workbook
    Add --> Sheet
    Add --> Style
    Add --> Workbook
    Remove --> Sheet
    Remove --> Workbook
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-83](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-64](), [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-64]()

---

