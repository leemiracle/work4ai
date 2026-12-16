<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page Format Conversion · fetched 2026-11-26 -->

# Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/requirements.txt](Matrix/document-convert/requirements.txt)
- [Matrix/document-convert/utils.py](Matrix/document-convert/utils.py)

</details>



## Overview

The Format Conversion module is a core component of the MAP-NEO Document Conversion System that transforms documents from one format to another. This system enables the pipeline to convert various document types (PDF, HTML, images) into structured formats suitable for training the MAP-NEO Large Language Model, including Markdown, DOCX, and XLSX files.

For information about the overall document conversion pipeline, see [Document Conversion System](#2.2), and for details on OCR and layout analysis that happens before format conversion, see [OCR and Layout Analysis](#2.2.2).

Sources: [Matrix/document-convert/utils.py:1329-1364](), [Matrix/document-convert/utils.py:1367-1390]()

## Supported Format Conversions

The module supports the following conversion paths:

```mermaid
graph TD
    A["PDF Document"] --> |"OCR & Layout Analysis"| B["Structured Content"]
    B --> C["Markdown (.md)"]
    B --> D["Word Document (.docx)"]
    B --> E["Excel Spreadsheet (.xlsx)"]
    
    F["HTML Content"] --> |"Table Extraction"| G["HTML Tables"]
    G --> E
    G --> D
    
    H["Images with Text"] --> |"OCR Processing"| B
```

Sources: [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:692-717]()

## Key Components

The Format Conversion module consists of several specialized converters and utility classes that handle different aspects of document transformation:

```mermaid
classDiagram
    class "MarkdownDocument" {
        +content: string
        +add_figure()
        +add_table()
        +add_title()
        +add_text()
        +add_bullet_list()
        +save()
    }
    
    class "HtmlToDocx" {
        +table_style
        +paragraph_style
        +handle_table()
        +add_html_to_cell()
    }
    
    class "Element" {
        +element
        +style_dict
        +style()
    }
    
    class "Table" {
        +head: TableHead
        +body: TableBody
    }
    
    Element <|-- Table
    Element <|-- TableHead
    Element <|-- TableBody
    Element <|-- TableRow
    Element <|-- TableCell
    
    class "document_to_workbook()" {
        <<function>>
    }
    
    class "document_to_xl()" {
        <<function>>
    }
    
    class "convert_info_docx()" {
        <<function>>
    }
    
    class "convert_info_md()" {
        <<function>>
    }
```

Sources: [Matrix/document-convert/utils.py:554-586](), [Matrix/document-convert/utils.py:1058-1236](), [Matrix/document-convert/utils.py:1329-1364]()

### Markdown Conversion

The `MarkdownDocument` class provides a programmatic way to generate Markdown files from structured content. It supports adding various elements like figures, tables, headings, and text blocks to build a complete Markdown document.

```mermaid
sequenceDiagram
    participant "Structured Data" as SD
    participant "convert_info_md()" as CIM
    participant "MarkdownDocument" as MD
    participant "Markdown File" as MF
    
    SD->>CIM: Input structured content
    CIM->>MD: Create new document
    
    loop For each region in content
        alt region is figure
            CIM->>MD: add_figure()
        else region is table
            CIM->>MD: add_table()
        else region is text
            CIM->>MD: add_text()
        else region is title
            CIM->>MD: add_title()
        else region is list
            CIM->>MD: add_bullet_list()
        end
    end
    
    CIM->>MD: save()
    MD->>MF: Write to file
```

Sources: [Matrix/document-convert/utils.py:1329-1364](), [Matrix/document-convert/utils.py:1367-1390]()

### HTML to Excel Conversion

The system can convert HTML tables to Excel spreadsheets, preserving table structure and styling:

```mermaid
sequenceDiagram
    participant "HTML Document" as HTML
    participant "Premailer" as PR
    participant "get_Tables()" as GT
    participant "Table" as TB
    participant "document_to_workbook()" as DTW
    participant "Excel Workbook" as XL
    
    HTML->>PR: Inline CSS styles
    PR->>GT: Extract tables
    GT->>TB: Create Table objects
    TB->>DTW: Convert tables to sheets
    DTW->>XL: Generate workbook
```

The HTML to Excel conversion uses a hierarchy of classes to represent HTML table elements:

| Class | Purpose |
|-------|---------|
| `Element` | Base class for HTML elements with styling |
| `Table` | Represents an HTML table with head and body |
| `TableHead` | Represents the `<thead>` element |
| `TableBody` | Represents the `<tbody>` element |
| `TableRow` | Represents a `<tr>` element |
| `TableCell` | Represents `<td>` or `<th>` elements |

Sources: [Matrix/document-convert/utils.py:554-797](), [Matrix/document-convert/utils.py:632-637](), [Matrix/document-convert/utils.py:692-717]()

### HTML to DOCX Conversion

The `HtmlToDocx` class is a specialized HTML parser that converts HTML content to Word documents:

```mermaid
sequenceDiagram
    participant "HTML Content" as HTML
    participant "HtmlToDocx" as HTD
    participant "BeautifulSoup" as BS
    participant "Document" as DOC
    
    HTML->>HTD: Parse HTML
    HTD->>BS: Clean HTML (optional)
    
    loop For each HTML element
        alt element is table
            HTD->>HTD: handle_table()
            HTD->>DOC: add_table()
        else element is paragraph
            HTD->>DOC: add_paragraph()
        else element is list
            HTD->>DOC: add_paragraph() with formatting
        end
    end
    
    HTD->>DOC: Apply styles
```

The `handle_table()` method processes HTML tables recursively, handling nested tables and preserving cell merging and styling information.

Sources: [Matrix/document-convert/utils.py:1058-1236](), [Matrix/document-convert/utils.py:875-941]()

### Structured Content to Document Conversion

The system provides functions to convert the structured content (extracted by OCR and layout analysis) into various document formats:

1. `convert_info_docx()`: Converts structured content to a Word document
2. `convert_info_md()`: Converts structured content to a Markdown document
3. `to_excel()`: Converts HTML tables to Excel spreadsheets

```mermaid
graph TD
    A["Structured Content"] --> B{"Region Type?"}
    
    B -->|"Figure"| C["Add Image"]
    B -->|"Table"| D["Add Table"]
    B -->|"Text"| E["Add Text"]
    B -->|"Title"| F["Add Heading"]
    B -->|"List"| G["Add Bullet List"]
    
    C --> H["Output Document"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:1451-1452]()

## Implementation Details

### Excel Styling System

The Excel conversion maintains styling information from the source HTML:

1. CSS styles are parsed and converted to Excel styles using the `StyleDict` class
2. Font properties, cell alignment, borders, and fills are preserved
3. The `style_dict_to_named_style()` function converts CSS styles to Excel named styles

The system handles special cell types like currency, percentages, and dates with appropriate number formatting.

Sources: [Matrix/document-convert/utils.py:447-499](), [Matrix/document-convert/utils.py:502-550]()

### Markdown Document Construction

The `MarkdownDocument` class provides the following methods to build Markdown content:

- `add_figure()`: Adds an image with optional path
- `add_table()`: Adds an HTML table
- `add_title()`: Adds a heading with specified level (1-6)
- `add_text()`: Adds a paragraph of text
- `add_bullet_list()`: Adds a bulleted list of items
- `save()`: Writes the Markdown content to a file

Sources: [Matrix/document-convert/utils.py:1329-1364]()

### Document Saving

The conversion results are saved to the filesystem with appropriate file extensions:

```mermaid
graph TD
    A["Conversion Result"] --> B["save_structure_res()"]
    
    B --> C["Excel Files (.xlsx)"]
    B --> D["Markdown Files (.md)"]
    B --> E["Word Documents (.docx)"]
    B --> F["JSON Metadata (.txt)"]
    B --> G["Extracted Images (.jpg)"]
```

The `save_structure_res()` function handles saving both the structured data and any associated images extracted from the document.

Sources: [Matrix/document-convert/utils.py:1415-1450]()

## Dependencies

The Format Conversion module relies on several external libraries:

| Library | Purpose |
|---------|---------|
| python-docx | Word document creation and manipulation |
| openpyxl | Excel spreadsheet creation and manipulation |
| PyMuPDF (fitz) | PDF reading and processing |
| BeautifulSoup4 | HTML parsing and manipulation |
| lxml | XML/HTML processing |
| premailer | CSS style inlining for HTML |

These dependencies are specified in the project's requirements file.

Sources: [Matrix/document-convert/requirements.txt:1-37]()

## Integration with Document Conversion Pipeline

The Format Conversion module acts as the final stage in the document conversion pipeline:

```mermaid
flowchart LR
    A["PDF/Image Input"] --> B["OCR Processing"]
    B --> C["Layout Analysis"]
    C --> D["Structured Content"]
    D --> E["Format Conversion"]
    
    E --> F["Markdown (.md)"]
    E --> G["Word (.docx)"]
    E --> H["Excel (.xlsx)"]
    
    F --> I["Training Data"]
    G --> I
    H --> I
    
    I --> J["MAP-NEO LLM"]
```

By converting documents into these standardized formats, the Format Conversion module enables the MAP-NEO training pipeline to efficiently process diverse document types and incorporate their content into the language model training.

Sources: [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1451-1452]()

---

