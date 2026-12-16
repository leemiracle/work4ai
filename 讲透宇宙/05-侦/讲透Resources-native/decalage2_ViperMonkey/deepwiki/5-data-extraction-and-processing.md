<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/ViperMonkey · page 5 Data Extraction and Processing · fetched 2026-11-16 -->

# Data Extraction and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/.prospector.yaml](vipermonkey/.prospector.yaml)
- [vipermonkey/core/.prospector.yaml](vipermonkey/core/.prospector.yaml)
- [vipermonkey/core/excel.py](vipermonkey/core/excel.py)
- [vipermonkey/core/read_ole_fields.py](vipermonkey/core/read_ole_fields.py)

</details>



This document covers ViperMonkey's data extraction and processing capabilities, which extract and normalize various types of data from Office documents beyond just VBA macro code. This includes extracting text from OLE objects, form controls, embedded shapes, Excel spreadsheet cells, and other document elements that malicious VBA code may reference during execution.

For information about VBA code parsing and emulation, see [VBA Language Implementation](#3). For details about the execution context that uses extracted data, see [Execution Context and State Management](#2.2).

## Data Extraction Pipeline

ViperMonkey's data extraction system operates on multiple types of Office document formats and extracts various embedded data elements that VBA macros may access at runtime. The extraction process runs parallel to VBA code parsing and feeds extracted values into the execution context.

```mermaid
flowchart TD
    A[Office Document] --> B["filetype detection"]
    B --> C{"Office Format?"}
    
    C -->|Office 97| D["read_ole_fields"]
    C -->|Office 2007+| E["ZIP extraction"]
    C -->|Excel| F["excel.py processing"]
    
    subgraph OLE["OLE Data Extraction"]
        D --> G["get_ole_textbox_values1()"]
        D --> H["get_ole_textbox_values2()"]
        D --> I["get_msftedit_variables()"]
    end
    
    subgraph Modern["2007+ Document Processing"]
        E --> J["get_shapes_text_values_2007()"]
        E --> K["get_drawing_titles()"]
        E --> L["get_customxml_text()"]
        E --> M["get_defaulttargetframe_text()"]
        E --> N["get_vbaprojectbin()"]
    end
    
    subgraph Excel["Excel Processing"]
        F --> O["load_excel_libreoffice()"]
        F --> P["load_excel_xlrd()"]
        O --> Q["ExcelBook"]
        P --> Q
        Q --> R["pull_cells_workbook()"]
    end
    
    G --> S["VBA Context Integration"]
    H --> S
    I --> S
    J --> S
    K --> S
    L --> S
    M --> S
    R --> S
    
    S --> T["Variable/Value Pairs"]
    T --> U["Runtime Emulation"]
```

**Sources:** [vipermonkey/core/read_ole_fields.py:1-2000](), [vipermonkey/core/excel.py:1-807]()

## OLE Object Processing

The `read_ole_fields` module provides the core functionality for extracting text values from OLE objects embedded in Office 97 documents. This system uses pattern matching and binary data parsing to locate and extract text associated with form controls, text boxes, and other interactive elements.

```mermaid
graph TB
    subgraph MainFunctions["Primary Extraction Functions"]
        A["get_ole_textbox_values1()"] --> B["Pattern: DPB/GC chunk extraction"]
        C["get_ole_textbox_values2()"] --> D["Pattern: ID chunk extraction"] 
        E["get_msftedit_variables()"] --> F["Rich edit control parsing"]
    end
    
    subgraph HelperFunctions["Supporting Functions"]
        G["_get_field_names()"] --> H["VBA code analysis for object references"]
        I["_read_large_chunk()"] --> J["Binary chunk extraction with anchors"]
        K["_get_specific_names()"] --> L["Object name pattern matching"]
        M["_get_specific_values()"] --> N["Value extraction with regex patterns"]
    end
    
    subgraph Utilities["Utility Functions"]
        O["clean_names()"] --> P["Name validation and cleaning"]
        Q["remove_duplicates()"] --> R["Subsequence deduplication"]
        S["entropy()"] --> T["String randomness analysis"]
        U["is_garbage_vba()"] --> V["VBA quality assessment"]
    end
    
    A --> G
    C --> G
    C --> I
    I --> K
    I --> M
    K --> O
    M --> Q
    M --> S
```

**Sources:** [vipermonkey/core/read_ole_fields.py:937-1028](), [vipermonkey/core/read_ole_fields.py:1030-1172](), [vipermonkey/core/read_ole_fields.py:413-446]()

### OLE Data Extraction Methods

The system employs two primary approaches for extracting OLE object data, each targeting different document structures:

| Method | Function | Target Pattern | Use Case |
|--------|----------|----------------|----------|
| Method 1 | `get_ole_textbox_values1()` | `DPB=".*"` chunk | ActiveX object embedding with separated names/values |
| Method 2 | `get_ole_textbox_values2()` | `ID="{"` chunk | Standard form objects with co-located names/values |
| Rich Edit | `get_msftedit_variables()` | RTF pattern matching | Microsoft Rich Edit controls with embedded text |

**Sources:** [vipermonkey/core/read_ole_fields.py:1030-1172](), [vipermonkey/core/read_ole_fields.py:937-1028](), [vipermonkey/core/read_ole_fields.py:413-446]()

### Binary Pattern Recognition

The OLE extraction system uses specific binary patterns and anchors to locate data chunks within Office document streams:

```mermaid
graph LR
    subgraph Anchors["Chunk Anchors"]
        A["'ID=\"{'"] --> AA["Object definitions"]
        B["'\\x05\\x00\\x00\\x00\\x17\\x00'"] --> BB["Value sections"]
        C["'\\xd7\\x8c\\xfe\\xfb'"] --> CC["Alternative value markers"]
        D["'\\x00V\\x00B\\x00F\\x00r\\x00a\\x00m\\x00e\\x00'"] --> DD["VBFrame objects"]
    end
    
    subgraph Patterns["Extraction Patterns"]
        E["cruft_pats[]"] --> EE["Noise filtering"]
        F["name_pat1"] --> FF["Object name extraction"]
        G["val_pat"] --> GG["Value extraction with delimiters"]
        H["ascii_pat"] --> HH["ASCII string identification"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Sources:** [vipermonkey/core/read_ole_fields.py:614-629](), [vipermonkey/core/read_ole_fields.py:782-786](), [vipermonkey/core/read_ole_fields.py:902-914]()

## Office 2007+ Document Processing

For modern Office formats (DOCX, XLSX, PPTX), ViperMonkey extracts data from the underlying ZIP structure by parsing specific XML files and custom document properties.

```mermaid
flowchart TD
    A["unzip_data()"] --> B["ZIP file validation"]
    B --> C{"Extract Target Files"}
    
    C --> D["word/document.xml"]
    C --> E["docProps/custom.xml"] 
    C --> F["customXml/itemN.xml"]
    C --> G["word/vbaProject.bin"]
    C --> H["xl/vbaProject.bin"]
    
    D --> I["get_drawing_titles()"]
    E --> J["get_defaulttargetframe_text()"]
    F --> K["get_customxml_text()"]
    G --> L["get_vbaprojectbin()"]
    H --> L
    
    I --> M["Drawing object titles"]
    J --> N["Custom document properties"]
    K --> O["Custom XML part values"]
    L --> P["VBA project binary"]
    
    M --> Q["_clean_2007_text()"]
    N --> Q
    O --> Q
    
    Q --> R["XML entity decoding"]
    R --> S["Variable/Value pairs"]
```

**Sources:** [vipermonkey/core/read_ole_fields.py:127-175](), [vipermonkey/core/read_ole_fields.py:195-253](), [vipermonkey/core/read_ole_fields.py:304-361]()

## Excel Spreadsheet Processing

The Excel processing subsystem provides comprehensive support for reading spreadsheet data from both legacy (XLS) and modern (XLSX) formats through multiple extraction methods.

```mermaid
graph TB
    subgraph LoadingStrategies["Excel Loading Strategies"]
        A["load_excel()"] --> B["load_excel_libreoffice()"]
        A --> C["load_excel_xlrd()"]
        B --> D["subprocess soffice conversion"]
        C --> E["xlrd2 library parsing"]
    end
    
    subgraph DataStructures["Core Data Structures"]
        F["ExcelBook"] --> G["sheets[]"]
        F --> H["active_sheet_name"]
        G --> I["ExcelSheet"]
        I --> J["cells{(row,col): value}"]
        I --> K["name"]
    end
    
    subgraph CellAccess["Cell Access Methods"]
        L["cell(row, col)"] --> M["Direct cell lookup"]
        N["cell_dict(row, col)"] --> O["Cell with metadata"]
        P["pull_cells_sheet()"] --> Q["All cells as list"]
        R["pull_cells_workbook()"] --> S["All workbook cells"]
    end
    
    A --> F
    D --> T["_read_sheet_from_csv()"]
    E --> F
    T --> F
    F --> L
    F --> N
    F --> P
    F --> R
```

**Sources:** [vipermonkey/core/excel.py:292-319](), [vipermonkey/core/excel.py:719-806](), [vipermonkey/core/excel.py:599-717]()

### Excel Data Integration

The Excel processing system integrates with VBA emulation by providing cell data that macros can access through object model references:

| Access Pattern | Implementation | Example Reference |
|----------------|----------------|-------------------|
| Cell by index | `ExcelSheet.cell(row, col)` | `Cells(1, 1)` |
| Cell by name | Alpha-numeric conversion | `Range("A1")` |
| Sheet by index | `ExcelBook.sheet_by_index()` | `Worksheets(1)` |
| Sheet by name | `ExcelBook.sheet_by_name()` | `Worksheets("Sheet1")` |
| Workbook cells | `pull_cells_workbook()` | `ActiveWorkbook.Cells` |

**Sources:** [vipermonkey/core/excel.py:669-697](), [vipermonkey/core/excel.py:765-795](), [vipermonkey/core/excel.py:563-597]()

## Data Quality and Filtering

ViperMonkey implements several data quality mechanisms to filter out noise and identify meaningful extracted content:

```mermaid
graph TD
    subgraph QualityChecks["Data Quality Assessment"]
        A["is_garbage_vba()"] --> B["Non-ASCII character ratio analysis"]
        C["entropy()"] --> D["String randomness calculation"]
        E["is_name()"] --> F["Valid identifier pattern matching"]
    end
    
    subgraph Filtering["Content Filtering"]
        G["cruft_pats[]"] --> H["Microsoft Forms cruft removal"]
        I["clean_names()"] --> J["Object name sanitization"]
        K["remove_duplicates()"] --> L["Subsequence deduplication"]
    end
    
    subgraph Validation["Data Validation"]
        M["filetype detection"] --> N["PE file rejection"]
        O["stream_names filtering"] --> P["OLE stream name exclusion"]
        Q["bad_pct threshold"] --> R["Garbage ratio limits"]
    end
    
    A --> G
    C --> K
    E --> I
    B --> M
    D --> O
    F --> Q
```

**Sources:** [vipermonkey/core/read_ole_fields.py:62-111](), [vipermonkey/core/read_ole_fields.py:476-497](), [vipermonkey/core/read_ole_fields.py:1232-1270]()

The extracted data undergoes multiple validation and cleaning stages before integration with the VBA execution context, ensuring that only meaningful content influences macro behavior analysis while filtering out document formatting artifacts and Microsoft Office metadata.

---

