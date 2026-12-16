<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 4 Document Format Processors · fetched 2026-11-19 -->

# Document Format Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/partition/test_epub.py](test_unstructured/partition/test_epub.py)
- [test_unstructured/partition/test_org.py](test_unstructured/partition/test_org.py)
- [test_unstructured/partition/test_rst.py](test_unstructured/partition/test_rst.py)
- [test_unstructured/partition/test_rtf.py](test_unstructured/partition/test_rtf.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/file_utils/file_conversion.py](unstructured/file_utils/file_conversion.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/epub.py](unstructured/partition/epub.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/odt.py](unstructured/partition/odt.py)
- [unstructured/partition/org.py](unstructured/partition/org.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/rst.py](unstructured/partition/rst.py)
- [unstructured/partition/rtf.py](unstructured/partition/rtf.py)

</details>



## Purpose and Scope

This page documents the **format-specific partitioner functions** that process individual document types and convert them into structured `Element` objects. Each partitioner is specialized for a particular file format (PDF, DOCX, HTML, etc.) and implements format-specific logic for extracting and classifying document content.

This page is organized by document category:
- **PDF and Image Processing** ([PDF and Image Processing](#4.1)): Entry points and strategies for visual document formats.
- **Office Documents** ([Office Documents (DOCX, PPTX, XLSX)](#4.2)): DOCX, PPTX, XLSX partitioners with plugin architecture.
- **Email and Messages** ([Email and Messages](#4.3)): Email and MSG processing with attachment handling.
- **HTML and Web Content** ([HTML and Web Content](#4.4)): HTML partitioning with ontology transformation.
- **Other Formats** ([Other Formats (Plain Text, XML, Legacy Documents)](#4.5)): CSV, text, XML, and legacy format converters using Pandoc/LibreOffice.

For detailed information about the entry point and routing logic, see page 2 (Core Partitioning System). For an in-depth technical deep-dive into PDF/Image processing, see page 5.

## Overview of Document Format Processors

Document format processors are specialized functions that handle the partitioning of specific file types. Each processor:

1.  **Accepts standardized inputs**: `filename`, `file`, or other source parameters [unstructured/partition/auto.py:66-72]().
2.  **Extracts content**: Uses format-specific libraries (e.g., `pdfminer`, `python-docx`, `oxmsg`) to extract text, structure, and metadata.
3.  **Classifies elements**: Identifies element types (`Title`, `NarrativeText`, `Table`, etc.) based on document structure and heuristics [unstructured/partition/pdf.py:27-40]().
4.  **Returns Elements**: Produces a list of `Element` objects with appropriate metadata [unstructured/partition/pdf.py:151-152]().

The partitioning system supports over 20 document formats, including advanced handling for fillable PDF forms [CHANGELOG.md:39-40]() and newline-delimited JSON (NDJSON) [unstructured/file_utils/filetype.py:137-150]().

Sources: [unstructured/partition/auto.py:30-57](), [unstructured/partition/pdf.py:127-152](), [CHANGELOG.md:11-17](), [CHANGELOG.md:39-40]()

## Partitioner Loading Architecture

### Diagram: Partitioner Loading and Dispatch Mechanism

```mermaid
graph TB
    subgraph "Entry Point"
        PARTITION["partition()<br/>auto.py:30"]
    end
    
    subgraph "File Type Detection"
        DETECT["detect_filetype()<br/>filetype.py:67"]
        FILETYPE["FileType Enum<br/>model.py"]
    end
    
    subgraph "Partitioner Loader"
        LOADER["_PartitionerLoader<br/>auto.py:49"]
        CACHE["_partitioners: dict<br/>Module-lifetime cache"]
        GET["get(file_type)<br/>Returns Partitioner"]
    end
    
    subgraph "Format-Specific Partitioners"
        PDF["partition_pdf()<br/>pdf.py:127"]
        IMAGE["partition_image()<br/>image.py:17"]
        DOCX["partition_docx()<br/>docx.py"]
        EPUB["partition_epub()<br/>epub.py:15"]
        HTML["partition_html()<br/>html.py"]
        OTHERS["... 15+ other formats"]
    end
    
    PARTITION --> DETECT
    DETECT --> FILETYPE
    PARTITION --> LOADER
    LOADER --> CACHE
    LOADER --> GET
    GET --> PDF
    GET --> IMAGE
    GET --> DOCX
    GET --> EPUB
    GET --> HTML
    GET --> OTHERS
```

The `partition()` function in `auto.py` serves as the universal entry point [unstructured/partition/auto.py:30-57](). It uses `detect_filetype()` to determine the document type [unstructured/file_utils/filetype.py:67-113](), then retrieves the appropriate format-specific partitioner function.

Sources: [unstructured/partition/auto.py:30-57](), [unstructured/file_utils/filetype.py:67-113](), [unstructured/partition/pdf.py:127-152]()

## Supported Document Formats

| Format | File Extension(s) | Partitioner Function | Processing Approach |
| :--- | :--- | :--- | :--- |
| **PDF** | `.pdf` | `partition_pdf()` | Multi-strategy: `fast`, `hi_res`, `ocr_only`, or `auto` [unstructured/partition/pdf.py:160-167]() |
| **Image** | `.jpg`, `.png`, `.heic`, etc. | `partition_image()` | Layout detection + OCR via `partition_pdf_or_image` [unstructured/partition/image.py:103-123]() |
| **Word Legacy** | `.doc` | `partition_doc()` | Converts to DOCX, then delegates to `partition_docx()` [test_unstructured/partition/test_auto.py:89-100]() |
| **EPUB** | `.epub` | `partition_epub()` | Converts to HTML via Pandoc, then `partition_html()` [unstructured/partition/epub.py:48-63]() |
| **RTF** | `.rtf` | `partition_rtf()` | Converts to HTML via Pandoc, then `partition_html()` [unstructured/partition/rtf.py:39-50]() |
| **ODT** | `.odt` | `partition_odt()` | Converts to DOCX via Pandoc, then `partition_docx()` [unstructured/partition/odt.py:52-60]() |
| **CSV** | `.csv` | `partition_csv()` | Pandas-based table extraction [test_unstructured/partition/test_auto.py:62-67]() |
| **NDJSON** | `.ndjson` | `partition_ndjson()` | Newline-delimited JSON record processing [unstructured/file_utils/filetype.py:137-150]() |

Sources: [unstructured/partition/pdf.py:127-152](), [unstructured/partition/image.py:17-38](), [unstructured/partition/epub.py:15-24](), [unstructured/partition/odt.py:15-22](), [unstructured/file_utils/filetype.py:137-150]()

## Partitioner Categories

### Direct Partitioners

Direct partitioners process files using format-specific libraries or layout models without intermediate format conversion:

### Diagram: Direct Partitioner Functions

```mermaid
graph LR
    subgraph "Visual Formats"
        PDF["partition_pdf<br/>pdf.py:127"]
        IMAGE["partition_image<br/>image.py:17"]
    end
    
    subgraph "XML/Structured Formats"
        DOCX["partition_docx"]
        PPTX["partition_pptx"]
        XLSX["partition_xlsx"]
    end
    
    subgraph "Text/Web Formats"
        HTML["partition_html"]
        TXT["partition_text"]
        CSV["partition_csv"]
    end
    
    PDF --> ELEMENTS["Element objects"]
    IMAGE --> ELEMENTS
    DOCX --> ELEMENTS
    PPTX --> ELEMENTS
    HTML --> ELEMENTS
    TXT --> ELEMENTS
    CSV --> ELEMENTS
```

Sources: [unstructured/partition/pdf.py:127-152](), [unstructured/partition/image.py:17-38](), [unstructured/partition/auto.py:30-57]()

### Conversion-Based Partitioners

Many legacy or complex formats are converted to an intermediate format (usually HTML or DOCX) before final partitioning:

-   **Pandoc-Based**: `partition_epub`, `partition_rtf`, `partition_rst`, and `partition_org` use `convert_file_to_html_text_using_pandoc` [unstructured/file_utils/file_conversion.py:60-66]() and then delegate to `partition_html` [unstructured/partition/epub.py:54-63]().
-   **DOCX-Based**: `partition_odt` and `partition_doc` convert the source to a temporary `.docx` file [unstructured/partition/odt.py:52-53]() before calling `partition_docx` [unstructured/partition/odt.py:54-60]().

Sources: [unstructured/partition/epub.py:48-63](), [unstructured/partition/rtf.py:39-50](), [unstructured/partition/odt.py:52-60](), [unstructured/file_utils/file_conversion.py:60-81]()

## Common Partitioner Patterns

### Decorator-Based Processing

Partitioners utilize decorators to handle common cross-cutting concerns:
-   **`@apply_metadata(FileType.PDF)`**: Automatically populates standard metadata fields [unstructured/partition/pdf.py:125]().
-   **`@add_chunking_strategy`**: Integrates the chunking system directly into the partitioner call [unstructured/partition/pdf.py:126]().
-   **`@requires_dependencies`**: Ensures required system or python packages (like `pypandoc` or `unstructured_inference`) are available before execution [unstructured/partition/odt.py:65](), [unstructured/file_utils/file_conversion.py:13]().

Sources: [unstructured/partition/pdf.py:125-126](), [unstructured/partition/odt.py:65](), [unstructured/file_utils/file_conversion.py:13]()

### JSON/NDJSON Rehydration

`partition()` supports rehydrating elements from JSON or NDJSON files. `is_ndjson_processable()` differentiates between a single multi-line JSON object and a sequence of JSON records [unstructured/file_utils/filetype.py:137-150]().

Sources: [unstructured/file_utils/filetype.py:116-178](), [test_unstructured/partition/test_auto.py:52]()

## Special Cases

### PDF Form Extraction
The system can extract values from fillable PDF form fields (AcroForms) which are otherwise invisible to standard text extraction passes. This is controlled by the `extract_forms` parameter [unstructured/partition/pdf.py:144]().

### Security and URL Fetching
Centralized outbound URL fetching is handled via `unstructured/safe_http.py`, providing protection against SSRF and unauthorized private network access during partitioning [CHANGELOG.md:17-18]().

Sources: [unstructured/partition/pdf.py:144](), [CHANGELOG.md:17-18](), [CHANGELOG.md:39-40]()

## Integration with Core System

### Diagram: Format Processors in System Context

```mermaid
graph TB
    subgraph "Entry Layer [Page 2]"
        AUTO["partition()<br/>auto.py:30"]
    end
    
    subgraph "Format Processors [Page 4]"
        PDF["partition_pdf()"]
        IMAGE["partition_image()"]
        OFFICE["partition_docx/pptx/xlsx"]
        CONV["Pandoc/LibreOffice Converters"]
    end
    
    subgraph "Element Model [Page 3]"
        ELEMENTS["Element objects<br/>Title, Text, Table, etc."]
        METADATA["ElementMetadata"]
    end
    
    subgraph "Post-Processing [Pages 6-7]"
        CHUNK["Chunking System"]
        CLEAN["Cleaning Utilities"]
    end
    
    AUTO --> PDF
    AUTO --> IMAGE
    AUTO --> OFFICE
    AUTO --> CONV
    
    PDF --> ELEMENTS
    IMAGE --> ELEMENTS
    OFFICE --> ELEMENTS
    CONV --> ELEMENTS
    
    ELEMENTS --> METADATA
    ELEMENTS --> CHUNK
    ELEMENTS --> CLEAN
```

Sources: [unstructured/partition/auto.py:30-57](), [unstructured/documents/elements.py:27-40](), [unstructured/partition/pdf.py:127-152]()

---

