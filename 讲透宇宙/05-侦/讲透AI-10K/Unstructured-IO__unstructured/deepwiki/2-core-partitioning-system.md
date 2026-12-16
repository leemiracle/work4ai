<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 2 Core Partitioning System · fetched 2026-11-19 -->

# Core Partitioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/partition/test_strategies.py](test_unstructured/partition/test_strategies.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/partition/__init__.py](unstructured/partition/__init__.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/strategies.py](unstructured/partition/strategies.py)

</details>



## Purpose and Scope

The Core Partitioning System is the central orchestration layer of the `unstructured` library that routes documents to appropriate format-specific processors. It handles file type detection, strategy selection, dependency checking, and ensures all partitioners return standardized `Element` objects with consistent metadata.

This document covers the high-level routing architecture, file type detection, and strategy selection. For details on:
- **Entry Points and File Type Detection**, see [Entry Points and File Type Detection](#2.1)
- **Partitioning Strategies and Configuration**, see [Partitioning Strategies and Configuration](#2.2)
- **Partitioner Loader and Dependency Management**, see [Partitioner Loader and Dependency Management](#2.3)
- **Format-specific partitioners** (DOCX, PDF, HTML, etc.), see pages [4](), [4.1](), [4.2](), [4.3](), [4.4](), [4.5]()
- **PDF/Image processing pipelines** in detail, see [5]()
- **Element data model and metadata**, see [3]()

---

## System Architecture Overview

The partitioning system follows a pipeline architecture with four main stages: entry point validation, file type detection, strategy determination, and partitioner execution.

### High-Level Routing Flow
This diagram illustrates the logical flow from the main entry point to the format-specific code entities.

```mermaid
graph TB
    subgraph "Entry Point [unstructured/partition/auto.py]"
        partition["partition()"]
    end
    
    subgraph "Detection [unstructured/file_utils/filetype.py]"
        detect_filetype["detect_filetype()"]
        FileTypeDetector["_FileTypeDetector"]
        FileType["FileType Enum"]
    end
    
    subgraph "Orchestration [unstructured/partition/auto.py]"
        Loader["_PartitionerLoader"]
        Strategy["determine_pdf_or_image_strategy()"]
    end
    
    subgraph "Processors [unstructured/partition/]"
        pdf["pdf.partition_pdf"]
        docx["docx.partition_docx"]
        html["html.partition_html"]
        msg["msg.partition_msg"]
    end
    
    partition --> detect_filetype
    detect_filetype --> FileTypeDetector
    FileTypeDetector --> FileType
    partition --> Strategy
    partition --> Loader
    Loader --> pdf
    Loader --> docx
    Loader --> html
    Loader --> msg
```

**Sources:**
- [unstructured/partition/auto.py:30-151]()
- [unstructured/file_utils/filetype.py:67-113]()
- [unstructured/partition/strategies.py:24-31]()

---

## Entry Point: `partition()` Function

The `partition()` function is the primary entry point for document processing. It accepts documents via filename, file object, or URL, automatically detects the file type, and routes to the appropriate partitioner [unstructured/partition/auto.py:30-57]().

### Function Signature and Key Parameters
[unstructured/partition/auto.py:30-143]()

- **Input Sources**: Exactly one of `filename`, `file`, or `url` must be provided [unstructured/partition/auto.py:144-144]().
- **Strategy**: Controlled by the `strategy` parameter, defaulting to `PartitionStrategy.AUTO` [unstructured/partition/auto.py:40-40]().
- **Metadata**: Parameters like `metadata_filename` and `data_source_metadata` allow enriching the output elements [unstructured/partition/auto.py:51-52]().

### Routing Logic
The function identifies the `FileType` and selects the corresponding partitioner using a `_PartitionerLoader` instance [unstructured/partition/auto.py:190-193](). Special logic is applied for complex types:
- **PDF/Images**: Receive detailed arguments for OCR, table extraction, and model selection [unstructured/partition/auto.py:210-248]().
- **JSON/NDJSON**: Validated via `is_json_processable` or `is_ndjson_processable` before routing [unstructured/partition/auto.py:250-265]().
- **Outbound URLs**: Fetches are centralized through `unstructured/safe_http.py` for security [CHANGELOG.md:17-17]().

**Sources:**
- [unstructured/partition/auto.py:144-265]()
- [unstructured/file_utils/filetype.py:116-150]()
- [CHANGELOG.md:17-17]()

---

## File Type Detection System

File type detection is handled by `detect_filetype()`, which uses a multi-strategy approach to resolve a document to a `FileType` enum member [unstructured/file_utils/filetype.py:67-113]().

### Detection Pipeline
The `_FileTypeDetector` (internal to `filetype.py`) executes sequential strategies until a match is found [unstructured/file_utils/filetype.py:10-15]():
1. **Asserted Content-Type**: Uses the `content_type` provided by the caller [unstructured/file_utils/filetype.py:12-12]().
2. **MIME Guessing**: Uses `libmagic` (falling back to the `filetype` package) to inspect file headers [unstructured/file_utils/filetype.py:13-14]().
3. **Extension Mapping**: Falls back to mapping filename extensions to `FileType` members [unstructured/file_utils/filetype.py:15-15]().

Specialized differentiators like `_ZipFileDifferentiator` handle ambiguous MIME types like `application/zip` to distinguish between DOCX, XLSX, and ODT [unstructured/file_utils/filetype.py:23-26]().

For details, see [Entry Points and File Type Detection](#2.1).

**Sources:**
- [unstructured/file_utils/filetype.py:1-27]()
- [unstructured/file_utils/filetype.py:67-113]()

---

## Strategy and Configuration

The system supports multiple partitioning strategies defined in the `PartitionStrategy` enumeration: `AUTO`, `FAST`, `HI_RES`, and `OCR_ONLY` [unstructured/partition/utils/constants.py:77-77]().

### Strategy Selection Logic
For PDF and Image files, the system uses `determine_pdf_or_image_strategy()` to resolve the best approach based on file extractability and user requirements [unstructured/partition/strategies.py:24-31]().
- **AUTO**: Switches to `HI_RES` if table extraction (`infer_table_structure`) or image extraction is requested; otherwise uses `FAST` if text is extractable [unstructured/partition/strategies.py:94-110]().
- **FAST**: Direct text extraction (e.g., via `pdfminer.six`). Not available for images [unstructured/partition/strategies.py:20-21]().
- **HI_RES**: Layout detection using models. Defaults to `HI_RES` for images [unstructured/partition/strategies.py:87-91]().

For details, see [Partitioning Strategies and Configuration](#2.2).

**Sources:**
- [unstructured/partition/strategies.py:8-84]()
- [unstructured/partition/pdf.py:159-167]()

---

## Dependency and Loader Management

Partitioners are loaded lazily by the `_PartitionerLoader` to minimize startup overhead and handle optional dependencies gracefully [unstructured/partition/auto.py:49-49]().

### Dependency Checking
The system uses the `@requires_dependencies` decorator to ensure that heavy libraries (like `unstructured_inference` or `unstructured_pytesseract`) are present before executing specific logic [unstructured/partition/pdf.py:114-114](). If a strategy like `HI_RES` is requested but `unstructured_inference` is missing, the system attempts a graceful fallback to `OCR_ONLY` or `FAST` [unstructured/partition/strategies.py:58-70]().

For details, see [Partitioner Loader and Dependency Management](#2.3).

**Sources:**
- [unstructured/partition/strategies.py:34-84]()
- [unstructured/partition/pdf.py:114-122]()
- [unstructured/partition/auto.py:49-49]()

---

## Data Standardization

Regardless of the input format, all partitioners return a list of `Element` objects [unstructured/partition/auto.py:27-27](). These elements represent document structures such as `Title`, `NarrativeText`, or `Table` [unstructured/partition/pdf.py:27-40](). Standard metadata is applied to these elements, including file type, filename, and page numbers [unstructured/partition/pdf.py:125-127]().

**Sources:**
- [unstructured/partition/auto.py:58-143]()
- [unstructured/partition/pdf.py:27-40]()

---

