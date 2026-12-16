<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [scripts/image/test-all-outbound-connectivity-scenarios.sh](scripts/image/test-all-outbound-connectivity-scenarios.sh)
- [scripts/image/test-outbound-connectivity.sh](scripts/image/test-outbound-connectivity.sh)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/test_telemetry.py](test_unstructured/test_telemetry.py)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)
- [unstructured/__init__.py](unstructured/__init__.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/logger.py](unstructured/logger.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/telemetry.py](unstructured/telemetry.py)

</details>



The `unstructured` library is an open-source document processing system that extracts structured content from unstructured documents. It transforms documents in various formats (PDFs, images, Office files, HTML, email, and more) into a standardized list of typed `Element` objects representing document components such as titles, narrative text, tables, and images.

The library provides:
- **Auto-detection partitioning** via `partition()` that automatically routes documents to specialized processors [unstructured/partition/auto.py:30-57]().
- **60+ file format support** including PDF, DOCX, PPTX, XLSX, HTML, images, and email [README.md:55-57]().
- **Multiple processing strategies** optimized for speed (`FAST`), accuracy (`HI_RES`), or `OCR_ONLY` workflows [unstructured/partition/utils/constants.py:76-78]().
- **Rich metadata extraction** including coordinates, page numbers, language detection, and table structure [unstructured/documents/elements.py:27-40]().
- **Serialization formats** for downstream use (JSON, CSV, Markdown, etc.) [test_unstructured/partition/test_auto.py:52-52]().
- **Chunking capabilities** for preparing documents for embedding and RAG pipelines [unstructured/partition/pdf.py:21-21]().

## System Architecture

### High-Level Architecture

The `unstructured` library follows a layered architecture with specialized subsystems for detection, extraction, and enrichment.

```mermaid
graph TB
    subgraph "User_Interfaces"
        CLI["CLI Tools & Scripts"]
        PYTHON_LIB["Python Library<br/>partition()"]
    end
    
    subgraph "Core_Partitioning_System"
        AUTO["partition()<br/>auto.py"]
        PARTITION_REGISTRY["FileType enum +<br/>_PartitionerLoader"]
        
        subgraph "Document_Partitioners"
            PDF["partition_pdf()<br/>FAST/HI_RES/OCR_ONLY"]
            IMAGE["partition_image()<br/>OCR + Layout Detection"]
            OFFICE["Office Partitioners<br/>DOCX/PPTX/XLSX/CSV"]
            EMAIL["Email Partitioners<br/>EML/MSG"]
            TEXT["Text Partitioners<br/>TXT/HTML/XML/MD"]
        end
    end
    
    subgraph "Processing_Infrastructure"
        OCR["OCR Agents<br/>Tesseract/Paddle/GoogleVision"]
        LAYOUT["Layout Detection<br/>Model inference"]
        PDFMINER["PDFMiner<br/>Text extraction"]
        SAFE_HTTP["safe_http.py<br/>Outbound URL Fetching"]
        MERGE["Layout Merging<br/>array_merge_inferred_layout_with_extracted_layout"]
    end
    
    subgraph "Output_PostProcessing"
        ELEMENTS["Document Elements<br/>Title/Text/Table/Image"]
        CHUNKING["Chunking System<br/>chunk_by_title()"]
        SERIALIZATION["Serialization<br/>JSON/CSV/Markdown"]
    end
    
    CLI --> AUTO
    PYTHON_LIB --> AUTO
    
    AUTO --> SAFE_HTTP
    AUTO --> PARTITION_REGISTRY
    PARTITION_REGISTRY --> PDF
    PARTITION_REGISTRY --> IMAGE
    PARTITION_REGISTRY --> OFFICE
    PARTITION_REGISTRY --> EMAIL
    PARTITION_REGISTRY --> TEXT
    
    PDF --> PDFMINER
    PDF --> OCR
    PDF --> LAYOUT
    PDF --> MERGE
    
    IMAGE --> OCR
    IMAGE --> LAYOUT
    
    PDF --> ELEMENTS
    IMAGE --> ELEMENTS
    OFFICE --> ELEMENTS
    EMAIL --> ELEMENTS
    TEXT --> ELEMENTS
    
    ELEMENTS --> CHUNKING
    ELEMENTS --> SERIALIZATION
```

**Key Components**:
- **Entry point**: `partition()` in [unstructured/partition/auto.py:30-57]() provides auto-detection and routing.
- **Registry**: `FileType` enum in [unstructured/file_utils/model.py:48-48]() and `_PartitionerLoader` in [unstructured/partition/auto.py:49-49]().
- **Partitioners**: File-type-specific processors in `unstructured/partition/`.
- **Security**: `safe_http.py` centralizes outbound URL fetching with SSRF protection [CHANGELOG.md:17-17]().
- **Processing infrastructure**: OCR agents defined in [unstructured/partition/utils/constants.py:72-72](), and layout detection via `unstructured-inference`.

**Sources**: [unstructured/partition/auto.py:1-57](), [unstructured/file_utils/model.py:48-48](), [unstructured/partition/pdf.py:127-152](), [CHANGELOG.md:17-17]().

### Document Processing Flow

The processing flow demonstrates how the system handles complex documents like PDFs by merging extracted and inferred data.

```mermaid
graph LR
    subgraph "Input_Layer"
        FILE["File Input<br/>filename/file/url"]
        DETECT["detect_filetype()<br/>Strategy hierarchy"]
    end
    
    subgraph "Strategy_Selection"
        AUTO_STRAT["determine_pdf_or_image_strategy()"]
        VALIDATE["validate_strategy()<br/>Check dependencies"]
    end
    
    subgraph "Processing_Paths"
        FAST["FAST Strategy<br/>PDFMiner only"]
        HIRES["HI_RES Strategy<br/>Model + PDFMiner + OCR"]
        OCR_ONLY["OCR_ONLY Strategy<br/>Tesseract/Paddle/GoogleVision"]
    end
    
    subgraph "Data_Sources"
        MODEL["Object Detection Model<br/>inferred_layout"]
        PDFM["PDFMiner<br/>extracted_layout"]
        OCR_SYS["OCR System<br/>ocr_data"]
    end
    
    subgraph "Merge_Refine"
        MERGE_LAYOUT["array_merge_inferred_layout_with_extracted_layout"]
        SORT["sort_page_elements()<br/>XY-cut or basic"]
    end
    
    subgraph "Element_Creation"
        CLASSIFY["Element Classification<br/>Type determination"]
        METADATA["Metadata Application<br/>apply_metadata decorator"]
        ELEMENTS_OUT["list[Element]"]
    end
    
    FILE --> DETECT
    DETECT --> AUTO_STRAT
    AUTO_STRAT --> VALIDATE
    
    VALIDATE --> FAST
    VALIDATE --> HIRES
    VALIDATE --> OCR_ONLY
    
    FAST --> PDFM
    HIRES --> MODEL
    HIRES --> PDFM
    HIRES --> OCR_SYS
    OCR_ONLY --> OCR_SYS
    
    MODEL --> MERGE_LAYOUT
    PDFM --> MERGE_LAYOUT
    OCR_SYS --> MERGE_LAYOUT
    
    MERGE_LAYOUT --> SORT
    PDFM --> SORT
    OCR_SYS --> SORT
    
    SORT --> CLASSIFY
    CLASSIFY --> METADATA
    METADATA --> ELEMENTS_OUT
```

The `HI_RES` strategy combines three independent data sources:
- **Object detection model** inference for layout regions via `unstructured-inference`.
- **PDFMiner** extraction for embedded text, including specialized handling for bold text and AcroForm fields [CHANGELOG.md:39-40]().
- **OCR** text recognition for images and regions without embedded text.

**Sources**: [unstructured/partition/pdf.py:127-152](), [unstructured/partition/strategies.py:68-68](), [CHANGELOG.md:39-40](), [unstructured/partition/utils/sorting.py:79-79]().

## Core Concepts

### Element Type Hierarchy

The library produces a `list[Element]` where each element represents a semantic component. Recent enhancements include `enrichment_origins` metadata to track model provenance [CHANGELOG.md:49-50]().

| Element Type | Purpose | Key Metadata Fields |
|--------------|---------|-------------------|
| `Title` | Document or section headings | `category_depth` [CHANGELOG.md:29-29]() |
| `NarrativeText` | Body paragraphs | `languages`, `filename` |
| `Table` | Tabular data | `text_as_html` [CHANGELOG.md:11-11]() |
| `ListItem` | Bulleted or numbered list items | `page_number` |
| `Image` | Embedded images | `image_base64`, `image_mime_type` |

**Metadata System**:
- **ElementMetadata**: Stores fields like `filename`, `page_number`, `filetype`, and `languages` [unstructured/partition/pdf.py:30-30]().
- **CoordinatesMetadata**: Spatial information using `PixelSpace` or `PointSpace` [unstructured/partition/pdf.py:26-28]().

**Sources**: [unstructured/partition/pdf.py:27-40](), [CHANGELOG.md:29-29](), [CHANGELOG.md:49-50]().

### Partitioning Strategies

The system supports multiple processing strategies for PDF and image documents [unstructured/partition/utils/constants.py:76-78]():

| Strategy | Description |
|----------|-------------|
| `AUTO` | Automatically selects best strategy based on extractability [unstructured/partition/pdf.py:166-167](). |
| `FAST` | Direct text extraction from PDF content stream [unstructured/partition/pdf.py:165-166](). |
| `HI_RES` | Layout detection model + extraction + OCR [unstructured/partition/pdf.py:162-164](). |
| `OCR_ONLY` | Pure OCR without layout model [unstructured/partition/pdf.py:164-165](). |

**Sources**: [unstructured/partition/pdf.py:160-167](), [unstructured/partition/utils/constants.py:76-78]().

### File Type Detection

File type detection uses a multi-strategy approach implemented in `detect_filetype()` [unstructured/file_utils/filetype.py:67-113]():

1. **Content-Type Assertion**: Uses MIME type provided by caller [unstructured/file_utils/filetype.py:80-82]().
2. **Binary Inspection**: Guesses MIME-type using `libmagic` or the `filetype` package [unstructured/file_utils/filetype.py:13-14]().
3. **Extension Mapping**: Maps filename extension to a `FileType` member [unstructured/file_utils/filetype.py:15-15]().
4. **Specialized Differentiators**: Discriminating between ambiguous types like ZIP-based Office files [unstructured/file_utils/filetype.py:23-27]().

**Sources**: [unstructured/file_utils/filetype.py:1-113]().

## Main Entry Points

### Universal Entry Point: `partition()`

The `partition()` function is the primary interface, providing automatic routing and metadata augmentation [unstructured/partition/auto.py:30-57]().

```python
def partition(
    filename: Optional[str] = None,
    file: Optional[IO[bytes]] = None,
    url: Optional[str] = None,
    strategy: str = PartitionStrategy.AUTO,
    # ... additional parameters
) -> list[Element]:
```

**Sources**: [unstructured/partition/auto.py:30-57]().

### Specialized Partitioners

- **PDF**: `partition_pdf` [unstructured/partition/pdf.py:127-152]().
- **Image**: `partition_image` [unstructured/partition/image.py:17-123]().
- **Office**: `partition_docx`, `partition_xlsx`, `partition_csv` [test_unstructured/partition/test_auto.py:62-133]().

## Development and Deployment

- **Dependency Management**: Uses `uv` for fast, reproducible dependency resolution [Makefile:15-16]().
- **Docker**: Provides a multi-arch production image based on `wolfi-base` [Dockerfile:1-1]().
- **CI/CD**: Automated testing across Python 3.11, 3.12, and 3.13 [.github/workflows/ci.yml:19-19]().

**Sources**: [Makefile:15-16](), [Dockerfile:1-1](), [.github/workflows/ci.yml:19-19]().

## Next Steps

For detailed information on specific areas, see the following pages:
- **[Getting Started](#1.1)** — Installation, environment setup, and Docker usage.
- **Core Partitioning System** — Deep dive into `partition()` and strategy selection.
- **Elements and Data Model** — Details on the `Element` hierarchy and metadata.
- **PDF/Image Processing Deep Dive** — Technical details of layout detection and OCR.

---

