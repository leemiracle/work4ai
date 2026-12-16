# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [environment.yml](environment.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/partition/utils/test_config.py](test_unstructured/partition/utils/test_config.py)
- [test_unstructured/test_cli_doctor.py](test_unstructured/test_cli_doctor.py)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)
- [unstructured/__main__.py](unstructured/__main__.py)
- [unstructured/cli.py](unstructured/cli.py)
- [unstructured/doctor.py](unstructured/doctor.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [uv.lock](uv.lock)

</details>



The `unstructured` library provides a comprehensive suite of tools for ingesting and pre-processing diverse document formats (PDFs, HTML, Word docs, etc.) into structured data models optimized for downstream ML and LLM tasks [README.md:40-41](). This page details the technical environment setup, dependency management, and containerization strategies used by the repository.

### Installation and Environment Setup

The repository uses `uv` for high-performance Python package management and dependency resolution [Makefile:13-16](). It supports Python versions 3.11, 3.12, and 3.13 [.github/workflows/ci.yml:19]().

#### Development Environment Initialization
To set up a local development environment, use the provided `Makefile` targets which wrap `uv` commands:

| Command | Description | Implementation |
| :--- | :--- | :--- |
| `make install` | Installs all core and extra dependencies | `uv sync --locked --all-extras --all-groups` [Makefile:16]() |
| `make lock` | Updates the `uv.lock` file | `uv lock --upgrade` [Makefile:21]() |
| `make tidy` | Auto-formats code and fixes linting | `uv run ruff format .` [Makefile:117-118]() |

#### System Dependencies
Certain document types require system-level binaries. For instance, PDF and image processing depend on `tesseract-ocr`, `poppler-utils`, and `libmagic-dev` [.github/workflows/ci.yml:102-105](). Office formats may require `libreoffice` for legacy conversions [.github/workflows/ci.yml:102]().

### Dependency Management & Extras

`unstructured` employs an extensive "extras" system in `pyproject.toml` to minimize the default installation footprint while supporting over 60 file types [pyproject.toml:50-143]().

#### Core vs. Optional
- **Core Dependencies**: Included in the base install, such as `lxml`, `beautifulsoup4`, and `numpy` [pyproject.toml:23-48]().
- **Document Extras**: Specialized libraries like `python-docx` for `.docx` [pyproject.toml:58-60]() or `pandas` for `.csv` [pyproject.toml:52-54]().
- **Feature Extras**: Capabilities like `paddleocr` for advanced OCR [pyproject.toml:135-139]() or `ingest` for cloud connectors [pyproject.toml:140-143]().

#### Dependency Data Flow
The following diagram illustrates how configuration files and the build system interact to produce a functional environment.

**Environment Construction Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        PYP["pyproject.toml"]
        UVL["uv.lock"]
    end

    subgraph "Code Entities"
        CLI["unstructured.cli:main"]
        DOCTOR["unstructured.doctor:main"]
    end

    subgraph "System Binaries"
        TESS["Tesseract OCR"]
        POP["Poppler"]
        LIBO["LibreOffice"]
    end

    PYP -->|Defines Extras| UVL
    UVL -->|Resolves| VENV[".venv"]
    VENV -->|Provides| CLI
    VENV -->|Provides| DOCTOR
    
    TESS -.->|Required by| PDF_PROC["partition_pdf"]
    POP -.->|Required by| PDF_PROC
    LIBO -.->|Required by| DOC_PROC["partition_doc"]
```
**Sources:** [pyproject.toml:1-160](), [uv.lock:1-35](), [Makefile:13-21](), [unstructured/cli.py:1-10]().

### Unstructured CLI Doctor

The `unstructured` CLI provides a "doctor" command to diagnose the local environment and verify that necessary system dependencies are installed and accessible.

- **Entry Point**: The CLI is defined in `unstructured.cli:main` [pyproject.toml:146]().
- **Functionality**: It checks for the presence of binaries like `tesseract` and `libreoffice`, and validates that Python extras (e.g., `pdf`, `docx`) are correctly installed [unstructured/doctor.py:1-50]().

### Docker Usage

The repository provides a robust Docker infrastructure based on the `wolfi-base` image for security and minimal size [Dockerfile:1]().

#### Dockerfile Implementation Details
1. **Multi-Stage Build**: Uses a base stage to install system packages like `poppler`, `libreoffice`, and `tesseract` [Dockerfile:14-19]().
2. **Custom Binary Paths**: Symlinks `soffice.bin` to `/usr/bin/libreoffice` for compatibility [Dockerfile:32-33]().
3. **OpenCV Workaround**: Explicitly replaces PyPI wheels with a source-built `opencv-contrib-python-headless` to mitigate FFMPEG vulnerabilities [Dockerfile:80-114]().
4. **Model Initialization**: Pre-downloads spaCy and Table Transformer models during the build phase to allow offline execution [Dockerfile:75-78]().

#### Docker Entity Association
The diagram below bridges the high-level Docker targets to the specific scripts and configurations they execute.

**Docker Component Architecture**
```mermaid
graph LR
    subgraph "Make Targets"
        DB["make docker-build"]
        DT["make docker-test"]
        DST["make docker-smoke-test"]
    end

    subgraph "Scripts"
        BS["scripts/docker-build.sh"]
        SS["scripts/docker-smoke-test.sh"]
    end

    subgraph "Container Context"
        DOCKERFILE["Dockerfile"]
        INIT_LIBO["initialize-libreoffice.sh"]
        VENV_APP["/app/.venv"]
    end

    DB --> BS
    BS --> DOCKERFILE
    DT -->|Executes| PYTEST["pytest"]
    DST --> SS
    SS -->|Runs| LOCAL_SH["/app/test_unstructured_ingest/src/local.sh"]
    DOCKERFILE -->|Copies| INIT_LIBO
    DOCKERFILE -->|Creates| VENV_APP
```
**Sources:** [Dockerfile:1-120](), [Makefile:143-171](), [scripts/docker-smoke-test.sh:1-48]().

### Quick Start Example

Once the environment is set up, partitioning a document is the primary entry point. The library automatically detects the file type and routes it to the appropriate handler.

```python
from unstructured.partition.auto import partition

# Partitioning a PDF with the HI_RES strategy
elements = partition(
    filename="example-docs/layout-parser-paper.pdf",
    strategy="hi_res",
)

# Accessing structured data
for element in elements:
    print(f"Type: {element.category}, Text: {element.text[:50]}")
```
**Sources:** [README.md:40-58](), [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]().

### Continuous Integration (CI)

The CI pipeline in `.github/workflows/ci.yml` ensures environment stability across versions.
- **Matrix Testing**: Runs tests against Python 3.11, 3.12, and 3.13 [.github/workflows/ci.yml:19]().
- **Extra Dependency Validation**: Specifically tests different combinations of extras (e.g., `csv`, `docx`, `pdf-image`) to ensure `requires_dependencies` decorators function correctly [.github/workflows/ci.yml:138-160]().
- **License Compliance**: Uses `make check-licenses` to verify that all third-party dependencies adhere to project standards [.github/workflows/ci.yml:39]().

**Sources:** [.github/workflows/ci.yml:1-220](), [Makefile:103-105]().

---

# Page: Core Partitioning System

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

# Page: Entry Points and File Type Detection

# Entry Points and File Type Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [example-docs/language-docs/fr_olap.pdf](example-docs/language-docs/fr_olap.pdf)
- [test_unstructured/file_utils/test_encoding.py](test_unstructured/file_utils/test_encoding.py)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured_ingest/src/airtable-diff.sh](test_unstructured_ingest/src/airtable-diff.sh)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/errors.py](unstructured/errors.py)
- [unstructured/file_utils/encoding.py](unstructured/file_utils/encoding.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)

</details>



## Purpose and Scope

This page documents how documents enter the Unstructured partitioning system and how file types are automatically detected to route documents to appropriate processors. It covers the `partition()` function in `auto.py`, the `detect_filetype()` logic, and the `FileType` enumeration system.

For information about partitioning strategies (AUTO, FAST, HI_RES, OCR_ONLY) and how they're selected, see [2.2](). For details on specific format partitioners, see [4](). For PDF/image processing pipelines, see [4.1]() and [5]().

---

## Entry Points

The unstructured library provides three primary ways to partition documents:

### Direct Python Import

The most common entry point is the `partition()` function in `auto.py`, which automatically detects file type and routes to the appropriate partitioner [unstructured/partition/auto.py:30-57]().

```python
from unstructured.partition.auto import partition

elements = partition(filename="document.pdf")
```

The `partition()` function signature accepts either a file path, file-like object, or URL [unstructured/partition/auto.py:30-56](). It serves as the primary router, handling URL fetching via `safe_get` [unstructured/partition/auto.py:24]() and validating that exactly one input source is provided [unstructured/partition/auto.py:144]().

**Sources:** [unstructured/partition/auto.py:30-143](), [unstructured/partition/auto.py:144-145]()

### File-Specific Partitioners

Users can also directly import format-specific partitioners when the file type is already known. These functions are often wrapped with decorators like `@apply_metadata` and `@add_chunking_strategy` [unstructured/partition/pdf.py:125-126]().

```python
from unstructured.partition.pdf import partition_pdf
from unstructured.partition.image import partition_image

# Use format-specific partitioner directly
elements = partition_pdf(filename="document.pdf", strategy="hi_res")
```

Format-specific partitioners expose parameters relevant to their format. For example, `partition_pdf()` supports PDF-specific options like `pdfminer_*` margins and `extract_images_in_pdf` [unstructured/partition/pdf.py:127-152](). `partition_image()` acts as a wrapper that routes calls to `partition_pdf_or_image` with `is_image=True` [unstructured/partition/image.py:103-106]().

**Sources:** [unstructured/partition/pdf.py:127-152](), [unstructured/partition/image.py:17-123](), [test_unstructured/partition/test_auto.py:123-134]()

### API Client Integration

The library supports `partition_via_api()` for processing documents through the Unstructured API service. This is typically used via the `unstructured-client` SDK, but the core library maintains logic for routing and batching [CHANGELOG.md:17-18]().

---

## File Type Detection Flow

The following diagram illustrates how a document enters the system and is routed to the appropriate partitioner:

**Figure 1: Partitioning Routing Logic**
```mermaid
graph TB
    Input["partition(filename, file, url)"] --> ExactlyOne["exactly_one() validation"]
    ExactlyOne --> URLCheck{url provided?}
    
    URLCheck -->|Yes| FetchURL["safe_get(url)"]
    FetchURL --> HTTPFetch["unstructured/safe_http.py"]
    HTTPFetch --> DetectFromResponse["detect_filetype()<br/>with response content-type"]
    
    URLCheck -->|No| DetectLocal["detect_filetype()<br/>file_path, file, content_type"]
    
    DetectFromResponse --> FileTypeEnum["FileType enum value"]
    DetectLocal --> FileTypeEnum
    
    FileTypeEnum --> SpecialCase{Special case?}
    
    SpecialCase -->|PDF| PDFHandler["partition_pdf()"]
    SpecialCase -->|Image| ImageHandler["partition_image()"]
    SpecialCase -->|JSON| JSONValidator["is_json_processable()"]
    SpecialCase -->|NDJSON| NDJSONValidator["is_ndjson_processable()"]
    
    SpecialCase -->|Other| LoadPartitioner["_PartitionerLoader.get(file_type)"]
    
    LoadPartitioner --> LoadModule["importlib.import_module()"]
    LoadModule --> CallPartitioner["Call partitioner function"]
    
    PDFHandler --> Elements["list[Element]"]
    ImageHandler --> Elements
    JSONValidator --> Elements
    NDJSONValidator --> Elements
    CallPartitioner --> Elements
    
    Elements --> AugmentMetadata["Add metadata (url, filetype)"]
    AugmentMetadata --> Return["Return elements"]
```
**Sources:** [unstructured/partition/auto.py:144-293](), [unstructured/partition/auto.py:24](), [unstructured/file_utils/filetype.py:67-113]()

---

## File Type Detection Strategies

The `detect_filetype()` function employs a sequence of strategies to determine document type. The first strategy to confidently determine a type returns that value [unstructured/file_utils/filetype.py:1-6]().

### Strategy 1: Direct Binary Type Detection

For binary formats like Compound File Binary (CFB) or ZIP-based archives, the system inspects the file structure directly.

- **CFB formats** (detected by `_OleFileDetector` using `olefile`): DOC, PPT, XLS, MSG [unstructured/file_utils/filetype.py:44-45]().
- **ZIP formats** (detected by `_ZipFileDifferentiator` using `zipfile`): DOCX, PPTX, XLSX, ODT, EPUB [unstructured/file_utils/filetype.py:39]().

**Sources:** [unstructured/file_utils/filetype.py:23-26](), [test_unstructured/file_utils/test_filetype.py:41-52]()

### Strategy 2: Asserted Content-Type

If a `content_type` is provided (e.g., from an HTTP header), the system attempts to map it to a `FileType` member. This strategy is used as a fallback or hint but can be overridden if binary inspection proves it incorrect [unstructured/file_utils/filetype.py:80-82]().

**Sources:** [unstructured/file_utils/filetype.py:67-73](), [test_unstructured/file_utils/test_filetype.py:75-96]()

### Strategy 3: MIME-Type Guessing

The system uses **libmagic** (if available) or the **filetype** package to guess the MIME-type by inspecting the file's "magic numbers" [unstructured/file_utils/filetype.py:60-64]().

**Figure 2: MIME Guessing and Refinement**
```mermaid
graph TB
    GuessMIME["_FileTypeDetectionContext.mime_type"] --> LibmagicCheck{LIBMAGIC_AVAILABLE?}
    
    LibmagicCheck -->|Yes| UseMagic["import magic<br/>magic.from_file()"]
    LibmagicCheck -->|No| UseFiletype["filetype.guess_mime()"]
    
    UseMagic --> ApplyRules["Refinement Logic"]
    UseFiletype --> ApplyRules
    
    ApplyRules --> XMLCheck{MIME is XML?}
    XMLCheck -->|Yes| CheckExt{extension is HTML?}
    CheckExt -->|Yes| ReturnHTML["FileType.HTML"]
    CheckExt -->|No| ReturnXML["FileType.XML"]
    
    XMLCheck -->|No| MapMIME["FileType.from_mime_type()"]
```
**Sources:** [unstructured/file_utils/filetype.py:60-64](), [unstructured/file_utils/filetype.py:159-162]()

### Strategy 4: Filename Extension

As a final resort, the system maps the filename extension to a `FileType` [unstructured/file_utils/filetype.py:15](). This is extracted from the `file_path` or provided `metadata_file_path` [unstructured/file_utils/filetype.py:72-73]().

---

## FileType Enumeration

The `FileType` enum in `unstructured/file_utils/model.py` defines all supported document types.

| FileType | Canonical MIME Type | Extensions | Partitioner Module |
|----------|---------------------|------------|-------------------|
| PDF | `application/pdf` | `.pdf` | `unstructured.partition.pdf` |
| DOCX | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | `.docx` | `unstructured.partition.docx` |
| HTML | `text/html` | `.html`, `.htm` | `unstructured.partition.html` |
| CSV | `text/csv` | `.csv` | `unstructured.partition.csv` |
| JSON | `application/json` | `.json` | `unstructured.partition.json` |
| NDJSON | `application/x-ndjson` | `.ndjson` | `unstructured.partition.json` |

**Sources:** [unstructured/file_utils/model.py:42](), [unstructured/partition/auto.py:13-18]()

---

## Partitioner Loader and Routing

### _PartitionerLoader Class

The `_PartitionerLoader` class in `auto.py` manages the lazy loading of partitioner functions. It ensures that expensive imports (like those for PDF or Image processing) only occur when needed [unstructured/partition/auto.py:49]().

**Key Features:**
- **Lazy Loading**: Partitioner modules are loaded via `importlib.import_module` only when a file of that type is encountered [unstructured/partition/auto.py:6-7]().
- **Dependency Checking**: It uses the `dependency_exists` utility to verify that required extras (e.g., `unstructured-inference` for PDF hi-res) are installed [unstructured/partition/auto.py:25]().

**Sources:** [unstructured/partition/auto.py:49](), [unstructured/partition/auto.py:333-360]() (implied by usage)

---

## Special Case Handling

### JSON and NDJSON Disambiguation

`partition()` includes specific logic to distinguish between standard JSON and Newline-Delimited JSON (NDJSON) [unstructured/partition/auto.py:252-270]().

- `is_json_processable()`: Checks if the file text matches the `LIST_OF_DICTS_PATTERN` [unstructured/file_utils/filetype.py:116-134]().
- `is_ndjson_processable()`: Validates that the input consists of newline-delimited JSON objects, specifically checking that the first line independently parses as a JSON object to avoid misclassifying pretty-printed JSON [unstructured/file_utils/filetype.py:137-162]().

### Encoding Detection

For textual formats, `detect_file_encoding()` uses `charset_normalizer` to determine the character set [unstructured/file_utils/encoding.py:3-4](). If detection confidence is below `ENCODE_REC_THRESHOLD` (0.8), it iterates through a list of `COMMON_ENCODINGS` until one successfully decodes the file [unstructured/file_utils/encoding.py:8-32]().

**Sources:** [unstructured/file_utils/encoding.py:62-115](), [unstructured/file_utils/filetype.py:49]()

---

## Usage Examples

### Auto-Detection from Filename
```python
from unstructured.partition.auto import partition

# System detects .csv and routes to partition_csv
elements = partition(filename="stanley-cups.csv")
```

### Handling Remote Documents
```python
# Fetches from URL via safe_http, detects type, then partitions
elements = partition(url="https://example.com/report.pdf")
```

**Sources:** [test_unstructured/partition/test_auto.py:62-68](), [unstructured/partition/auto.py:30-57]()

---

# Page: Partitioning Strategies and Configuration

# Partitioning Strategies and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/common/test_lang.py](test_unstructured/partition/common/test_lang.py)
- [test_unstructured/partition/common/test_metadata.py](test_unstructured/partition/common/test_metadata.py)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/test_strategies.py](test_unstructured/partition/test_strategies.py)
- [test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json](test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json)
- [unstructured/partition/common/lang.py](unstructured/partition/common/lang.py)
- [unstructured/partition/common/metadata.py](unstructured/partition/common/metadata.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/strategies.py](unstructured/partition/strategies.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)

</details>



## Purpose and Scope

This page describes the partitioning strategy system used across the `unstructured` library to control how documents are processed. Strategies determine the trade-off between processing speed and extraction accuracy by selecting different processing pipelines—from fast text extraction to high-resolution layout detection with OCR.

This page covers:
- The `PartitionStrategy` enumeration and its members.
- Strategy validation rules and constraints.
- General strategy selection logic across document types.
- How strategies flow from entry points to format-specific partitioners.
- Configuration parameters that influence strategy behavior via `ENVConfig`.

For detailed implementation of PDF/image strategy pipelines, including the fallback logic and merging algorithms, see [Strategy Pipeline and Decision Flow](). For information about how file types are detected before strategy selection, see [Entry Points and File Type Detection]().

**Sources:** [unstructured/partition/utils/constants.py:52-53](), [unstructured/partition/strategies.py:8-109](), [unstructured/partition/utils/config.py:26-281]()

## Strategy Enumeration

The `PartitionStrategy` class defines four strategy constants that control document processing behavior:

| Strategy | Description | Best For |
|----------|-------------|----------|
| `AUTO` | Automatically selects between `FAST`, `HI_RES`, or `OCR_ONLY` based on document characteristics. | General purpose, balanced speed/accuracy. |
| `FAST` | Text extraction without layout detection or OCR. | Extractable text documents, maximum speed. |
| `HI_RES` | Layout detection with optional OCR supplementation. | Complex layouts, tables, images requiring structure. |
| `OCR_ONLY` | Full-page OCR without attempting text extraction. | Scanned documents, images with text. |

**Implementation Details:**

```python
class PartitionStrategy:
    AUTO = "auto"
    FAST = "fast"
    OCR_ONLY = "ocr_only"
    HI_RES = "hi_res"
```
[unstructured/partition/utils/constants.py:52-53]()

The strategy parameter is passed to partitioning functions and determines which processing pipeline is invoked. For PDF and image files, the strategy has the most significant impact on processing.

**Sources:** [unstructured/partition/utils/constants.py:52-53](), [unstructured/partition/strategies.py:11-16]()

## Strategy Validation and Constraints

### Validation Function

The `validate_strategy()` function in `unstructured/partition/strategies.py` enforces rules about which strategies are valid for different file types.

**Strategy Validation Logic**
```mermaid
graph TB
    Input["validate_strategy(strategy, is_image)"] --> CheckValid{"strategy in<br/>valid_strategies?"}
    CheckValid -->|No| RaiseInvalid["raise ValueError:<br/>'not a valid strategy'"]
    CheckValid -->|Yes| CheckFast{"strategy == FAST<br/>and is_image?"}
    CheckFast -->|Yes| RaiseFast["raise ValueError:<br/>'fast not available for images'"]
    CheckFast -->|No| Success["Validation passes"]
    
    ValidList["Valid Strategies:<br/>AUTO, FAST, OCR_ONLY, HI_RES"]
    ValidList -.-> CheckValid
```
**Sources:** [unstructured/partition/strategies.py:8-22]()

### Key Constraints

1.  **Image File Restriction:** The `FAST` strategy cannot be used with image files because images do not contain extractable text. This is explicitly checked in `validate_strategy`. [unstructured/partition/strategies.py:20-21]()
2.  **Strategy String Values:** The strategy must be one of the four defined constants. Custom strategy strings are not supported and will raise a `ValueError`. [unstructured/partition/strategies.py:17-18]()
3.  **Dependency Fallbacks:** If `HI_RES` is requested but `unstructured_inference` is missing, the system attempts to fall back to `OCR_ONLY` (if Tesseract is present) or `FAST`. [unstructured/partition/strategies.py:58-70]()

**Sources:** [unstructured/partition/strategies.py:8-84]()

## Strategy Determination for PDF and Image Files

### Automatic Strategy Selection

When `strategy="auto"`, the `determine_pdf_or_image_strategy()` function selects the optimal strategy based on document characteristics and provided arguments.

**Automatic Strategy Decision Flow**
```mermaid
graph TB
    Start["determine_pdf_or_image_strategy(strategy, ...)"] --> CheckAuto{"strategy == AUTO?"}
    CheckAuto -->|No| Return["Return strategy<br/>as-is"]
    CheckAuto -->|Yes| CheckImage{"is_image?"}
    
    CheckImage -->|Yes| ImageDecision["return HI_RES<br/>(images always use HI_RES)"]
    
    CheckImage -->|No| CheckFeatures{"infer_table_structure<br/>or extract_images_in_pdf<br/>or extract_image_block_types?"}
    
    CheckFeatures -->|Yes| ReturnHiRes["return HI_RES<br/>(features require layout detection)"]
    CheckFeatures -->|No| CheckExtractable{"pdf_text_extractable?"}
    
    CheckExtractable -->|Yes| ReturnFast["return FAST"]
    CheckExtractable -->|No| ReturnOCR["return OCR_ONLY"]
```
**Sources:** [unstructured/partition/strategies.py:24-46](), [unstructured/partition/strategies.py:87-110]()

### Decision Logic

The automatic strategy determination follows this priority:

1.  **For image files:** Always use `HI_RES` because images require layout detection and OCR. [unstructured/partition/strategies.py:87-91]()
2.  **For extractable PDFs with advanced features:** Use `HI_RES` when:
    *   `infer_table_structure=True` (requires layout detection to identify tables). [unstructured/partition/strategies.py:103-104]()
    *   `extract_images_in_pdf=True` or `extract_image_block_types` is specified. [unstructured/partition/strategies.py:103-104]()
3.  **For extractable PDFs:** Use `FAST` for maximum speed. [unstructured/partition/strategies.py:106-107]()
4.  **For non-extractable PDFs:** Use `OCR_ONLY` when text cannot be extracted directly. [unstructured/partition/strategies.py:108-109]()

**Sources:** [unstructured/partition/strategies.py:24-110]()

## Configuration Parameters via ENVConfig

The `ENVConfig` class manages parameters that can be tweaked via system environment variables. These parameters influence the behavior of partitioning strategies, particularly for OCR and PDF rendering.

| Environment Variable | Property in `ENVConfig` | Default | Purpose |
|----------------------|-------------------------|---------|---------|
| `OCR_AGENT` | `OCR_AGENT` | `tesseract` | Selects the OCR engine (Tesseract, Paddle). [unstructured/partition/utils/config.py:110-112]() |
| `PDF_RENDER_DPI` | `PDF_RENDER_DPI` | `200` | Resolution for rendering PDF pages for layout detection. [unstructured/partition/utils/config.py:204-206]() |
| `TESSERACT_MIN_TEXT_HEIGHT` | `TESSERACT_MIN_TEXT_HEIGHT` | `12` | Minimum text height for OCR processing. [unstructured/partition/utils/config.py:77-83]() |
| `OCR_LAYOUT_SUBREGION_THRESHOLD` | `OCR_LAYOUT_SUBREGION_THRESHOLD` | `0.5` | Threshold for determining if OCR results belong to a subregion. [unstructured/partition/utils/config.py:186-188]() |

### OCR Agent Configuration
`ENVConfig` allows switching between OCR agents. The selected `OCR_AGENT` is used by the `ocr` module to process images when strategies `HI_RES` or `OCR_ONLY` are selected. [unstructured/partition/utils/config.py:110-112]()

**Sources:** [unstructured/partition/utils/config.py:26-281]()

## Strategy Execution and Data Flow

The following diagram bridges the high-level strategy selection to the low-level processing functions in the codebase.

**Code Entity Interaction Diagram**
```mermaid
graph TD
    subgraph "Strategy Decision Layer"
        P["partition()"] --> VS["validate_strategy()"]
        VS --> DPS["determine_pdf_or_image_strategy()"]
    end

    subgraph "Processing Implementation"
        DPS -->|FAST| PM["process_file_with_pdfminer()"]
        DPS -->|HI_RES| INF["unstructured_inference.layout.DocumentLayout"]
        DPS -->|OCR_ONLY| OCR["process_file_with_ocr()"]
    end

    subgraph "Configuration Layer"
        ENV["ENVConfig"] -.-> PM
        ENV -.-> INF
        ENV -.-> OCR
    end

    PM --> EL["List[Element]"]
    INF --> EL
    OCR --> EL
```
**Sources:** [unstructured/partition/strategies.py:8-110](), [unstructured/partition/pdf_image/pdfminer_processing.py:43-59](), [unstructured/partition/utils/config.py:26-281]()

---

# Page: Partitioner Loader and Dependency Management

# Partitioner Loader and Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/test_utils.py](test_unstructured/test_utils.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [unstructured/utils.py](unstructured/utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the lazy-loading partitioner system and dependency management infrastructure in the `unstructured` library. The system enables on-demand loading of document-type-specific partitioners while checking for required optional dependencies and providing clear error messages when dependencies are missing. This allows the library to support many document types without requiring users to install heavy machine learning dependencies they do not need.

For information about file-type detection that precedes partitioner selection, see **2.1 Entry Points and File Type Detection**. For details about partition strategies, see **2.2 Partitioning Strategies and Configuration**.

---

## System Architecture

The partitioner loader system implements a lazy-loading pattern with dependency validation. When a document needs to be partitioned via the `partition()` entry point, the system detects its file type, loads the appropriate partitioner function (only if not already cached), validates that required dependencies are installed, and executes the partitioner.

### High-Level Flow Diagram

```mermaid
flowchart TD
    Client["Client calls partition()"]
    DetectType["detect_filetype() returns FileType enum"]
    GetPartitioner["_PartitionerLoader.get(file_type)"]
    CheckCache{"Partitioner in cache?"}
    LoadPartitioner["_load_partitioner()"]
    ImportModule["importlib.import_module()"]
    CheckDeps["@requires_dependencies validates dependencies"]
    DepsOK{"Dependencies installed?"}
    Cache["Store in _partitioner_cache"]
    Execute["Execute partitioner function"]
    RaiseError["Raise ImportError with installation instructions"]
    
    Client --> DetectType
    DetectType --> GetPartitioner
    GetPartitioner --> CheckCache
    CheckCache -->|No| LoadPartitioner
    CheckCache -->|Yes| Execute
    LoadPartitioner --> ImportModule
    ImportModule --> CheckDeps
    CheckDeps --> DepsOK
    DepsOK -->|Yes| Cache
    DepsOK -->|No| RaiseError
    Cache --> Execute
```

**Sources:** [unstructured/partition/auto.py:30-143](), [unstructured/partition/auto.py:289-327]()

---

## _PartitionerLoader Class

The `_PartitionerLoader` class is the core component that manages on-demand loading and caching of partitioner functions. It provides a single interface for retrieving any partitioner while handling import logic, dependency validation, and performance optimization through caching.

### Class Structure

```mermaid
classDiagram
    class _PartitionerLoader {
        -_partitioner_cache: dict
        +get(file_type: FileType) Partitioner
        -_load_partitioner(file_type: FileType) Partitioner
        -_partitioner_module_path(file_type: FileType) str
    }
    
    class FileType {
        <<enumeration>>
        PDF
        DOCX
        XLSX
        CSV
        HTML
        +partitioner_shortname: str
    }
    
    class Partitioner {
        <<TypeAlias>>
        Callable[..., list[Element]]
    }
    
    _PartitionerLoader --> FileType: uses
    _PartitionerLoader --> Partitioner: returns
```

**Sources:** [unstructured/partition/auto.py:27-28](), [unstructured/partition/auto.py:289-370](), [unstructured/file_utils/model.py]()

### Lazy Loading Implementation

The loader implements a three-step process for each partitioner request:

1.  **Cache Check**: Verify if partitioner is already loaded in `_partitioner_cache` [unstructured/partition/auto.py:296-301]().
2.  **Module Import**: Use `importlib.import_module()` to dynamically load the partitioner module based on the `FileType` [unstructured/partition/auto.py:309-311]().
3.  **Function Extraction**: Get the specific partition function from the module (e.g., `partition_pdf` from `unstructured.partition.pdf`) [unstructured/partition/auto.py:312-314]().

| Step | Code Location | Purpose |
| :--- | :--- | :--- |
| Cache initialization | [unstructured/partition/auto.py:292-294]() | Create empty `_partitioner_cache` dict. |
| Cache lookup | [unstructured/partition/auto.py:296-301]() | Return cached partitioner if available. |
| Module path construction | [unstructured/partition/auto.py:341-370]() | Map `FileType` to module path string. |
| Dynamic import | [unstructured/partition/auto.py:309-311]() | Use `importlib.import_module()`. |
| Function retrieval | [unstructured/partition/auto.py:312-314]() | Get `partition_{name}` function via `getattr()`. |
| Cache storage | [unstructured/partition/auto.py:318-319]() | Store loaded partitioner for reuse. |

---

## Dependency Checking Mechanisms

The library employs two complementary mechanisms for managing optional dependencies: the `@requires_dependencies` decorator for validation and the `dependency_exists()` utility for conditional logic.

### @requires_dependencies Decorator

The `@requires_dependencies` decorator wraps partitioner functions to ensure required dependencies are available before execution [unstructured/utils.py:80-117](). When dependencies are missing, it raises an `ImportError` with specific installation instructions [unstructured/utils.py:93-101]().

**Usage Example:**

From [unstructured/partition/pdf.py:114-115]():
```python
@requires_dependencies("unstructured_inference")
def default_hi_res_model() -> str:
    from unstructured_inference.models.base import DEFAULT_MODEL
    return os.environ.get("UNSTRUCTURED_HI_RES_MODEL_NAME", DEFAULT_MODEL)
```

The decorator validates that `unstructured_inference` is importable before allowing the function to execute. If not installed, it raises an error directing users to install the appropriate extra (e.g., `pip install "unstructured[pdf]"`).

**Sources:** [unstructured/partition/pdf.py:114-115](), [unstructured/utils.py:80-117]()

### dependency_exists() Utility

The `dependency_exists()` function provides boolean checks for conditional feature enablement without raising exceptions [unstructured/utils.py:120-128](). This enables graceful degradation and fallback strategies.

**Usage in Strategy Determination:**

From [unstructured/partition/auto.py:25]():
```python
from unstructured.utils import dependency_exists
# Used to check for existence before routing
```

**Sources:** [unstructured/utils.py:120-128](), [unstructured/partition/auto.py:25]()

---

## Extras System and pyproject.toml

The library defines optional dependencies in `pyproject.toml` using Python's extras mechanism [pyproject.toml:50-143](). This allows users to install only the dependencies needed for their specific document types.

### Document Type Extras (Representative)

| Extra Group | Key Dependencies | Supported File Types |
| :--- | :--- | :--- |
| `pdf` | `unstructured[image]` [pyproject.toml:88-90]() | PDF documents |
| `image` | `pdfminer.six`, `pikepdf`, `pypdf`, `unstructured-inference` [pyproject.toml:65-75]() | JPG, PNG, TIFF, HEIC |
| `docx` | `python-docx` [pyproject.toml:58-60]() | Word documents |
| `xlsx` | `pandas`, `openpyxl`, `xlrd` [pyproject.toml:108-114]() | Excel files |
| `csv` | `pandas` [pyproject.toml:52-54]() | CSV files |
| `audio` | `openai-whisper` [pyproject.toml:116-118]() | Audio partitioning |

**Sources:** [pyproject.toml:50-143](), [unstructured/partition/pdf.py:12-19]()

---

## Error Messages and User Guidance

When dependencies are missing, the system provides actionable error messages that guide users to install the correct extras.

### Error Flow for Missing Dependency

```mermaid
sequenceDiagram
    participant User
    participant partition as partition() (unstructured/partition/auto.py)
    participant Loader as _PartitionerLoader
    participant Decorator as @requires_dependencies (unstructured/utils.py)
    
    User->>partition: partition(filename="doc.pdf")
    partition->>Loader: get(FileType.PDF)
    Loader->>Loader: import_module("unstructured.partition.pdf")
    Loader->>Decorator: Triggered on partition_pdf()
    Decorator->>Decorator: run_check() calls dependency_exists()
    Note over Decorator: Import Fails
    Decorator-->>User: ImportError: "Following dependencies are missing... Please install them using pip install 'unstructured[pdf]'"
```

**Sources:** [unstructured/partition/auto.py:289-327](), [unstructured/utils.py:80-117]()

---

## Custom Partitioner Registration

The system supports registering custom partitioners for new or override file types through the `register_partitioner()` function and `create_file_type()` helper.

### Registration API

From [test_unstructured/partition/test_auto.py:48-49]():
```python
from unstructured.file_utils.model import FileType, create_file_type, register_partitioner

# Create custom file type
CUSTOM_TYPE = create_file_type(name="CUSTOM", mime_type="application/x-custom")

# Register custom partitioner
register_partitioner(CUSTOM_TYPE, my_custom_partition_function)
```

This enables extensibility for proprietary document formats or internal processing pipelines without modifying the core library.

**Sources:** [unstructured/file_utils/model.py](), [test_unstructured/partition/test_auto.py:48-49]()

---

## Performance and Optimization

The partitioner loader implements several optimizations to minimize overhead:

### Caching and Lazy Loading
- **Partitioner Cache**: The `_PartitionerLoader` maintains an internal `_partitioner_cache` dictionary [unstructured/partition/auto.py:292]().
- **Dependency Isolation**: Partitioner-specific imports are kept within the partitioner functions or modules, preventing them from being loaded during the initial `import unstructured` call [unstructured/partition/pdf.py:114-122]().
- **Memory Footprint**: Only the modules required for the specific file types being processed are imported into the Python process.

### Resource Limits
For image processing, the library sets limits like `PILImage.MAX_IMAGE_PIXELS = 5e8` to prevent decompression bomb attacks while allowing high-DPI renders [unstructured/partition/pdf.py:111]().

**Sources:** [unstructured/partition/auto.py:292-301](), [unstructured/partition/pdf.py:111-122](), [unstructured/utils.py:120-128]()

---

# Page: Elements and Data Model

# Elements and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/documents/html_files/example.html](test_unstructured/documents/html_files/example.html)
- [test_unstructured/documents/html_files/example_full_doc.html](test_unstructured/documents/html_files/example_full_doc.html)
- [test_unstructured/documents/html_files/example_with_alternative_text.html](test_unstructured/documents/html_files/example_with_alternative_text.html)
- [test_unstructured/documents/html_files/example_with_inline_fields.html](test_unstructured/documents/html_files/example_with_inline_fields.html)
- [test_unstructured/documents/html_files/three_tables.html](test_unstructured/documents/html_files/three_tables.html)
- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/unstructured_json_output/three_tables.json](test_unstructured/documents/unstructured_json_output/three_tables.json)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/documents/mappings.py](unstructured/documents/mappings.py)

</details>



## Purpose and Scope

This document describes the element representation system in Unstructured, which defines how document components are structured and represented after partitioning. Elements are the fundamental output data structure produced by all partitioning operations.

**Scope:**
- Element class hierarchy and type system
- ElementMetadata structure and dynamic field system
- Serialization/deserialization mechanisms
- Element ID generation and management

**Related Pages:**
- For how elements are created during partitioning, see [Core Partitioning System](#2)
- For the full list of concrete classes, see [Element Type Hierarchy](#3.1)
- For the dynamic metadata structure, see [Metadata System](#3.2)
- For persistence and ID details, see [Serialization and ID Management](#3.3)

---

## Element Class Hierarchy

The element system uses a multi-level inheritance hierarchy where all document components derive from the abstract `Element` base class. The hierarchy provides two intermediate classes—`Text` and `CheckBox`—with most concrete element types inheriting from `Text`.

### Class Structure Diagram

```mermaid
graph TB
    Element["Element<br/>(Abstract Base)<br/>unstructured/documents/elements.py:662"]
    
    Text["Text<br/>Base for text elements<br/>unstructured/documents/elements.py:807"]
    CheckBox["CheckBox<br/>Form checkboxes<br/>unstructured/documents/elements.py:763"]
    
    Title["Title<br/>category='Title'<br/>unstructured/documents/elements.py:909"]
    NarrativeText["NarrativeText<br/>category='NarrativeText'<br/>unstructured/documents/elements.py:896"]
    ListItem["ListItem<br/>category='ListItem'<br/>unstructured/documents/elements.py:903"]
    Table["Table<br/>category='Table'<br/>unstructured/documents/elements.py:939"]
    Image["Image<br/>category='Image'<br/>unstructured/documents/elements.py:927"]
    Header["Header<br/>category='Header'<br/>unstructured/documents/elements.py:951"]
    Footer["Footer<br/>category='Footer'<br/>unstructured/documents/elements.py:957"]
    FigureCaption["FigureCaption<br/>category='FigureCaption'<br/>unstructured/documents/elements.py:890"]
    CompositeElement["CompositeElement<br/>category='CompositeElement'<br/>Created by chunking<br/>unstructured/documents/elements.py:879"]
    Formula["Formula<br/>category='Formula'<br/>unstructured/documents/elements.py:873"]
    
    PageBreak["PageBreak"]
    CodeSnippet["CodeSnippet"]
    Address["Address"]
    EmailAddress["EmailAddress"]
    PageNumber["PageNumber"]
    FormKeysValues["FormKeysValues"]
    DocumentData["DocumentData"]
    
    Element --> Text
    Element --> CheckBox
    
    Text --> Title
    Text --> NarrativeText
    Text --> ListItem
    Text --> Table
    Text --> Image
    Text --> Header
    Text --> Footer
    Text --> FigureCaption
    Text --> CompositeElement
    Text --> Formula
    Text --> PageBreak
    Text --> CodeSnippet
    Text --> Address
    Text --> EmailAddress
    Text --> PageNumber
    Text --> FormKeysValues
    Text --> DocumentData
```

**Sources:** [unstructured/documents/elements.py:662-987]()

### Element Base Class

The `Element` class ([unstructured/documents/elements.py:662-761]()) defines the core behavior for all element types:

**Key Attributes:**
- `text`: String content (defaults to empty string even when not defined) [unstructured/documents/elements.py:679-680]()
- `category`: String identifier (e.g., "Title", "NarrativeText") [unstructured/documents/elements.py:674-674]()
- `_element_id`: Lazily-generated unique identifier [unstructured/documents/elements.py:748-752]()
- `metadata`: `ElementMetadata` instance containing all metadata fields [unstructured/documents/elements.py:682-682]()

**Key Behaviors:**
1. **Lazy ID Generation**: IDs are generated as UUIDs on first access [unstructured/documents/elements.py:748-752]()
2. **Coordinate Conversion**: Can convert spatial coordinates between coordinate systems using `convert_coordinates_to_new_system` [unstructured/documents/elements.py:711-731]()
3. **Hash ID Conversion**: Can convert UUID to deterministic hash-based ID via `id_to_hash()` [unstructured/documents/elements.py:733-746]()
4. **Serialization**: Provides `to_dict()` method for JSON-compatible representation [unstructured/documents/elements.py:684-696]()

**Sources:** [unstructured/documents/elements.py:662-761]()

### Text Element Class

The `Text` class ([unstructured/documents/elements.py:807-871]()) extends `Element` and serves as the base for most concrete element types:

**Additional Attributes:**
- `text`: Required string parameter (overrides base class default) [unstructured/documents/elements.py:815-815]()
- `embeddings`: Optional list of float values for vector embeddings [unstructured/documents/elements.py:816-816]()

**Key Methods:**
- `apply(*cleaners)`: Applies text cleaning functions in sequence [unstructured/documents/elements.py:851-863]()

For a deep dive into the specific subclasses and their semantic meanings, see [Element Type Hierarchy](#3.1).

**Sources:** [unstructured/documents/elements.py:807-871](), [test_unstructured/documents/test_elements.py:77-89]()

---

## Metadata System

The metadata system uses a fully dynamic design that supports both predefined "known" fields and arbitrary user-defined fields.

### ElementMetadata Architecture

```mermaid
graph LR
    subgraph "ElementMetadata Design"
        ElementMetadata["ElementMetadata<br/>Fully dynamic fields<br/>unstructured/documents/elements.py:149"]
        KnownFields["Known Fields<br/>Declared at class level<br/>Type-checked"]
        AdHocFields["Ad-Hoc Fields<br/>User-defined<br/>No type checking"]
        
        ElementMetadata --> KnownFields
        ElementMetadata --> AdHocFields
    end
    
    subgraph "Sub-Object Metadata"
        CoordinatesMetadata["CoordinatesMetadata<br/>Spatial information<br/>unstructured/documents/elements.py:54"]
        DataSourceMetadata["DataSourceMetadata<br/>Provenance<br/>unstructured/documents/elements.py:30"]
        
        Points["points: tuple[tuple[float, float], ...]"]
        System["system: CoordinateSystem"]
        
        URL["url: str"]
        Version["version: str"]
        Dates["date_created/modified/processed"]
        
        CoordinatesMetadata --> Points
        CoordinatesMetadata --> System
        
        DataSourceMetadata --> URL
        DataSourceMetadata --> Version
        DataSourceMetadata --> Dates
    end
    
    ElementMetadata -.contains.-> CoordinatesMetadata
    ElementMetadata -.contains.-> DataSourceMetadata
```

**Sources:** [unstructured/documents/elements.py:30-450]()

### ElementMetadata Class

The `ElementMetadata` class ([unstructured/documents/elements.py:149-450]()) implements a fully dynamic field system. Unlike traditional dataclasses, it:

1. **Only stores non-None values**: Setting a field to `None` removes it from `__dict__` [unstructured/documents/elements.py:318-326]()
2. **Supports known and ad-hoc fields**: Known fields get type-checking support, ad-hoc fields are preserved [unstructured/documents/elements.py:162-301]()
3. **Consolidation**: Uses `ConsolidationStrategy` to define how fields merge during chunking [unstructured/documents/elements.py:452-524]()

For details on available fields, coordinate systems, and consolidation rules, see [Metadata System](#3.2).

**Sources:** [unstructured/documents/elements.py:149-301](), [unstructured/documents/elements.py:452-524]()

---

## Serialization and Deserialization

The serialization system converts elements to and from various representations, with JSON being the primary interchange format.

### Serialization Pipeline

```mermaid
graph LR
    Elements["list[Element]<br/>In-memory objects"]
    
    ToDict["elements_to_dicts()<br/>unstructured/staging/base.py:138"]
    ElementDicts["list[dict]<br/>Element dicts"]
    
    ToJSON["elements_to_json()<br/>unstructured/staging/base.py:211"]
    ToCSV["convert_to_csv()<br/>unstructured/staging/base.py:382"]
    ToDF["convert_to_dataframe()<br/>unstructured/staging/base.py:458"]
    ToBase64["elements_to_base64_gzipped_json()<br/>unstructured/staging/base.py:116"]
    ToMD["elements_to_md()<br/>unstructured/staging/base.py:170"]
    
    JSONStr["JSON string"]
    CSVStr["CSV string"]
    DataFrame["pd.DataFrame"]
    Base64Str["Base64 gzipped JSON"]
    MDStr["Markdown string"]
    
    Elements --> ToDict
    ToDict --> ElementDicts
    
    ElementDicts --> ToJSON
    ElementDicts --> ToCSV
    ElementDicts --> ToDF
    ElementDicts --> ToBase64
    Elements --> ToMD
    
    ToJSON --> JSONStr
    ToCSV --> CSVStr
    ToDF --> DataFrame
    ToBase64 --> Base64Str
    ToMD --> MDStr
```

**Sources:** [unstructured/staging/base.py:103-458]()

### Core Serialization and ID Management

The repository maintains a dual ID system:
- **UUIDs**: Randomly assigned upon element creation [unstructured/documents/elements.py:748-752]()
- **Hash IDs**: Deterministic IDs calculated from element content and context via `assign_and_map_hash_ids` [unstructured/documents/elements.py:529-561]()

For full details on staging functions and ID management logic, see [Serialization and ID Management](#3.3).

**Sources:** [unstructured/documents/elements.py:529-561](), [unstructured/staging/base.py:70-140]()

---

## Element Equality and Comparison

Element equality is based on content, not identity.

**Text Element Equality** ([unstructured/documents/elements.py:832-842]()): Compares `text`, `metadata.coordinates`, `category`, and `embeddings`.

**ElementMetadata Equality** ([unstructured/documents/elements.py:302-310]()): Compares all populated fields except debug fields (those listed in `DEBUG_FIELD_NAMES`).

**Sources:** [unstructured/documents/elements.py:302-310](), [unstructured/documents/elements.py:832-842]()

---

## Summary Table: Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `Element` | [unstructured/documents/elements.py:662]() | Abstract base class for all elements |
| `Text` | [unstructured/documents/elements.py:807]() | Base class for text-containing elements |
| `ElementMetadata` | [unstructured/documents/elements.py:149]() | Dynamic metadata container |
| `CoordinatesMetadata` | [unstructured/documents/elements.py:54]() | Spatial bounding box information |
| `DataSourceMetadata` | [unstructured/documents/elements.py:30]() | Document provenance information |
| `elements_to_dicts()` | [unstructured/staging/base.py:138]() | Serialize elements to dicts |
| `elements_from_dicts()` | [unstructured/staging/base.py:70]() | Deserialize dicts to elements |

**Sources:** [unstructured/documents/elements.py](), [unstructured/staging/base.py]()

---

# Page: Element Type Hierarchy

# Element Type Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/documents/html_files/example.html](test_unstructured/documents/html_files/example.html)
- [test_unstructured/documents/html_files/example_full_doc.html](test_unstructured/documents/html_files/example_full_doc.html)
- [test_unstructured/documents/html_files/example_with_alternative_text.html](test_unstructured/documents/html_files/example_with_alternative_text.html)
- [test_unstructured/documents/html_files/example_with_inline_fields.html](test_unstructured/documents/html_files/example_with_inline_fields.html)
- [test_unstructured/documents/html_files/three_tables.html](test_unstructured/documents/html_files/three_tables.html)
- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/unstructured_json_output/three_tables.json](test_unstructured/documents/unstructured_json_output/three_tables.json)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/documents/mappings.py](unstructured/documents/mappings.py)

</details>



This page documents the complete hierarchy of `Element` subclasses that represent different types of document content extracted by the partitioning system. Each element type has a specific semantic meaning (e.g., `Title`, `NarrativeText`, `Table`) and carries both text content and rich metadata.

For information about element metadata fields and their structures, see [Metadata System (3.2)](). For serialization of elements to various formats, see [Serialization and ID Management (3.3)]().

## Purpose and Scope

The element type hierarchy defines the taxonomy of semantic document components that partitioners produce. Understanding this hierarchy is essential for:
- Processing partitioned document output.
- Filtering elements by type using `filter_element_types` [unstructured/staging/base.py:461-487]().
- Understanding what semantic information each element conveys.
- Working with the type mapping system that connects string representations to Python classes [unstructured/documents/elements.py:1003-1044]().

## Core Element Base Classes

The element system has a two-level base class hierarchy with `Element` as the abstract root and `Text` as the primary concrete base for most element types.

### Class Hierarchy Overview

Title: Element Class Inheritance Structure
```mermaid
graph TB
    Element["Element (Abstract Base)"]
    CheckBox["CheckBox"]
    Text["Text"]
    
    Element --> CheckBox
    Element --> Text
    
    Text --> Formula["Formula"]
    Text --> CompositeElement["CompositeElement"]
    Text --> FigureCaption["FigureCaption"]
    Text --> NarrativeText["NarrativeText"]
    Text --> ListItem["ListItem"]
    Text --> Title["Title"]
    Text --> Address["Address"]
    Text --> EmailAddress["EmailAddress"]
    Text --> Image["Image"]
    Text --> PageBreak["PageBreak"]
    Text --> Table["Table"]
    Text --> Header["Header"]
    Text --> Footer["Footer"]
    Text --> CodeSnippet["CodeSnippet"]
    Text --> PageNumber["PageNumber"]
    Text --> FormKeysValues["FormKeysValues"]
    Text --> DocumentData["DocumentData"]
    
    Table --> TableChunk["TableChunk"]
```
**Sources:** [unstructured/documents/elements.py:676-1001]()

### Element Abstract Base Class

The `Element` class [unstructured/documents/elements.py:676-775]() provides the foundation for all document elements:

| Feature | Description |
|---------|-------------|
| **ID Management** | Lazy UUID generation, convertible to deterministic hashes via `id_to_hash()` [unstructured/documents/elements.py:721-744](). |
| **Metadata** | Every element carries an `ElementMetadata` instance [unstructured/documents/elements.py:688](). |
| **Coordinates** | Optional spatial location via `CoordinatesMetadata` [unstructured/documents/elements.py:695-703](). |
| **Text Attribute** | All elements have a `text` attribute (defaults to empty string) [unstructured/documents/elements.py:717-719](). |
| **Category** | Class-level `category` attribute defines the element's semantic type [unstructured/documents/elements.py:691](). |

**Sources:** [unstructured/documents/elements.py:676-775]()

### CheckBox Element

`CheckBox` [unstructured/documents/elements.py:777-819]() is a direct `Element` subclass for form checkbox elements. Unlike `Text` elements, it carries a boolean state:

```python
CheckBox(
    checked: bool = False,
    element_id: Optional[str] = None,
    coordinates: Optional[Points] = None,
    coordinate_system: Optional[CoordinateSystem] = None,
    metadata: Optional[ElementMetadata] = None,
    detection_origin: Optional[str] = None,
)
```
**Sources:** [unstructured/documents/elements.py:777-819]()

### Text Base Class

`Text` [unstructured/documents/elements.py:821-885]() is the base for all text-bearing elements. It introduces embedding support and text cleaning capabilities:

| Feature | Description |
|---------|-------------|
| **Required Text** | Must be initialized with a `text: str` parameter [unstructured/documents/elements.py:821](). |
| **Embeddings** | Optional `embeddings: list[float]` for vector representations [unstructured/documents/elements.py:840](). |
| **Cleaners** | `apply(*cleaners)` method for text transformations [unstructured/documents/elements.py:846-857](). |

**Sources:** [unstructured/documents/elements.py:821-885]()

## Text Element Subclass Taxonomy

The following classes represent specific semantic types identified during partitioning.

### Structural Elements
- **Title** [unstructured/documents/elements.py:923-926](): Section headings, titles, or sub-titles.
- **Header** [unstructured/documents/elements.py:965-968](): Repeating content at the top of pages.
- **Footer** [unstructured/documents/elements.py:971-974](): Repeating content at the bottom of pages.
- **PageNumber** [unstructured/documents/elements.py:983-986](): Page identifiers.
- **PageBreak** [unstructured/documents/elements.py:947-950](): Explicit markers for page transitions.

### Content Elements
- **NarrativeText** [unstructured/documents/elements.py:910-914](): Paragraphs of prose or body text.
- **ListItem** [unstructured/documents/elements.py:917-920](): Items in a list (bulleted or numbered).
- **Formula** [unstructured/documents/elements.py:887-890](): Mathematical equations or expressions.
- **CodeSnippet** [unstructured/documents/elements.py:977-980](): Blocks of source code.

### Data and Media Elements
- **Table** [unstructured/documents/elements.py:953-956](): Tabular data. Often contains `text_as_html` in metadata [unstructured/documents/elements.py:228]().
- **TableChunk** [unstructured/documents/elements.py:959-962](): Fragments of a table split during chunking.
- **Image** [unstructured/documents/elements.py:941-944](): Metadata container for visual figures.
- **FigureCaption** [unstructured/documents/elements.py:904-907](): Text describing an image or figure.

### Extracted Entity Elements
- **Address** [unstructured/documents/elements.py:929-932](): Physical mailing addresses.
- **EmailAddress** [unstructured/documents/elements.py:935-938](): Email contact strings.
- **FormKeysValues** [unstructured/documents/elements.py:989-992](): Key-value pairs extracted from forms. Uses `FormKeyValuePair` structures in metadata [unstructured/documents/elements.py:144-148]().
- **DocumentData** [unstructured/documents/elements.py:995-1000](): High-level document metadata.

### Chunking-Specific Elements
- **CompositeElement** [unstructured/documents/elements.py:893-901](): An element representing the concatenation of multiple smaller elements, typically produced by `chunk_by_title` or `chunk_basic`.

**Sources:** [unstructured/documents/elements.py:887-1001](), [unstructured/documents/elements.py:144-148]()

## ElementType String Constants

The `ElementType` class [unstructured/documents/elements.py:615-673]() provides standardized string constants used for serialization and interoperability with models like YOLOX.

Title: Natural Language Space to Code Entity Space (Constants)
```mermaid
graph LR
    NL["'NarrativeText'"] -->|"Maps to"| EC["ElementType.NARRATIVE_TEXT"]
    NL2["'Title'"] -->|"Maps to"| EC2["ElementType.TITLE"]
    NL3["'BulletedText'"] -->|"Maps to"| EC3["ElementType.BULLETED_TEXT"]
    
    EC -->|"Used in"| MC["TYPE_TO_TEXT_ELEMENT_MAP"]
    EC2 -->|"Used in"| MC
    EC3 -->|"Used in"| MC
```
**Sources:** [unstructured/documents/elements.py:615-673](), [unstructured/documents/elements.py:1003-1044]()

## Type-to-Class Mapping System

The `TYPE_TO_TEXT_ELEMENT_MAP` [unstructured/documents/elements.py:1003-1044]() is a registry used to instantiate the correct Python class based on a string category. This is critical for deserialization in `elements_from_dicts` [unstructured/staging/base.py:70-90]().

Title: Data Flow from Dict to Element Instance
```mermaid
graph TD
    Dict["dict['type']"] -->|"Lookup"| Map["TYPE_TO_TEXT_ELEMENT_MAP"]
    Map -->|"Returns"| Class["Element Class (e.g. Title)"]
    Class -->|"Instantiates"| Instance["Element Object"]
    
    subgraph "unstructured/staging/base.py"
        EFD["elements_from_dicts()"]
    end
    
    EFD --> Dict
    Instance -->|"Return list"| EFD
```

### Mapping Logic
- **Backward Compatibility**: Multiple string types can map to one class. For example, `BulletedText`, `ListItem`, and `ListItemOther` all map to the `ListItem` class [unstructured/documents/elements.py:1017-1019]().
- **Model Normalization**: Model-specific labels like `Abstract`, `Threading`, and `Form` are normalized to `NarrativeText` [unstructured/documents/elements.py:1010-1015]().
- **Ontology Integration**: The system also maintains a mapping between `OntologyElement` classes (used in HTML partitioning) and core `Element` classes via `get_ontology_to_unstructured_type_mapping()` [unstructured/documents/mappings.py:33-129]().

**Sources:** [unstructured/documents/elements.py:1003-1044](), [unstructured/staging/base.py:70-90](), [unstructured/documents/mappings.py:33-129]()

## Deserialization and Staging

When elements are restored from JSON or Base64 gzipped strings, the system relies on the hierarchy and mapping to reconstruct objects.

1. **`elements_from_dicts`**: Iterates through dictionaries, identifies the type, and calls the appropriate constructor [unstructured/staging/base.py:70-90]().
2. **`elements_from_base64_gzipped_json`**: Decompresses data and passes it to `elements_from_dicts` [unstructured/staging/base.py:42-67]().

**Sources:** [unstructured/staging/base.py:42-90]()

---

# Page: Metadata System

# Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/test_html_sanitization.py](test_unstructured/documents/test_html_sanitization.py)
- [test_unstructured/partition/common/test_lang.py](test_unstructured/partition/common/test_lang.py)
- [test_unstructured/partition/common/test_metadata.py](test_unstructured/partition/common/test_metadata.py)
- [test_unstructured/partition/html/test_convert.py](test_unstructured/partition/html/test_convert.py)
- [test_unstructured/partition/html/test_xss_sanitization.py](test_unstructured/partition/html/test_xss_sanitization.py)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/ideas-page.html.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/ideas-page.html.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/nested/2023-Jan-economic-outlook.pdf.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/nested/2023-Jan-economic-outlook.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/stanley-cups.xlsx.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/stanley-cups.xlsx.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint/ideas-page.html.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint/ideas-page.html.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint/nested/2023-Jan-economic-outlook.pdf.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint/nested/2023-Jan-economic-outlook.pdf.html)
- [test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json](test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/partition/common/lang.py](unstructured/partition/common/lang.py)
- [unstructured/partition/common/metadata.py](unstructured/partition/common/metadata.py)

</details>



## Purpose and Scope

The Metadata System provides rich contextual information about elements extracted from documents. This includes spatial coordinates, source information, document properties, and processing metadata. Every `Element` instance carries an `ElementMetadata` object that can store both predefined fields and user-defined ad-hoc fields.

This page covers the metadata data structures, field types, serialization/deserialization, and consolidation strategies. It also details the post-partitioning processing logic such as language detection, hierarchy assignment, and HTML sanitization.

## Core Metadata Classes

The metadata system consists of three primary classes that work together to provide comprehensive document context:

Title: Metadata Class Relationships
```mermaid
classDiagram
    class Element {
        +ElementMetadata metadata
        +str id
        +str text
        +to_dict() dict
    }
    
    class ElementMetadata {
        +Optional~str~ filename
        +Optional~int~ page_number
        +Optional~CoordinatesMetadata~ coordinates
        +Optional~DataSourceMetadata~ data_source
        +Optional~list[str]~ languages
        +Optional~str~ filetype
        +Optional~str~ text_as_html
        +to_dict() dict
        +from_dict(dict) ElementMetadata
    }
    
    class CoordinatesMetadata {
        +Optional~Points~ points
        +Optional~CoordinateSystem~ system
        +to_dict() dict
        +from_dict(dict) CoordinatesMetadata
    }
    
    class DataSourceMetadata {
        +Optional~str~ url
        +Optional~str~ version
        +Optional~dict~ record_locator
        +Optional~str~ date_created
        +Optional~str~ date_modified
        +Optional~str~ date_processed
        +to_dict() dict
        +from_dict(dict) DataSourceMetadata
    }
    
    Element "1" --> "1" ElementMetadata : "contains"
    ElementMetadata "1" --> "0..1" CoordinatesMetadata : "contains"
    ElementMetadata "1" --> "0..1" DataSourceMetadata : "contains"
```
Sources: [unstructured/documents/elements.py:31-42](), [unstructured/documents/elements.py:55-70](), [unstructured/documents/elements.py:150-212](), [unstructured/documents/elements.py:618-632]()

### ElementMetadata

`ElementMetadata` is a dynamic replacement for dataclass-based metadata, allowing for flexible field management. It is defined in `unstructured/documents/elements.py` [unstructured/documents/elements.py:150-151]().

**Key Characteristics:**
- **Sparse Storage**: Only fields with non-None values are stored in `__dict__` [unstructured/documents/elements.py:318-327]().
- **Type-Checking Support**: Known fields (like `filename`, `languages`, `page_number`) are declared at the class level for IDE support [unstructured/documents/elements.py:163-212]().
- **Ad-hoc Fields**: Users can add arbitrary fields at runtime via standard attribute assignment [unstructured/documents/elements.py:312-316]().

**Known Field Categories:**

| Category | Fields | Purpose |
|----------|---------|---------|
| Document Identity | `filename`, `file_directory`, `filetype` | Identify source document [unstructured/documents/elements.py:178-180]() |
| Document Structure | `page_number`, `category_depth`, `parent_id` | Location and hierarchy [unstructured/documents/elements.py:164-199]() |
| Spatial Location | `coordinates` | Bounding box coordinates [unstructured/documents/elements.py:165]() |
| Data Source | `data_source` | Origin and versioning info [unstructured/documents/elements.py:166]() |
| Content Properties | `languages`, `emphasized_text_contents`, `links` | Content characteristics [unstructured/documents/elements.py:190-201]() |
| Table Metadata | `text_as_html` | HTML representation of tables [unstructured/documents/elements.py:206]() |
| Image Metadata | `image_base64`, `image_url`, `image_mime_type` | Image data payloads [unstructured/documents/elements.py:181-184]() |

Sources: [unstructured/documents/elements.py:163-212]()

### CoordinatesMetadata

`CoordinatesMetadata` captures the spatial location of an element using bounding box corners (`points`) and a `CoordinateSystem` [unstructured/documents/elements.py:56-60]().

**Constraint:** Both `points` and `system` must be present together or both must be `None`. The constructor validates this invariant [unstructured/documents/elements.py:62-67]().

**Sources:** [unstructured/documents/elements.py:56-127]()

### DataSourceMetadata

`DataSourceMetadata` captures information about the origin and lifecycle of the document, including `url`, `version`, and `date_processed` [unstructured/documents/elements.py:32-41]().

**Sources:** [unstructured/documents/elements.py:32-52]()

## Metadata Field System

Title: Metadata Field Logic and Constraints
```mermaid
graph TB
    subgraph "unstructured.documents.elements.ElementMetadata"
        Known["Known Fields<br/>(Declared in Class)"]
        AdHoc["Ad-hoc Fields<br/>(Dynamic Assignment)"]
        Debug["Debug Fields<br/>(DEBUG_FIELD_NAMES)"]
    end
    
    subgraph "System Behavior"
        Known --> Consolidated["Participates in<br/>ConsolidationStrategy"]
        AdHoc --> Serialized["Included in<br/>to_dict()"]
        Debug --> NotSerialized["Excluded from<br/>to_dict() / equality"]
    end
    
    subgraph "Storage"
        Consolidated --> Sparse["Sparse Storage<br/>(None values removed)"]
        Serialized --> Sparse
        NotSerialized --> Sparse
    end
```
Sources: [unstructured/documents/elements.py:150-217](), [unstructured/documents/elements.py:318-327](), [unstructured/documents/elements.py:474-524]()

### Debug Fields

Debug fields, such as `detection_origin`, are listed in `DEBUG_FIELD_NAMES` [unstructured/documents/elements.py:213-217]().
- They are **not serialized** to dict/JSON [unstructured/documents/elements.py:390-391]().
- They are **excluded** from equality comparison [unstructured/documents/elements.py:303-310]().
- They are suppressed unless `UNSTRUCTURED_INCLUDE_DEBUG_METADATA` is set [unstructured/documents/elements.py:213-217]().

Sources: [unstructured/documents/elements.py:213-217](), [unstructured/documents/elements.py:390-391]()

## Metadata Lifecycle and Operations

### Serialization (To Dict/JSON)

Serialization is handled primarily by `ElementMetadata.to_dict()` [unstructured/documents/elements.py:386-418]().

1. **Sparse Output**: Only non-None values are included in the resulting dictionary [unstructured/documents/elements.py:386-418]().
2. **Coordinate Handling**: `CoordinatesMetadata.to_dict()` converts the internal `CoordinateSystem` object to its class name and includes layout dimensions [unstructured/documents/elements.py:81-87]().

Sources: [unstructured/documents/elements.py:81-87](), [unstructured/documents/elements.py:386-418]()

### Deserialization (From Dict/JSON)

`ElementMetadata.from_dict()` rehydrates metadata from a dictionary [unstructured/documents/elements.py:329-353]().

1. **Coordinate Reconstruction**: Uses `TYPE_TO_COORDINATE_SYSTEM_MAP` to map system names back to concrete classes like `RelativeCoordinateSystem` [unstructured/documents/elements.py:105-125]().
2. **DataSource Rehydration**: `DataSourceMetadata.from_dict()` filters the input dictionary to only include supported fields [unstructured/documents/elements.py:46-52]().

Sources: [unstructured/documents/elements.py:46-52](), [unstructured/documents/elements.py:329-353]()

## Metadata Consolidation in Chunking

When chunking, metadata from multiple source elements must be merged into the chunk's metadata. This is governed by `ConsolidationStrategy` [unstructured/documents/elements.py:452-472]().

Title: Metadata Consolidation Flow
```mermaid
graph LR
    subgraph "unstructured.chunking"
        E1["Element 1 Metadata"]
        E2["Element 2 Metadata"]
        E3["Element 3 Metadata"]
    end
    
    subgraph "unstructured.documents.elements.ConsolidationStrategy"
        E1 & E2 & E3 --> Apply["Apply Field Strategies"]
        
        Apply --> FIRST["FIRST:<br/>filename, page_number"]
        Apply --> LIST_UNIQUE["LIST_UNIQUE:<br/>languages"]
        Apply --> LIST_CONCAT["LIST_CONCAT:<br/>emphasized_text"]
        Apply --> DROP["DROP:<br/>coordinates, parent_id"]
    end
    
    FIRST & LIST_UNIQUE & LIST_CONCAT --> ChunkMeta["Consolidated Chunk Metadata"]
```
Sources: [unstructured/documents/elements.py:452-524]()

### Consolidation Strategies Mapping

| Strategy | Fields |
|----------|--------|
| `DROP` | `coordinates`, `parent_id`, `detection_class_prob`, `category_depth`, `is_continuation` [unstructured/documents/elements.py:474-512]() |
| `FIRST` | `filename`, `filetype`, `page_number`, `url`, `data_source` [unstructured/documents/elements.py:513-522]() |
| `LIST_UNIQUE` | `languages` [unstructured/documents/elements.py:524]() |
| `LIST_CONCATENATE` | `emphasized_text_contents`, `link_urls` [unstructured/documents/elements.py:523]() |
| `STRING_CONCATENATE`| `text_as_html` [unstructured/documents/elements.py:523]() |

Sources: [unstructured/documents/elements.py:474-524]()

## Hierarchy and Post-Processing

The `apply_metadata` decorator (found in `unstructured/partition/common/metadata.py`) standardizes metadata after partitioning [unstructured/partition/common/metadata.py:155-185]().

### Hierarchy Assignment
`set_element_hierarchy()` calculates `parent_id` based on `category_depth` and a predefined `HIERARCHY_RULE_SET` [unstructured/partition/common/metadata.py:99-147](). 
- `Title` and `Header` categories act as parent containers for categories like `NarrativeText`, `ListItem`, and `Table` [unstructured/partition/common/metadata.py:36-60]().
- `category_depth` is used to determine nesting for elements of the same category (e.g., nested `ListItem`s) [unstructured/partition/common/metadata.py:120-138]().

### Language Metadata
Language detection is handled by `apply_lang_metadata()` [unstructured/partition/common/lang.py:15-16]().
- Supports `auto` detection using `langdetect` [unstructured/partition/common/lang.py:8-12]().
- Standardizes language codes to ISO 639-2 (Tesseract format) using `iso639` [unstructured/partition/common/lang.py:7-12]().
- Can detect language per-element or for the whole document [unstructured/partition/common/lang.py:155-162]().

### HTML Sanitization
The `text_as_html` metadata field is subject to strict XSS sanitization to prevent malicious script injection [test_unstructured/partition/html/test_xss_sanitization.py:1-10]().
- Strips event handlers like `onmouseover` and `onerror` [test_unstructured/partition/html/test_xss_sanitization.py:51-55]().
- Neutralizes `javascript:` protocol in `href` attributes [test_unstructured/partition/html/test_xss_sanitization.py:57-59]().
- Filters overlay styles (e.g., `position:fixed`, `z-index`) that could be used for UI redressing [test_unstructured/partition/html/test_xss_sanitization.py:84-95]().

Sources: [unstructured/partition/common/metadata.py:36-147](), [unstructured/partition/common/lang.py:7-12](), [test_unstructured/partition/html/test_xss_sanitization.py:1-95]()

---

# Page: Serialization and ID Management

# Serialization and ID Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_utils.py](test_unstructured/partition/pdf_image/test_pdfminer_utils.py)
- [test_unstructured/partition/test_json.py](test_unstructured/partition/test_json.py)
- [test_unstructured/partition/test_ndjson.py](test_unstructured/partition/test_ndjson.py)
- [test_unstructured/staging/test_base.py](test_unstructured/staging/test_base.py)
- [test_unstructured/testfiles/staging/formula-elements.json](test_unstructured/testfiles/staging/formula-elements.json)
- [test_unstructured_ingest/expected-structured-output-markdown/Sharepoint-with-permissions/nested/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/Sharepoint-with-permissions/nested/page-with-formula.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/Sharepoint/nested/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/Sharepoint/nested/page-with-formula.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/biomed-api/65/11/main.PMC6312790.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/biomed-api/65/11/main.PMC6312790.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/s3/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/s3/page-with-formula.pdf.md)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/file_utils/ndjson.py](unstructured/file_utils/ndjson.py)
- [unstructured/partition/json.py](unstructured/partition/json.py)
- [unstructured/partition/ndjson.py](unstructured/partition/ndjson.py)
- [unstructured/staging/base.py](unstructured/staging/base.py)

</details>



This document covers two critical cross-cutting concerns for the Element data model: (1) how elements generate and manage their unique identifiers, supporting both random UUIDs and deterministic hash-based IDs, and (2) how elements are serialized to and deserialized from various formats including JSON, CSV, DataFrames, and compressed representations.

For information about the Element type hierarchy and basic element structure, see [3.1 Element Type Hierarchy](). For metadata field definitions and consolidation strategies, see [3.2 Metadata System]().

## ID Management System

Every `Element` instance must have a unique identifier. The system supports two ID schemes: random UUIDs (default) and deterministic hash-based IDs (for reproducibility). The ID system is designed to be lazy, deterministic when needed, and to maintain referential integrity through parent-child relationships.

### UUID Auto-Generation

Elements self-assign a random UUID on first access to the `id` property. The UUID is generated lazily—only when the `id` property is accessed for the first time.

**Diagram: Lazy UUID Generation Flow**

```mermaid
graph TB
    AccessID["element.id accessed"]
    CheckNull{"_element_id<br/>is None?"}
    GenUUID["Generate UUID<br/>str(uuid.uuid4())"]
    ReturnID["Return _element_id"]
    
    AccessID --> CheckNull
    CheckNull -->|"Yes"| GenUUID
    CheckNull -->|"No"| ReturnID
    GenUUID --> ReturnID
```

The `Element` class stores the ID in `_element_id` and generates it on demand:

[unstructured/documents/elements.py:748-752]()

```python
@property
def id(self):
    if self._element_id is None:
        self._element_id = str(uuid.uuid4())
    return self._element_id
```

Elements can also be constructed with an explicit `element_id` string for deserialization purposes:

[unstructured/documents/elements.py:679-699]()

Sources: `unstructured/documents/elements.py:748-752`, `test_unstructured/documents/test_elements.py:38-76`

### Deterministic Hash-Based IDs

For reproducible document processing pipelines, the system can convert UUIDs to deterministic hash-based IDs. This is essential for scenarios where consistent IDs are needed across multiple processing runs of the same document.

**Diagram: Hash ID Calculation Process**

```mermaid
graph LR
    Text["element.text"]
    Filename["element.metadata.filename"]
    PageNum["element.metadata.page_number"]
    SeqNum["sequence_number<br/>(position on page)"]
    
    Text --> Concat["Concatenate:<br/>filename + text +<br/>page_number + seq_num"]
    Filename --> Concat
    PageNum --> Concat
    SeqNum --> Concat
    
    Concat --> SHA256["SHA-256 Hash"]
    SHA256 --> Truncate["Truncate to<br/>32 characters"]
    Truncate --> HashID["Hash ID"]
```

The `id_to_hash()` method computes a deterministic ID from element content and position:

[unstructured/documents/elements.py:733-746]()

```python
def id_to_hash(self, sequence_number: int) -> str:
    """Calculates and assigns a deterministic hash as an ID.
    
    The hash ID is based on element's text, sequence number on page,
    page number and its filename.
    """
    data = f"{self.metadata.filename}{self.text}{self.metadata.page_number}{sequence_number}"
    self._element_id = hashlib.sha256(data.encode()).hexdigest()[:32]
    return self.id
```

The `sequence_number` parameter represents the element's position on its page, ensuring that duplicate text on the same page receives different IDs.

Sources: `unstructured/documents/elements.py:733-746`, `test_unstructured/documents/test_elements.py:39-55`

### Document-Level Hash ID Assignment

The `assign_and_map_hash_ids()` function processes an entire document's elements, converting all UUIDs to hash IDs while maintaining parent-child relationships:

[unstructured/documents/elements.py:529-561]()

**Diagram: Document-Level Hash ID Assignment Flow**

```mermaid
graph TB
    Elements["List of Elements<br/>(with UUID IDs)"]
    
    GroupByPage["Group elements<br/>by page_number"]
    CalcSeq["Calculate sequence<br/>number within each page"]
    
    ConvertID["For each element:<br/>old_id = element.id<br/>new_id = element.id_to_hash(seq)"]
    BuildMap["Build mapping:<br/>old_id → new_id"]
    
    UpdateParents["For each element with parent_id:<br/>element.metadata.parent_id =<br/>mapping[old_parent_id]"]
    
    ReturnElements["Return elements<br/>(with hash IDs)"]
    
    Elements --> GroupByPage
    GroupByPage --> CalcSeq
    CalcSeq --> ConvertID
    ConvertID --> BuildMap
    BuildMap --> UpdateParents
    UpdateParents --> ReturnElements
```

The function performs three key operations:

1. **Sequence Number Calculation**: Groups elements by page and assigns sequence numbers using `groupby` and `enumerate` [unstructured/documents/elements.py:543-546]().
2. **ID Conversion**: Converts each UUID to a hash using the sequence number via `element.id_to_hash(i)` [unstructured/documents/elements.py:548-552]().
3. **Parent ID Remapping**: Updates all `parent_id` references to use new hash IDs [unstructured/documents/elements.py:554-559]().

Sources: `unstructured/documents/elements.py:529-561`, `test_unstructured/documents/test_elements.py:32`

### Process Metadata Decorator

The `process_metadata` decorator integrates hash ID assignment into the partitioning pipeline:

[unstructured/documents/elements.py:564-598]()

When applied to a partition function, this decorator:
1. Calls the partition function to produce elements.
2. Checks the `unique_element_ids` parameter.
3. If `unique_element_ids=False`, converts all IDs to deterministic hashes via `assign_and_map_hash_ids()`.

Sources: `unstructured/documents/elements.py:564-598`

## Serialization System

The serialization system converts `Element` objects to various formats suitable for storage, transmission, and downstream processing. Primary logic resides in `unstructured/staging/base.py`.

### Element to Dict Conversion

The foundational serialization format is a Python dictionary. Every element type implements a `to_dict()` method.

**Diagram: Element to Dict Serialization Pipeline**

```mermaid
graph TB
    Element["Element Instance"]
    
    ToDict["element.to_dict()"]
    
    BaseDict["Base dict:<br/>type, element_id,<br/>text, metadata"]
    
    MetaToDict["metadata.to_dict()"]
    
    CoordMeta{"coordinates<br/>present?"}
    DataMeta{"data_source<br/>present?"}
    OrigElem{"orig_elements<br/>present?"}
    
    CoordDict["coordinates.to_dict()"]
    DataDict["data_source.to_dict()"]
    CompressOrig["elements_to_base64_gzipped_json"]
    
    FinalDict["Final Dict<br/>(JSON-serializable)"]
    
    Element --> ToDict
    ToDict --> BaseDict
    BaseDict --> MetaToDict
    
    MetaToDict --> CoordMeta
    MetaToDict --> DataMeta
    MetaToDict --> OrigElem
    
    CoordMeta -->|"Yes"| CoordDict
    DataMeta -->|"Yes"| DataDict
    OrigElem -->|"Yes"| CompressOrig
    
    CoordMeta -->|"No"| FinalDict
    DataMeta -->|"No"| FinalDict
    OrigElem -->|"No"| FinalDict
    
    CoordDict --> FinalDict
    DataDict --> FinalDict
    CompressOrig --> FinalDict
```

The base `Element.to_dict()` method produces a standard structure including `type`, `element_id`, and `metadata` [unstructured/documents/elements.py:754-760]().

The `ElementMetadata.to_dict()` implementation handles nested objects specially:

[unstructured/documents/elements.py:386-417]()

**Dict Format Characteristics**

| Field | Type | Source | Notes |
|-------|------|--------|-------|
| `type` | str | Element category | Element type name (e.g., "Title", "NarrativeText") |
| `element_id` | str | Element ID | UUID or hash ID |
| `text` | str | Element text content | Empty string for non-text elements |
| `metadata` | dict | ElementMetadata | Nested metadata dictionary |
| `checked` | bool | CheckBox only | Checkbox state [unstructured/staging/base.py:202-203]() |

The batch conversion function `elements_to_dicts()` maps `to_dict()` over an iterable [unstructured/staging/base.py:199-201]().

Sources: `unstructured/documents/elements.py:754-870`, `unstructured/staging/base.py:199-203`, `test_unstructured/staging/test_base.py:91-100`

### JSON and NDJSON Serialization

JSON is the primary interchange format. The `elements_to_json()` function serializes elements to a JSON array [unstructured/staging/base.py:246-267]().

**NDJSON Serialization**

Newline-delimited JSON (NDJSON) serializes each element as a separate JSON object on its own line, using `ndjson_dumps` [unstructured/staging/base.py:270-290]().

Sources: `unstructured/staging/base.py:246-290`, `unstructured/file_utils/ndjson.py:6-14`

### Base64 Gzipped JSON

For compact transmission (especially in HTTP responses), elements can be compressed using gzip and encoded as Base64. This format is primarily used for the `orig_elements` metadata field.

**Diagram: Base64 Gzipped JSON Compression Pipeline**

```mermaid
graph LR
    Elements["Element Objects"]
    
    PrecisionAdj["_fix_metadata_field_precision<br/>(round coordinates)"]
    
    ToDicts["elements_to_dicts"]
    
    JSONDumps["json.dumps<br/>(sorted keys)"]
    
    Compress["zlib.compress"]
    
    Base64["base64.b64encode"]
    
    B64String["Base64 String"]
    
    Elements --> PrecisionAdj
    PrecisionAdj --> ToDicts
    ToDicts --> JSONDumps
    JSONDumps --> Compress
    Compress --> Base64
    Base64 --> B64String
```

[unstructured/staging/base.py:177-196]()

The decompression process reverses these steps, with a safety check for `MAX_DECOMPRESSED_SIZE` (default 200MB) [unstructured/staging/base.py:167-193]().

Sources: `unstructured/staging/base.py:167-196`, `test_unstructured/staging/test_base.py:41-89`

### Formula Markdown Serialization

Mathematical formulas receive specialized serialization logic for Markdown, allowing for normalization of Unicode math glyphs to LaTeX and heuristic-based wrapping in display math delimiters (`$$`).

**Formula Normalization Logic**

[unstructured/staging/base.py:57-82]()

- **Display Math Heuristics**: `_formula_auto_use_display_math` checks for LaTeX signals like `\`, `^`, and math operators [unstructured/staging/base.py:90-113]().
- **Style Control**: Options include `auto`, `display_math`, and `plain` [unstructured/staging/base.py:126-164]().

Sources: `unstructured/staging/base.py:57-164`, `test_unstructured_ingest/expected-structured-output-markdown/Sharepoint/nested/page-with-formula.pdf.md:3-5`

### CSV and DataFrame Export

Elements can be exported to CSV format with metadata flattened into columns:

[unstructured/staging/base.py:416-440]()

**Diagram: CSV Conversion Process**

```mermaid
graph TB
    Elements["Element Objects"]
    
    ToDicts["elements_to_dicts"]
    
    FlattenMeta["For each element dict:<br/>metadata = pop('metadata')<br/>flatten_dict(metadata)<br/>add flattened fields to row"]
    
    GetFieldnames["_get_table_fieldnames<br/>(type, text, element_id,<br/>+ all metadata fields)"]
    
    CSVWriter["csv.DictWriter"]
    
    WriteHeader["Write header row"]
    WriteRows["Write data rows"]
    
    CSVString["CSV String"]
    
    Elements --> ToDicts
    ToDicts --> FlattenMeta
    FlattenMeta --> GetFieldnames
    GetFieldnames --> CSVWriter
    CSVWriter --> WriteHeader
    WriteHeader --> WriteRows
    WriteRows --> CSVString
```

**DataFrame Conversion**

Elements can be converted to pandas DataFrames via `convert_to_dataframe()` [unstructured/staging/base.py:491-513](). The system defines standard pandas dtypes for element fields to ensure consistency [unstructured/staging/base.py:443-488]().

Sources: `unstructured/staging/base.py:416-513`, `test_unstructured/staging/test_base.py:130-166`

## Deserialization System

Deserialization reconstructs `Element` objects from their serialized forms.

### From Dict Deserialization

The `elements_from_dicts()` function is the core deserialization mechanism [unstructured/staging/base.py:195-215]().

**Diagram: Dict to Element Reconstruction**

```mermaid
graph TB
    DictList["List of element dicts"]
    
    IterateDicts["For each dict"]
    
    ExtractID["element_id = dict['element_id']"]
    ExtractMeta["metadata = ElementMetadata.from_dict<br/>(dict['metadata'])"]
    
    CheckType{"dict['type']<br/>in TYPE_TO_TEXT_ELEMENT_MAP?"}
    
    GetElementClass["ElementCls = <br/>TYPE_TO_TEXT_ELEMENT_MAP[type]"]
    CreateElement["ElementCls(text=...,<br/>element_id=...,<br/>metadata=...)"]
    
    CheckCheckBox{"type == 'CheckBox'?"}
    CreateCheckBox["CheckBox(checked=...,<br/>element_id=...,<br/>metadata=...)"]
    
    Skip["Skip element"]
    
    AppendList["Append to elements list"]
    
    ReturnElements["Return List[Element]"]
    
    DictList --> IterateDicts
    IterateDicts --> ExtractID
    IterateDicts --> ExtractMeta
    IterateDicts --> CheckType
    
    CheckType -->|"Yes"| GetElementClass
    GetElementClass --> CreateElement
    CreateElement --> AppendList
    
    CheckType -->|"No"| CheckCheckBox
    CheckCheckBox -->|"Yes"| CreateCheckBox
    CreateCheckBox --> AppendList
    CheckCheckBox -->|"No"| Skip
    
    AppendList --> ReturnElements
```

The function uses `TYPE_TO_TEXT_ELEMENT_MAP` to resolve element type strings to Python classes [unstructured/staging/base.py:208-209]().

### Partitioning Serialized JSON

The `partition_json()` function allows "rehydrating" serialized elements back into the partitioning pipeline [unstructured/partition/json.py:30-88](). This is useful for:
- Combining previously partitioned documents.
- Performing multiple chunking runs without re-partitioning cost [unstructured/partition/json.py:6-7]().

Sources: `unstructured/partition/json.py:30-88`, `unstructured/staging/base.py:195-215`, `test_unstructured/partition/test_json.py:35-42`

## Serialization Format Summary

| Format | Function | Primary Use Case |
|--------|----------|------------------|
| Dict | `elements_to_dicts()` | Internal interchange and base for other formats |
| JSON | `elements_to_json()` | Primary API output and storage |
| NDJSON | `elements_to_ndjson()` | Streaming and line-oriented processing |
| Base64 Gzip | `elements_to_base64_gzipped_json()` | Compact storage for `orig_elements` metadata |
| CSV | `convert_to_csv()` | Spreadsheet analysis and tabular export |
| DataFrame | `convert_to_dataframe()` | Integration with Pandas/Data science stacks |
| Markdown | `elements_to_md()` | Human-readable documentation format |

Sources: `unstructured/staging/base.py`, `unstructured/partition/json.py`

---

# Page: Document Format Processors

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

# Page: PDF and Image Processing

# PDF and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a high-level overview of the PDF and image processing subsystem in the `unstructured` library. It covers the entry points (`partition_pdf()` and `partition_image()`), strategy selection logic, and the general processing pipeline. This subsystem is the most complex part of the library, involving layout detection models, OCR agents, and sophisticated merging algorithms to reconcile extracted text with inferred visual regions.

## Entry Points

PDF and image documents are processed through two main entry point functions that share a common processing pipeline.

### partition_pdf()

The `partition_pdf()` function is the primary entry point for processing PDF documents. It accepts either a `filename` or a `file` (file-like object) and routes the document through the appropriate processing strategy. It includes parameters for PDF-specific features like `password` protection, `hi_res_model_name` for layout detection, and PDFMiner layout tuning parameters such as `pdfminer_word_margin` [unstructured/partition/pdf.py:127-152](). It is decorated with `@apply_metadata(FileType.PDF)` and `@add_chunking_strategy` to handle post-processing tasks [unstructured/partition/pdf.py:125-126]().

### partition_image()

The `partition_image()` function handles image files (JPG, PNG, TIFF, BMP, HEIC). It delegates to the same underlying processing pipeline as `partition_pdf()` by calling `_partition_pdf_or_image_local()` with the `is_image=True` flag [unstructured/partition/image.py:113-116](). Note that `PartitionStrategy.FAST` is not valid for images as they lack an underlying text stream; attempting to use it will result in a validation error [unstructured/partition/strategies.py:61-64]().

### Shared Processing Pipeline

Both entry points delegate to `_partition_pdf_or_image_local()`, which implements the core processing logic [unstructured/partition/pdf.py:587](). This function determines the appropriate strategy and routes the document through text extraction, layout detection, OCR, and/or element extraction pipelines. It also handles the conversion of PDF pages to images when visual analysis is required [unstructured/partition/pdf.py:730-735]().

**Sources:** [unstructured/partition/pdf.py](), [unstructured/partition/image.py](), [unstructured/partition/strategies.py]()

## Processing Strategies

The library supports four processing strategies that balance speed, accuracy, and capability based on document characteristics.

### Strategy Types

| Strategy | Description | Use Case | Requirements |
|----------|-------------|----------|--------------|
| `FAST` | Direct text extraction via PDFMiner | Text-based PDFs without tables/images | PDF with extractable text |
| `HI_RES` | Layout detection + text extraction + OCR | Complex layouts with tables/images | `unstructured-inference` |
| `OCR_ONLY` | Full-page OCR without layout detection | Scanned documents | Tesseract or other OCR agent |
| `AUTO` | Automatic strategy selection | General purpose | Adapts to available dependencies |

[unstructured/partition/utils/constants.py:76-80]()

### Strategy Determination Flow

The logic for choosing a strategy resides in `determine_pdf_or_image_strategy` [unstructured/partition/strategies.py:24](). It considers the user's request, the file type, and the extractability of text via `pdf_text_extractable` [unstructured/partition/strategies.py:48-52]().

```mermaid
graph TB
    START["partition_pdf() or partition_image()<br/>with strategy parameter"]
    
    VALIDATE["validate_strategy()<br/>strategies.py:8"]
    
    AUTO_CHECK{"strategy == PartitionStrategy.AUTO?"}
    
    DETERMINE["determine_pdf_or_image_strategy()<br/>strategies.py:24"]
    
    IS_IMAGE{"is_image == True?"}
    
    IMAGE_AUTO["_determine_image_auto_strategy()<br/>Returns PartitionStrategy.HI_RES"]
    
    PDF_AUTO["_determine_pdf_auto_strategy()<br/>strategies.py:94"]
    
    CHECK_TABLE{"infer_table_structure == True<br/>OR extract_image_block_types?"}
    
    CHECK_TEXT{"pdf_text_extractable == True?"}
    
    RET_HIRES["PartitionStrategy.HI_RES"]
    RET_FAST["PartitionStrategy.FAST"]
    RET_OCR["PartitionStrategy.OCR_ONLY"]
    
    USE_STRATEGY["Use specified strategy"]
    
    DEP_CHECK["Dependency validation:<br/>unstructured_inference_installed<br/>pytesseract_installed"]
    
    FALLBACK["Apply fallback logic:<br/>strategies.py:48"]
    
    ROUTE{"Route to strategy path"}
    
    FAST_PATH["_partition_pdf_with_pdfparser()"]
    HIRES_PATH["_partition_pdf_or_image_local()"]
    OCR_PATH["_partition_pdf_or_image_with_ocr()"]
    
    START --> VALIDATE
    VALIDATE --> DETERMINE
    
    DETERMINE --> AUTO_CHECK
    
    AUTO_CHECK -->|"Yes"| IS_IMAGE
    AUTO_CHECK -->|"No"| USE_STRATEGY
    
    IS_IMAGE -->|"Yes"| IMAGE_AUTO
    IS_IMAGE -->|"No"| PDF_AUTO
    
    IMAGE_AUTO --> RET_HIRES
    
    PDF_AUTO --> CHECK_TABLE
    CHECK_TABLE -->|"Yes"| RET_HIRES
    CHECK_TABLE -->|"No"| CHECK_TEXT
    CHECK_TEXT -->|"Yes"| RET_FAST
    CHECK_TEXT -->|"No"| RET_OCR
    
    USE_STRATEGY --> DEP_CHECK
    RET_HIRES --> DEP_CHECK
    RET_FAST --> DEP_CHECK
    RET_OCR --> DEP_CHECK
    
    DEP_CHECK --> FALLBACK
    FALLBACK --> ROUTE
    
    ROUTE -->|"FAST"| FAST_PATH
    ROUTE -->|"HI_RES"| HIRES_PATH
    ROUTE -->|"OCR_ONLY"| OCR_PATH
```

**Sources:** [unstructured/partition/strategies.py:8-109](), [unstructured/partition/pdf.py:251-395]()

### Strategy Validation and Fallbacks

The system validates strategies and applies fallback logic when dependencies are unavailable. For instance, if `HI_RES` is requested but the `unstructured-inference` library is missing, the system will attempt to fall back to `OCR_ONLY` or `FAST` depending on the file's capabilities and user-provided arguments [unstructured/partition/strategies.py:48-84]().

**Sources:** [unstructured/partition/strategies.py](), [test_unstructured/partition/test_strategies.py]()

## High-Level Processing Pipeline

The following diagram bridges the natural language concepts of "partitioning" to the specific code entities involved in the pipeline.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        EP_PDF["partition_pdf()<br/>pdf.py:127"]
        EP_IMG["partition_image()<br/>image.py:16"]
    end

    subgraph "Core Router"
        UNIFIED["_partition_pdf_or_image_local()<br/>pdf.py:587"]
    end

    subgraph "Extraction Engines"
        PDFMINER["process_file_with_pdfminer()<br/>pdfminer_processing.py:43"]
        INF_MODEL["process_file_with_model()<br/>unstructured_inference"]
        OCR_ENGINE["process_file_with_ocr()<br/>ocr.py:105"]
    end

    subgraph "Logic & Merging"
        MERGE["array_merge_inferred_layout_with_extracted_layout()<br/>pdfminer_processing.py:220"]
        CLEAN["clean_pdfminer_inner_elements()<br/>pdfminer_processing.py:768"]
    end

    EP_PDF --> UNIFIED
    EP_IMG --> UNIFIED

    UNIFIED --> PDFMINER
    UNIFIED --> INF_MODEL
    UNIFIED --> OCR_ENGINE

    PDFMINER --> MERGE
    INF_MODEL --> MERGE
    MERGE --> OCR_ENGINE
    OCR_ENGINE --> CLEAN
    CLEAN --> OUT["List[Element]"]
```

**Sources:** [unstructured/partition/pdf.py:587-899](), [unstructured/partition/pdf_image/pdfminer_processing.py:43-220](), [unstructured/partition/pdf_image/ocr.py:105-147]()

### Strategy-Specific Processing

#### FAST Strategy
This strategy uses `pdfminer.six` to extract text and layout information directly from the PDF's internal structure. It is highly efficient but cannot process images or tables visually.

- **Key Function**: `_partition_pdf_with_pdfparser()` [unstructured/partition/pdf.py:370-376]().
- **Implementation**: It uses `open_pdfminer_pages_generator()` to iterate through pages [unstructured/partition/pdf_image/pdfminer_utils.py:155]() and `get_text_with_deduplication()` to handle "fake bold" text where characters are drawn twice at slight offsets [unstructured/partition/pdf_image/pdfminer_utils.py:64]().

#### HI_RES Strategy
This is the most advanced strategy. It uses an object detection model (like YOLOX or Detectron2) to find regions (Title, Text, Table, Image) and then populates those regions using either extracted PDF text or OCR.

- **Merging Algorithm**: `_merge_extracted_into_inferred_when_almost_the_same` [unstructured/partition/pdf_image/pdfminer_processing.py:138]() and `_merge_extracted_that_are_subregion_of_inferred_text` [unstructured/partition/pdf_image/pdfminer_processing.py:179]() are used to align visual boxes from the model with text boxes from PDFMiner.
- **Table Extraction**: If `infer_table_structure` is enabled, it uses specialized models to extract cell structures, producing a `text_as_html` metadata field [unstructured/partition/pdf.py:168-172]().

#### OCR_ONLY Strategy
This strategy ignores the PDF text stream and treats every page as an image.

- **OCR Agents**: Supports `OCR_AGENT_TESSERACT`, `OCR_AGENT_PADDLE`, and `GOOGLEVISION` [unstructured/partition/utils/constants.py:71-73]().
- **Flow**: It renders PDF pages to images via `convert_pdf_to_image()` and then passes them to `process_file_with_ocr()` [unstructured/partition/pdf_image/pdf_image_utils.py:115]().

**Sources:** [unstructured/partition/pdf.py](), [unstructured/partition/pdf_image/pdfminer_processing.py](), [unstructured/partition/pdf_image/ocr.py]()

## Output Elements and Metadata

The pipeline produces a list of `Element` subclasses. Common types include `Title`, `NarrativeText`, `Table`, and `Image` [unstructured/partition/pdf.py:27-40]().

### Metadata Enrichment
Elements are enriched with metadata such as:
- **Coordinates**: `CoordinatesMetadata` containing the bounding box in `PixelSpace` or `PointSpace` [unstructured/documents/coordinates.py:26-27]().
- **Source**: `Source` metadata indicates which part of the pipeline produced the element (e.g., `Source.PDFMINER`) [unstructured/partition/utils/constants.py:28]().
- **Form Data**: Values typed into fillable PDF form fields are recovered from widget annotations and emitted as elements [unstructured/partition/pdf_image/pdfminer_processing.py:58]().

**Sources:** [unstructured/partition/pdf.py:126-248](), [unstructured/documents/elements.py:27-40](), [unstructured/partition/pdf_image/pdfminer_processing.py]()

## Configuration via Environment Variables

The behavior of PDF and image processing can be tuned using the `ENVConfig` class [unstructured/partition/utils/config.py:26]().

| Variable | Property | Description |
|----------|----------|-------------|
| `PDF_RENDER_DPI` | `PDF_RENDER_DPI` | Resolution for rendering PDF pages to images (default 200). |
| `TESSERACT_MIN_TEXT_HEIGHT` | `TESSERACT_MIN_TEXT_HEIGHT` | Min text height for Tesseract; scales image if below. |
| `OCR_AGENT` | `OCR_AGENT` | Default OCR engine (default "tesseract"). |
| `EXTRACT_TABLE_AS_CELLS` | `EXTRACT_TABLE_AS_CELLS` | Adds `table_as_cells` to Table element metadata if True. |

[unstructured/partition/utils/config.py:77-183]()

**Sources:** [unstructured/partition/utils/config.py](), [unstructured/partition/pdf.py]()

---

# Page: Office Documents (DOCX, PPTX, XLSX)

# Office Documents (DOCX, PPTX, XLSX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/csv-with-line-delimiter.csv](example-docs/csv-with-line-delimiter.csv)
- [example-docs/group-shapes-nested.pptx](example-docs/group-shapes-nested.pptx)
- [test_unstructured/partition/test_constants.py](test_unstructured/partition/test_constants.py)
- [test_unstructured/partition/test_csv.py](test_unstructured/partition/test_csv.py)
- [test_unstructured/partition/test_doc.py](test_unstructured/partition/test_doc.py)
- [test_unstructured/partition/test_docx.py](test_unstructured/partition/test_docx.py)
- [test_unstructured/partition/test_odt.py](test_unstructured/partition/test_odt.py)
- [test_unstructured/partition/test_pptx.py](test_unstructured/partition/test_pptx.py)
- [test_unstructured/partition/test_tsv.py](test_unstructured/partition/test_tsv.py)
- [test_unstructured/partition/test_xlsx.py](test_unstructured/partition/test_xlsx.py)
- [typings/pptx/shapes/autoshape.pyi](typings/pptx/shapes/autoshape.pyi)
- [typings/pptx/shapes/shapetree.pyi](typings/pptx/shapes/shapetree.pyi)
- [typings/pptx/slide.pyi](typings/pptx/slide.pyi)
- [typings/pptx/text/text.pyi](typings/pptx/text/text.pyi)
- [unstructured/partition/csv.py](unstructured/partition/csv.py)
- [unstructured/partition/doc.py](unstructured/partition/doc.py)
- [unstructured/partition/docx.py](unstructured/partition/docx.py)
- [unstructured/partition/ppt.py](unstructured/partition/ppt.py)
- [unstructured/partition/pptx.py](unstructured/partition/pptx.py)
- [unstructured/partition/tsv.py](unstructured/partition/tsv.py)
- [unstructured/partition/xlsx.py](unstructured/partition/xlsx.py)

</details>



This document describes the partitioning of Microsoft Office document formats and related spreadsheet formats. These partitioners extract structured content from DOCX (Word), PPTX (PowerPoint), XLSX (Excel), CSV, and TSV files, producing standardized `Element` objects with rich metadata. For legacy Office formats (DOC, PPT), see the conversion mechanisms at the end of this document. For PDF and image processing, see [PDF and Image Processing](). For HTML-based formats, see [HTML and Web Content]().

## Entry Points and Common Options

Each Office format has a dedicated `partition_*()` function that serves as the entry point:

Title: Office Partitioning Entry Points
```mermaid
graph TB
    subgraph "Entry_Functions"
        partition_docx["partition_docx()"]
        partition_pptx["partition_pptx()"]
        partition_xlsx["partition_xlsx()"]
        partition_csv["partition_csv()"]
        partition_tsv["partition_tsv()"]
    end
    
    subgraph "Options_Objects"
        DocxPartitionerOptions["DocxPartitionerOptions"]
        PptxPartitionerOptions["PptxPartitionerOptions"]
        XlsxPartitionerOptions["_XlsxPartitionerOptions"]
        CsvPartitioningContext["_CsvPartitioningContext"]
    end
    
    subgraph "Core_Partitioners"
        DocxPartitioner["_DocxPartitioner"]
        PptxPartitioner["_PptxPartitioner"]
        ConnectedComponents["_ConnectedComponents"]
    end
    
    subgraph "Output"
        Elements["list[Element]"]
    end
    
    partition_docx --> DocxPartitionerOptions
    partition_pptx --> PptxPartitionerOptions
    partition_xlsx --> XlsxPartitionerOptions
    partition_csv --> CsvPartitioningContext
    
    DocxPartitionerOptions --> DocxPartitioner
    PptxPartitionerOptions --> PptxPartitioner
    XlsxPartitionerOptions --> ConnectedComponents
    
    DocxPartitioner --> Elements
    PptxPartitioner --> Elements
    ConnectedComponents --> Elements
    partition_csv --> Elements
    partition_tsv --> Elements
```

Sources: [unstructured/partition/docx.py:135-182](), [unstructured/partition/pptx.py:82-126](), [unstructured/partition/xlsx.py:45-135](), [unstructured/partition/csv.py:22-73](), [unstructured/partition/tsv.py:22-64]()

### Common Parameters

All Office document partitioners share these parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `filename` | `str \| None` | File path to partition |
| `file` | `IO[bytes] \| None` | File-like object (alternative to filename) |
| `infer_table_structure` | `bool` | Generate `text_as_html` metadata for tables (default: `True`) |
| `metadata_filename` | `str \| None` | Override filename in metadata |
| `metadata_last_modified` | `str \| None` | Override last modified date |
| `starting_page_number` | `int` | First page number (default: `1`) |

Sources: [unstructured/partition/docx.py:135-170](), [unstructured/partition/pptx.py:82-114](), [unstructured/partition/xlsx.py:45-75]()

## DOCX Partitioning

The DOCX partitioner extracts content from Microsoft Word 2007+ documents using the `python-docx` library. It processes sections, paragraphs, tables, headers, footers, and page breaks while preserving document structure.

### Document Structure and Iteration

Title: DOCX Iteration and Data Flow
```mermaid
graph TB
    partition_docx["partition_docx()"]
    DocxPartitionerOptions["DocxPartitionerOptions"]
    DocxPartitioner["_DocxPartitioner.iter_document_elements()"]
    
    partition_docx --> DocxPartitionerOptions
    DocxPartitionerOptions --> DocxPartitioner
    
    subgraph "Document_Structure"
        Document["Document (python-docx)"]
        Sections["document.sections"]
        
        Section["Section"]
        Header["Header"]
        Body["Body_Content"]
        Footer["Footer"]
        
        Paragraph["Paragraph"]
        Table["Table (DocxTable)"]
        
        Document --> Sections
        Sections --> Section
        Section --> Header
        Section --> Body
        Section --> Footer
        Body --> Paragraph
        Body --> Table
    end
    
    subgraph "Iteration_Strategy"
        iter_section_page_breaks["_iter_section_page_breaks()"]
        iter_section_headers["_iter_section_headers()"]
        iter_inner_content["section.iter_inner_content()"]
        iter_paragraph_elements["_iter_paragraph_elements()"]
        iter_table_element["_iter_table_element()"]
        iter_section_footers["_iter_section_footers()"]
        
        DocxPartitioner --> iter_section_page_breaks
        iter_section_page_breaks --> iter_section_headers
        iter_section_headers --> iter_inner_content
        iter_inner_content --> iter_paragraph_elements
        iter_inner_content --> iter_table_element
        iter_table_element --> iter_section_footers
    end
    
    subgraph "Element_Generation"
        TextElements["Text, Title, ListItem, NarrativeText"]
        TableElement["Table"]
        HeaderElement["Header"]
        FooterElement["Footer"]
        PageBreakElement["PageBreak"]
    end
    
    iter_section_page_breaks --> PageBreakElement
    iter_section_headers --> HeaderElement
    iter_paragraph_elements --> TextElements
    iter_table_element --> TableElement
    iter_section_footers --> FooterElement
```

Sources: [unstructured/partition/docx.py:372-433]()

The partitioner iterates through the document in a specific order:

1. **Section page breaks** - Handles section start types (`EVEN_PAGE`, `ODD_PAGE`, `NEXT_PAGE`) [unstructured/partition/docx.py:723-759]().
2. **Section headers** - Primary, first-page, and even-page headers [unstructured/partition/docx.py:660-689]().
3. **Body content** - Paragraphs and tables via `section.iter_inner_content()` [unstructured/partition/docx.py:410-415]().
4. **Section footers** - Primary, first-page, and even-page footers [unstructured/partition/docx.py:691-722]().

Sources: [unstructured/partition/docx.py:392-420]()

### Element Type Classification

DOCX paragraphs are classified into element types through a multi-step process:

Title: DOCX Paragraph Classification Logic
```mermaid
graph TB
    Paragraph["Paragraph"]
    classify["_classify_paragraph_to_element()"]
    
    Paragraph --> classify
    
    classify --> check_empty["Check_if_empty"]
    check_empty -->|empty| skip["Skip (no element)"]
    
    check_empty -->|has_text| check_list["_is_list_item()"]
    check_list -->|true| ListItem["ListItem<br/>(clean_bullets)"]
    
    check_list -->|false| check_style["_style_based_element_type()"]
    check_style -->|found| StyleElement["Element_from<br/>STYLE_TO_ELEMENT_MAPPING"]
    
    check_style -->|not found| parse_text["_parse_paragraph_text_for_element_type()"]
    parse_text -->|email| EmailAddress
    parse_text -->|address| Address
    parse_text -->|narrative| NarrativeText
    parse_text -->|title| Title
    parse_text -->|none_match| DefaultText["Text (default)"]
```

Sources: [unstructured/partition/docx.py:434-481]()

#### Style-Based Classification

The partitioner first checks the paragraph's Word style against `STYLE_TO_ELEMENT_MAPPING`:

```python
STYLE_TO_ELEMENT_MAPPING = {
    "Heading 1": Title,
    "Heading 2": Title,
    # ... Heading 3-9
    "List": ListItem,
    "List Bullet": ListItem,
    # ... other list styles
    "Subtitle": Title,
    "Title": Title,
}
```

Sources: [unstructured/partition/docx.py:57-88]()

#### Text-Based Classification

If no style match is found, the partitioner uses NLP heuristics from the `text_type` module:
- `is_bulleted_text()` - Detects bullet characters [unstructured/partition/docx.py:50]().
- `is_email_address()` - Email pattern matching [unstructured/partition/docx.py:51]().
- `is_us_city_state_zip()` - Address pattern matching [unstructured/partition/docx.py:53]().
- `is_possible_narrative_text()` - Narrative text heuristics [unstructured/partition/docx.py:52]().

Sources: [unstructured/partition/docx.py:48-53](), [unstructured/partition/docx.py:467-477]()

### Table Processing

DOCX tables are converted to both plain text and HTML representations:

Title: DOCX Table Extraction and Conversion
```mermaid
graph LR
    DocxTable["DocxTable<br/>(python-docx)"]
    convert_table_to_html["_convert_table_to_html()"]
    iter_table_texts["_iter_table_texts()"]
    
    DocxTable --> convert_table_to_html
    DocxTable --> iter_table_texts
    
    subgraph "HTML_Conversion"
        iter_row["For_each_row"]
        iter_cell["For_each_cell"]
        iter_cell_blocks["iter_cell_block_items()"]
        handle_nested["Handle_nested_tables"]
        htmlify["htmlify_matrix_of_cell_texts()"]
        
        convert_table_to_html --> iter_row
        iter_row --> iter_cell
        iter_cell --> iter_cell_blocks
        iter_cell_blocks --> handle_nested
        handle_nested --> htmlify
    end
    
    subgraph "Text_Extraction"
        extract_cells["Extract_cell_texts"]
        flatten["Flatten_to_single_string"]
        
        iter_table_texts --> extract_cells
        extract_cells --> flatten
    end
    
    htmlify --> TableElement["Table_element<br/>with_text_as_html"]
    flatten --> TableElement
```

Sources: [unstructured/partition/docx.py:482-541](), [unstructured/partition/docx.py:761-825]()

Key features:
- **Nested table handling** - Tables within table cells are recursed into and flattened [unstructured/partition/docx.py:804-807]().
- **Cell spanning** - Vertical merges (`vMerge="continue"`) are skipped [unstructured/partition/docx.py:785-786]().
- **Grid alignment** - `grid_cols_before` and `grid_cols_after` preserve column alignment [unstructured/partition/docx.py:778-779]().

Sources: [unstructured/partition/docx.py:500-541]()

### Page Break Detection

DOCX page breaks come from two sources:

1. **Section starts** - `WD_SECTION_START.EVEN_PAGE` and `WD_SECTION_START.ODD_PAGE` [unstructured/partition/docx.py:723-759]().
2. **Rendered page breaks** - `w:lastRenderedPageBreak` elements inserted by Word [unstructured/partition/docx.py:595-641]().

Title: DOCX Page Break Logic
```mermaid
graph TB
    Section["New_Section"]
    check_type["Check_section.start_type"]
    
    Section --> check_type
    
    check_type -->|EVEN_PAGE| check_current_even["Is_current_page_even?"]
    check_current_even -->|yes| add_break_even["Add_1_PageBreak"]
    check_current_even -->|no| no_break_even["No_extra_break_needed"]
    
    check_type -->|ODD_PAGE| check_first["Is_first_section?"]
    check_first -->|yes| no_break_first["No_break_(implicit_odd)"]
    check_first -->|no| check_current_odd["Is_current_page_odd?"]
    check_current_odd -->|yes| add_break_odd["Add_1_PageBreak"]
    check_current_odd -->|no| no_break_odd["No_extra_break_needed"]
    
    check_type -->|CONTINUOUS/NEXT_PAGE| no_break_other["No_extra_break"]
    
    subgraph "Paragraph_Processing"
        Paragraph["Paragraph"]
        check_pb["Check_contains_page_break"]
        
        Paragraph --> check_pb
        check_pb -->|true| split["Split_at_page_break"]
        split --> preceding["Process_preceding_fragment"]
        preceding --> pb["Emit_PageBreak"]
        pb --> following["Process_following_fragment"]
        following --> recurse["Recurse_if_more_breaks"]
        
        check_pb -->|false| process["Process_paragraph"]
    end
```

Sources: [unstructured/partition/docx.py:723-759](), [unstructured/partition/docx.py:595-641]()

The page number is tracked in `DocxPartitionerOptions._page_counter` and included in metadata based on the presence of `w:lastRenderedPageBreak` elements [unstructured/partition/docx.py:313-331]().

Sources: [unstructured/partition/docx.py:268-291](), [unstructured/partition/docx.py:313-331]()

## PPTX Partitioning

The PPTX partitioner processes PowerPoint 2007+ presentations using the `python-pptx` library. It extracts text from slides, shapes, tables, and notes while maintaining a spatial ordering of elements.

### Slide Processing Flow

Title: PPTX Slide Extraction Pipeline
```mermaid
graph TB
    partition_pptx["partition_pptx()"]
    PptxPartitionerOptions["PptxPartitionerOptions"]
    PptxPartitioner["_PptxPartitioner"]
    
    partition_pptx --> PptxPartitionerOptions
    PptxPartitionerOptions --> PptxPartitioner
    
    subgraph "Slide_Iteration"
        iter_pres["_iter_presentation_elements()"]
        for_slide["For_each_slide"]
        increment_page["increment_page_number()"]
        maybe_notes["_iter_maybe_slide_notes()"]
        order_shapes["_order_shapes()"]
        
        PptxPartitioner --> iter_pres
        iter_pres --> for_slide
        for_slide --> increment_page
        increment_page --> maybe_notes
        maybe_notes --> order_shapes
    end
    
    subgraph "Shape_Processing"
        title_shape["Title_Shape?"]
        iter_title["_iter_title_shape_element()"]
        
        has_table["Has_Table?"]
        iter_table["_iter_table_element()"]
        
        has_text["Has_Text_Frame?"]
        iter_shape["_iter_shape_elements()"]
        
        is_picture["Is_Picture?"]
        iter_picture["_iter_picture_elements()"]
        
        order_shapes --> title_shape
        title_shape -->|yes| iter_title
        title_shape -->|no| has_table
        has_table -->|yes| iter_table
        has_table -->|no| has_text
        has_text -->|yes| iter_shape
        has_text -->|no| is_picture
        is_picture -->|yes| iter_picture
    end
    
    subgraph "Element_Types"
        Title["Title"]
        ListItem["ListItem"]
        NarrativeText["NarrativeText"]
        EmailAddress["EmailAddress"]
        Table["Table"]
        PageBreak["PageBreak"]
        Image["Image<br/>(via_picture_partitioner)"]
    end
    
    iter_title --> Title
    iter_title --> ListItem
    iter_title --> EmailAddress
    iter_shape --> NarrativeText
    iter_shape --> ListItem
    iter_table --> Table
    iter_picture --> Image
    increment_page --> PageBreak
```

Sources: [unstructured/partition/pptx.py:129-174]()

### Shape Ordering Algorithm

PPTX shapes are positioned freely on slides. The `_order_shapes()` method orders them spatially (top-to-bottom, left-to-right) and handles group shapes recursively [unstructured/partition/pptx.py:300-315]().

Sources: [unstructured/partition/pptx.py:300-315]()

### Paragraph Classification in Shapes

Each paragraph in a shape's text frame is classified:

Title: PPTX Paragraph Classification
```mermaid
graph TB
    Paragraph["Paragraph_in_Shape"]
    check_empty["Check_text.strip()"]
    
    Paragraph --> check_empty
    check_empty -->|empty| skip["Skip"]
    
    check_empty -->|has_text| check_bullet["_is_bulleted_paragraph()"]
    check_bullet -->|true| ListItem["ListItem<br/>(with_level_metadata)"]
    
    check_bullet -->|false| check_email["is_email_address()"]
    check_email -->|true| EmailAddress["EmailAddress"]
    
    check_email -->|false| check_narrative["is_possible_narrative_text()"]
    check_narrative -->|true| NarrativeText["NarrativeText"]
    
    check_narrative -->|false| check_title["is_possible_title()"]
    check_title -->|true| Title["Title<br/>(level_+_1_if_not_title_shape)"]
    
    check_title -->|false| Text["Text"]
```

Sources: [unstructured/partition/pptx.py:216-244](), [unstructured/partition/pptx.py:268-298]()

The `category_depth` metadata reflects the paragraph's indentation level (`paragraph.level`), providing hierarchical context [unstructured/partition/pptx.py:226-227]().

Sources: [unstructured/partition/pptx.py:226-227](), [unstructured/partition/pptx.py:293-298]()

### Table Extraction

PPTX tables are extracted from `GraphicFrame` shapes and converted to HTML:

```python
def _iter_table_element(graphfrm: GraphicFrame) -> Iterator[Table]:
    """Generate zero-or-one Table element for the table in shape."""
    if not (rows := list(graphfrm.table.rows)):
        return  # Empty table
    
    html_text = htmlify_matrix_of_cell_texts(
        [[cell.text for cell in row.cells] for row in rows]
    )
    # ...
```

Sources: [unstructured/partition/pptx.py:246-266]()

## XLSX Partitioning

The XLSX partitioner processes Excel 2007+ spreadsheets using `pandas` and `openpyxl`. It detects subtables within worksheets using graph-based connected component analysis.

### Subtable Detection Algorithm

The key innovation in XLSX partitioning is automatic subtable detection via the `find_subtable` parameter (default `True`) [unstructured/partition/xlsx.py:157-162]().

Title: XLSX Subtable Detection via Connected Components
```mermaid
graph TB
    Worksheet["Worksheet_DataFrame"]
    ConnectedComponents["_ConnectedComponents.from_worksheet_df()"]
    
    Worksheet --> ConnectedComponents
    
    subgraph "Graph_Construction"
        create_grid["Create_2D_grid_graph<br/>(nx.grid_2d_graph)"]
        find_empty["Find_empty_cells<br/>(df.isna())"]
        remove_nodes["Remove_empty_cell_nodes"]
        
        ConnectedComponents --> create_grid
        create_grid --> find_empty
        find_empty --> remove_nodes
    end
    
    subgraph "Component_Detection"
        find_components["Find_connected_components<br/>(nx.connected_components)"]
        merge_overlapping["_merge_overlapping_tables()"]
        
        remove_nodes --> find_components
        find_components --> merge_overlapping
    end
    
    subgraph "Subtable_Processing"
        Component["_ConnectedComponent"]
        SubtableParser["_SubtableParser"]
        
        merge_overlapping --> Component
        Component --> extract_subtable["component.subtable"]
        extract_subtable --> SubtableParser
    end
    
    subgraph "Element_Generation"
        leading_rows["Leading_single-cell_rows<br/>(Title, Text, ListItem)"]
        core_table["Core_table<br/>(Table)"]
        trailing_rows["Trailing_single-cell_rows<br/>(Title, Text, ListItem)"]
        
        SubtableParser --> leading_rows
        SubtableParser --> core_table
        SubtableParser --> trailing_rows
    end
```

Sources: [unstructured/partition/xlsx.py:273-356](), [unstructured/partition/xlsx.py:104-134]()

### Single-Cell Row Parsing

Within each subtable, `_SubtableParser` identifies leading and trailing single-cell rows (typically titles or notes) [unstructured/partition/xlsx.py:358-439]().

```python
def _create_element(text: str) -> Element:
    if is_bulleted_text(text):
        return ListItem(text=clean_bullets(text))
    elif is_possible_numbered_list(text):
        return ListItem(text=text)
    elif is_possible_narrative_text(text):
        return NarrativeText(text=text)
    elif is_possible_title(text):
        return Title(text=text)
    else:
        return Text(text=text)
```

Sources: [unstructured/partition/xlsx.py:441-452]()

## CSV and TSV Partitioning

CSV and TSV files are partitioned as single `Table` elements using `pandas` for parsing.

### CSV Delimiter Detection

The CSV partitioner auto-detects delimiters using Python's `csv.Sniffer` [unstructured/partition/csv.py:114-133]().

```python
def delimiter(self) -> str | None:
    sniffer = csv.Sniffer()
    # ...
    try:
        return sniffer.sniff(data, delimiters=",;|").delimiter
    except csv.Error:
        return None
```

Sources: [unstructured/partition/csv.py:114-133]()

### Processing Flow

Title: CSV and TSV Processing Data Flow
```mermaid
graph LR
    CSV["CSV/TSV_File"]
    Context["_CsvPartitioningContext"]
    
    CSV --> Context
    
    subgraph "Parsing"
        detect_delim["Detect_delimiter<br/>(csv.Sniffer)"]
        read_csv["pd.read_csv()"]
        
        Context --> detect_delim
        detect_delim --> read_csv
    end
    
    subgraph "Conversion"
        to_html["df.to_html()"]
        HtmlTable["HtmlTable.from_html_text()"]
        
        read_csv --> to_html
        to_html --> HtmlTable
    end
    
    subgraph "Output"
        TableElement["Table_element<br/>text_+_text_as_html"]
        
        HtmlTable --> TableElement
    end
```

Sources: [unstructured/partition/csv.py:50-73](), [unstructured/partition/tsv.py:40-64]()

## Legacy Format Conversion

Legacy Office formats (DOC, PPT) are converted to modern formats via LibreOffice command-line utilities before partitioning [unstructured/partition/doc.py:14-103]().

### DOC to DOCX Conversion

Title: Legacy Document Conversion Mechanism
```mermaid
graph LR
    DOC["DOC_File"]
    partition_doc["partition_doc()"]
    
    DOC --> partition_doc
    
    subgraph "Conversion"
        temp_dir["Create_temp_directory"]
        write_source["Write_file.doc<br/>(if_from_file_object)"]
        convert["convert_office_doc()<br/>LibreOffice_CLI"]
        
        partition_doc --> temp_dir
        temp_dir --> write_source
        write_source --> convert
    end
    
    subgraph "Partitioning"
        DOCX["document.docx"]
        partition_docx_call["partition_docx()"]
        override_meta["Override_metadata<br/>FileType.DOC"]
        
        convert --> DOCX
        DOCX --> partition_docx_call
        partition_docx_call --> override_meta
    end
    
    override_meta --> Elements["list[Element]"]
```

Sources: [unstructured/partition/doc.py:14-103]()

The conversion uses LibreOffice's `soffice` command with a target filter:

```python
convert_office_doc(
    source_file_path,
    target_dir,
    target_format="docx",
    target_filter="MS Word 2007 XML",
)
```

Sources: [unstructured/partition/doc.py:74-79]()

## Metadata Enrichment

All Office document partitioners apply standard metadata via the `@apply_metadata` decorator [unstructured/partition/docx.py:133]().

Title: Office Metadata Application
```mermaid
graph LR
    Partition["partition_*()"]
    apply_meta["@apply_metadata(FileType.*)"]
    
    Partition --> apply_meta
    
    subgraph "Metadata_Fields"
        filename["filename"]
        filetype["filetype<br/>(MIME_type)"]
        last_mod["last_modified"]
        page_num["page_number"]
        page_name["page_name<br/>(XLSX_only)"]
        text_html["text_as_html<br/>(tables)"]
        detect_origin["detection_origin"]
        languages["languages<br/>(from_lang_detect)"]
    end
    
    apply_meta --> filename
    apply_meta --> filetype
    apply_meta --> last_mod
    apply_meta --> page_num
    apply_meta --> page_name
    apply_meta --> text_html
    apply_meta --> detect_origin
    apply_meta --> languages
```

Sources: [unstructured/partition/docx.py:133](), [unstructured/partition/pptx.py:80](), [unstructured/partition/xlsx.py:43]()

---

# Page: Email and Messages

# Email and Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/test_email.py](test_unstructured/partition/test_email.py)
- [test_unstructured/partition/test_msg.py](test_unstructured/partition/test_msg.py)
- [test_unstructured/partition/test_text.py](test_unstructured/partition/test_text.py)
- [test_unstructured_ingest/expected-structured-output/outlook/21be155fb0c95885.eml.json](test_unstructured_ingest/expected-structured-output/outlook/21be155fb0c95885.eml.json)
- [test_unstructured_ingest/expected-structured-output/outlook/497eba8c81c801c6.eml.json](test_unstructured_ingest/expected-structured-output/outlook/497eba8c81c801c6.eml.json)
- [test_unstructured_ingest/expected-structured-output/outlook/4a16a411f162ebbb.eml.json](test_unstructured_ingest/expected-structured-output/outlook/4a16a411f162ebbb.eml.json)
- [test_unstructured_ingest/expected-structured-output/salesforce/EmailMessage/02sHu00001efErPIAU.eml.json](test_unstructured_ingest/expected-structured-output/salesforce/EmailMessage/02sHu00001efErPIAU.eml.json)
- [test_unstructured_ingest/expected-structured-output/salesforce/EmailMessage/02sHu00001efErQIAU.eml.json](test_unstructured_ingest/expected-structured-output/salesforce/EmailMessage/02sHu00001efErQIAU.eml.json)
- [unstructured/partition/email.py](unstructured/partition/email.py)
- [unstructured/partition/msg.py](unstructured/partition/msg.py)
- [unstructured/partition/text.py](unstructured/partition/text.py)
- [unstructured/partition/xml.py](unstructured/partition/xml.py)

</details>



## Purpose and Scope

This document describes the partitioning of email and message documents into structured elements. The system handles two primary formats:

- **Email (.eml files)**: RFC 822 compliant email messages, exported from various email clients [unstructured/partition/email.py:1-4]().
- **MSG (.msg files)**: Microsoft Outlook email messages [unstructured/partition/msg.py:22-31]().

Both partitioners extract message bodies, headers, and optionally process attachments. For PDF and image processing, see [PDF and Image Processing](#4.1). For HTML content within emails, the system delegates to [HTML and Web Content](#4.4).

## Email (.eml) Partitioning Architecture

The email partitioner processes RFC 822 compliant email files using Python's standard library `email` module [unstructured/partition/email.py:9-11](). The architecture follows a three-tier design with clear separation between option validation, partitioning logic, and attachment handling.

### System to Code Entity Mapping: Email Partitioning

The following diagram bridges the conceptual partitioning flow to the specific classes and functions in `unstructured/partition/email.py`.

```mermaid
graph TB
    Entry["partition_email()<br/>(email.py:31)"]
    Context["EmailPartitioningContext<br/>(email.py:79)"]
    Partitioner["_EmailPartitioner<br/>(email.py:314)"]
    AttachPartitioner["_AttachmentPartitioner<br/>(email.py:371)"]
    
    Entry -->|"load()"| Context
    Context -->|"iter_elements()"| Partitioner
    Partitioner --> BodyElements["_iter_email_body_elements()<br/>(email.py:341)"]
    Partitioner --> AttachmentLoop["_AttachmentPartitioner.iter_attachments()<br/>(email.py:382)"]
    
    BodyElements --> BodyPart["body_part property<br/>(email.py:132)"]
    BodyPart --> ContentType{{"Content Type?"}}
    
    ContentType -->|"text/html"| HTML["partition_html()<br/>(email.py:25)"]
    ContentType -->|"text/plain"| Text["partition_text()<br/>(email.py:26)"]
    
    AttachmentLoop --> AttachPartitioner
    AttachPartitioner --> AutoPartition["partition()<br/>(email.py:398)"]
    
    HTML --> Elements["List[Element]"]
    Text --> Elements
    AutoPartition --> Elements
    
    Elements --> Metadata["Add email_metadata<br/>(email.py:159)"]
    Metadata --> Output["Final Elements"]
```

**Sources:** [unstructured/partition/email.py:31-436]()

### EmailPartitioningContext

The `EmailPartitioningContext` class encapsulates all partitioning options with lazy evaluation and validation [unstructured/partition/email.py:79-120](). It provides computed properties that resolve metadata priorities and extract email headers.

| Property | Purpose | Priority Order |
|----------|---------|----------------|
| `metadata_file_path` | Filename for metadata | `metadata_filename` → `filename` → `None` [email.py:193-205]() |
| `metadata_last_modified` | Timestamp for metadata | `metadata_last_modified` → Date header → filesystem → `None` [email.py:208-221]() |
| `content_type_preference` | HTML vs plain text | Based on `content_source` arg (default: HTML preferred) [email.py:150-157]() |
| `body_part` | Message body MIME part | Extracted via `msg.get_body()` [email.py:132-138]() |
| `email_metadata` | Email-specific fields | Computed from headers (From, To, Cc, Bcc, Subject, Message-ID) [email.py:159-172]() |

The context performs validation on construction [unstructured/partition/email.py:291-311]():
- Ensures either `filename` or `file` is provided [email.py:293-294]().
- Validates file is opened in binary mode [email.py:302-306]().
- Validates `content_source` is in `VALID_CONTENT_SOURCES` (`"text/html"` or `"text/plain"`) [email.py:28, 308-311]().

**Sources:** [unstructured/partition/email.py:79-312](), [test_unstructured/partition/test_email.py:169-178]()

## MIME Message Processing

The email partitioner handles complex MIME multipart messages with multiple content types, encodings, and character sets.

```mermaid
graph TB
    subgraph "MIME Parsing"
        EMLFile["EML File Bytes"]
        EmailMsg["email.message_from_binary_file()<br/>(email.py:229)"]
        MsgObj["EmailMessage<br/>policy=email.policy.default"]
        
        EMLFile --> EmailMsg
        EmailMsg --> MsgObj
    end
    
    subgraph "Body Part Selection"
        MsgObj --> GetBody["msg.get_body()<br/>preferencelist=(email.py:138)"]
        GetBody --> Preference{{"content_type_preference"}}
        
        Preference -->|"('html', 'plain')"| PreferHTML["Prefer HTML, fallback plain"]
        Preference -->|"('plain', 'html')"| PreferPlain["Prefer plain, fallback HTML"]
        
        PreferHTML --> BodyPart["MIMEPart"]
        PreferPlain --> BodyPart
    end
    
    subgraph "Content Extraction"
        BodyPart --> GetContentType["part.get_content_type()"]
        BodyPart --> GetContent["part.get_content()"]
        
        GetContentType --> Type{{"Type?"}}
        GetContent --> Content["str content"]
        
        Type -->|"text/html"| HTMLDel["partition_html(text=content)"]
        Type -->|"text/plain"| TextDel["partition_text(text=content)"]
        
        Content --> HTMLDel
        Content --> TextDel
    end
```

The Python `email` module and `unstructured` logic automatically handle:
- **Transfer encodings**: Base64 [test_unstructured/partition/test_email.py:104-105](), Quoted-Printable [test_unstructured/partition/test_email.py:118-128]().
- **Character sets**: UTF-8, ISO-8859-1, windows-1255, and others [test_unstructured/partition/test_email.py:71-82, 108-116]().
- **MIME structure**: Multipart messages with multiple parts [test_unstructured/partition/test_email.py:39-54]().

The `content_source` parameter [unstructured/partition/email.py:35, 46-49]() controls preference when both HTML and plain text versions exist.

**Sources:** [unstructured/partition/email.py:132-172](), [unstructured/partition/email.py:341-368](), [test_unstructured/partition/test_email.py:71-127]()

## MSG (.msg) Partitioning Architecture

The MSG partitioner uses the `oxmsg` library [unstructured/partition/msg.py:9]() to parse Microsoft Outlook message files. It follows a similar architectural pattern to email partitioning but with Outlook-specific considerations.

### System to Code Entity Mapping: MSG Partitioning

```mermaid
graph TB
    Entry["partition_msg()<br/>(msg.py:22)"]
    Options["MsgPartitionerOptions<br/>(msg.py:59)"]
    Partitioner["_MsgPartitioner<br/>(msg.py:179)"]
    AttachPartitioner["_AttachmentPartitioner<br/>(msg.py:238)"]
    
    Entry --> Options
    Options --> LoadMsg["oxmsg.Message.load()<br/>(msg.py:143)"]
    LoadMsg --> MsgObj["Message object"]
    
    Options --> Partitioner
    Partitioner --> Encrypted{{"is_encrypted?"}}
    
    Encrypted -->|"True"| Warning["logger.warning()<br/>(msg.py:188)"]
    Warning --> EmptyList["Return empty list"]
    
    Encrypted -->|"False"| BodyMethod["_iter_message_body_elements()<br/>(msg.py:208)"]
    
    BodyMethod --> BodyChoice{{"Body type?"}}
    BodyChoice -->|"html_body exists"| HTMLPart["partition_html(text=html_body)<br/>(msg.py:213)"]
    BodyChoice -->|"body exists"| TextPart["partition_text(text=body)<br/>(msg.py:221)"]
    
    HTMLPart --> Elements["List[Element]"]
    TextPart --> Elements
    
    Partitioner --> AttachLoop{{"process_attachments?"}}
    AttachLoop -->|"True"| AttachPartitioner
    AttachPartitioner --> TempFile["Save to temp file<br/>(msg.py:258)"]
    TempFile --> AutoPart["partition()<br/>(msg.py:264)"]
    AutoPart --> Elements
```

### Key Differences from Email Partitioning

1. **Library**: Uses `oxmsg.Message` instead of stdlib `email` [unstructured/partition/msg.py:9, 141-143]().
2. **Encryption Detection**: Checks `Content-Type` header for "encrypted" string [unstructured/partition/msg.py:114-123]().
3. **Body Access**: Direct properties `html_body` and `body` from `oxmsg` [unstructured/partition/msg.py:212, 220]().
4. **Attachment Handling**: Saves to temporary files before partitioning [unstructured/partition/msg.py:256-260]().
5. **Filename Sanitization**: Implements security measures against path traversal attacks [unstructured/partition/msg.py:278-298]().

**Sources:** [unstructured/partition/msg.py:1-316](), [test_unstructured/partition/test_msg.py:38-116]()

## Attachment Processing

Both email and MSG partitioners support recursive attachment processing through the `process_attachments` parameter (default `True` [unstructured/partition/email.py:38](), [unstructured/partition/msg.py:28]()).

### Attachment Flow

```mermaid
graph TB
    subgraph "Attachment Discovery"
        Message["Email/MSG Message"]
        Message --> IterAttach["msg.iter_attachments()<br/>(email.py:382) or<br/>msg.attachments (msg.py:254)"]
        IterAttach --> AttachList["List of Attachments"]
    end
    
    subgraph "Per-Attachment Processing"
        AttachList --> ForEach["For each attachment"]
        ForEach --> ExtractBytes["Extract file bytes<br/>(email.py:427)<br/>(msg.py:313)"]
        ExtractBytes --> Filename["Get filename<br/>(email.py:422)<br/>(msg.py:278)"]
        Filename --> Sanitize["Sanitize filename<br/>(MSG only)<br/>(msg.py:286)"]
        Sanitize --> AutoPart["partition()<br/>(email.py:398)<br/>(msg.py:264)"]
    end
    
    subgraph "Error Handling"
        AutoPart --> TryPartition{{"Can partition?"}}
        TryPartition -->|"Success"| Elements["Elements"]
        TryPartition -->|"EXPECTED_ATTACHMENT_ERRORS"| Skip["Silently skip<br/>(email.py:404)<br/>(msg.py:270)"]
    end
```

### Security: MSG Filename Sanitization

The MSG attachment partitioner implements comprehensive filename sanitization to prevent path traversal attacks [unstructured/partition/msg.py:278-298]():

```python
# unstructured/partition/msg.py:286-296
safe_filename = os.path.basename(raw_filename.replace("\\", "/"))
safe_filename = safe_filename.replace("\0", "")
if not safe_filename or safe_filename in (".", ".."):
    safe_filename = "unknown"
```

This addresses potential security vulnerabilities where malicious attachments might attempt to overwrite local files [unstructured/partition/msg.py:280-284]().

**Sources:** [unstructured/partition/email.py:371-436](), [unstructured/partition/msg.py:238-316](), [test_unstructured/partition/test_msg.py:121-160]()

## Metadata Extraction and Propagation

Email and MSG partitioners extract comprehensive metadata from message headers and propagate it to all elements.

### Metadata Priority and Application

The metadata system follows a priority hierarchy for file and timestamp information:

**Filename Metadata Priority** [unstructured/partition/email.py:193-205](), [unstructured/partition/msg.py:126-132]():
1. Caller-supplied `metadata_filename` parameter.
2. Source `filename` parameter.
3. `None` (when only file-like object provided).

**Last Modified Priority** [unstructured/partition/email.py:208-221](), [unstructured/partition/msg.py:135-139]():
1. Caller-supplied `metadata_last_modified` parameter.
2. Date from message Date/Sent header (parsed to ISO8601).
3. Filesystem last-modified (for file paths only).
4. `None`.

### Email-Specific Metadata Fields

The `email_metadata` property [unstructured/partition/email.py:159-172]() and `extra_msg_metadata` property [unstructured/partition/msg.py:80-111]() populate the following `ElementMetadata` fields:

- `bcc_recipient`: List of blind carbon-copy addresses.
- `cc_recipient`: List of carbon-copy addresses.
- `email_message_id`: The unique message identifier (stripped of angle brackets in MSG [unstructured/partition/msg.py:98-99]()).
- `sent_from`: List of sender addresses.
- `sent_to`: List of recipient addresses.
- `subject`: The message subject line.

**Sources:** [unstructured/partition/email.py:159-172](), [unstructured/partition/msg.py:79-111](), [test_unstructured/partition/test_email.py:182-198](), [test_unstructured/partition/test_msg.py:44-59]()

## Content Type Handling

The partitioners delegate actual content extraction to specialized partitioners based on content type.

**HTML Processing** [unstructured/partition/email.py:353-360](), [unstructured/partition/msg.py:213-219]():
- Calls `partition_html(text=content, ...)` [unstructured/partition/email.py:25]().
- Passes through `**kwargs` for chunking and other strategies.

**Text Processing** [unstructured/partition/email.py:362-368](), [unstructured/partition/msg.py:221-227]():
- Calls `partition_text(text=content, ...)` [unstructured/partition/email.py:26]().
- Identifies elements like `NarrativeText`, `Title`, and `ListItem` based on heuristics in `element_from_text` [unstructured/partition/text.py:111-166]().

### Edge Cases

- **Empty Messages**: Returns empty list if content is whitespace-only or body is missing [test_unstructured/partition/test_email.py:133-142]().
- **Encrypted Messages**: Returns empty list to avoid processing sensitive unreadable content [unstructured/partition/msg.py:188](), [test_unstructured/partition/test_email.py:144-148]().
- **Inline Content**: Processes parts marked with `Content-Disposition: inline` as body content [test_unstructured/partition/test_email.py:150-160]().

**Sources:** [unstructured/partition/email.py:341-368](), [unstructured/partition/msg.py:208-236](), [unstructured/partition/text.py:111-166](), [test_unstructured/partition/test_email.py:133-160]()

---

# Page: HTML and Web Content

# HTML and Web Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [test_unstructured/documents/test_html_sanitization.py](test_unstructured/documents/test_html_sanitization.py)
- [test_unstructured/documents/test_ontology_to_unstructured_parsing.py](test_unstructured/documents/test_ontology_to_unstructured_parsing.py)
- [test_unstructured/documents/unstructured_json_output/example.json](test_unstructured/documents/unstructured_json_output/example.json)
- [test_unstructured/documents/unstructured_json_output/example_full_doc.json](test_unstructured/documents/unstructured_json_output/example_full_doc.json)
- [test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json](test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json)
- [test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json](test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json)
- [test_unstructured/partition/html/test_convert.py](test_unstructured/partition/html/test_convert.py)
- [test_unstructured/partition/html/test_html_to_ontology_parsing.py](test_unstructured/partition/html/test_html_to_ontology_parsing.py)
- [test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py](test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py)
- [test_unstructured/partition/html/test_parser.py](test_unstructured/partition/html/test_parser.py)
- [test_unstructured/partition/html/test_partition.py](test_unstructured/partition/html/test_partition.py)
- [test_unstructured/partition/html/test_partition_v2.py](test_unstructured/partition/html/test_partition_v2.py)
- [test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py](test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py)
- [test_unstructured/partition/html/test_xss_sanitization.py](test_unstructured/partition/html/test_xss_sanitization.py)
- [test_unstructured/partition/test_md.py](test_unstructured/partition/test_md.py)
- [test_unstructured/test_safe_http.py](test_unstructured/test_safe_http.py)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/ideas-page.html.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/ideas-page.html.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/nested/2023-Jan-economic-outlook.pdf.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/nested/2023-Jan-economic-outlook.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/stanley-cups.xlsx.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint-with-permissions/stanley-cups.xlsx.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint/ideas-page.html.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint/ideas-page.html.html)
- [test_unstructured_ingest/expected-structured-output-html/Sharepoint/nested/2023-Jan-economic-outlook.pdf.html](test_unstructured_ingest/expected-structured-output-html/Sharepoint/nested/2023-Jan-economic-outlook.pdf.html)
- [unstructured/documents/ontology.py](unstructured/documents/ontology.py)
- [unstructured/partition/html/convert.py](unstructured/partition/html/convert.py)
- [unstructured/partition/html/parser.py](unstructured/partition/html/parser.py)
- [unstructured/partition/html/partition.py](unstructured/partition/html/partition.py)
- [unstructured/partition/html/transformations.py](unstructured/partition/html/transformations.py)
- [unstructured/partition/md.py](unstructured/partition/md.py)
- [unstructured/safe_http.py](unstructured/safe_http.py)

</details>



## Purpose and Scope

This document describes the HTML partitioning system, which uses an `OntologyElement` intermediate representation to convert HTML documents into structured `Element` objects. Unlike other format partitioners that directly produce elements, the HTML partitioner employs a two-stage approach: first parsing HTML to a semantic ontology tree, then converting that tree to flattened unstructured elements. This architecture enables bidirectional conversion between HTML and elements, allowing round-trip transformations and advanced HTML structure preservation.

For information about text-based classification used in plain text partitioning, see [6](). For email-specific HTML handling, see [4.3]().

## System Architecture

The HTML partitioning system consists of three primary components working in sequence:

Title: HTML Partitioning Data Flow
```mermaid
graph TB
    Input["HTML Input<br/>(BeautifulSoup parsed)"]
    Ontology["OntologyElement Tree<br/>(Intermediate Representation)"]
    Elements["Unstructured Elements<br/>(Flattened List)"]
    BackToOntology["OntologyElement<br/>(Reconstructed)"]
    
    Input -->|"parse_html_to_ontology()"| Ontology
    Ontology -->|"ontology_to_unstructured_elements()"| Elements
    Elements -->|"unstructured_elements_to_ontology()"| BackToOntology
    
    Ontology -->|"to_html()"| HTML["HTML Output"]
    Ontology -->|"to_text()"| Text["Plain Text"]
    
    subgraph "Classification Layer"
        Maps["HTML_TAG_AND_CSS_NAME_TO_ELEMENT_TYPE_MAP<br/>CSS_CLASS_TO_ELEMENT_TYPE_MAP<br/>HTML_TAG_TO_DEFAULT_ELEMENT_TYPE_MAP"]
    end
    
    Input -.->|"uses"| Maps
    
    subgraph "Element Combining"
        Combine["combine_inline_elements()"]
    end
    
    Ontology -.->|"applies"| Combine
```
Sources: [unstructured/partition/html/transformations.py:20-21](), [unstructured/partition/html/transformations.py:24-83](), [unstructured/partition/html/transformations.py:461-490]()

## OntologyElement Intermediate Representation

The `OntologyElement` system provides a structured, hierarchical representation of document content that closely mirrors HTML semantics while enabling rich semantic tagging.

### Element Type Taxonomy

The ontology categorizes all elements into 14 high-level types defined by `ElementTypeEnum`:

| Category | Description | Example Classes |
|----------|-------------|-----------------|
| `layout` | Structural containers | `Document`, `Page`, `Section`, `Column` |
| `text` | Textual content | `Paragraph`, `Title`, `NarrativeText`, `Header` |
| `list` | List structures | `OrderedList`, `UnorderedList`, `ListItem` |
| `table` | Tabular data | `Table`, `TableRow`, `TableCell` |
| `media` | Visual/audio content | `Image`, `Figure`, `Video`, `Audio` |
| `code` | Code blocks | `CodeBlock`, `InlineCode` |
| `mathematical` | Math expressions | `Formula`, `Equation` |
| `reference` | Citations/references | `Footnote`, `Citation`, `Bibliography` |
| `metadata` | Document metadata | `Author`, `MetaDate`, `Keywords` |
| `navigation` | Navigation elements | `Hyperlink`, `TableOfContents`, `Index` |
| `form` | Form elements | `Form`, `FormField`, `Checkbox` |
| `annotation` | Markup/changes | `Comment`, `Highlight`, `RevisionInsertion` |
| `specialized_text` | Structured text | `Address`, `EmailAddress`, `PhoneNumber` |
| `document_specific` | Document artifacts | `Letterhead`, `Signature`, `Watermark` |

Sources: [unstructured/documents/ontology.py:30-45](), [unstructured/documents/ontology.py:175-623]()

### OntologyElement Base Class

Each ontology element is a Pydantic model with the following core attributes:

Title: OntologyElement Class Hierarchy
```mermaid
classDiagram
    class OntologyElement {
        +str text
        +str css_class_name
        +str html_tag_name
        +ElementTypeEnum elementType
        +list~OntologyElement~ children
        +str description
        +list~str~ allowed_tags
        +dict additional_attributes
        +to_html(add_children: bool) str
        +to_text(add_children: bool, add_img_alt_text: bool) str
        +generate_unique_id() str
        +id property
        +page_number property
    }
    
    class Document {
        +description: "Root element of the document"
        +elementType: layout
        +allowed_tags: ["body"]
    }
    
    class Page {
        +description: "A single side of a paper"
        +elementType: layout
        +allowed_tags: ["div"]
    }
    
    class Paragraph {
        +description: "A distinct section of a piece of writing"
        +elementType: text
        +allowed_tags: ["p"]
    }
    
    class Table {
        +description: "A set of data arranged in rows and columns"
        +elementType: table
        +allowed_tags: ["table"]
    }
    
    class Hyperlink {
        +description: "A reference to data that the user can follow"
        +elementType: navigation
        +allowed_tags: ["a"]
    }
    
    OntologyElement <|-- Document
    OntologyElement <|-- Page
    OntologyElement <|-- Paragraph
    OntologyElement <|-- Table
    OntologyElement <|-- Hyperlink
```

Key initialization behavior:
- If `css_class_name` is empty, it defaults to the class name (e.g., `"Paragraph"`) [unstructured/documents/ontology.py:69-70]().
- If `html_tag_name` is empty, it defaults to the first allowed tag [unstructured/documents/ontology.py:71-72]().
- A unique ID is automatically generated if not provided in `additional_attributes` [unstructured/documents/ontology.py:73-74]().
- The `to_html()` method reconstructs valid HTML from the element tree, applying XSS sanitization to attributes [unstructured/documents/ontology.py:80-97]().
- The `to_text()` method extracts plain text, optionally including image alt text [unstructured/documents/ontology.py:99-130]().

Sources: [unstructured/documents/ontology.py:47-66](), [unstructured/documents/ontology.py:67-75](), [unstructured/documents/ontology.py:80-130]()

## HTML Partitioning Entry Points

### partition_html
The primary entry point `partition_html` supports two parser versions: `"v1"` (legacy `lxml`-based) and `"v2"` (the `OntologyElement` system).

Title: partition_html Internal Flow
```mermaid
graph TD
    Start["partition_html()"] --> Options["HtmlPartitionerOptions"]
    Options --> Source{"Source Type?"}
    Source -->|filename| ReadFile["read_txt_file()"]
    Source -->|url| SafeHTTP["safe_get() with SSRF protection"]
    Source -->|text/file| LoadText["Load string"]
    
    ReadFile --> Version{"html_parser_version?"}
    SafeHTTP --> Version
    LoadText --> Version
    
    Version -->|v1| V1Parser["unstructured.partition.html.parser.html_parser"]
    Version -->|v2| V2Pipeline["parse_html_to_ontology() -> ontology_to_unstructured_elements()"]
    
    V1Parser --> Metadata["@apply_metadata"]
    V2Pipeline --> Metadata
    Metadata --> Chunking["@add_chunking_strategy"]
    Chunking --> Output["list[Element]"]
```
Sources: [unstructured/partition/html/partition.py:28-47](), [unstructured/partition/html/partition.py:149-172](), [unstructured/partition/html/partition.py:192-211]()

### Markdown Support
`partition_md` functions by first converting Markdown to HTML using the `markdown` library and then routing the result through `partition_html` [unstructured/partition/md.py:114-126]().

## HTML Parsing Pipeline (V2)

### Preprocessing and Root Detection

The `parse_html_to_ontology()` function serves as the entry point for converting raw HTML to the ontology representation:

Title: HTML to Ontology Preprocessing
```mermaid
graph TB
    Input["HTML String Input"]
    
    Input --> RemoveEmptyDivs["remove_empty_divs_from_html_content()"]
    RemoveEmptyDivs --> RemoveEmptyTags["remove_empty_tags_from_html_content()"]
    RemoveEmptyTags --> Parse["BeautifulSoup parse<br/>(html.parser)"]
    
    Parse --> FindDoc["Find &lt;body class='Document'&gt;<br/>or &lt;div class='Page'&gt;"]
    FindDoc -->|"Found"| ParseElement["parse_html_to_ontology_element()"]
    FindDoc -->|"Not Found"| Error["ValueError:<br/>No Document/Page element"]
    
    ParseElement --> Output["OntologyElement Tree"]
    
    subgraph "Preprocessing"
        RemoveEmptyDivs
        RemoveEmptyTags
    end
```

The preprocessing steps:
1. **Remove empty divs** - Divs with no attributes are unwrapped (children promoted) [unstructured/partition/html/transformations.py:532-534]().
2. **Remove empty tags** - Empty `p`, `span`, `div`, and heading tags with no attributes are removed [unstructured/partition/html/transformations.py:539-549]().
3. **Find root** - Locates `<body class="Document">` or `<div class="Page">` as the document root [unstructured/partition/html/transformations.py:502-510]().

Sources: [unstructured/partition/html/transformations.py:493-516](), [unstructured/partition/html/transformations.py:519-551]()

### Recursive Parsing Algorithm

The `parse_html_to_ontology_element()` function recursively builds the ontology tree using a depth-first traversal:

Title: Recursive HTML Element Parsing
```mermaid
graph TB
    Start["parse_html_to_ontology_element(soup, recursion_depth)"]
    
    Start --> ExtractClass["extract_tag_and_ontology_class_from_tag()"]
    ExtractClass --> GetAttrs["get_escaped_attributes()"]
    
    GetAttrs --> CheckBR{"Is &lt;br&gt; tag?"}
    CheckBR -->|"Yes"| ReturnParagraph["Return Paragraph(text='', html_tag='br')"]
    
    CheckBR -->|"No"| CheckChildren{"Has children<br/>and depth < RECURSION_LIMIT?"}
    
    CheckChildren -->|"Yes"| RecurseChildren["For each child:<br/>- If Tag: parse_html_to_ontology_element(child, depth+1)<br/>- If text: Paragraph(text=str(child))"]
    RecurseChildren --> BuildWithChildren["Build OntologyElement<br/>with children list"]
    
    CheckChildren -->|"No"| ExtractText["Extract text content<br/>from soup.contents"]
    ExtractText --> BuildNoChildren["Build OntologyElement<br/>with text, no children"]
    
    BuildWithChildren --> Return["Return OntologyElement"]
    BuildNoChildren --> Return
    ReturnParagraph --> Return
```

Key parsing decisions:
- **Recursion decision**: Recurse if the element has HTML children AND depth < 50 [unstructured/partition/html/transformations.py:579-582]().
- **Attribute Escaping**: All attributes are escaped via `get_escaped_attributes` to prevent XSS during intermediate representation [unstructured/partition/html/transformations.py:559]().
- **Classification Logic**: Uses `extract_tag_and_ontology_class_from_tag` which checks `HTML_TAG_AND_CSS_NAME_TO_ELEMENT_TYPE_MAP` and `CSS_CLASS_TO_ELEMENT_TYPE_MAP` [unstructured/partition/html/transformations.py:611-638]().

Sources: [unstructured/partition/html/transformations.py:554-608](), [unstructured/partition/html/transformations.py:611-675]()

## Ontology to Unstructured Elements Conversion

The `ontology_to_unstructured_elements()` function flattens the hierarchical ontology tree into a list of `Element` objects while preserving structure through parent-child relationships in metadata.

### Conversion Process

Title: Ontology to Element Conversion
```mermaid
graph TB
    Input["OntologyElement Tree"]
    
    Input --> CheckType{"Element Type?"}
    
    CheckType -->|"layout"| CheckDoc{"Is Document?"}
    CheckDoc -->|"No"| CreateEmpty["Create empty Text element<br/>with metadata.text_as_html"]
    CheckDoc -->|"Yes"| SkipCreate["Skip element creation"]
    
    CreateEmpty --> RecurseChildren["Recurse on children<br/>with parent_id = element.id"]
    SkipCreate --> RecurseChildren
    
    CheckType -->|"content"| MapClass["Map OntologyElement class<br/>to Element class via<br/>ONTOLOGY_CLASS_TO_UNSTRUCTURED_ELEMENT_TYPE"]
    
    MapClass --> CreateElement["Create Element with:<br/>- text from to_text()<br/>- metadata.text_as_html<br/>- metadata.parent_id<br/>- metadata.category_depth<br/>- metadata.page_number"]
    
    RecurseChildren --> Combine["combine_inline_elements()"]
    
    CreateElement --> Return["Return element list"]
    Combine --> Return
```

### Layout vs Content Elements

**Layout elements** (`elementType == ElementTypeEnum.layout`):
- Create empty `Text` elements as placeholders (except `Document`) [unstructured/partition/html/transformations.py:110-125]().
- Recursion depth is tracked to handle nesting limits [unstructured/partition/html/transformations.py:106]().
- Preserve structure through `parent_id` in metadata [unstructured/partition/html/transformations.py:119]().

**Content elements**:
- Mapped via `ONTOLOGY_CLASS_TO_UNSTRUCTURED_ELEMENT_TYPE` [unstructured/partition/html/transformations.py:144-146]().
- `category_depth` is derived from HTML heading levels (e.g., `h1` -> 0) [unstructured/partition/html/transformations.py:150-153]().
- HTML is injected into `ElementMetadata.text_as_html` [unstructured/partition/html/transformations.py:165]().

Sources: [unstructured/partition/html/transformations.py:24-83](), [unstructured/partition/html/transformations.py:86-170]()

## Security and Sanitization

### XSS Protection
The system implements strict sanitization for HTML output and intermediate storage:
- `is_safe_tag`: Validates tags against an allowed list [unstructured/documents/ontology.py:85]().
- `sanitize_attributes`: Removes event handlers (`on*`) and unsafe URI schemes (`javascript:`) [unstructured/documents/ontology.py:137]().
- `html.escape`: Used for all attribute values and text content during `to_html()` calls [unstructured/documents/ontology.py:139-140]().

### Safe HTTP (SSRF Protection)
The `safe_get` utility in `safe_http.py` is used for all URL fetching to prevent Server-Side Request Forgery [unstructured/partition/html/partition.py:161](). It enforces strict validation on target URLs and is used in both `partition_html` and `partition_md` [unstructured/partition/md.py:97]().

Sources: [unstructured/documents/ontology.py:132-141](), [unstructured/partition/html/partition.py:160-170](), [unstructured/partition/md.py:96-108]()

---

# Page: Other Formats (Plain Text, XML, Legacy Documents)

# Other Formats (Plain Text, XML, Legacy Documents)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/common/test_lang.py](test_unstructured/partition/common/test_lang.py)
- [test_unstructured/partition/common/test_metadata.py](test_unstructured/partition/common/test_metadata.py)
- [test_unstructured/partition/test_email.py](test_unstructured/partition/test_email.py)
- [test_unstructured/partition/test_epub.py](test_unstructured/partition/test_epub.py)
- [test_unstructured/partition/test_msg.py](test_unstructured/partition/test_msg.py)
- [test_unstructured/partition/test_org.py](test_unstructured/partition/test_org.py)
- [test_unstructured/partition/test_rst.py](test_unstructured/partition/test_rst.py)
- [test_unstructured/partition/test_rtf.py](test_unstructured/partition/test_rtf.py)
- [test_unstructured/partition/test_text.py](test_unstructured/partition/test_text.py)
- [test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json](test_unstructured_ingest/expected-structured-output/local-single-file/UDHR_first_article_all.txt.json)
- [unstructured/file_utils/file_conversion.py](unstructured/file_utils/file_conversion.py)
- [unstructured/partition/common/lang.py](unstructured/partition/common/lang.py)
- [unstructured/partition/common/metadata.py](unstructured/partition/common/metadata.py)
- [unstructured/partition/email.py](unstructured/partition/email.py)
- [unstructured/partition/epub.py](unstructured/partition/epub.py)
- [unstructured/partition/msg.py](unstructured/partition/msg.py)
- [unstructured/partition/odt.py](unstructured/partition/odt.py)
- [unstructured/partition/org.py](unstructured/partition/org.py)
- [unstructured/partition/rst.py](unstructured/partition/rst.py)
- [unstructured/partition/rtf.py](unstructured/partition/rtf.py)
- [unstructured/partition/text.py](unstructured/partition/text.py)
- [unstructured/partition/xml.py](unstructured/partition/xml.py)

</details>



This document covers the partitioners for plain text, XML, and legacy document formats (DOC, PPT, ODT, RTF, RST, ORG, EPUB). These formats are processed either through direct NLP-based classification, memory-efficient XML parsing, or via conversion to intermediate formats using external tools like LibreOffice and Pandoc.

---

## Plain Text Partitioner

The plain text partitioner splits text into paragraphs and classifies each segment into appropriate element types based on content analysis and heuristics.

### Classification Pipeline

```mermaid
graph TD
    partition_text["partition_text()"]
    read["read_txt_file()"]
    grouper["paragraph_grouper"]
    split["_split_by_paragraph()"]
    loop["For each paragraph"]
    classify["element_from_text()"]
    
    partition_text --> read
    read --> grouper
    grouper --> split
    split --> loop
    loop --> classify
    
    subgraph "Text Classification Logic"
        is_bullet["is_bulleted_text()"]
        is_email["is_email_address()"]
        is_addr["is_us_city_state_zip()"]
        is_num["is_possible_numbered_list()"]
        is_narr["is_possible_narrative_text()"]
        is_title["is_possible_title()"]
        
        classify --> is_bullet
        is_bullet --> is_email
        is_email --> is_addr
        is_addr --> is_num
        is_num --> is_narr
        is_narr --> is_title
    end
    
    ListItem["ListItem"]
    EmailAddress["EmailAddress"]
    Address["Address"]
    NarrativeText["NarrativeText"]
    Title["Title"]
    Text["Text (Default)"]
    
    is_bullet -->|True| ListItem
    is_email -->|True| EmailAddress
    is_addr -->|True| Address
    is_num -->|True| ListItem
    is_narr -->|True| NarrativeText
    is_title -->|True| Title
    is_title -->|False| Text
```

**Sources:** [unstructured/partition/text.py:42-108](), [unstructured/partition/text.py:111-167]()

### Implementation Details
The `partition_text` function handles the core logic of reading and segmenting text. It supports an `auto_paragraph_grouper` to fix paragraphs interrupted by line breaks [unstructured/partition/text.py:85-90](). The segmentation is performed using `PARAGRAPH_PATTERN` at [unstructured/partition/text.py:214-216]().

The classification is delegated to `element_from_text`, which uses a series of boolean checks from `unstructured.partition.text_type` to determine the semantic type of each string [unstructured/partition/text.py:111-166]().

---

## XML Partitioner

The XML partitioner provides two modes: preserving the raw XML tags or extracting leaf text content using a memory-efficient streaming parser.

### Data Flow and Parsing

```mermaid
graph TD
    partition_xml["partition_xml()"]
    keep_tags{"xml_keep_tags?"}
    
    partition_xml --> keep_tags
    
    keep_tags -->|True| raw["Text(text=raw_xml)"]
    keep_tags -->|False| stream["get_leaf_elements()"]
    
    subgraph "Streaming Parser"
        iterparse["lxml.etree.iterparse()"]
        xpath{"xml_path?"}
        filter["XPath filtering"]
        yield["Yield element.text"]
        
        stream --> iterparse
        iterparse --> xpath
        xpath -->|Yes| filter
        xpath -->|No| yield
    end
    
    classify["element_from_text()"]
    yield --> classify
```

**Sources:** [unstructured/partition/xml.py:25-86](), [unstructured/partition/xml.py:103-131]()

### Memory Efficiency
For large XML files, the partitioner uses `lxml.etree.iterparse` with `events=("start", "end")` [unstructured/partition/xml.py:110](). It clears elements from memory as they are processed via `element.clear()` to maintain a low memory footprint [unstructured/partition/xml.py:127](). If an `xml_path` is provided, the system loads the tree to apply the XPath filter [unstructured/partition/xml.py:114-117]().

---

## Legacy Document Conversion (Pandoc & LibreOffice)

Many legacy formats (RTF, EPUB, ODT, etc.) are handled by converting them to a "modern" intermediate format (HTML or DOCX) before partitioning.

### Conversion Architecture

```mermaid
graph TD
    subgraph "Input Formats"
        RTF["RTF"]
        EPUB["EPUB"]
        RST["RST"]
        ORG["ORG"]
        ODT["ODT"]
    end

    subgraph "Conversion Engines"
        Pandoc["pypandoc.convert_file()"]
        LibreOffice["soffice --headless"]
    end

    subgraph "Intermediate Partitioners"
        partition_html["partition_html()"]
        partition_docx["partition_docx()"]
    end

    RTF --> Pandoc
    EPUB --> Pandoc
    RST --> Pandoc
    ORG --> Pandoc
    ODT --> LibreOffice
    
    Pandoc -->|HTML| partition_html
    LibreOffice -->|DOCX| partition_docx
```

**Sources:** [unstructured/partition/epub.py:48-63](), [unstructured/partition/rtf.py:39-50](), [unstructured/partition/odt.py:52-62](), [unstructured/file_utils/file_conversion.py:60-81]()

### Format-Specific Pipelines

| Format | Intermediate | Function | Key Logic |
| :--- | :--- | :--- | :--- |
| **EPUB** | HTML | `partition_epub` | Uses `convert_file_to_html_text_using_pandoc` [unstructured/partition/epub.py:48-52]() |
| **RTF** | HTML | `partition_rtf` | Converts via Pandoc then calls `partition_html` [unstructured/partition/rtf.py:39-43]() |
| **ODT** | DOCX | `partition_odt` | Converts via Pandoc/LibreOffice to DOCX then calls `partition_docx` [unstructured/partition/odt.py:53-60]() |
| **RST** | HTML | `partition_rst` | Uses `convert_file_to_html_text_using_pandoc` [unstructured/partition/rst.py:45-49]() |

### Security and Sandboxing
When using Pandoc for conversion, the system attempts to run in a restricted environment by setting `sandbox=True` [unstructured/partition/odt.py:114](). For ODT conversion, if the sandbox fails due to known Pandoc limitations with DOCX output, it can fall back to non-sandboxed mode if the environment variable `ALLOW_PANDOC_NO_SANDBOX` is set to `"true"` [unstructured/partition/odt.py:112-123]().

---

## Email and MSG Formats

Email partitioning involves complex MIME handling and optional attachment processing.

### Email Partitioning Flow

```mermaid
graph TD
    partition_email["partition_email()"]
    ctx["EmailPartitioningContext"]
    body["_EmailPartitioner.iter_elements()"]
    
    subgraph "MIME Processing"
        get_body["msg.get_body()"]
        pref["content_type_preference"]
        html_p["partition_html()"]
        text_p["partition_text()"]
    end
    
    partition_email --> ctx
    ctx --> get_body
    get_body --> pref
    pref -->|HTML| html_p
    pref -->|Plain| text_p
```

**Sources:** [unstructured/partition/email.py:31-76](), [unstructured/partition/email.py:132-138]()

### Attachment Handling
Both `partition_email` and `partition_msg` support a `process_attachments` flag [unstructured/partition/email.py:38](), [unstructured/partition/msg.py:28](). If enabled, the partitioner iterates through all attachments and recursively calls the `partition()` entry point for each, appending the resulting elements to the main list [test_unstructured/partition/test_msg.py:121-129]().

### Outlook MSG Processing
MSG files are processed using the `oxmsg` library [unstructured/partition/msg.py:9](). The `MsgPartitionerOptions` class extracts specific email metadata such as `sent_from`, `sent_to`, and `subject` [unstructured/partition/msg.py:79-111]().

---

## Metadata and Hierarchy

Elements produced by these partitioners undergo a metadata application process via the `apply_metadata` decorator [unstructured/partition/common/metadata.py:155-185]().

### Hierarchy Assignment
The `set_element_hierarchy` function assigns `parent_id` based on `HIERARCHY_RULE_SET` [unstructured/partition/common/metadata.py:36-60](). It uses a stack-based approach to determine parent-child relationships between categories like `Title`, `NarrativeText`, and `ListItem` [unstructured/partition/common/metadata.py:99-147]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        set_hierarchy["set_element_hierarchy()"]
        rule_set["HIERARCHY_RULE_SET"]
        meta["ElementMetadata"]
    end

    subgraph "Natural Language Space"
        Parent["Parent Element (e.g. Title)"]
        Child["Child Element (e.g. NarrativeText)"]
    end

    set_hierarchy --> rule_set
    rule_set --> Parent
    Parent -->|parent_id| Child
    Child -->|category_depth| meta
```

**Sources:** [unstructured/partition/common/metadata.py:36-60](), [unstructured/partition/common/metadata.py:99-147]()

---

## Summary of Element Types

The partitioners in this category typically produce the following `unstructured.documents.elements` subclasses:

*   **Title**: Extracted via `is_possible_title` heuristics [unstructured/partition/text.py:155-160]().
*   **NarrativeText**: Identified via NLP patterns for continuous prose [unstructured/partition/text.py:149-154]().
*   **ListItem**: Detected via bullet points or numbering [unstructured/partition/text.py:128-134]().
*   **Address / EmailAddress**: Specifically classified in plain text based on regex patterns [unstructured/partition/text.py:135-142]().

**Sources:** [unstructured/partition/text.py:13-24](), [unstructured/partition/text.py:111-166]()

---

# Page: PDF/Image Processing Deep Dive

# PDF/Image Processing Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_ocr.py](test_unstructured/partition/pdf_image/test_ocr.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/utils/ocr_models/test_ocr_interface.py](test_unstructured/partition/utils/ocr_models/test_ocr_interface.py)
- [unstructured/partition/pdf_image/ocr.py](unstructured/partition/pdf_image/ocr.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)
- [unstructured/partition/utils/constants.py](unstructured/partition/utils/constants.py)
- [unstructured/partition/utils/ocr_models/ocr_interface.py](unstructured/partition/utils/ocr_models/ocr_interface.py)
- [unstructured/partition/utils/ocr_models/paddle_ocr.py](unstructured/partition/utils/ocr_models/paddle_ocr.py)
- [unstructured/partition/utils/ocr_models/tesseract_ocr.py](unstructured/partition/utils/ocr_models/tesseract_ocr.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation of the PDF and image partitioning pipeline, the most complex processing system in the `unstructured` library. It covers the complete flow from strategy selection through text extraction, OCR, object detection, layout merging, and final element generation.

**Relationships to other pages:**
- For high-level partitioning concepts and entry points, see [Core Partitioning System](#2)
- For element type definitions and metadata structures, see [Elements and Data Model](#3)
- For evaluation metrics specific to PDF processing, see [Metrics and Evaluation](#9)
- For chunking strategies that operate on PDF outputs, see [Chunking System](#7)

**Key characteristics of this pipeline:**
- Handles both PDF and image formats through unified code paths.
- Combines multiple extraction techniques: PDFMiner for embedded text, object detection (e.g., YOLOX) for layout, and OCR for non-extractable text.
- Employs sophisticated merging algorithms to produce optimal results by reconciling inferred and extracted layouts.
- Highly configurable through environment variables (`ENVConfig`) and function parameters.

---

## High-Level Architecture

### Entry Points and Flow

The PDF/Image processing pipeline can be invoked through multiple entry points that converge to a common processing path. The core logic resides in `_partition_pdf_or_image_local` [unstructured/partition/pdf.py:592-880](), which orchestrates the interaction between extraction models and OCR agents.

```mermaid
graph TB
    subgraph "Entry Points"
        PartitionPDF["partition_pdf()<br/>pdf.py:130-253"]
        PartitionImage["partition_image()<br/>image.py:17-119"]
        PartitionAuto["partition()<br/>auto.py:30-293"]
    end
    
    subgraph "Unified Processing"
        PartitionPdfOrImage["partition_pdf_or_image()<br/>pdf.py:256-400"]
        StrategyDetermine["determine_pdf_or_image_strategy()<br/>strategies.py:24-90"]
    end
    
    subgraph "Strategy-Specific Paths"
        Fast["FAST Strategy<br/>extractable_elements()<br/>pdf.py:403-424"]
        HiRes["HI_RES Strategy<br/>_partition_pdf_or_image_local()<br/>pdf.py:592-880"]
        OcrOnly["OCR_ONLY Strategy<br/>_partition_pdf_or_image_with_ocr()"]
    end
    
    subgraph "Core Processing Components"
        PDFMiner["PDFMiner Extraction<br/>process_file_with_pdfminer()<br/>pdfminer_processing.py:43-54"]
        ObjectDetection["Object Detection<br/>process_file_with_model()"]
        OCR["OCR Processing<br/>process_file_with_ocr()<br/>ocr.py:105-148"]
        Merge["Layout Merging<br/>array_merge_inferred_layout_with_extracted_layout()"]
    end
    
    PartitionPDF --> PartitionPdfOrImage
    PartitionImage --> PartitionPdfOrImage
    PartitionAuto --> PartitionPDF
    PartitionAuto --> PartitionImage
    
    PartitionPdfOrImage --> StrategyDetermine
    StrategyDetermine -->|fast| Fast
    StrategyDetermine -->|hi_res| HiRes
    StrategyDetermine -->|ocr_only| OcrOnly
    
    HiRes --> PDFMiner
    HiRes --> ObjectDetection
    HiRes --> Merge
    HiRes --> OCR
    
    Fast --> PDFMiner
    OcrOnly --> OCR
```

**Sources:** 
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/ocr.py:105-148]()
- [test_unstructured/partition/pdf_image/test_pdf.py:206-208]()

### Key Function Signatures

| Function | Purpose | Location |
|----------|---------|----------|
| `process_file_with_pdfminer()` | Core PDFMiner entry point for text/link extraction | [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]() |
| `process_file_with_ocr()` | Main OCR processing loop for files | [unstructured/partition/pdf_image/ocr.py:105-148]() |
| `save_elements()` | Utility to save extracted images/tables to disk or payload | [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]() |
| `convert_pdf_to_image()` | PDF rendering utility wrapping `unstructured-inference` | [unstructured/partition/pdf_image/pdf_image_utils.py:58-83]() |

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/ocr.py:105-148]()
- [unstructured/partition/pdf_image/pdf_image_utils.py:58-136]()

---

## PDFMiner Text Extraction Pipeline

For details, see [PDFMiner Text Extraction](#5.2).

### Extraction Flow

PDFMiner extraction is handled via `process_file_with_pdfminer`, which generates an extracted layout and links. It handles complex PDF features like CMaps for character encoding [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]() and AcroForm widgets [unstructured/partition/pdf_image/pdfminer_processing.py:30-34]().

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]()

### PDFMiner Configuration

The `PDFMinerConfig` class controls text extraction behavior:

```python
# From pdfminer_utils.py:23-23
class PDFMinerConfig(BaseModel):
    line_overlap: Optional[float] = None
    word_margin: Optional[float] = None
    line_margin: Optional[float] = None
    char_margin: Optional[float] = None
```

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_utils.py:23-23]()

---

## OCR Processing Architecture

For details, see [OCR Agents and Configuration](#5.3).

### OCR Agent System

The system uses an `OCRAgent` abstract base class to support multiple backends.

```mermaid
graph TB
    subgraph "OCR Agent Interface"
        OCRAgent["OCRAgent (ABC)<br/>ocr_interface.py"]
    end
    
    subgraph "Concrete Implementations"
        Tesseract["OCRAgentTesseract<br/>tesseract_ocr.py"]
        Paddle["OCRAgentPaddle<br/>paddle_ocr.py"]
        GoogleVision["OCRAgentGoogleVision<br/>google_vision_ocr.py"]
    end
    
    subgraph "Configuration"
        EnvConfig["ENVConfig<br/>config.py:26-203"]
        OCRAgentEnv["OCR_AGENT env var<br/>config.py:110-112"]
    end
    
    OCRAgent --> Tesseract
    OCRAgent --> Paddle
    OCRAgent --> GoogleVision
    
    EnvConfig --> OCRAgentEnv
    OCRAgentEnv --> Tesseract
    OCRAgentEnv --> Paddle
```

**Sources:**
- [unstructured/partition/utils/ocr_models/ocr_interface.py:1-33]()
- [unstructured/partition/utils/config.py:110-112]()
- [unstructured/partition/pdf_image/ocr.py:111-117]()

### Tesseract Optimization

Tesseract performance is optimized by scaling images based on estimated text height. Configuration parameters like `TESSERACT_MIN_TEXT_HEIGHT` and `TESSERACT_MAX_TEXT_HEIGHT` determine if an image needs to be zoomed to reach the `TESSERACT_OPTIMUM_TEXT_HEIGHT`.

**Sources:**
- [unstructured/partition/utils/config.py:77-97]()
- [test_unstructured/partition/pdf_image/test_ocr.py:35-38]()

---

## Layout Detection and Merging Algorithm

For details, see [Layout Detection and Merging Algorithm](#5.4).

### Vectorized Merging Rules

The system employs a series of rules to reconcile extracted text (from PDFMiner) with inferred layout (from models like YOLOX). Key logic is found in `_merge_extracted_into_inferred_when_almost_the_same` [unstructured/partition/pdf_image/pdfminer_processing.py:138-180]() and `aggregate_embedded_text_by_block` [unstructured/partition/pdf_image/pdfminer_processing.py:20-22]().

| Rule | Function | Purpose |
|------|----------|---------|
| **Rule 1** | `_merge_extracted_into_inferred_when_almost_the_same` | Merges regions with high IOU. |
| **Rule 2** | `_mark_non_table_inferred_for_removal_if_has_subregion_relationship` | Removes redundant inferred elements. |
| **Rule 3** | `aggregate_embedded_text_by_block` | Aggregates text for image-like elements (Table, Figure). |

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:138-180]()
- [unstructured/partition/pdf_image/pdfminer_processing.py:20-22]()
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py:194-200]()

---

## Element Extraction and Image Processing

For details, see [Element Extraction and Image Processing](#5.5).

### Saving Visual Elements

The `save_elements` function [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]() handles the extraction of `Image` and `Table` categories. It uses `pad_bbox` [unstructured/partition/pdf_image/pdf_image_utils.py:101-114]() to add padding around elements before cropping.

**Sources:**
- [unstructured/partition/pdf_image/pdf_image_utils.py:101-136]()
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:163-171]()

### PDF Rendering

PDF pages are rendered into images using `convert_pdf_to_image` [unstructured/partition/pdf_image/pdf_image_utils.py:58-83](). If the page is too large, it raises a `UnprocessableEntityError` wrapping the underlying `PdfRenderTooLargeError`.

**Sources:**
- [unstructured/partition/pdf_image/pdf_image_utils.py:58-83]()
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:67-74]()

---

## Configuration Reference

### Key Environment Variables (`ENVConfig`)

| Variable | Default | Purpose |
|----------|---------|---------|
| `PDF_RENDER_DPI` | 200 | Resolution for rendering PDF pages. |
| `OCR_AGENT` | `tesseract` | Default OCR implementation. |
| `TESSERACT_MIN_TEXT_HEIGHT` | 12 | Minimum height for OCR quality. |
| `TESSERACT_CHARACTER_CONFIDENCE_THRESHOLD` | 0.0 | Filter for low-confidence OCR results. |
| `EXTRACT_IMAGE_BLOCK_CROP_HORIZONTAL_PAD` | 0 | Padding for saved image elements. |

**Sources:**
- [unstructured/partition/utils/config.py:26-203]()
- [unstructured/partition/utils/constants.py:24-25]()

---

# Page: Strategy Pipeline and Decision Flow

# Strategy Pipeline and Decision Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/pdf_image/conftest.py](test_unstructured/partition/pdf_image/conftest.py)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_inference_utils.py](test_unstructured/partition/pdf_image/test_inference_utils.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/test_strategies.py](test_unstructured/partition/test_strategies.py)
- [unstructured/partition/pdf_image/inference_utils.py](unstructured/partition/pdf_image/inference_utils.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/strategies.py](unstructured/partition/strategies.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)

</details>



## Purpose and Scope

This document details the strategy selection and validation pipeline for PDF and image processing. It covers the `determine_pdf_or_image_strategy()` function logic, dependency validation via `validate_strategy()`, automatic strategy determination, and the fallback mechanisms when required dependencies are unavailable.

For detailed information about how each strategy processes documents once selected, see **5.2 PDFMiner Text Extraction**, **5.3 OCR Agents and Configuration**, and **5.4 Layout Detection and Merging Algorithm**.

## Strategy Types and Characteristics

The system supports four partitioning strategies, defined in the `PartitionStrategy` enum in `unstructured/partition/utils/constants.py`:

| Strategy | Description | Requirements | Use Case |
|----------|-------------|--------------|----------|
| `AUTO` | Automatically selects the best strategy | None (delegates to other strategies) | Default choice when optimal strategy is unknown |
| `FAST` | PDFMiner text extraction only | PDF with extractable text | Fast processing of text-based PDFs |
| `HI_RES` | Layout detection model + PDFMiner + OCR | `unstructured_inference` | Highest quality, supports tables, images, complex layouts |
| `OCR_ONLY` | OCR-based text extraction | `unstructured_pytesseract` | Scanned documents, images, PDFs without extractable text |

**Sources:** [unstructured/partition/utils/constants.py:52-53](), [unstructured/partition/strategies.py:11-16]()

## Strategy Selection Flow

### High-Level Decision Tree

```mermaid
flowchart TD
    Start["partition_pdf() or partition_image()"] --> IsAuto{"strategy == AUTO?"}
    
    IsAuto -->|Yes| IsImage{"is_image?"}
    IsAuto -->|No| Validate["validate_strategy(strategy, is_image)"]
    
    IsImage -->|Yes| ImageAuto["_determine_image_auto_strategy()<br/>Returns: HI_RES"]
    IsImage -->|No| PDFAuto["_determine_pdf_auto_strategy()"]
    
    PDFAuto --> TableOrExtract{"infer_table_structure<br/>OR extract_element?"}
    TableOrExtract -->|Yes| ReturnHiRes1["Return HI_RES"]
    TableOrExtract -->|No| TextExtract{"pdf_text_extractable?"}
    
    TextExtract -->|Yes| ReturnFast["Return FAST"]
    TextExtract -->|No| ReturnOCR["Return OCR_ONLY"]
    
    ImageAuto --> Validate
    ReturnHiRes1 --> Validate
    ReturnFast --> Validate
    ReturnOCR --> Validate
    
    Validate --> CheckDeps["determine_pdf_or_image_strategy()<br/>Check dependencies & fallbacks"]
    
    CheckDeps --> DepCheck{"Check dependencies"}
    
    DepCheck --> HiResCheck{"strategy == HI_RES<br/>AND no inference?"}
    HiResCheck -->|Yes| HasPytest1{"Has pytesseract?"}
    HasPytest1 -->|Yes| FallbackOCR1["Fallback to OCR_ONLY"]
    HasPytest1 -->|No| FallbackFast1["Fallback to FAST"]
    
    HiResCheck -->|No| OCRCheck{"strategy == OCR_ONLY<br/>AND no pytesseract?"}
    OCRCheck -->|Yes| TextExtract2{"pdf_text_extractable?"}
    TextExtract2 -->|Yes| FallbackFast2["Fallback to FAST"]
    TextExtract2 -->|No| FallbackHiRes["Fallback to HI_RES"]
    
    OCRCheck -->|No| NoDeps{"No dependencies<br/>AND not extractable?"}
    NoDeps -->|Yes| RaiseError["Raise ValueError"]
    NoDeps -->|No| Success["Return selected strategy"]
    
    FallbackOCR1 --> Success
    FallbackFast1 --> Success
    FallbackFast2 --> Success
    FallbackHiRes --> Success
```

**Sources:** [unstructured/partition/strategies.py:24-84]()

## Strategy Validation

### validate_strategy Function

The `validate_strategy()` function performs initial validation before dependency checking:

```mermaid
flowchart LR
    Input["validate_strategy(strategy, is_image)"] --> ValidCheck{"strategy in<br/>valid_strategies?"}
    
    ValidCheck -->|No| Error1["Raise ValueError:<br/>'not a valid strategy'"]
    ValidCheck -->|Yes| ImageFastCheck{"strategy == FAST<br/>AND is_image?"}
    
    ImageFastCheck -->|Yes| Error2["Raise ValueError:<br/>'fast not available for images'"]
    ImageFastCheck -->|No| Pass["Validation passes"]
```

Valid strategies list: `[AUTO, FAST, OCR_ONLY, HI_RES]`

**Key Rules:**
- The `FAST` strategy cannot be used with images (only with PDFs) [unstructured/partition/strategies.py:20-21]().
- All other strategies work with both PDFs and images.
- Invalid strategy names raise `ValueError` [unstructured/partition/strategies.py:17-18]().

**Sources:** [unstructured/partition/strategies.py:8-22](), [test_unstructured/partition/test_strategies.py:9-30]()

## Auto-Strategy Determination

### Image Auto-Strategy

For images, the `AUTO` strategy always selects `HI_RES`:

```mermaid
flowchart LR
    ImageInput["is_image=True<br/>strategy=AUTO"] --> Decision["_determine_image_auto_strategy()"]
    Decision --> HiRes["Return HI_RES"]
    
    Note["Reason: Images are typically<br/>single-page, so quality > speed"] -.-> Decision
```

**Sources:** [unstructured/partition/strategies.py:87-91](), [test_unstructured/partition/test_strategies.py:125-130]()

### PDF Auto-Strategy

For PDFs, the `AUTO` strategy uses a decision tree based on document characteristics:

```mermaid
flowchart TD
    PDFInput["is_image=False<br/>strategy=AUTO"] --> AutoFunc["_determine_pdf_auto_strategy(<br/>pdf_text_extractable,<br/>infer_table_structure,<br/>extract_element)"]
    
    AutoFunc --> TableCheck{"infer_table_structure<br/>OR extract_element?"}
    
    TableCheck -->|Yes| HiRes["Return HI_RES"]
    TableNote["Tables and image extraction<br/>require layout detection model"] -.-> HiRes
    
    TableCheck -->|No| ExtractCheck{"pdf_text_extractable?"}
    
    ExtractCheck -->|Yes| Fast["Return FAST"]
    FastNote["Text is embedded,<br/>use PDFMiner only"] -.-> Fast
    
    ExtractCheck -->|No| OCROnly["Return OCR_ONLY"]
    OCRNote["Text not embedded,<br/>requires OCR"] -.-> OCROnly
```

**Decision Criteria:**

1. **HI_RES if:**
   - `infer_table_structure=True` (need table structure detection) [unstructured/partition/strategies.py:103-104]().
   - `extract_element=True` (need element extraction, e.g., images or specific blocks) [unstructured/partition/strategies.py:103-104]().

2. **FAST if:**
   - Text is extractable from PDF (embedded fonts) [unstructured/partition/strategies.py:106-107]().
   - No table/image extraction needed.

3. **OCR_ONLY if:**
   - Text is not extractable (scanned/flattened PDF) [unstructured/partition/strategies.py:108-109]().
   - No table/image extraction needed.

**Sources:** [unstructured/partition/strategies.py:94-109](), [test_unstructured/partition/test_strategies.py:62-123]()

## Dependency Checking and Fallback Logic

### Dependency Requirements by Strategy

```mermaid
flowchart LR
    subgraph Dependencies
        Inference["unstructured_inference<br/>(Layout detection model)"]
        Pytesseract["unstructured_pytesseract<br/>(Tesseract OCR)"]
        PDFMiner["pdfminer.six<br/>(Always available)"]
    end
    
    subgraph Strategies
        Fast["FAST"] --> PDFMiner
        HiRes["HI_RES"] --> Inference
        HiRes --> PDFMiner
        HiRes -.optional.-> Pytesseract
        OCR["OCR_ONLY"] --> Pytesseract
    end
```

**Sources:** [unstructured/partition/strategies.py:34-35]()

### Fallback Mechanism

The `determine_pdf_or_image_strategy()` function implements fallback logic when dependencies are missing:

#### HI_RES Fallback

```mermaid
flowchart TD
    HiResReq["Strategy: HI_RES"] --> CheckInf{"unstructured_inference<br/>installed?"}
    
    CheckInf -->|Yes| UseHiRes["Use HI_RES"]
    CheckInf -->|No| WarnHiRes["Log warning:<br/>'Cannot use hi_res'"]
    
    WarnHiRes --> CheckPyt{"pytesseract<br/>installed?"}
    CheckPyt -->|Yes| FallOCR["Fallback to OCR_ONLY<br/>Log: 'Falling back to ocr_only'"]
    CheckPyt -->|No| FallFast["Fallback to FAST<br/>Log: 'Falling back to fast'"]
```

**Code Reference:** [unstructured/partition/strategies.py:58-70]()

#### OCR_ONLY Fallback

```mermaid
flowchart TD
    OCRReq["Strategy: OCR_ONLY"] --> CheckPyt{"pytesseract<br/>installed?"}
    
    CheckPyt -->|Yes| UseOCR["Use OCR_ONLY"]
    CheckPyt -->|No| WarnOCR["Log warning:<br/>'Cannot use ocr_only'"]
    
    WarnOCR --> CheckText{"pdf_text_extractable?"}
    CheckText -->|Yes| FallFast["Fallback to FAST<br/>Log: 'Falling back to fast'"]
    CheckText -->|No| FallHiRes["Fallback to HI_RES<br/>Log: 'Falling back to hi_res'"]
```

**Code Reference:** [unstructured/partition/strategies.py:72-82]()

### Unprocessable Document Error

If no processing path is available, the system raises an error:

```mermaid
flowchart TD
    Check["Check capabilities"] --> AllFalse{"unstructured_inference: NO<br/>AND pytesseract: NO<br/>AND pdf_text_extractable: NO"}
    
    AllFalse -->|Yes| Error["Raise ValueError:<br/>'unstructured_inference is not installed,<br/>pytesseract is not installed and<br/>the text of the PDF is not extractable...'"]
    
    AllFalse -->|No| Continue["Continue with selected strategy"]
```

**Code Reference:** [unstructured/partition/strategies.py:48-56]()

## Integration with Partitioning Functions

### Strategy Determination Implementation

The logic for determining the final strategy is encapsulated in `determine_pdf_or_image_strategy` which checks for `unstructured_pytesseract` and `unstructured_inference` availability [unstructured/partition/strategies.py:34-35]().

```mermaid
flowchart LR
    subgraph "Strategy Pipeline Functions"
        Validate["validate_strategy()"]
        Determine["determine_pdf_or_image_strategy()"]
        AutoPDF["_determine_pdf_auto_strategy()"]
        AutoImg["_determine_image_auto_strategy()"]
    end
    
    Validate -.-> Determine
    Determine --> AutoPDF
    Determine --> AutoImg
```

**Sources:** 
- [unstructured/partition/strategies.py:8-110]()

## Key Functions Reference

### validate_strategy()

**Location:** [unstructured/partition/strategies.py:8-22]()

**Signature:**
```python
def validate_strategy(strategy: str, is_image: bool = False)
```

**Purpose:** Validates that the requested strategy is valid and compatible with the file type. Raises `ValueError` if strategy is invalid or incompatible (e.g., `FAST` for images).

### determine_pdf_or_image_strategy()

**Location:** [unstructured/partition/strategies.py:24-84]()

**Signature:**
```python
def determine_pdf_or_image_strategy(
    strategy: str,
    is_image: bool = False,
    pdf_text_extractable: bool = False,
    infer_table_structure: bool = False,
    extract_images_in_pdf: bool = False,
    extract_image_block_types: Optional[List[str]] = None,
)
```

**Purpose:** Determines the final strategy to use, handling `AUTO` strategy resolution and dependency-based fallbacks.

**Returns:** A `PartitionStrategy` value (`FAST`, `HI_RES`, or `OCR_ONLY`).

### _determine_image_auto_strategy()

**Location:** [unstructured/partition/strategies.py:87-91]()

**Purpose:** Returns `HI_RES` for image `AUTO` strategy.

### _determine_pdf_auto_strategy()

**Location:** [unstructured/partition/strategies.py:94-109]()

**Purpose:** Determines the optimal strategy for PDFs based on document characteristics (extractability) and requirements (table/image extraction).

**Sources:** [unstructured/partition/strategies.py:8-110]()

---

# Page: PDFMiner Text Extraction

# PDFMiner Text Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_utils.py](test_unstructured/partition/pdf_image/test_pdfminer_utils.py)
- [test_unstructured/staging/test_base.py](test_unstructured/staging/test_base.py)
- [test_unstructured/testfiles/staging/formula-elements.json](test_unstructured/testfiles/staging/formula-elements.json)
- [test_unstructured_ingest/expected-structured-output-markdown/Sharepoint-with-permissions/nested/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/Sharepoint-with-permissions/nested/page-with-formula.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/Sharepoint/nested/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/Sharepoint/nested/page-with-formula.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/biomed-api/65/11/main.PMC6312790.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/biomed-api/65/11/main.PMC6312790.pdf.md)
- [test_unstructured_ingest/expected-structured-output-markdown/s3/page-with-formula.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/s3/page-with-formula.pdf.md)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)
- [unstructured/staging/base.py](unstructured/staging/base.py)

</details>



## Purpose and Scope

This page documents the PDFMiner-based text extraction system in Unstructured, which extracts embedded text, images, and form widgets from PDF documents with precise coordinate information. PDFMiner is the primary extraction engine for the `FAST` strategy and provides the "ground truth" embedded text data for the `HI_RES` strategy.

This page covers:
- `process_file_with_pdfminer()` internals and data flow.
- `text_is_embedded()` detection for distinguishing between actual text and hidden OCR layers.
- `open_pdfminer_pages_generator()` and automatic PDF repair using `pikepdf`.
- CMap handling for custom embedded fonts.
- AcroForm widget extraction.
- Advanced deduplication logic for "fake bold" characters and overlapping regions.

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:43-59](), [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]()

## System Architecture

The PDFMiner extraction system processes PDF documents in three stages: initialization with error handling, per-page extraction, and post-processing. The output is a collection of `TextRegion` objects containing text content, coordinates, and source metadata.

```mermaid
graph TB
    subgraph "Entry Points"
        FILE["process_file_with_pdfminer()<br/>filename: str"]
        DATA["process_data_with_pdfminer()<br/>file: BinaryIO"]
    end
    
    subgraph "Initialization & Iteration"
        INIT["init_pdfminer()<br/>CustomPDFPageInterpreter"]
        OPEN["open_pdfminer_pages_generator()<br/>Iterate pages<br/>Handle PSSyntaxError"]
        REPAIR["pikepdf.Pdf.open()<br/>Repair corrupted structures"]
    end
    
    subgraph "Per-Page Extraction"
        PROCESS["process_page_layout_from_pdfminer()"]
        CMAP["_parse_embedded_cmap_stream()<br/>Handle custom CIDFonts"]
        TEXT_OBJ["extract_text_objects()<br/>LTTextLine recursion"]
        IMG_OBJ["extract_image_objects()<br/>LTImage recursion"]
        WIDGET["get_widget_text_from_annots()<br/>AcroForm data"]
        DEDUP_CHAR["deduplicate_chars_in_text_line()<br/>Fake-bold removal"]
    end
    
    subgraph "Post-Processing"
        DEDUP["remove_duplicate_elements()<br/>IOU threshold"]
        SORT["sort_text_regions()<br/>BASIC then XY-CUT"]
    end
    
    FILE --> DATA
    DATA --> OPEN
    INIT --> OPEN
    OPEN --> REPAIR
    OPEN --> PROCESS
    
    PROCESS --> TEXT_OBJ
    PROCESS --> IMG_OBJ
    PROCESS --> WIDGET
    TEXT_OBJ --> DEDUP_CHAR
    TEXT_OBJ --> CMAP
    
    IMG_OBJ --> DEDUP
    DEDUP_CHAR --> DEDUP
    WIDGET --> DEDUP
    DEDUP --> SORT
```

**Diagram: PDFMiner Processing Pipeline**

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:43-59](), [unstructured/partition/pdf_image/pdfminer_utils.py:46-132](), [unstructured/partition/pdf_image/pdfminer_processing.py:419-480]()

## Initialization and PDF Repair

### Custom Interpreter and Render Mode
The system uses `CustomPDFPageInterpreter` [unstructured/partition/pdf_image/pdfminer_utils.py:9-15]() to extend the standard PDFMiner behavior. It patches `LTChar` objects with a `rendermode` attribute during the `do_TJ` operation [test_unstructured/partition/pdf_image/test_pdfminer_utils.py:43-70](). This is critical for detecting invisible text (render mode 3).

### Automatic Error Recovery
`open_pdfminer_pages_generator` [unstructured/partition/pdf_image/pdfminer_utils.py:24]() provides a robust wrapper. If a `PSSyntaxError` is encountered, the system attempts to repair the file using `pikepdf`.

| Error Scope | Detection Point | Repair Action |
| :--- | :--- | :--- |
| **Document-level** | `PDFPage.get_pages()` | Repairs the entire file via `pikepdf.Pdf.open()` and saves to a temporary location. |
| **Page-level** | `interpreter.process_page()` | Extracts the specific page data and repairs only that page. |

**Sources:** [unstructured/partition/pdf_image/pdfminer_utils.py:85-127]() (referenced from existing logic), [test_unstructured/partition/pdf_image/test_pdf.py:210-213]()

## Advanced Text Handling

### CMap Handling for CIDFonts
PDFMiner often fails to parse custom embedded CMaps, leading to missing text. Unstructured implements `_parse_embedded_cmap_stream` to manually parse `begincidrange` and `begincidchar` blocks [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]().
- **Limits:** To prevent resource exhaustion, streams are capped at 1MB (`_MAX_CMAP_STREAM_BYTES`) and mappings at 131,072 entries (`_MAX_CODE2CID_MAPPINGS`) [unstructured/partition/pdf_image/pdfminer_utils.py:38-43]().

### "Fake Bold" Deduplication
Some PDF generators create bold text by rendering the same character twice at slightly offset positions. `_is_duplicate_char` [unstructured/partition/pdf_image/pdfminer_utils.py:20]() identifies these duplicates.
- **Criteria:** Identical text, position within a threshold, and a high overlap ratio [test_unstructured/partition/pdf_image/test_pdfminer_utils.py:176-199]().

### AcroForm Widget Extraction
Text within interactive form fields (widgets) is extracted via `get_widget_text_from_annots` [unstructured/partition/pdf_image/pdfminer_processing.py:30](). It iterates through page annotations, looking for `/FT` (Field Type) keys such as `/Tx` (Text) and `/Btn` (Button/Checkbox) [unstructured/partition/pdf_image/pdfminer_processing.py:43]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_utils.py:46-132](), [unstructured/partition/pdf_image/pdfminer_processing.py:30]()

## Layout Generation and Coordinate Mapping

The extraction process maps PDFMiner's `LTItem` hierarchy into a flat list of regions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PDF_TEXT["Embedded Text Block"]
        PDF_IMAGE["Embedded Image/Figure"]
        PDF_FORM["AcroForm Widget"]
    end

    subgraph "Code Entity Space"
        LT_TEXT["pdfminer.layout.LTTextLine"]
        LT_IMG["pdfminer.layout.LTImage"]
        ANNOT["pdfminer.pdftypes.PDFObjRef (Annots)"]
        
        PROC["process_page_layout_from_pdfminer()"]
        
        ROT["_rotate_bboxes()"]
        RECT["rect_to_bbox()"]
        
        REGION["unstructured_inference.inference.elements.TextRegion"]
    end

    PDF_TEXT --> LT_TEXT
    PDF_IMAGE --> LT_IMG
    PDF_FORM --> ANNOT
    
    LT_TEXT --> PROC
    LT_IMG --> PROC
    ANNOT --> PROC
    
    PROC --> ROT
    ROT --> RECT
    RECT --> REGION
```

**Diagram: Mapping PDFMiner Objects to TextRegions**

**Coordinate Transformation:**
- **Rotation:** `_rotate_bboxes` mirrors PIL rotation (counter-clockwise) to align the PDFMiner layer with object-detection layers [unstructured/partition/pdf_image/pdfminer_processing.py:62-81]().
- **Inversion:** `rect_to_bbox` converts PDF bottom-left origin to Unstructured top-left origin [unstructured/partition/pdf_image/pdfminer_utils.py:25]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:62-81](), [unstructured/partition/pdf_image/pdfminer_processing.py:419-480]()

## Merging and Deduplication Logic

### Strategy Merging
When using `HI_RES`, extracted PDFMiner text is merged with layout regions identified by ML models via `array_merge_inferred_layout_with_extracted_layout` [test_unstructured/partition/pdf_image/test_merge_elements.py:9]().

| Function | Logic |
| :--- | :--- |
| `_merge_extracted_into_inferred_when_almost_the_same` | Merges elements if IOU exceeds `same_region_threshold`. Updates inferred bbox to bound both [unstructured/partition/pdf_image/pdfminer_processing.py:138-171](). |
| `clean_pdfminer_inner_elements` | Removes PDFMiner elements that fall inside a `Table` element identified by the vision model [unstructured/partition/pdf_image/pdfminer_processing.py:29](). |

### Invisible Text Detection (`text_is_embedded`)
The `text_is_embedded` function [unstructured/partition/pdf_image/pdfminer_processing.py:33]() determines if a block is actual content or a hidden OCR layer. It checks the ratio of characters with `rendermode == 3` or missing color attributes [test_unstructured/partition/pdf_image/test_pdfminer_processing.py:33]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:138-171](), [test_unstructured/partition/pdf_image/test_merge_elements.py:62-85](), [unstructured/partition/pdf_image/pdfminer_processing.py:29]()

## Configuration Parameters

PDFMiner behavior is tuned via `env_config` [unstructured/partition/utils/config.py:27]().

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `PDF_RENDER_DPI` | 200 | DPI used for coordinate scaling during extraction [unstructured/partition/pdf_image/pdfminer_processing.py:45](). |
| `TESSERACT_MIN_TEXT_HEIGHT` | 12 | Minimum height for text before scaling up for OCR fallback [unstructured/partition/utils/config.py:78-83](). |
| `OCR_LAYOUT_SUBREGION_THRESHOLD` | 0.5 | Threshold for determining if an OCR region is a subregion of an inferred block [unstructured/partition/utils/config.py:186-187](). |

**Sources:** [unstructured/partition/utils/config.py:27-187](), [unstructured/partition/pdf_image/pdfminer_processing.py:43-59]()

---

# Page: OCR Agents and Configuration

# OCR Agents and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/pdf_image/test_ocr.py](test_unstructured/partition/pdf_image/test_ocr.py)
- [test_unstructured/partition/utils/ocr_models/test_ocr_interface.py](test_unstructured/partition/utils/ocr_models/test_ocr_interface.py)
- [unstructured/partition/pdf_image/ocr.py](unstructured/partition/pdf_image/ocr.py)
- [unstructured/partition/utils/constants.py](unstructured/partition/utils/constants.py)
- [unstructured/partition/utils/ocr_models/google_vision_ocr.py](unstructured/partition/utils/ocr_models/google_vision_ocr.py)
- [unstructured/partition/utils/ocr_models/ocr_interface.py](unstructured/partition/utils/ocr_models/ocr_interface.py)
- [unstructured/partition/utils/ocr_models/paddle_ocr.py](unstructured/partition/utils/ocr_models/paddle_ocr.py)
- [unstructured/partition/utils/ocr_models/tesseract_ocr.py](unstructured/partition/utils/ocr_models/tesseract_ocr.py)

</details>



This page documents the Optical Character Recognition (OCR) subsystem within the PDF/image processing pipeline. It covers the OCR agent architecture, the three supported OCR implementations (Tesseract, PaddleOCR, Google Vision), character confidence filtering, image scaling logic, and environment configuration.

## OCR Agent Architecture

The codebase uses an abstraction layer to support multiple OCR engines through a common interface. This design allows users to switch between OCR implementations without changing application code.

### Agent Interface and Selection

The `OCRAgent` abstract base class defines the standard interface for all OCR implementations.

```mermaid
graph TB
    subgraph "Agent Selection"
        ENV["env_config.OCR_AGENT"]
        DEFAULT["Default: OCRAgentTesseract"]
        AGENT_SELECT["OCRAgent.get_agent()"]
    end
    
    subgraph "OCRAgent Interface"
        BASE["OCRAgent (ABC)"]
        GET_TEXT["get_text_from_image()"]
        GET_LAYOUT["get_layout_from_image()"]
        GET_ELEMENTS["get_layout_elements_from_image()"]
        IS_SORTED["is_text_sorted()"]
    end
    
    subgraph "Implementations"
        TESS["OCRAgentTesseract"]
        PADDLE["OCRAgentPaddle"]
        GOOGLE["OCRAgentGoogleVision"]
    end
    
    subgraph "Agent Loading & Security"
        GET_INSTANCE["OCRAgent.get_instance()"]
        CACHE["@lru_cache(OCR_AGENT_CACHE_SIZE)"]
        WHITELIST["OCR_AGENT_MODULES_WHITELIST"]
        IMPORT["importlib.import_module()"]
    end
    
    ENV --> AGENT_SELECT
    AGENT_SELECT --> GET_INSTANCE
    
    BASE --> GET_TEXT
    BASE --> GET_LAYOUT
    BASE --> GET_ELEMENTS
    BASE --> IS_SORTED
    
    GET_INSTANCE --> CACHE
    CACHE --> WHITELIST
    WHITELIST --> IMPORT
    
    IMPORT --> TESS
    IMPORT --> PADDLE
    IMPORT --> GOOGLE
```

**Sources:** [unstructured/partition/utils/ocr_models/ocr_interface.py:24-96](), [unstructured/partition/utils/constants.py:28-42](), [unstructured/partition/utils/config.py:110-117]()

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_text_from_image()` | Extract plain text from an image | `str` |
| `get_layout_from_image()` | Extract text regions with bounding boxes | `TextRegions` |
| `get_layout_elements_from_image()` | Convert OCR output to layout elements | `LayoutElements` |
| `is_text_sorted()` | Indicate if OCR returns text in reading order | `bool` |

Agent selection happens through `OCRAgent.get_agent(language)` [unstructured/partition/utils/ocr_models/ocr_interface.py:28-34](), which reads the `OCR_AGENT` environment variable via `env_config` [unstructured/partition/utils/ocr_models/ocr_interface.py:82](). The `get_instance()` method [unstructured/partition/utils/ocr_models/ocr_interface.py:36-55]() performs instantiation with LRU caching and validates against `OCR_AGENT_MODULES_WHITELIST` [unstructured/partition/utils/constants.py:37-42]() for security.

## OCR Agent Implementations

### Tesseract OCR Agent

The Tesseract agent includes auto-zoom functionality to optimize OCR quality based on estimated text height. It uses `unstructured_pytesseract` to interface with the Tesseract binary.

```mermaid
graph TB
    subgraph "Tesseract Pipeline"
        START["OCRAgentTesseract.get_layout_from_image()"]
        INIT_OCR["image_to_data_with_character_confidence_filter()"]
        EST_HEIGHT["Estimate text height (Quantile)"]
        CHECK_RANGE{"Height in range?"}
        CALC_ZOOM["Calculate zoom factor"]
        ZOOM_IMG["zoom_image()"]
        FINAL_OCR["Re-run OCR on zoomed image"]
        PARSE["OCRAgentTesseract.parse_data()"]
    end

    subgraph "Character Filtering"
        HOCR["hocr_to_dataframe()"]
        WORD["extract_word_from_hocr()"]
        CONF_FILTER["Filter by TESSERACT_CHARACTER_CONFIDENCE_THRESHOLD"]
    end

    START --> INIT_OCR
    INIT_OCR --> HOCR
    HOCR --> EST_HEIGHT
    EST_HEIGHT --> CHECK_RANGE
    CHECK_RANGE -->|No| CALC_ZOOM
    CALC_ZOOM --> ZOOM_IMG
    ZOOM_IMG --> FINAL_OCR
    FINAL_OCR --> PARSE
    CHECK_RANGE -->|Yes| PARSE
    
    HOCR --> WORD
    WORD --> CONF_FILTER
```

**Sources:** [unstructured/partition/utils/ocr_models/tesseract_ocr.py:50-92](), [unstructured/partition/utils/config.py:72-102]()

**Auto-Zoom Logic:**
1. Estimates text height using `TESSERACT_TEXT_HEIGHT_QUANTILE` (default 0.5) [unstructured/partition/utils/ocr_models/tesseract_ocr.py:67-69]().
2. If height is outside `TESSERACT_MIN_TEXT_HEIGHT` or `TESSERACT_MAX_TEXT_HEIGHT`, it calculates a zoom factor to reach `TESSERACT_OPTIMUM_TEXT_HEIGHT` [unstructured/partition/utils/ocr_models/tesseract_ocr.py:70-83]().
3. Constrains zoom by `TESSERACT_MAX_SIZE` to prevent memory issues [unstructured/partition/utils/ocr_models/tesseract_ocr.py:74-83]().

**Character Confidence:**
Individual characters are filtered out during HOCR parsing in `extract_word_from_hocr` if their probability is below `TESSERACT_CHARACTER_CONFIDENCE_THRESHOLD` [unstructured/partition/utils/ocr_models/tesseract_ocr.py:148-172]().

### PaddleOCR Agent

The PaddleOCR agent automatically detects GPU availability [unstructured/partition/utils/ocr_models/paddle_ocr.py:36]() and attempts to enable MKL-DNN for CPU acceleration [unstructured/partition/utils/ocr_models/paddle_ocr.py:49]().

**Data Flow:**
- `get_layout_from_image()` calls `self.agent.ocr()` [unstructured/partition/utils/ocr_models/paddle_ocr.py:79]().
- `parse_data()` converts Paddle's quadrilateral points into axis-aligned rectangles by taking min/max coordinates [unstructured/partition/utils/ocr_models/paddle_ocr.py:129-133]().
- `is_text_sorted()` returns `False`, indicating that results may require external sorting [unstructured/partition/utils/ocr_models/paddle_ocr.py:69]().

### Google Vision OCR Agent

The Google Vision agent uses the `ImageAnnotatorClient` and supports custom endpoints via `GOOGLEVISION_API_ENDPOINT` [unstructured/partition/utils/ocr_models/google_vision_ocr.py:25-31]().

**Text Assembly:**
It performs granular text reconstruction in `_get_text_from_paragraph()`, iterating through symbols and words to correctly place spaces and line breaks based on `detected_break` metadata [unstructured/partition/utils/ocr_models/google_vision_ocr.py:100-116]().

## OCR Configuration and ENVConfig

The `ENVConfig` class centralizes environment-driven parameters for OCR processing.

| Parameter | Default | Code Pointer |
|-----------|---------|--------------|
| `OCR_AGENT` | Tesseract | [unstructured/partition/utils/config.py:110-113]() |
| `TESSERACT_MIN_TEXT_HEIGHT` | 12 | [unstructured/partition/utils/config.py:77-83]() |
| `TESSERACT_MAX_TEXT_HEIGHT` | 100 | [unstructured/partition/utils/config.py:86-92]() |
| `TESSERACT_OPTIMUM_TEXT_HEIGHT` | 20 | [unstructured/partition/utils/config.py:95-97]() |
| `TESSERACT_CHARACTER_CONFIDENCE_THRESHOLD` | 0.0 | [unstructured/partition/utils/config.py:100-102]() |
| `OCR_LAYOUT_SUBREGION_THRESHOLD` | 0.5 | [unstructured/partition/utils/config.py:186-188]() |
| `IMAGE_CROP_PAD` | 0 | [unstructured/partition/utils/config.py:58-60]() |

**Sources:** [unstructured/partition/utils/config.py:58-232]()

## OCR Processing Flow

OCR is integrated into the PDF/Image pipeline via `process_file_with_ocr()` [unstructured/partition/pdf_image/ocr.py:105-118]().

```mermaid
graph LR
    subgraph "Entry Points"
        DATA["process_data_with_ocr()"]
        FILE["process_file_with_ocr()"]
    end

    subgraph "Core Logic"
        SUPP["supplement_page_layout_with_ocr()"]
        MODE{"OCRMode?"}
        FULL["FULL_PAGE"]
        INDIV["INDIVIDUAL_BLOCKS"]
    end

    DATA --> FILE
    FILE --> SUPP
    SUPP --> MODE
    MODE --> FULL
    MODE --> INDIV
    
    FULL -->|Entire Image| AGENT_LAYOUT["get_layout_from_image()"]
    INDIV -->|Cropped Elements| AGENT_TEXT["get_text_from_image()"]
```

**Sources:** [unstructured/partition/pdf_image/ocr.py:35-203]()

1. **FULL_PAGE Mode**: Processes the entire page image. The resulting OCR layout is merged with the existing layout using `merge_out_layout_with_ocr_layout()` [unstructured/partition/pdf_image/ocr.py:230-237]().
2. **INDIVIDUAL_BLOCKS Mode**: Iterates through identified layout elements that lack text, crops the image to that element's bounding box (plus `IMAGE_CROP_PAD`), and runs OCR on the crop [unstructured/partition/pdf_image/ocr.py:238-261]().

### Text Aggregation and Subregion Matching
When merging OCR results, the system uses `aggregate_embedded_text_by_block()` to associate OCR text with layout elements [unstructured/partition/pdf_image/pdfminer_processing.py:162-178](). It relies on `bboxes1_is_almost_subregion_of_bboxes2()` to determine if OCR regions belong inside a specific layout block [unstructured/partition/pdf_image/pdfminer_processing.py:559-573]().

**Sources:** [unstructured/partition/pdf_image/ocr.py:206-285](), [unstructured/partition/pdf_image/pdfminer_processing.py:162-573]()

---

# Page: Layout Detection and Merging Algorithm

# Layout Detection and Merging Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/utils/test_sorting.py](test_unstructured/partition/utils/test_sorting.py)
- [unstructured/partition/pdf_image/analysis/__init__.py](unstructured/partition/pdf_image/analysis/__init__.py)
- [unstructured/partition/pdf_image/analysis/bbox_visualisation.py](unstructured/partition/pdf_image/analysis/bbox_visualisation.py)
- [unstructured/partition/pdf_image/analysis/layout_dump.py](unstructured/partition/pdf_image/analysis/layout_dump.py)
- [unstructured/partition/pdf_image/analysis/processor.py](unstructured/partition/pdf_image/analysis/processor.py)
- [unstructured/partition/pdf_image/analysis/tools.py](unstructured/partition/pdf_image/analysis/tools.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)
- [unstructured/partition/utils/sorting.py](unstructured/partition/utils/sorting.py)
- [unstructured/partition/utils/xycut.py](unstructured/partition/utils/xycut.py)

</details>



## Purpose and Scope

This page documents the technical implementation of the layout merging system used during high-resolution PDF and image processing. The algorithm reconciles data from three distinct sources:
1.  **Extracted layout**: Text and coordinates extracted from the PDF structure via `pdfminer` [unstructured/partition/pdf_image/pdfminer_processing.py:43-59]().
2.  **Inferred layout**: Semantic element classifications (Title, Table, Figure, etc.) and bounding boxes detected by ML models like YOLOX or Detectron2 [unstructured/partition/pdf_image/pdfminer_processing.py:106-135]().
3.  **OCR layout**: Text detected from rendered images by OCR agents (Tesseract, Paddle, Google Vision) when embedded text is missing or the strategy is `OCR_ONLY`.

The core of this system is a rule-based merging logic, primarily implemented in `array_merge_inferred_layout_with_extracted_layout`, which determines which elements to preserve, which to merge, and how to resolve spatial conflicts between overlapping detections.

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:43-59](), [unstructured/partition/pdf_image/pdfminer_processing.py:106-135]()

---

## Three-Source Merging Architecture

The merging process coordinates multiple data structures, primarily `LayoutElements` (vectorized inference results) and `TextRegions` (individual text blocks).

```mermaid
graph TB
    subgraph "Natural Language Space (Concepts)"
        PDF_STR["PDF Document Structure"]
        VISUAL["Visual Layout Elements"]
        TEXT_IMG["Text within Images"]
    end

    subgraph "Code Entity Space (Implementation)"
        PM["process_file_with_pdfminer()"]
        INF["unstructured_inference.models"]
        OCR_A["OCRAgent.get_layout_from_image()"]
        
        EXT_L["extracted_layout: LayoutElements"]
        INF_L["inferred_layout: LayoutElements"]
        OCR_L["ocr_layout: TextRegions"]
        
        MERGE_FUNC["array_merge_inferred_layout_with_extracted_layout()"]
        SUPP_FUNC["supplement_page_layout_with_ocr()"]
    end

    PDF_STR -- "Extracts" --> PM
    PM -- "Produces" --> EXT_L
    
    VISUAL -- "Detects" --> INF
    INF -- "Produces" --> INF_L
    
    TEXT_IMG -- "OCR" --> OCR_A
    OCR_A -- "Produces" --> OCR_L

    EXT_L --> MERGE_FUNC
    INF_L --> MERGE_FUNC
    
    MERGE_FUNC -- "Merged Layout" --> SUPP_FUNC
    OCR_L --> SUPP_FUNC
    
    SUPP_FUNC -- "Final" --> FINAL["PageLayout"]
```

**Figure 1: Conceptual to Code Mapping for Layout Merging**

| Component | Data Type | Role | Source |
| :--- | :--- | :--- | :--- |
| **PDFMiner** | `List[List[TextRegion]]` | Provides precise coordinates for embedded text. | [pdfminer_processing.py:43-59]() |
| **Inference** | `LayoutElements` | Provides semantic labels (e.g., `ElementType.TABLE`) via numpy arrays. | [pdfminer_processing.py:106-135]() |
| **OCR Agent** | `TextRegions` | Provides text for regions where extraction failed. | [test_unstructured/partition/pdf_image/test_pdf.py:196-204]() |

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:43-59](), [unstructured/partition/pdf_image/pdfminer_processing.py:106-135]()

---

## The 5-Rule Merging Algorithm

The function `array_merge_inferred_layout_with_extracted_layout` implements a sequential 5-rule process to combine inferred and extracted layouts using vectorized operations on `LayoutElements` [unstructured/partition/pdf_image/pdfminer_processing.py:210-372]().

### Algorithm Flow

```mermaid
flowchart TD
    START["Input: inferred_layout, extracted_layout"]
    
    RULE0["Rule 0: Filter Full-Page Images<br/>Remove extracted images > FULL_PAGE_REGION_THRESHOLD"]
    
    RULE1["Rule 1: Drop Inferred if Image Overlap<br/>If inferred ≈ extracted_image (IOU > threshold)"]
    
    RULE2["Rule 2: Update Inferred with Extracted Text<br/>If inferred ≈ extracted_text (IOU > threshold)<br/>Update text + Expand bbox"]
    
    RULE3["Rule 3: Merge Extracted Subregions<br/>If extracted ⊂ inferred_text<br/>Expand inferred bbox (Iterative max_rounds=5)"]
    
    RULE4["Rule 4: Remove Non-Table Inferred Subregions<br/>If inferred (non-Table) ⊂ extracted"]
    
    RULE5["Rule 5: Keep Remaining Extracted<br/>Retain all un-merged extracted elements"]
    
    CONCAT["LayoutElements.concatenate()"]
    
    START --> RULE0 --> RULE1 --> RULE2 --> RULE3 --> RULE4 --> RULE5 --> CONCAT
```

**Figure 2: The 5-Rule Merging Logic Flow**

### Detailed Implementation Details

#### Rule 2: Almost Same Region Merge
When an extracted text element and an inferred element are nearly identical in space, the system trusts the extracted text but keeps the inferred semantic label. The inferred element's bounding box is updated to the `_minimum_containing_coords` of both [unstructured/partition/pdf_image/pdfminer_processing.py:138-172]().

#### Rule 3: Subregion Iteration
Because expanding a bounding box can encompass new subregions, Rule 3 runs for up to 5 rounds [unstructured/partition/pdf_image/pdfminer_processing.py:217-218](). It uses `bboxes1_is_almost_subregion_of_bboxes2` to identify extracted elements that reside within inferred text blocks [unstructured/partition/pdf_image/pdfminer_processing.py:289-333]().

#### Rule 4: Table Protection
Inferred elements of type `ElementType.TABLE` are specifically protected. Even if they are subregions of extracted elements, they are not removed, as table detection is prioritized over raw text extraction for these regions [unstructured/partition/pdf_image/pdfminer_processing.py:174-208]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:138-208](), [unstructured/partition/pdf_image/pdfminer_processing.py:210-372]()

---

## Bounding Box Operations and IOU

The merging logic relies on vectorized spatial operations to handle high-volume coordinate data efficiently using `numpy`.

### Key Spatial Functions

| Function | Logic | Purpose |
| :--- | :--- | :--- |
| `boxes_iou` | `(inter / (area1 + area2 - inter)) > threshold` | Detects if two boxes represent the same object. [pdfminer_processing.py:573-584]() |
| `bboxes1_is_almost_subregion_of_bboxes2` | `(inter / area1) > threshold` and `area1 <= area2` | Detects nested elements. [pdfminer_processing.py:547-561]() |
| `_minimum_containing_coords` | `[min(x1), min(y1), max(x2), max(y2)]` | Expands boxes during merging. [pdfminer_processing.py:88-103]() |
| `_validate_bbox` | `x2-x1 > 0` and `y2-y1 > 0` | Filters out invalid/zero-area boxes. [pdfminer_processing.py:84-85]() |

### Thresholds and Configuration
The algorithm uses thresholds defined in `env_config`.
- **Same Region Threshold**: Default 0.75 [unstructured/partition/pdf_image/pdfminer_processing.py:213]().
- **Subregion Threshold**: Default 0.5 [unstructured/partition/pdf_image/pdfminer_processing.py:214]().
- **OCR Subregion Threshold**: Configurable via `OCR_LAYOUT_SUBREGION_THRESHOLD` [unstructured/partition/utils/config.py:186-188]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:547-584](), [unstructured/partition/utils/config.py:186-188]()

---

## Coordinate System Transitions and Rotation

During layout detection, coordinate systems may shift due to image rotation or scaling.

### Rotation Correction
If a page image is rotated (e.g., to make text upright), the PDFMiner bounding boxes must be transformed to match the object detection layer. `_rotate_bboxes` mirrors the PIL convention (counter-clockwise) for 90, 180, and 270 degrees [unstructured/partition/pdf_image/pdfminer_processing.py:62-81]().

### XY-Cut Sorting
After merging, elements are often sorted into a logical reading order using the XY-Cut algorithm. This recursive approach splits the page horizontally and vertically based on projection histograms [unstructured/partition/utils/xycut.py:96-153](). The sorting can be configured to prioritize the X or Y direction via `recursive_xy_cut_swapped` [unstructured/partition/utils/xycut.py:155-212]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:62-81](), [unstructured/partition/utils/xycut.py:96-212]()

---

## Layout Annotation and Debugging

The system provides utilities to visualize the results of the merging algorithm for technical verification.

```mermaid
graph LR
    subgraph "Annotation Inputs"
        IMG["Source Image"]
        LYT["Final PageLayout"]
    end

    subgraph "annotate_layout_elements()"
        DRAW["Draw Bounding Boxes"]
        LABEL["Add Element Category Labels"]
        COLOR["Assign Source-Based Colors"]
    end

    LYT --> DRAW
    IMG --> DRAW
    DRAW --> LABEL --> COLOR --> OUT["Annotated Image"]
```

**Figure 3: Layout Annotation Data Flow**

The `BboxLabels` dataclass and `BBox` representation are used to overlay semantic information onto the rendered page image [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:47-60](). The system calculates optimal font sizes and line thicknesses relative to the page dimensions [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:129-176]().

**Sources:** [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:47-176]()

---

## Post-Processing: Deduplication and Cleanup

After merging, the system performs final cleanup:

1.  **Duplicate Removal**: `remove_duplicate_elements` uses a matrix-based IOU check to drop elements that are nearly identical [unstructured/partition/pdf_image/pdfminer_processing.py:695-712]().
2.  **Inner Element Cleaning**: `clean_pdfminer_inner_elements` removes PDFMiner text regions that are contained within larger semantic blocks (like Tables) to prevent double-counting text [unstructured/partition/pdf_image/pdfminer_processing.py:664-693]().
3.  **Image Deduplication**: Specifically checks for overlapping image/figure regions that might be redundant [test_unstructured/partition/pdf_image/test_pdfminer_processing.py:158-169]().

**Sources:** [unstructured/partition/pdf_image/pdfminer_processing.py:664-712](), [test_unstructured/partition/pdf_image/test_pdfminer_processing.py:158-169]()

---

# Page: Element Extraction and Image Processing

# Element Extraction and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/pdf/figure-overlay-text.pdf](example-docs/pdf/figure-overlay-text.pdf)
- [example-docs/rotated-page-90.pdf](example-docs/rotated-page-90.pdf)
- [pyproject.toml](pyproject.toml)
- [scripts/check-licenses.sh](scripts/check-licenses.sh)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured_ingest/expected-structured-output-html/biomed-api/65/11/main.PMC6312790.pdf.html](test_unstructured_ingest/expected-structured-output-html/biomed-api/65/11/main.PMC6312790.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/biomed-api/75/29/main.PMC6312793.pdf.html](test_unstructured_ingest/expected-structured-output-html/biomed-api/75/29/main.PMC6312793.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/google-drive/recalibrating-risk-report.pdf.html](test_unstructured_ingest/expected-structured-output-html/google-drive/recalibrating-risk-report.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html](test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html)
- [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.html](test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.html)
- [test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md)
- [test_unstructured_ingest/expected-structured-output/azure/Core-Skills-for-Biomedical-Data-Scientists-2-pages.pdf.json](test_unstructured_ingest/expected-structured-output/azure/Core-Skills-for-Biomedical-Data-Scientists-2-pages.pdf.json)
- [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json](test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json)
- [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.png.json](test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.png.json)
- [test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json)
- [test_unstructured_ingest/expected-structured-output/biomed-api/75/29/main.PMC6312793.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-api/75/29/main.PMC6312793.pdf.json)
- [test_unstructured_ingest/expected-structured-output/biomed-path/07/07/sbaa031.073.PMC7234218.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-path/07/07/sbaa031.073.PMC7234218.pdf.json)
- [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json](test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json)
- [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json](test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [uv.lock](uv.lock)

</details>



This document covers the image processing and element extraction stages of PDF/image partitioning: converting PDF pages to images, extracting and saving image blocks from detected elements, image processing utilities, and handling layout data structures. These operations transform raw layout data from object detection and OCR into the structured document elements that the library returns to users.

For information about the preceding stages, see **5.4 Layout Detection and Merging Algorithm** for how layouts are created and merged, **5.3 OCR Agents and Configuration** for OCR processing, and **5.2 PDFMiner Text Extraction** for text extraction.

The primary module for these utilities is:
- `unstructured/partition/pdf_image/pdf_image_utils.py`: PDF to image conversion, image block extraction, and image processing utilities [unstructured/partition/pdf_image/pdf_image_utils.py:1-25]().

Sources: [unstructured/partition/pdf_image/pdf_image_utils.py:1-25]()

---

## PDF to Image Conversion

The `convert_pdf_to_image` function acts as a wrapper around the `unstructured-inference` library's rendering capabilities. It is essential for the `HI_RES` strategy, which processes PDFs as images through object detection models and OCR.

### convert_pdf_to_image Function

```python
def convert_pdf_to_image(
    filename: str,
    file: Optional[Union[bytes, BinaryIO]] = None,
    dpi: Optional[int] = None,
    output_folder: Optional[Union[str, PurePath]] = None,
    path_only: bool = False,
    password: Optional[str] = None,
) -> Union[List[Image.Image], List[str]]
```
[unstructured/partition/pdf_image/pdf_image_utils.py:58-65]()

**Parameters:**
- `filename`: Path to PDF file (required if `file` is `None`) [unstructured/partition/pdf_image/pdf_image_utils.py:59]().
- `file`: File-like object or bytes (required if `filename` is empty) [unstructured/partition/pdf_image/pdf_image_utils.py:60]().
- `dpi`: Resolution for rendering (defaults to `env_config.PDF_RENDER_DPI`) [unstructured/partition/pdf_image/pdf_image_utils.py:61-69]().
- `output_folder`: Directory to save rendered images (required if `path_only=True`) [unstructured/partition/pdf_image/pdf_image_utils.py:62-132]().
- `path_only`: If `True`, returns list of file paths instead of PIL Image objects [unstructured/partition/pdf_image/pdf_image_utils.py:63]().

### PdfRenderTooLargeError Handling
The function handles rendering failures when the resulting image would exceed pixel limits defined in `env_config.PDF_RENDER_MAX_PIXELS_PER_PAGE` [unstructured/partition/pdf_image/pdf_image_utils.py:79-80](). If a `PdfRenderTooLargeError` is caught from the underlying `render_pdf_to_image` call, it is re-raised as an `UnprocessableEntityError` [unstructured/partition/pdf_image/pdf_image_utils.py:81-82]().

### Conversion Utilities Flow

Title: PDF to Image Conversion and Error Handling
```mermaid
graph TB
    subgraph "Input Source"
        IN_FILE["file: bytes | BinaryIO"]
        IN_NAME["filename: str"]
    end
    
    subgraph "unstructured.partition.pdf_image.pdf_image_utils"
        CONV["convert_pdf_to_image()"]
        EX_ONE["exactly_one(filename, file)"]
        DPI_VAL["dpi = env_config.PDF_RENDER_DPI"]
    end
    
    subgraph "unstructured_inference.inference.layout"
        RENDER["render_pdf_to_image()"]
    end
    
    subgraph "Error Handling"
        ERR_LARGE["PdfRenderTooLargeError"]
        ERR_UNPROC["UnprocessableEntityError"]
    end
    
    IN_FILE --> CONV
    IN_NAME --> CONV
    CONV --> EX_ONE
    EX_ONE --> DPI_VAL
    DPI_VAL --> RENDER
    RENDER -- "Exceeds Max Pixels" --> ERR_LARGE
    ERR_LARGE --> ERR_UNPROC
    RENDER -- "Success" --> OUT["List[Image.Image] | List[str]"]
```

Sources: [unstructured/partition/pdf_image/pdf_image_utils.py:58-82](), [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:67-75]()

---

## Image Block Extraction with save_elements

The `save_elements` function extracts specific element types (Images, Tables, etc.) from documents by cropping their bounding box regions from page images and either saving them as separate image files or embedding them as base64 in element metadata [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]().

### save_elements Function

```python
def save_elements(
    elements: List["Element"],
    starting_page_number: int,
    element_category_to_save: str,
    pdf_image_dpi: int,
    filename: str = "",
    file: bytes | IO[bytes] | None = None,
    is_image: bool = False,
    extract_image_block_to_payload: bool = False,
    output_dir_path: str | None = None,
    password: Optional[str] = None,
)
```
[unstructured/partition/pdf_image/pdf_image_utils.py:117-128]()

**Process:**
1. **Source Resolution**: If the source is an image (`is_image=True`), it identifies the file path or creates a temporary file from bytes [unstructured/partition/pdf_image/pdf_image_utils.py:149-162](). If it is a PDF, it renders the pages using `convert_pdf_to_image` [unstructured/partition/pdf_image/pdf_image_utils.py:164-172]().
2. **Filtering**: Iterates through `elements` and selects only those matching `element_category_to_save` (e.g., `ElementType.IMAGE`) [unstructured/partition/pdf_image/pdf_image_utils.py:175-177]().
3. **Padding**: Retrieves coordinates and applies horizontal/vertical padding defined by `env_config.EXTRACT_IMAGE_BLOCK_CROP_HORIZONTAL_PAD` and `env_config.EXTRACT_IMAGE_BLOCK_CROP_VERTICAL_PAD` [unstructured/partition/pdf_image/pdf_image_utils.py:183-190]().
4. **Cropping and Output**:
   - If `extract_image_block_to_payload` is `True`, the cropped image is converted to a base64 string and stored in `el.metadata.image_base64` [unstructured/partition/pdf_image/pdf_image_utils.py:205-220]().
   - Otherwise, the image is saved to `output_dir_path` with a unique filename (e.g., `figure-1-1.jpg`), and the path is stored in `el.metadata.image_path` [unstructured/partition/pdf_image/pdf_image_utils.py:222-233]().

Sources: [unstructured/partition/pdf_image/pdf_image_utils.py:117-233](), [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:163-200]()

---

## Image Processing Utilities

The `pdf_image_utils.py` module provides several utility functions for image manipulation and bounding box adjustments.

### write_image Function

Writes an image to disk, supporting both PIL Image and numpy ndarray formats [unstructured/partition/pdf_image/pdf_image_utils.py:34-48]().

```python
def write_image(image: Union[Image.Image, np.ndarray], output_image_path: str)
```
[unstructured/partition/pdf_image/pdf_image_utils.py:34]()

- **PIL Image**: Uses `image.save(output_image_path)` [unstructured/partition/pdf_image/pdf_image_utils.py:50-51]().
- **Numpy Array**: Uses `cv2.imwrite(output_image_path, image)` [unstructured/partition/pdf_image/pdf_image_utils.py:52-53]().

### Bounding Box Padding

Two functions handle padding for coordinates:
- `pad_element_bboxes`: Deep copies a `LayoutElement` and extends its `bbox` (x1, x2, y1, y2) by a scalar padding value [unstructured/partition/pdf_image/pdf_image_utils.py:85-98]().
- `pad_bbox`: Takes a raw tuple `(x1, y1, x2, y2)` and applies a tuple of `(h_padding, v_padding)` [unstructured/partition/pdf_image/pdf_image_utils.py:101-114]().

### Code Entity Association

Title: Image Utility and Extraction Entity Map
```mermaid
graph LR
    subgraph "Natural Language Space"
        SAVE["Save/Embed Image Elements"]
        PAD["Adjust Bounding Boxes"]
        WRITE["Persist Image Data"]
    end

    subgraph "Code Entity Space"
        UTIL_MOD["pdf_image_utils.py"]
        SAVE_FUNC["save_elements()"]
        PAD_FUNC["pad_bbox()"]
        WRITE_FUNC["write_image()"]
        
        UTIL_MOD --> SAVE_FUNC
        UTIL_MOD --> PAD_FUNC
        UTIL_MOD --> WRITE_FUNC
    end

    SAVE --> SAVE_FUNC
    PAD --> PAD_FUNC
    WRITE --> WRITE_FUNC
```

Sources: [unstructured/partition/pdf_image/pdf_image_utils.py:34-114](), [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:19-38]()

---

## Environment Configuration

The image processing behavior is heavily influenced by environment variables accessed via `env_config`:

| Environment Variable | Code Reference | Purpose |
|----------------------|----------------|---------|
| `PDF_RENDER_DPI` | [unstructured/partition/pdf_image/pdf_image_utils.py:69]() | Sets the DPI for rendering PDF pages to images. |
| `PDF_RENDER_MAX_PIXELS_PER_PAGE` | [unstructured/partition/pdf_image/pdf_image_utils.py:79]() | Maximum allowed pixels before raising `PdfRenderTooLargeError`. |
| `EXTRACT_IMAGE_BLOCK_CROP_HORIZONTAL_PAD` | [unstructured/partition/pdf_image/pdf_image_utils.py:186]() | Horizontal padding (px) applied when cropping elements. |
| `EXTRACT_IMAGE_BLOCK_CROP_VERTICAL_PAD` | [unstructured/partition/pdf_image/pdf_image_utils.py:187]() | Vertical padding (px) applied when cropping elements. |
| `GLOBAL_WORKING_PROCESS_DIR` | [unstructured/partition/pdf_image/pdf_image_utils.py:141]() | Base directory for storing extracted figures. |
| `GLOBAL_WORKING_DIR_ENABLED` | [unstructured/partition/pdf_image/pdf_image_utils.py:142]() | Boolean to enable/disable usage of the global working directory. |

Sources: [unstructured/partition/pdf_image/pdf_image_utils.py:68-80](), [unstructured/partition/pdf_image/pdf_image_utils.py:138-146](), [unstructured/partition/pdf_image/pdf_image_utils.py:186-187]()

---

# Page: Text Classification and NLP

# Text Classification and NLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/__init__.py](test_unstructured/__init__.py)
- [test_unstructured/cleaners/test_core.py](test_unstructured/cleaners/test_core.py)
- [test_unstructured/cleaners/test_extract.py](test_unstructured/cleaners/test_extract.py)
- [test_unstructured/nlp/__init__.py](test_unstructured/nlp/__init__.py)
- [test_unstructured/nlp/test_partition.py](test_unstructured/nlp/test_partition.py)
- [test_unstructured/nlp/test_tokenize.py](test_unstructured/nlp/test_tokenize.py)
- [test_unstructured/partition/test_text_type.py](test_unstructured/partition/test_text_type.py)
- [unstructured/cleaners/core.py](unstructured/cleaners/core.py)
- [unstructured/cleaners/extract.py](unstructured/cleaners/extract.py)
- [unstructured/cleaners/translate.py](unstructured/cleaners/translate.py)
- [unstructured/nlp/english-words.txt](unstructured/nlp/english-words.txt)
- [unstructured/nlp/english_words.py](unstructured/nlp/english_words.py)
- [unstructured/nlp/partition.py](unstructured/nlp/partition.py)
- [unstructured/nlp/patterns.py](unstructured/nlp/patterns.py)
- [unstructured/nlp/tokenize.py](unstructured/nlp/tokenize.py)
- [unstructured/partition/text_type.py](unstructured/partition/text_type.py)

</details>



## Purpose and Scope

This document describes the text classification and natural language processing (NLP) functions used throughout the `unstructured` library to determine element types during document partitioning. The module provides heuristic-based classifiers that distinguish between narrative text, titles, bulleted lists, and other text patterns using statistical analysis, linguistic features, and pattern matching.

These functions are primarily consumed during the partitioning process to assign appropriate element types (`Title`, `NarrativeText`, `ListItem`) to text segments extracted from documents. The system relies on a combination of regular expressions, dictionary lookups, and spaCy-based NLP processing.

**Sources:** [unstructured/partition/text_type.py:1-322](), [unstructured/nlp/tokenize.py:1-174]()

---

## System Overview

The text classification system operates as a filter pipeline where text segments pass through multiple heuristic checks. Each classifier function returns a boolean indicating whether the text matches specific characteristics. The system emphasizes precision over recall—when uncertain, it defaults to more conservative classifications.

### Classification Architecture

The following diagram illustrates the relationship between high-level classification functions and the underlying NLP infrastructure.

**Text Classification Flow**
```mermaid
graph TB
    subgraph "Input Text Segment"
        TEXT["Text String<br/>from Document"]
    end
    
    subgraph "Primary Classifiers [unstructured/partition/text_type.py]"
        NARRATIVE["is_possible_narrative_text()"]
        TITLE["is_possible_title()"]
        BULLET["is_bulleted_text()"]
    end
    
    subgraph "NLP Infrastructure [unstructured/nlp/tokenize.py]"
        SPACY["spaCy Model<br/>en_core_web_sm"]
        POS["pos_tag()"]
        SENT["sent_tokenize()"]
        WORD["word_tokenize()"]
    end
    
    subgraph "Pattern Detectors [unstructured/nlp/patterns.py]"
        RE_BULLET["UNICODE_BULLETS_RE"]
        RE_PHONE["US_PHONE_NUMBERS_RE"]
        RE_EMAIL["EMAIL_ADDRESS_PATTERN_RE"]
    end
    
    TEXT --> NARRATIVE
    TEXT --> TITLE
    TEXT --> BULLET
    
    NARRATIVE --> POS
    NARRATIVE --> SENT
    
    TITLE --> SENT
    TITLE --> WORD
    
    BULLET --> RE_BULLET
    
    POS --> SPACY
    SENT --> SPACY
    WORD --> SPACY
```

**Sources:** [unstructured/partition/text_type.py:27-167](), [unstructured/nlp/tokenize.py:151-174](), [unstructured/nlp/patterns.py:55-111]()

---

## NLP Infrastructure and Tokenization

The library uses **spaCy** as its primary NLP engine for tokenization and part-of-speech (POS) tagging.

### spaCy Model Management
The system automatically manages the installation of the `en_core_web_sm` model (version 3.8.0). It uses a `FileLock` at `_INSTALL_LOCK_PATH` (a path in the system temp directory) to prevent race conditions during multi-process installations [unstructured/nlp/tokenize.py:23-36, 127](). The installation process uses the `installer` library to handle the pinned spaCy model wheel [unstructured/nlp/tokenize.py:52-57]().

### Core Tokenization Functions
The following functions in `unstructured/nlp/tokenize.py` provide cached wrappers around spaCy:

| Function | spaCy Implementation | Caching |
|----------|----------------------|---------|
| `sent_tokenize(text)` | `doc.sents` via `_tokenize_for_cache` | `lru_cache(maxsize=128)` |
| `word_tokenize(text)` | `[token.text for token in doc]` | `lru_cache(maxsize=128)` |
| `pos_tag(text)` | `[(token.text, token.tag_) for token in doc]` | `lru_cache(maxsize=128)` |

**Note on Truncation:** To avoid spaCy's `ValueError E088` for extremely long strings, the `_process` function truncates input text if it exceeds `nlp.max_length`, attempting to cut at the last whitespace within the budget [unstructured/nlp/tokenize.py:151-167]().

**Sources:** [unstructured/nlp/tokenize.py:151-185]()

---

## Primary Classification Functions

### is_possible_narrative_text()
Determines if a text segment is "narrative" (prose). It applies sequential checks and returns `False` if any disqualify the text [unstructured/partition/text_type.py:27-33]().

| Check | Implementation / Logic |
|-------|------------------------|
| **Empty/Numeric** | Returns `False` if `len(text) == 0` or `text.isnumeric()` [unstructured/partition/text_type.py:58-64]() |
| **English Word** | If `language_checks` is True, requires at least one word from `ENGLISH_WORDS` [unstructured/partition/text_type.py:66-67]() |
| **Cap Ratio** | Disqualified if `exceeds_cap_ratio()` is True (default threshold 0.5) [unstructured/partition/text_type.py:74-76]() |
| **Alpha Ratio** | Disqualified if `under_non_alpha_ratio()` is True (default threshold 0.5) [unstructured/partition/text_type.py:81-82]() |
| **Verb Check** | Requires a verb if `sentence_count < 2` [unstructured/partition/text_type.py:84-86]() |

**Sources:** [unstructured/partition/text_type.py:27-88]()

### is_possible_title()
Identifies text likely to be a title or heading. Titles are generally short and do not end in terminal punctuation if they are all-caps [unstructured/partition/text_type.py:91-98]().

| Check | Implementation / Logic |
|-------|------------------------|
| **Length** | Returns `False` if word count > `title_max_word_length` (default 12) [unstructured/partition/text_type.py:133-134]() |
| **Punctuation** | Returns `False` if `isupper()` and ends in punctuation (via `ENDS_IN_PUNCT_RE`) [unstructured/partition/text_type.py:125-126]() |
| **Salutations** | Returns `False` if text ends with a comma [unstructured/partition/text_type.py:143-144]() |
| **Sentence Count**| Returns `False` if `sentence_count > 1` (using `sentence_min_length` threshold) [unstructured/partition/text_type.py:156-160]() |

**Sources:** [unstructured/partition/text_type.py:91-162]()

---

## Linguistic Analysis Helpers

### POS Tagging and Verb Detection
The `contains_verb()` function uses `pos_tag()` to check for specific Penn Treebank tags: `VB`, `VBG`, `VBD`, `VBN`, `VBP`, `VBZ` [unstructured/partition/text_type.py:22](). If the text is all uppercase, it is lowercased before tagging to improve accuracy [unstructured/partition/text_type.py:183-184]().

### English Word Validation
`contains_english_word()` splits text using `ENGLISH_WORD_SPLIT_RE` (`[\s\-,.!?_\/]+`) and checks if any token exists in the `ENGLISH_WORDS` set [unstructured/partition/text_type.py:23, 190-205](). The `ENGLISH_WORDS` set is derived from `english-words.txt` based on the NLTK corpus [unstructured/nlp/english_words.py:6-17]().

### Statistical Ratios
*   **`exceeds_cap_ratio()`**: Calculates the ratio of capitalized words to total alphabetic tokens. If text is all uppercase, it returns `True` [unstructured/partition/text_type.py:264-299]().
*   **`under_non_alpha_ratio()`**: Calculates the ratio of alphabetic characters to total non-whitespace characters [unstructured/partition/text_type.py:237-261]().

**Sources:** [unstructured/partition/text_type.py:180-299](), [unstructured/nlp/english_words.py:1-18]()

---

## Text Cleaning and Extraction

The library provides robust utilities in `unstructured/cleaners/core.py` and `extract.py` to prepare text for classification.

### Paragraph Grouping and Cleaning
*   **`group_broken_paragraphs()`**: Handles text where line breaks were inserted for visual formatting but do not represent semantic paragraph breaks [unstructured/cleaners/core.py:137-184](). It uses `PARAGRAPH_PATTERN_RE` and `DOUBLE_PARAGRAPH_PATTERN_RE` to distinguish between hard and soft breaks [unstructured/nlp/patterns.py:75-78]().
*   **`clean_ligatures()`**: Replaces common typographic ligatures (e.g., "ﬁ", "ﬂ") with their constituent characters [unstructured/cleaners/core.py:76-104]().
*   **`clean_bullets()`**: Removes unicode bullets from the start of a text segment [unstructured/cleaners/core.py:37-49]().

### Pattern Extraction
Specialized extractors use pre-defined regex patterns:

| Target | Regex Pattern | Function |
|--------|---------------|----------|
| **US Phone** | `US_PHONE_NUMBERS_RE` | `extract_us_phone_number()` [unstructured/cleaners/extract.py:87-101]() |
| **Email** | `EMAIL_ADDRESS_PATTERN` | `extract_email_address()` [unstructured/cleaners/extract.py:61-62]() |
| **IP Address** | `IP_ADDRESS_PATTERN_RE` | `extract_ip_address()` [unstructured/cleaners/extract.py:65-66]() |
| **Mapi ID** | `MAPI_ID_PATTERN` | `extract_mapi_id()` [unstructured/cleaners/extract.py:73-76]() |
| **Date/Time** | `EMAIL_DATETIMETZ_PATTERN` | `extract_datetimetz()` [unstructured/cleaners/extract.py:79-84]() |

**Sources:** [unstructured/cleaners/core.py:37-184](), [unstructured/cleaners/extract.py:61-101](), [unstructured/nlp/patterns.py:1-144]()

---

## Translation and Multilingual Support

The library includes utilities for language detection and translation in `unstructured/cleaners/translate.py`.

**Translation Data Flow**
```mermaid
graph LR
    subgraph "Translation Pipeline"
        IN["Input Text"]
        DET["langdetect.detect()"]
        MT["MarianMTModel<br/>(Helsinki-NLP)"]
        TOK["sent_tokenize()"]
        OUT["Translated Text"]
    end

    IN --> DET
    IN --> TOK
    TOK --> MT
    DET --> MT
    MT --> OUT
```

*   **`translate_text()`**: Uses `langdetect` to identify the source language if not provided, then applies Helsinki-NLP `MarianMT` models for translation to the target language (defaulting to English) [unstructured/cleaners/translate.py:24-72]().
*   **Chunking**: Large text is split using `sent_tokenize` and `chunk_by_attention_window` to fit within the translation model's attention window [unstructured/cleaners/translate.py:66]().

**Sources:** [unstructured/cleaners/translate.py:1-88]()

---

## Pattern Reference Table

The following table maps key regex patterns defined in `unstructured/nlp/patterns.py` to their functional roles in the NLP pipeline.

| Constant Name | Purpose | Sample Pattern |
|---------------|---------|----------------|
| `UNICODE_BULLETS` | List of unicode characters used for list detection | `\u2022`, `\u25cb`, `*`, `-` [unstructured/nlp/patterns.py:29-53]() |
| `NUMBERED_LIST_RE` | Matches "1." or "1)" style lists | `^\d+(\.|\))\s(.+)` [unstructured/nlp/patterns.py:142-143]() |
| `EMAIL_DATETIMETZ_PATTERN`| Matches email header date formats | `[A-Za-z]{3},\s\d{1,2}...` [unstructured/nlp/patterns.py:102-105]() |
| `JSON_PATTERN` | Detects JSON structures in text | `(?s)\{(?=.*:).*?(?:\}|$)...` [unstructured/nlp/patterns.py:127]() |
| `IMAGE_URL_PATTERN` | Detects URLs ending in image extensions | `\.(?:jpg|jpeg|png|gif|bmp|heic)` [unstructured/nlp/patterns.py:133-138]() |
| `IP_ADDRESS_PATTERN_RE` | Matches IPv4 and IPv6 addresses | `25[0-5]...` and `[a-z0-9]{4}::...` [unstructured/nlp/patterns.py:90-94]() |

**Sources:** [unstructured/nlp/patterns.py:1-144]()

---

# Page: Chunking System

# Chunking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/chunking/test_base.py](test_unstructured/chunking/test_base.py)
- [test_unstructured/chunking/test_basic.py](test_unstructured/chunking/test_basic.py)
- [test_unstructured/chunking/test_table_isolation.py](test_unstructured/chunking/test_table_isolation.py)
- [test_unstructured/chunking/test_title.py](test_unstructured/chunking/test_title.py)
- [test_unstructured/common/test_html_table.py](test_unstructured/common/test_html_table.py)
- [unstructured/chunking/__init__.py](unstructured/chunking/__init__.py)
- [unstructured/chunking/base.py](unstructured/chunking/base.py)
- [unstructured/chunking/basic.py](unstructured/chunking/basic.py)
- [unstructured/chunking/dispatch.py](unstructured/chunking/dispatch.py)
- [unstructured/chunking/title.py](unstructured/chunking/title.py)
- [unstructured/common/html_table.py](unstructured/common/html_table.py)

</details>



The Chunking System divides document elements into sized segments suitable for downstream processing, such as LLM embedding and retrieval. The system combines sequential `Element` objects from partitioning into `CompositeElement`, `Table`, or `TableChunk` objects that respect size constraints (character or token counts) and optionally semantic boundaries like titles or page breaks.

## System Architecture

The chunking system operates in four phases:
1.  **Pre-chunking**: Groups elements into `PreChunk` objects respecting size and boundary constraints.
2.  **Combination**: Merges small adjacent pre-chunks (primarily in `by_title`) to reduce fragmentation.
3.  **Chunk formation**: Converts each `PreChunk` into final chunk elements (`CompositeElement` or `Table`).
4.  **Text splitting**: Divides oversized elements by text-splitting with optional overlap.

**Chunking Pipeline: Code Entity Flow**

```mermaid
flowchart TD
    Elements["Element[]"] --> EntryPoints["Entry Points"]
    
    EntryPoints --> chunk_by_title["chunk_by_title()<br/>unstructured/chunking/title.py:23"]
    EntryPoints --> chunk_elements["chunk_elements()<br/>unstructured/chunking/basic.py:24"]
    
    chunk_by_title --> _chunk_by_title["_chunk_by_title()<br/>unstructured/chunking/title.py:119"]
    chunk_elements --> _chunk_elements["_chunk_elements()<br/>unstructured/chunking/basic.py:112"]
    
    _chunk_by_title --> ByTitleOpts["_ByTitleChunkingOptions<br/>boundary_predicates: (is_title, is_on_next_page?)"]
    _chunk_elements --> BasicOpts["_BasicChunkingOptions<br/>boundary_predicates: ()"]
    
    ByTitleOpts --> PreChunkerClass["PreChunker<br/>unstructured/chunking/base.py:243"]
    BasicOpts --> PreChunkerClass
    
    PreChunkerClass --> iter_pre_chunks["PreChunker.iter_pre_chunks()<br/>unstructured/chunking/base.py:246"]
    iter_pre_chunks --> PreChunkBuilderClass["PreChunkBuilder<br/>unstructured/chunking/base.py:318"]
    
    PreChunkBuilderClass --> add_element["add_element()<br/>unstructured/chunking/base.py:350"]
    PreChunkBuilderClass --> will_fit["will_fit()<br/>unstructured/chunking/base.py:371"]
    PreChunkBuilderClass --> flush["flush()<br/>unstructured/chunking/base.py:392"]
    
    flush --> PreChunkObjects["PreChunk[]<br/>unstructured/chunking/base.py:429"]
    
    PreChunkObjects --> PreChunkCombinerClass["PreChunkCombiner<br/>unstructured/chunking/base.py:928"]
    PreChunkCombinerClass --> iter_combined["iter_combined_pre_chunks()<br/>unstructured/chunking/base.py:935"]
    
    iter_combined --> PreChunkCombined["Combined PreChunk[]"]
    
    PreChunkCombined --> PreChunkIterChunks["PreChunk.iter_chunks()<br/>unstructured/chunking/base.py:469"]
    PreChunkIterChunks --> CheckTable{"len(elements)==1<br/>isinstance(Table)?"}
    
    CheckTable -->|"Yes"| TableChunkerClass["_TableChunker<br/>unstructured/chunking/base.py:690"]
    CheckTable -->|"No"| ChunkerClass["_Chunker<br/>unstructured/chunking/base.py:526"]
    
    TableChunkerClass --> TableOut["Table | TableChunk[]"]
    ChunkerClass --> CompOut["CompositeElement[]"]
```

**Entry Points**

| Function | Location | Strategy | Use Case |
| :--- | :--- | :--- | :--- |
| `chunk_by_title()` | [unstructured/chunking/title.py:23-39]() | Semantic boundaries | Documents with section structure (Titles) |
| `chunk_elements()` | [unstructured/chunking/basic.py:24-38]() | Sequential filling | Generic chunking without structural rules |
| `add_chunking_strategy` | [unstructured/chunking/dispatch.py:43-101]() | Decorator | Automated chunking after partitioning |

**Core Classes**

| Class | Location | Responsibility |
| :--- | :--- | :--- |
| `ChunkingOptions` | [unstructured/chunking/base.py:85-147]() | Configuration, validation, and defaults |
| `PreChunker` | [unstructured/chunking/base.py:243-315]() | Orchestrates grouping elements into pre-chunks |
| `PreChunkBuilder` | [unstructured/chunking/base.py:318-422]() | Incremental accumulation of elements for a single pre-chunk |
| `PreChunk` | [unstructured/chunking/base.py:429-519]() | Immutable container for elements destined for one or more chunks |
| `PreChunkCombiner` | [unstructured/chunking/base.py:928-1011]() | Merges adjacent pre-chunks that are under size thresholds |
| `_Chunker` | [unstructured/chunking/base.py:526-688]() | Final conversion of text elements into `CompositeElement` |
| `_TableChunker` | [unstructured/chunking/base.py:690-873]() | Logic for splitting or passing through `Table` elements |
| `_TextSplitter` | [unstructured/chunking/base.py:876-925]() | Splits text on separators when an element exceeds `hard_max` |

Sources:
- [unstructured/chunking/title.py:23-116]()
- [unstructured/chunking/basic.py:24-109]()
- [unstructured/chunking/base.py:85-1011]()
- [unstructured/chunking/dispatch.py:43-143]()

## Core Chunking Process

### 1. Pre-Chunking: Initial Element Grouping

`PreChunker` [unstructured/chunking/base.py:243-315]() iterates through partitioned elements. It uses a `PreChunkBuilder` [unstructured/chunking/base.py:318-422]() to group elements that "belong" together.

**PreChunker.iter_pre_chunks() Algorithm**

```mermaid
flowchart TD
    Elements["Element[]"] --> PreChunkerClass["PreChunker(elements, opts)"]
    PreChunkerClass --> IterMethod["iter_pre_chunks()"]
    IterMethod --> BuilderInit["builder = PreChunkBuilder(opts)"]
    
    BuilderInit --> ForLoop["for element in elements:"]
    ForLoop --> BoundaryCheck{"_is_in_new_semantic_unit()?<br/>unstructured/chunking/base.py:284"}
    
    BoundaryCheck -->|"True"| FlushBuilder["builder.flush()"]
    BoundaryCheck -->|"False"| WillFitCheck{"builder.will_fit(element)?<br/>unstructured/chunking/base.py:371"}
    
    WillFitCheck -->|"False"| FlushBuilder2["builder.flush()"]
    WillFitCheck -->|"True"| AddElement["builder.add_element(element)"]
    
    FlushBuilder --> YieldPreChunk["yield PreChunk"]
    FlushBuilder2 --> YieldPreChunk2["yield PreChunk"]
    
    YieldPreChunk --> AddElement
    YieldPreChunk2 --> AddElement
    
    AddElement --> ForLoop
    
    ForLoop --> EndLoop["end of elements"]
    EndLoop --> FinalFlush["builder.flush()"]
    FinalFlush --> YieldFinal["yield final PreChunk"]
```

**PreChunkBuilder.will_fit() Logic**
Located at [unstructured/chunking/base.py:371-390](), this method determines if an element can be added to the current group:
1.  **Empty Builder**: Always accepts the first element [unstructured/chunking/base.py:373-374]().
2.  **Table Isolation**: If `isolate_table` is enabled, `Table` elements are rejected if the builder is not empty, and non-table elements are rejected if the builder contains a table [unstructured/chunking/base.py:376-381]().
3.  **Soft Max Check**: If the current text length already exceeds `opts.soft_max`, the builder is "full" and rejects the element [unstructured/chunking/base.py:383-384]().
4.  **Hard Max Check**: If adding the element's text (plus separators) would exceed `opts.hard_max`, it is rejected [unstructured/chunking/base.py:388-390]().

**Boundary Predicates**
`ChunkingOptions.boundary_predicates` [unstructured/chunking/base.py:145-152]() returns functions that trigger a flush even if the element would fit:
- `is_title`: Triggers a new chunk when a `Title` element is encountered [unstructured/chunking/base.py:1200-1205]().
- `is_on_next_page()`: Triggers a new chunk when the page number changes, if `multipage_sections` is `False` [unstructured/chunking/base.py:1173-1197]().

Sources:
- [unstructured/chunking/base.py:243-422]()
- [unstructured/chunking/base.py:1173-1205]()
- [test_unstructured/chunking/test_table_isolation.py:35-78]()

### 2. Pre-Chunk Combination

`PreChunkCombiner` [unstructured/chunking/base.py:928-1011]() is used primarily by the `by_title` strategy to mitigate over-chunking caused by frequent titles or small sections.

**PreChunk.can_combine() Logic**
Located at [unstructured/chunking/base.py:447-457](), combination occurs if:
1.  The current pre-chunk's text length is less than `combine_text_under_n_chars`.
2.  The combined length of the current and next pre-chunk does not exceed `hard_max`.
3.  Table isolation rules are respected: a table pre-chunk never combines with a non-table neighbor [unstructured/chunking/base.py:455-457]().

In `chunk_by_title`, `combine_text_under_n_chars` defaults to `max_characters`, meaning chunks are combined whenever they fit [unstructured/chunking/title.py:135-138](). In `chunk_elements` (basic), it defaults to `0`, effectively disabling combination [unstructured/chunking/base.py:108-116]().

Sources:
- [unstructured/chunking/base.py:928-1011]()
- [unstructured/chunking/base.py:447-467]()
- [unstructured/chunking/title.py:102-116]()
- [test_unstructured/chunking/test_table_isolation.py:116-133]()

### 3. Final Chunk Formation

`PreChunk.iter_chunks()` [unstructured/chunking/base.py:469-486]() converts the grouped elements into final chunk objects.

**Dispatch Logic**:
- If the pre-chunk contains exactly one `Table` element (and `isolate_table` is True), it uses `_TableChunker` [unstructured/chunking/base.py:690-873]().
- Otherwise, it uses `_Chunker` [unstructured/chunking/base.py:526-688]() to produce one or more `CompositeElement` objects.

**Metadata Consolidation**:
`_Chunker` consolidates metadata from all elements in the pre-chunk [unstructured/chunking/base.py:569-601]().
- **FIRST**: Uses the value from the first element (e.g., `filename`, `page_number`).
- **LIST_UNIQUE**: Combines unique values (e.g., `languages`).
- **STRING_CONCATENATE**: Joins strings like `text_as_html`.
- **DROP**: Fields like `coordinates` are dropped as they are invalid for combined text [unstructured/chunking/base.py:634-668]().
- **ORIG_ELEMENTS**: If `include_orig_elements` is True, the original elements are stored in the chunk's metadata [unstructured/chunking/base.py:598-601]().

Sources:
- [unstructured/chunking/base.py:469-486]()
- [unstructured/chunking/base.py:526-873]()
- [test_unstructured/chunking/test_basic.py:123-141]()

### 4. Text Splitting with Overlap

When a single element (or a pre-chunk text) exceeds `hard_max`, `_TextSplitter` [unstructured/chunking/base.py:876-925]() divides it.

**Splitting Algorithm**:
1.  It searches for the last occurrence of preferred separators (default: `"\n"`, then `" "`) within the `hard_max` window [unstructured/chunking/base.py:910-918]().
2.  If no separator is found, it performs a hard character split at `hard_max`.
3.  **Overlap**: If `overlap` is specified, the splitter takes a "tail" of the specified length from the end of the first chunk and prefixes it to the next chunk [unstructured/chunking/base.py:923-925]().

Sources:
- [unstructured/chunking/base.py:876-925]()
- [unstructured/chunking/base.py:117-124]()

## Strategies

### Basic Chunking (`chunk_elements`)
Implemented in [unstructured/chunking/basic.py](), this strategy fills chunks sequentially. It does not respect titles or page boundaries as semantic breaks.

### By-Title Chunking (`chunk_by_title`)
Implemented in [unstructured/chunking/title.py](), this strategy starts a new chunk whenever a `Title` element is detected. It is the preferred strategy for structured documents like reports or manuals.

**Key Options for By-Title**:
- `multipage_sections`: If `False`, page breaks force a new chunk [unstructured/chunking/title.py:139-142]().
- `combine_text_under_n_chars`: Mitigates "orphaned" titles by combining them with subsequent text if they are short [unstructured/chunking/title.py:135-138]().

Sources:
- [unstructured/chunking/basic.py:24-109]()
- [unstructured/chunking/title.py:23-167]()

## Table Chunking and Reconstruction

The system provides specialized handling for `Table` elements.

**Table Isolation**:
By default, `isolate_table=True` ensures that `Table` elements are not combined with adjacent `Text` or `Title` elements [unstructured/chunking/base.py:128-133](). This prevents "pollution" of table data with narrative text.

**Table Splitting**:
`_TableChunker` [unstructured/chunking/base.py:690-873]() splits large tables into `TableChunk` elements.
- **Repeat Headers**: If `repeat_table_headers=True`, the header rows of the original table are prepended to every `TableChunk` [unstructured/chunking/base.py:125-127]().
- **HTML Maintenance**: The `text_as_html` metadata is updated for each chunk to contain only the relevant rows plus the repeated headers [unstructured/chunking/base.py:726-735]().

**Reconstruction**:
`reconstruct_table_from_chunks()` [unstructured/chunking/dispatch.py:146-173]() can take a list of elements containing `TableChunk` objects and merge them back into their original `Table` forms based on `table_id` metadata.

Sources:
- [unstructured/chunking/base.py:690-873]()
- [unstructured/chunking/dispatch.py:146-173]()
- [test_unstructured/chunking/test_table_isolation.py:1-198]()
- [unstructured/common/html_table.py:51-147]()

## Configuration and Defaults

The `ChunkingOptions` class [unstructured/chunking/base.py:85-147]() manages all parameters.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `max_characters` | 500 | Hard maximum character length per chunk. |
| `new_after_n_chars` | `max_characters` | Soft maximum. Chunks won't expand beyond this if the next element doesn't fit. |
| `overlap` | 0 | Length of text to overlap between split chunks. |
| `overlap_all` | `False` | If `True`, applies overlap to all chunks, not just those created by splitting. |
| `max_tokens` | `None` | Hard maximum token count (mutually exclusive with `max_characters`). |
| `tokenizer` | `None` | Required if `max_tokens` is used. Supports `tiktoken` models/encodings. |
| `isolate_table` | `True` | Keep tables in their own chunks. |

**Token Counting**:
The `TokenCounter` class [unstructured/chunking/base.py:54-78]() lazily loads `tiktoken` to count tokens for model-specific chunking limits.

Sources:
- [unstructured/chunking/base.py:33-40]()
- [unstructured/chunking/base.py:54-236]()

---

# Page: API Client Integration

# API Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [test_unstructured/partition/html/test_parser.py](test_unstructured/partition/html/test_parser.py)
- [test_unstructured/partition/html/test_partition.py](test_unstructured/partition/html/test_partition.py)
- [test_unstructured/partition/test_api.py](test_unstructured/partition/test_api.py)
- [test_unstructured/partition/test_md.py](test_unstructured/partition/test_md.py)
- [test_unstructured/staging/test_weaviate.py](test_unstructured/staging/test_weaviate.py)
- [test_unstructured/test_safe_http.py](test_unstructured/test_safe_http.py)
- [unstructured/partition/api.py](unstructured/partition/api.py)
- [unstructured/partition/html/parser.py](unstructured/partition/html/parser.py)
- [unstructured/partition/html/partition.py](unstructured/partition/html/partition.py)
- [unstructured/partition/md.py](unstructured/partition/md.py)
- [unstructured/safe_http.py](unstructured/safe_http.py)

</details>



## Purpose and Scope

This page documents the API client integration layer that enables remote document partitioning via the Unstructured REST API. The system provides Python functions for calling hosted or self-hosted API instances, including retry configuration, batch processing, and response deserialization. It also includes safe HTTP fetching mechanisms with SSRF protection for partitioning content directly from URLs.

For information about local partitioning (running partitioners directly within your Python process), see [Core Partitioning System](). For details about specific document format processors, see [Document Format Processors]().

---

## System Overview

The API client integration provides two primary access patterns:

1.  **Python SDK Integration** - `partition_via_api()` and `partition_multiple_via_api()` functions that wrap the `UnstructuredClient` SDK.
2.  **Safe HTTP Fetching** - The `safe_get()` utility used by format-specific partitioners (like `partition_html` and `partition_md`) to securely retrieve remote content while protecting against Server-Side Request Forgery (SSRF).

Both partitioning methods submit documents to the Unstructured API endpoint, which internally runs the same partitioning logic as the local library. The API returns structured JSON that is deserialized into `Element` objects using `elements_from_json()` or `elements_from_dicts()`.

**Sources:** [unstructured/partition/api.py:1-342](), [unstructured/partition/api.py:14-15](), [unstructured/safe_http.py:1-5]()

---

## API Client Architecture

```mermaid
graph TB
    subgraph "User Code"
        USER_CALL["partition_via_api()<br/>or partition_multiple_via_api()"]
    end
    
    subgraph "unstructured/partition/api.py"
        PARAM_VAL["Parameter Validation<br/>exactly_one(filename, file)"]
        FILE_PREP["File Preparation<br/>shared.Files construction"]
        RETRY_CONFIG["get_retries_config()<br/>Retry configuration cascade"]
        SDK_INIT["UnstructuredClient<br/>SDK initialization"]
    end
    
    subgraph "unstructured_client SDK"
        SDK_CLIENT["UnstructuredClient"]
        GENERAL["General.partition()"]
        OPERATIONS["operations.PartitionRequest"]
        SHARED["shared.PartitionParameters"]
        RETRIES["retries.RetryConfig"]
    end
    
    subgraph "API Endpoint"
        API["Unstructured API<br/>https://api.unstructured.io/<br/>or self-hosted"]
        AUTO_PARTITION["partition() orchestrator<br/>(same as local)"]
    end
    
    subgraph "Response Processing"
        RAW_RESP["response.raw_response.text<br/>(JSON string)"]
        DESERIAL["elements_from_json()<br/>or elements_from_dicts()"]
        ELEMENTS["List[Element]<br/>Return to user"]
    end
    
    USER_CALL --> PARAM_VAL
    PARAM_VAL --> FILE_PREP
    FILE_PREP --> RETRY_CONFIG
    RETRY_CONFIG --> SDK_INIT
    SDK_INIT --> SDK_CLIENT
    
    SDK_CLIENT --> OPERATIONS
    SDK_CLIENT --> SHARED
    SDK_CLIENT --> RETRIES
    
    OPERATIONS --> GENERAL
    SHARED --> GENERAL
    RETRIES --> GENERAL
    
    GENERAL --> API
    API --> AUTO_PARTITION
    
    AUTO_PARTITION --> RAW_RESP
    RAW_RESP --> DESERIAL
    DESERIAL --> ELEMENTS
    ELEMENTS --> USER_CALL
```

**API Client Request Flow**

The diagram shows how user calls flow through validation, SDK construction, API invocation, and response deserialization. The SDK handles HTTP transport, authentication, and retry logic, while the API endpoint runs the full partitioning pipeline remotely.

**Sources:** [unstructured/partition/api.py:24-138](), [unstructured/partition/api.py:232-341]()

---

## Single-Document Processing

### partition_via_api Function

The `partition_via_api()` function provides a drop-in replacement for local `partition()` calls, routing the request to a remote API instance:

```python
def partition_via_api(
    filename: Optional[str] = None,
    content_type: Optional[str] = None,
    file: Optional[IO[bytes]] = None,
    file_filename: Optional[str] = None,
    api_url: str = "https://api.unstructured.io/general/v0/general",
    api_key: str = "",
    metadata_filename: Optional[str] = None,
    # ... retry params ...
    **request_kwargs: Any,
) -> list[Element]
```

### Input Modes

The function accepts documents in two mutually exclusive modes:

| Mode | Parameters | Use Case |
|------|-----------|----------|
| **File Path** | `filename: str` | Document on local filesystem |
| **File Object** | `file: IO[bytes]`<br/>`metadata_filename: str` | Pre-opened file or in-memory bytes |

The `exactly_one()` validation ensures only one input mode is provided [unstructured/partition/api.py:79]().

### Response Handling

The API returns JSON that is deserialized into `Element` objects:

```python
if response.status_code == 200:
    return elements_from_json(text=response.raw_response.text)
else:
    raise ValueError(f"Receive unexpected status code {response.status_code} from the API.")
```

The `elements_from_json()` function (from `unstructured.staging.base`) reconstructs the full element hierarchy with metadata [unstructured/partition/api.py:132-137]().

**Sources:** [unstructured/partition/api.py:24-138](), [test_unstructured/partition/test_api.py:37-80]()

---

## Batch Processing

### partition_multiple_via_api Function

The `partition_multiple_via_api()` function processes multiple documents in a single HTTP request:

```python
def partition_multiple_via_api(
    filenames: Optional[list[str]] = None,
    content_types: Optional[list[str]] = None,
    files: Optional[Sequence[IO[bytes]]] = None,
    file_filenames: Optional[list[str]] = None,
    api_url: str = "https://api.unstructured.io/general/v0/general",
    api_key: str = "",
    metadata_filenames: Optional[list[str]] = None,
    **request_kwargs: Any,
) -> list[list[Element]]
```

### Batch Request Construction

The batch function uses `requests.post()` directly (rather than the SDK) to support multipart file uploads. The API returns a list of lists, where each inner list contains elements for one document [unstructured/partition/api.py:327-337]().

### Response Structure Normalization

The API has special handling for single-file batch requests to ensure consistent return types:

```python
# NOTE(robinson) - this check is because if only one filename is passed, the return
# type from the API is a list of objects instead of a list of lists
if not isinstance(response_list[0], list):
    response_list = [response_list]
```

**Sources:** [unstructured/partition/api.py:232-341](), [test_unstructured/partition/test_api.py:324-362]()

---

## Safe HTTP and SSRF Protection

When partitioning content from a URL (e.g., in `partition_html` or `partition_md`), the library uses `safe_get()` to prevent Server-Side Request Forgery (SSRF) attacks.

### Validation Pipeline

```mermaid
graph TD
    subgraph "unstructured/safe_http.py"
        SAFE_GET["safe_get(url)"]
        VAL_URL["_validate_url()"]
        CHECK_SCHEME["Check Scheme<br/>(http/https only)"]
        CHECK_HOST["Check Hostname<br/>(Blocked list/localhost)"]
        DNS_RESOLVE["Fast-fail DNS Check<br/>(socket.getaddrinfo)"]
        CHECK_IP["_is_ip_blocked()<br/>(Private/Internal ranges)"]
        
        subgraph "Connect-Time Protection"
            ADAPTER["_SafeHTTPAdapter"]
            CONN["_SafeHTTPConnection"]
            ATOMIC_CONN["_safe_create_connection()"]
        end
    end

    SAFE_GET --> VAL_URL
    VAL_URL --> CHECK_SCHEME
    CHECK_SCHEME --> CHECK_HOST
    CHECK_HOST --> DNS_RESOLVE
    DNS_RESOLVE --> CHECK_IP
    CHECK_IP --> ADAPTER
    ADAPTER --> CONN
    CONN --> ATOMIC_CONN
    ATOMIC_CONN -->|"Validated IP"| REMOTE_SERVER["Remote Server"]
```

**SSRF Protection Flow**

The system employs multiple layers of defense:
1.  **URL Parsing**: Rejects non-HTTP schemes and out-of-range ports [unstructured/safe_http.py:144-152]().
2.  **Hostname Denylist**: Blocks specific hostnames like `localhost`, `metadata.google.internal`, and `metadata.azure.com` [unstructured/safe_http.py:41-51]().
3.  **IP Range Validation**: `_is_ip_blocked()` checks for private, loopback, link-local, and CGNAT ranges (e.g., `10.0.0.0/8`, `192.168.0.0/16`) [unstructured/safe_http.py:80-111]().
4.  **Atomic Connection**: `_safe_create_connection()` resolves the hostname and validates the IP immediately before connecting to prevent DNS-rebinding attacks [unstructured/safe_http.py:190-201]().

**Sources:** [unstructured/safe_http.py:1-201](), [unstructured/partition/html/partition.py:161-170](), [unstructured/partition/md.py:97-108]()

---

## Retry Configuration

### Retry Configuration Cascade

The `get_retries_config()` function implements a configuration cascade, prioritizing explicit user parameters over SDK defaults or module constants.

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `retries_initial_interval` | 3000 ms | Initial delay before first retry |
| `retries_max_interval` | 720000 ms | Maximum delay between retries |
| `retries_exponent` | 1.5 | Exponential backoff multiplier |
| `retries_max_elapsed_time` | 1800000 ms | Total time budget (30 min) |

If all parameters are `None`, the function returns `None`, allowing the SDK to use its internal defaults [unstructured/partition/api.py:148-152]().

**Sources:** [unstructured/partition/api.py:16-21](), [unstructured/partition/api.py:140-229](), [test_unstructured/partition/test_api.py:227-322]()

---

## Parameter Deprecation Handling

The API client manages the transition from `file_filename` to `metadata_filename` with validation logic that prevents providing both and warns when the legacy parameter is used [unstructured/partition/api.py:81-92]().

```python
if metadata_filename and file_filename:
    raise ValueError(
        "Only one of metadata_filename and file_filename is specified. "
        "metadata_filename is preferred. file_filename is marked for deprecation.",
    )
```

**Sources:** [unstructured/partition/api.py:81-92](), [test_unstructured/partition/test_api.py:82-103]()

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [test_unstructured/benchmarks/__init__.py](test_unstructured/benchmarks/__init__.py)
- [test_unstructured/benchmarks/test_benchmark_standardize_quotes.py](test_unstructured/benchmarks/test_benchmark_standardize_quotes.py)
- [test_unstructured/metrics/test_evaluate.py](test_unstructured/metrics/test_evaluate.py)
- [test_unstructured/metrics/test_table_alignment.py](test_unstructured/metrics/test_table_alignment.py)
- [test_unstructured/metrics/test_table_structure.py](test_unstructured/metrics/test_table_structure.py)
- [test_unstructured/metrics/test_text_extraction.py](test_unstructured/metrics/test_text_extraction.py)
- [test_unstructured_ingest/check-diff-evaluation-metrics.sh](test_unstructured_ingest/check-diff-evaluation-metrics.sh)
- [test_unstructured_ingest/evaluation-ingest-cp.sh](test_unstructured_ingest/evaluation-ingest-cp.sh)
- [test_unstructured_ingest/evaluation-metrics.sh](test_unstructured_ingest/evaluation-metrics.sh)
- [test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv](test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv)
- [test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv](test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv)
- [unstructured/metrics/evaluate.py](unstructured/metrics/evaluate.py)
- [unstructured/metrics/table/__init__.py](unstructured/metrics/table/__init__.py)
- [unstructured/metrics/table/table_alignment.py](unstructured/metrics/table/table_alignment.py)
- [unstructured/metrics/table/table_eval.py](unstructured/metrics/table/table_eval.py)
- [unstructured/metrics/table/table_extraction.py](unstructured/metrics/table/table_extraction.py)
- [unstructured/metrics/text_extraction.py](unstructured/metrics/text_extraction.py)
- [unstructured/metrics/utils.py](unstructured/metrics/utils.py)

</details>



The metrics and evaluation system provides quantitative assessment of document extraction quality. This system enables regression testing and performance tracking by comparing extraction outputs against ground truth datasets.

For detailed information about specific metric calculations, see [Text and Table Metrics](#9.2). For the complete evaluation framework architecture, see [Evaluation Framework](#9.1). For general testing infrastructure, see [Testing Infrastructure](#10).

---

## Purpose and Scope

The evaluation system calculates accuracy metrics for different aspects of document processing:

| Metric Type | Purpose | Key Metrics |
|------------|---------|-------------|
| **Text Extraction** | Character-level text accuracy | CCT accuracy, % missing text |
| **Element Type** | Element classification accuracy | Type frequency matching |
| **Table Structure** | Table detection and content | Detection F1, structure accuracy |
| **Object Detection** | Layout model performance | mAP, precision, recall, F1 |

The system follows a template method pattern where specialized calculators inherit from `BaseMetricsCalculator` and implement metric-specific logic while sharing common orchestration code.

---

## Evaluation Architecture Overview

### System Flow Diagram
The following diagram illustrates the relationship between the core evaluation classes and the CI/CD orchestration scripts.

```mermaid
graph TB
    subgraph "Calculator Hierarchy [evaluate.py]"
        BASE["BaseMetricsCalculator<br/>(Abstract Base)"]
        TEXT["TextExtractionMetricsCalculator"]
        ELEM["ElementTypeMetricsCalculator"]
        TABLE["TableStructureMetricsCalculator"]
        OD_BASE["ObjectDetectionMetricsCalculatorBase"]
        
        BASE --> TEXT
        BASE --> ELEM
        BASE --> TABLE
        BASE --> OD_BASE
    end
    
    subgraph "Input Sources"
        DOCS_DIR["documents_dir/<br/>Extraction outputs"]
        GT_DIR["ground_truths_dir/<br/>Gold standards"]
        S3["S3: utic-dev-tech-fixtures<br/>small-eval-*"]
    end
    
    subgraph "Processing Pipeline"
        DISCOVER["File Discovery<br/>__post_init__()"]
        EXECUTOR["Parallel Processing<br/>ProcessPoolExecutor"]
        PROCESS_DOC["_process_document()<br/>Per-file metrics"]
        GEN_DF["_generate_dataframes()<br/>Aggregate statistics"]
    end
    
    subgraph "CI Orchestration"
        EVAL_SCRIPT["evaluation-metrics.sh"]
        CHECK_DIFF["check-diff-evaluation-metrics.sh"]
        FIXTURES["test_unstructured_ingest/<br/>metrics/"]
    end
    
    S3 --> GT_DIR
    DOCS_DIR --> BASE
    GT_DIR --> BASE
    
    BASE --> DISCOVER
    DISCOVER --> EXECUTOR
    EXECUTOR --> PROCESS_DOC
    PROCESS_DOC --> GEN_DF
    
    EVAL_SCRIPT --> TEXT
    EVAL_SCRIPT --> ELEM
    EVAL_SCRIPT --> TABLE
    
    CHECK_DIFF --> FIXTURES
```
**Sources:** [unstructured/metrics/evaluate.py:64-204](), [test_unstructured_ingest/evaluation-metrics.sh:1-73]()

---

## BaseMetricsCalculator Template Pattern

The `BaseMetricsCalculator` class implements the template method pattern, providing common workflow orchestration while delegating metric-specific logic to subclasses.

### Class Hierarchy

```mermaid
classDiagram
    class BaseMetricsCalculator {
        <<abstract>>
        +documents_dir: Path
        +ground_truths_dir: Path
        -_document_paths: list[Path]
        -_ground_truth_paths: list[Path]
        +calculate(executor, export_dir, visualize_progress, display_agg_df)
        #_process_document(doc)* 
        #_generate_dataframes(rows)*
    }
    
    class TextExtractionMetricsCalculator {
        +default_tsv_name: "all-docs-cct.tsv"
        +_process_document(doc)
        +_get_ccts(doc)
    }
    
    class TableStructureMetricsCalculator {
        +default_tsv_name: "all-docs-table-structure-accuracy.tsv"
        +_process_document(doc)
    }
    
    BaseMetricsCalculator <|-- TextExtractionMetricsCalculator
    BaseMetricsCalculator <|-- TableStructureMetricsCalculator
    BaseMetricsCalculator <|-- ElementTypeMetricsCalculator
    BaseMetricsCalculator <|-- ObjectDetectionMetricsCalculatorBase
```
**Sources:** [unstructured/metrics/evaluate.py:64-204]()

### Workflow Execution
The `calculate()` method orchestrates the complete evaluation workflow:
1. **File Discovery** [unstructured/metrics/evaluate.py:75-90](): `__post_init__()` discovers all files in `documents_dir` and `ground_truths_dir`.
2. **Parallel Processing** [unstructured/metrics/evaluate.py:173-190](): `_process_all_documents()` uses `ProcessPoolExecutor` to process files in parallel.
3. **Safe Execution** [unstructured/metrics/evaluate.py:192-199](): `_try_process_document()` wraps per-document processing with error handling.
4. **Export** [unstructured/metrics/evaluate.py:153-158](): Results are written to TSV files using `_write_to_file()`.

---

## Specialized Metric Calculators

### TextExtractionMetricsCalculator
Evaluates character-level text extraction accuracy by comparing extracted text against ground truth using edit distance algorithms.

*   **Key Metrics**: `cct-accuracy` (Levenshtein based) and `cct-%missing` (Bag-of-words based).
*   **Logic**: Uses `calculate_accuracy` [unstructured/metrics/text_extraction.py:57-66]() and `calculate_percent_missing_text` [unstructured/metrics/text_extraction.py:160-170]().

For algorithm details, see [Text and Table Metrics](#9.2).

### ElementTypeMetricsCalculator
Evaluates element type classification accuracy by comparing the frequency distribution of element types.

*   **Key Metric**: `element-type-accuracy`.
*   **Logic**: Uses `get_element_type_frequency` and `calculate_element_type_percent_match` [unstructured/metrics/evaluate.py:19-22]().

### TableStructureMetricsCalculator
Evaluates table extraction quality across detection, structure, and content dimensions using the `TableEvalProcessor`.

*   **Key Metrics**: `table_level_acc`, `table_detection_f1`, and `composite_structure_acc` [unstructured/metrics/table/table_eval.py:40-61]().
*   **Logic**: Leverages `TableAlignment` [unstructured/metrics/table/table_alignment.py:9-11]() to match predicted tables to ground truth before calculating cell-level metrics.

---

## CI/CD Integration

The evaluation system integrates into CI/CD through shell scripts that orchestrate metric calculation and fixture comparison.

### evaluation-metrics.sh
Main orchestration script that downloads gold standards and runs metric calculations [test_unstructured_ingest/evaluation-metrics.sh:1-73](). It maps user inputs to specific `evaluate.py` commands like `measure-text-extraction-accuracy-command` [test_unstructured_ingest/evaluation-metrics.sh:15-24]().

### check-diff-evaluation-metrics.sh
Compares newly computed metrics against checked-in fixtures [test_unstructured_ingest/check-diff-evaluation-metrics.sh:1-75]().
*   If `OVERWRITE_FIXTURES` is set to `true`, it updates the checked-in TSV files in `test_unstructured_ingest/metrics/` [test_unstructured_ingest/check-diff-evaluation-metrics.sh:46-55]().
*   Otherwise, it performs a `diff` and fails the build if regressions are detected [test_unstructured_ingest/check-diff-evaluation-metrics.sh:56-74]().

---

## Utility Functions

The `unstructured/metrics/utils.py` module provides statistical aggregation and data preparation functions:
*   **Statistical Aggregation**: `_mean`, `_stdev`, and `_pstdev` for summarizing results across a corpus [unstructured/metrics/utils.py:178-217]().
*   **Data Prep**: `_prepare_output_cct` converts JSON or TXT files into a standardized string for text comparison [unstructured/metrics/utils.py:16-34]().
*   **Grouping**: `get_mean_grouping` allows for aggregating results by metadata fields like `doctype` or `connector` [unstructured/metrics/evaluate.py:509-536]().

**Sources:** [unstructured/metrics/utils.py:1-247](), [unstructured/metrics/evaluate.py:509-595]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/fake-email.txt](example-docs/fake-email.txt)
- [example-docs/simple.pptx](example-docs/simple.pptx)
- [scripts/performance/quick_partition_bench.py](scripts/performance/quick_partition_bench.py)
- [test_unstructured/file_utils/test_model.py](test_unstructured/file_utils/test_model.py)
- [test_unstructured/metrics/test_element_type.py](test_unstructured/metrics/test_element_type.py)
- [test_unstructured/metrics/test_evaluate.py](test_unstructured/metrics/test_evaluate.py)
- [test_unstructured_ingest/check-diff-evaluation-metrics.sh](test_unstructured_ingest/check-diff-evaluation-metrics.sh)
- [test_unstructured_ingest/evaluation-ingest-cp.sh](test_unstructured_ingest/evaluation-ingest-cp.sh)
- [test_unstructured_ingest/evaluation-metrics.sh](test_unstructured_ingest/evaluation-metrics.sh)
- [test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv](test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv)
- [test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv](test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv)
- [unstructured/file_utils/model.py](unstructured/file_utils/model.py)
- [unstructured/metrics/element_type.py](unstructured/metrics/element_type.py)
- [unstructured/metrics/evaluate.py](unstructured/metrics/evaluate.py)
- [unstructured/metrics/table_structure.py](unstructured/metrics/table_structure.py)
- [unstructured/metrics/utils.py](unstructured/metrics/utils.py)

</details>



## Purpose and Scope

The Evaluation Framework provides a comprehensive system for assessing the quality of document processing outputs across multiple dimensions including text extraction accuracy, element type classification, table structure preservation, and object detection performance. This framework enables quantitative regression testing by comparing processing outputs against gold-standard ground truth data and generating statistical metrics.

For information about the specific metric calculation algorithms (text accuracy, table alignment, object detection), see **9.2 Text and Table Metrics**. For information about the testing infrastructure that uses these metrics, see **10.2 Ingest Test Orchestration**.

## Architecture Overview

The evaluation framework is built on a template method pattern where `BaseMetricsCalculator` defines the common workflow and specialized calculators implement domain-specific metric computation logic.

### Framework Component Hierarchy

```mermaid
graph TB
    subgraph "Core Framework [unstructured/metrics/evaluate.py]"
        BASE["BaseMetricsCalculator<br/>(Abstract Base Class)"]
        CALCULATE["calculate()<br/>Main orchestration"]
        PROCESS_ALL["_process_all_documents()<br/>Parallel execution"]
        PROCESS_DOC["_process_document()<br/>Per-document metrics"]
        GEN_DF["_generate_dataframes()<br/>Aggregation"]
    end
    
    subgraph "Specialized Calculators [unstructured/metrics/evaluate.py]"
        TEXT_CALC["TextExtractionMetricsCalculator<br/>CCT accuracy + % missing"]
        ELEM_CALC["ElementTypeMetricsCalculator<br/>Type frequency matching"]
        TABLE_CALC["TableStructureMetricsCalculator<br/>Table detection + structure"]
        OD_AGG["ObjectDetectionAggregatedMetricsCalculator<br/>Overall OD metrics"]
        OD_CLASS["ObjectDetectionPerClassMetricsCalculator<br/>Per-class OD metrics"]
    end
    
    subgraph "Processors"
        TABLE_PROC["TableEvalProcessor<br/>unstructured/metrics/table/table_eval.py"]
        OD_PROC["ObjectDetectionEvalProcessor<br/>unstructured/metrics/object_detection.py"]
    end
    
    subgraph "Output [unstructured/metrics/utils.py]"
        PER_DOC_TSV["all-docs-*.tsv<br/>Per-document metrics"]
        AGG_TSV["aggregate-*.tsv<br/>Mean/StdDev/Count"]
        GROUPED_TSV["all-doctype-agg-*.tsv<br/>Grouped by metadata"]
    end
    
    BASE --> CALCULATE
    CALCULATE --> PROCESS_ALL
    PROCESS_ALL --> PROCESS_DOC
    PROCESS_DOC --> GEN_DF
    GEN_DF --> PER_DOC_TSV
    GEN_DF --> AGG_TSV
    
    BASE -.implements.-> TEXT_CALC
    BASE -.implements.-> ELEM_CALC
    BASE -.implements.-> TABLE_CALC
    BASE -.implements.-> OD_AGG
    BASE -.implements.-> OD_CLASS
    
    TABLE_CALC --> TABLE_PROC
    OD_AGG --> OD_PROC
    OD_CLASS --> OD_PROC
    
    TEXT_CALC --> GROUPED_TSV
    ELEM_CALC --> GROUPED_TSV
```

**Sources:** [unstructured/metrics/evaluate.py:65-109](), [unstructured/metrics/evaluate.py:207-215](), [unstructured/metrics/evaluate.py:341-351](), [unstructured/metrics/evaluate.py:448-456](), [unstructured/metrics/evaluate.py:664-672](), [unstructured/metrics/evaluate.py:777-785]()

## BaseMetricsCalculator Template Pattern

The `BaseMetricsCalculator` abstract base class implements the template method pattern, defining a standard workflow that all metric calculators follow.

### Orchestration Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Calculator as BaseMetricsCalculator
    participant Executor as ProcessPoolExecutor
    participant Storage as File System
    
    Client->>Calculator: __post_init__()
    Calculator->>Storage: Discover files in documents_dir
    Calculator->>Storage: Discover files in ground_truths_dir
    Calculator-->>Client: Ready
    
    Client->>Calculator: calculate(executor, export_dir)
    Calculator->>Executor: Create executor pool (default_executor)
    
    loop For each document in _document_paths
        Executor->>Calculator: _try_process_document(doc)
        Calculator->>Calculator: _process_document(doc)
        Note over Calculator: Subclass-specific logic
        Calculator-->>Executor: [filename, doctype, connector, metrics...]
    end
    
    Executor-->>Calculator: List of rows
    Calculator->>Calculator: _generate_dataframes(rows)
    Note over Calculator: Create per-doc and aggregated DataFrames
    
    Calculator->>Storage: _write_to_file(all-docs-*.tsv)
    Calculator->>Storage: _write_to_file(aggregate-*.tsv)
    Calculator-->>Client: DataFrame (per-document metrics)
```

### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__post_init__()` | Auto-discover files in provided directories via `Path.glob("*")` | Concrete [unstructured/metrics/evaluate.py:75-90]() |
| `calculate()` | Main orchestration: parallel processing and output generation | Concrete [unstructured/metrics/evaluate.py:125-160]() |
| `_process_all_documents()` | Triggers parallel execution using `executor.map` | Concrete [unstructured/metrics/evaluate.py:173-190]() |
| `_try_process_document()` | Safe wrapper with error handling for single document processing | Concrete [unstructured/metrics/evaluate.py:192-199]() |
| `_process_document()` | Extract metrics for a single document | **Abstract** [unstructured/metrics/evaluate.py:201-203]() |
| `_generate_dataframes()` | Convert rows to per-doc and aggregated DataFrames | **Abstract** [unstructured/metrics/evaluate.py:102-109]() |
| `default_tsv_name` | Property: filename for per-document TSV | **Abstract** [unstructured/metrics/evaluate.py:92-95]() |
| `default_agg_tsv_name` | Property: filename for aggregated TSV | **Abstract** [unstructured/metrics/evaluate.py:97-100]() |

**Sources:** [unstructured/metrics/evaluate.py:65-203]()

## Specialized Metric Calculators

### TextExtractionMetricsCalculator

Evaluates text extraction quality by comparing processed outputs against ground truth text using edit distance and bag-of-words similarity.

**Key Features:**
- Supports both JSON and TXT input formats via `_prepare_output_cct` [unstructured/metrics/utils.py:16-34]().
- Calculates CCT (Corpus-level Content-based Text) accuracy using `calculate_accuracy` [unstructured/metrics/evaluate.py:388-390]().
- Computes percentage of missing text via `calculate_percent_missing_text` [unstructured/metrics/evaluate.py:392-394]().
- Performance optimization: skips accuracy calculation if file sizes differ significantly [unstructured/metrics/evaluate.py:398-400]().

**Sources:** [unstructured/metrics/evaluate.py:340-444]()

### ElementTypeMetricsCalculator

Evaluates element type classification accuracy by comparing the frequency distribution of element types.

**Key Features:**
- Uses `get_element_type_frequency` to map `(type, category_depth)` to counts [unstructured/metrics/element_type.py:18-40]().
- Calculates match percentage using `calculate_element_type_percent_match` [unstructured/metrics/element_type.py:43-93]().
- Supports weighted depth matching (correct type but different depth) [unstructured/metrics/element_type.py:91]().

**Sources:** [unstructured/metrics/evaluate.py:447-506](), [unstructured/metrics/element_type.py:1-109]()

### TableStructureMetricsCalculator

Evaluates table detection and structure extraction accuracy using the `TableEvalProcessor`.

**Key Features:**
- Table detection metrics: precision, recall, F1 [unstructured/metrics/evaluate.py:255-257]().
- Table-level accuracy: content similarity of matched tables [unstructured/metrics/evaluate.py:254]().
- Composite structure accuracy combining index and content metrics [unstructured/metrics/evaluate.py:258]().
- Helper `image_or_pdf_to_dataframe` facilitates isolated evaluation of the table transformer model [unstructured/metrics/table_structure.py:12-29]().

**Sources:** [unstructured/metrics/evaluate.py:206-337](), [unstructured/metrics/table_structure.py:1-49]()

### Object Detection Metric Calculators

Calculators for assessing layout detection performance using the `ObjectDetectionEvalProcessor`.

| Calculator | Purpose |
|------------|---------|
| `ObjectDetectionAggregatedMetricsCalculator` | Class-aggregated metrics (mAP, Precision, Recall, F1) [unstructured/metrics/evaluate.py:663-774](). |
| `ObjectDetectionPerClassMetricsCalculator` | Per-class breakdown of detection performance [unstructured/metrics/evaluate.py:777-898](). |

## Output and Aggregation

### Output Files

Calculators generate TSV files using `_write_to_file` [unstructured/metrics/utils.py:101-122]().

1.  **Per-Document TSV**: Metrics for every file processed (e.g., `all-docs-cct.tsv`).
2.  **Aggregated TSV**: Statistical summary including `average`, `sample_sd`, `population_sd`, and `count` [unstructured/metrics/evaluate.py:53-60]().

### Grouping and Statistics

The framework provides `get_mean_grouping` to aggregate results by metadata like `doctype` or `connector` [unstructured/metrics/evaluate.py:509-595]().

**Statistical Helpers:**
- `_mean`: Average calculation [unstructured/metrics/utils.py:178-191]().
- `_stdev`: Sample standard deviation [unstructured/metrics/utils.py:193-207]().
- `_pstdev`: Population standard deviation [unstructured/metrics/utils.py:209-225]().
- `_count`: Count of non-null values [unstructured/metrics/utils.py:227-229]().

## Development and CI Integration

The evaluation framework is used in ingest tests to prevent quality regressions.

### CI Workflow Integration

```mermaid
graph TB
    subgraph "Ingest Orchestration"
        EVAL_SH["test_unstructured_ingest/evaluation-metrics.sh"]
        CHECK_SH["test_unstructured_ingest/check-diff-evaluation-metrics.sh"]
    end
    
    subgraph "Python Execution"
        INGEST_EVAL["unstructured/ingest/evaluate.py"]
        METRICS_EVAL["unstructured/metrics/evaluate.py"]
    end
    
    subgraph "Data Sources"
        S3["S3: utic-dev-tech-fixtures"]
    end
    
    EVAL_SH -- "1. Download GT" --> S3
    EVAL_SH -- "2. Run" --> INGEST_EVAL
    INGEST_EVAL -- "3. Calculate" --> METRICS_EVAL
    EVAL_SH -- "4. Verify" --> CHECK_SH
```

**Key Scripts:**
- `evaluation-metrics.sh`: Orchestrates the evaluation by downloading ground truths from S3 and calling the evaluation script [test_unstructured_ingest/evaluation-metrics.sh:1-73]().
- `check-diff-evaluation-metrics.sh`: Compares the latest run in `metrics-tmp/` against checked-in fixtures in `metrics/`. If `OVERWRITE_FIXTURES=true`, it updates the fixtures [test_unstructured_ingest/check-diff-evaluation-metrics.sh:1-75]().

**Sources:** [test_unstructured_ingest/evaluation-metrics.sh:1-73](), [test_unstructured_ingest/check-diff-evaluation-metrics.sh:1-75](), [unstructured/metrics/utils.py:1-229]()

---

# Page: Text and Table Metrics

# Text and Table Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [test_unstructured/benchmarks/__init__.py](test_unstructured/benchmarks/__init__.py)
- [test_unstructured/benchmarks/test_benchmark_standardize_quotes.py](test_unstructured/benchmarks/test_benchmark_standardize_quotes.py)
- [test_unstructured/metrics/test_table_alignment.py](test_unstructured/metrics/test_table_alignment.py)
- [test_unstructured/metrics/test_table_structure.py](test_unstructured/metrics/test_table_structure.py)
- [test_unstructured/metrics/test_text_extraction.py](test_unstructured/metrics/test_text_extraction.py)
- [unstructured/metrics/table/__init__.py](unstructured/metrics/table/__init__.py)
- [unstructured/metrics/table/table_alignment.py](unstructured/metrics/table/table_alignment.py)
- [unstructured/metrics/table/table_eval.py](unstructured/metrics/table/table_eval.py)
- [unstructured/metrics/table/table_extraction.py](unstructured/metrics/table/table_extraction.py)
- [unstructured/metrics/text_extraction.py](unstructured/metrics/text_extraction.py)

</details>



This page documents the metrics and algorithms used to evaluate the accuracy of text extraction and table structure extraction. These metrics form the foundation of the quality control system described in [9.1 Evaluation Framework]().

## Overview

The metrics system consists of two primary domains:

1.  **Text Extraction Metrics**: Measure the accuracy and completeness of extracted text using edit distance and bag-of-words comparison.
2.  **Table Structure Metrics**: Evaluate table detection accuracy and structural alignment at both table-level and cell-level granularity using the Deckerd format.

Both metric systems support comparison between predicted output and ground truth data, with results aggregated across documents in the evaluation framework.

## Text Extraction Metrics

### Edit Distance Calculation

The core text accuracy metric uses Levenshtein edit distance to quantify similarity between extracted text and source text.

**Title: Text Similarity Data Flow**
```mermaid
graph TB
    subgraph "Edit Distance Pipeline"
        Input1["output_text<br/>(extracted)"]
        Input2["source_text<br/>(ground truth)"]
        
        Prep1["prepare_str()"]
        Prep2["prepare_str()"]
        
        Input1 --> Prep1
        Input2 --> Prep2
        
        Standardize1["standardize_quotes()"]
        Standardize2["standardize_quotes()"]
        
        Prep1 --> Standardize1
        Prep2 --> Standardize2
        
        LevenshteinCalc["Levenshtein.distance()<br/>from rapidfuzz"]
        
        Standardize1 --> LevenshteinCalc
        Standardize2 --> LevenshteinCalc
        
        LevenshteinCalc --> Normalize["Normalize by source length<br/>distance / max(len(source), 1)"]
        
        Normalize --> ReturnType{return_as}
        
        ReturnType -->|"score"| Score["Return 1 - normalized_distance<br/>(similarity score 0-1)"]
        ReturnType -->|"distance"| Distance["Return raw distance<br/>(number of operations)"]
    end
    
    subgraph "Configuration"
        Weights["weights: Tuple[int, int, int]<br/>default=(2, 1, 1)<br/>(insertion, deletion, substitution)"]
        WhitespaceOpt["standardize_whitespaces: bool<br/>default=True"]
        
        Weights -.-> LevenshteinCalc
        WhitespaceOpt -.-> Prep1
        WhitespaceOpt -.-> Prep2
    end
```
Sources: [unstructured/metrics/text_extraction.py:69-120]()

The `calculate_edit_distance` function accepts the following parameters:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `output` | `Optional[str]` | - | Text extracted by partitioner |
| `source` | `Optional[str]` | - | Ground truth reference text |
| `weights` | `Tuple[int, int, int]` | `(2, 1, 1)` | Costs for insertion, deletion, substitution |
| `return_as` | `str` | `"distance"` | Return type: `"distance"` or `"score"` |
| `standardize_whitespaces` | `bool` | `True` | Collapse whitespace sequences |

**Implementation Details:**
*   **Quote Standardization**: The system handles over 30 Unicode quote variants (defined in `_DOUBLE_QUOTE_CODEPOINTS` and `_SINGLE_QUOTE_CODEPOINTS`) and maps them to standard ASCII `"` and `'` using a translation table [unstructured/metrics/text_extraction.py:7-54]().
*   **Normalization**: The raw distance is divided by the length of the source string (bounded at 1.0 to avoid division by zero) to produce a percentage [unstructured/metrics/text_extraction.py:114-115]().
*   **Convenience Wrapper**: `calculate_accuracy` is a wrapper that calls `calculate_edit_distance` with `return_as="score"` [unstructured/metrics/text_extraction.py:57-66]().

Sources: [unstructured/metrics/text_extraction.py:7-120]()

### Bag of Words and Missing Text Calculation

The bag-of-words approach measures text completeness by comparing word frequency distributions.

**Title: Bag of Words (BOW) Generation Logic**
```mermaid
graph TB
    subgraph "bag_of_words()"
        InputText["input text"]
        
        Lower["Convert to lowercase"]
        InputText --> Lower
        
        RemovePunct["remove_sentence_punctuation()<br/>Preserve hyphens and apostrophes"]
        Lower --> RemovePunct
        
        CleanBullets["clean_bullets()"]
        RemovePunct --> CleanBullets
        
        Split["Split on whitespace"]
        CleanBullets --> Split
        
        Filter["Filter and count:<br/>- Keep words len > 1<br/>- Keep single alphanumeric chars<br/>- Skip invalid character sequences"]
        Split --> Filter
        
        BOW["Dict[str, int]<br/>word -> frequency"]
        Filter --> BOW
    end
```
Sources: [unstructured/metrics/text_extraction.py:123-157]()

The `bag_of_words` function processes "clean, concatenated text" (CCT) by:
1.  Lowercasing and removing sentence punctuation while preserving `"-"` and `"'"` within words [unstructured/metrics/text_extraction.py:133]().
2.  Splitting text and iterating through tokens.
3.  Detecting and joining single-character tokens that may represent a word broken by spaces (e.g., "p i z z a") [unstructured/metrics/text_extraction.py:144-150]().

The `calculate_percent_missing_text` function uses these BOWs to determine the fraction of the ground truth missing from the output. If a word appears 3 times in source but only 1 time in output, 2 instances are marked missing [unstructured/metrics/text_extraction.py:160-174]().

Sources: [unstructured/metrics/text_extraction.py:123-174]()

## Table Structure Metrics

### Table Format Conversions

The metrics system uses a standardized "Deckerd" format as an intermediate representation for table cells.

**Title: Table Format Transformation Pipeline**
```mermaid
graph TB
    subgraph "Deckerd Representation"
        DeckerdCell["Deckerd Cell:<br/>{<br/>  x: col_index,<br/>  y: row_index,<br/>  w: colspan,<br/>  h: rowspan,<br/>  content: text<br/>}"]
    end
    
    subgraph "Conversion Functions"
        HTML["HTML Table String"] -->|"html_table_to_deckerd()"| DeckerdCell
        DeckerdCell -->|"deckerd_table_to_html()"| HTML
        
        DeckerdCell -->|"_convert_table_from_deckerd()"| FlatCell["Flat Cell Format:<br/>{row_index, col_index, content}"]
    end
    
    subgraph "Alignment Logic"
        FlatCell -->|"_sort_table_cells()"| SortedCells["Sorted by (row, col)"]
    end
```
Sources: [unstructured/metrics/table/table_extraction.py:41-140]()

#### Key Extraction Functions:
*   `html_table_to_deckerd`: Parses HTML via `BeautifulSoup`, extracts `colspan` and `rowspan`, and uses `_move_cells_for_spanned_cells` to adjust cell coordinates based on spans [unstructured/metrics/table/table_extraction.py:41-67]().
*   `_move_cells_for_spanned_cells`: Adjusts the `x` coordinate of cells to the right if a cell above or to the left spans multiple columns/rows [unstructured/metrics/table/table_extraction.py:15-38]().
*   `extract_and_convert_tables_from_prediction`: A high-level entry point that extracts cells from either `text_as_html` or `table_as_cells` metadata fields, with built-in fallback logic if the primary source is empty [unstructured/metrics/table/table_extraction.py:170-205]().

Sources: [unstructured/metrics/table/table_extraction.py:15-205]()

### Table Evaluation and Alignment

The `TableEvalProcessor` orchestrates the comparison between predicted tables and ground truth.

#### Table Detection Metrics
The system calculates standard detection metrics via `calculate_table_detection_metrics`:
*   **Recall**: `true_positive / ground_truth_count`
*   **Precision**: `true_positive / predicted_count`
*   **F1 Score**: Harmonic mean of Precision and Recall.
*   **Table Level Accuracy**: Uses `difflib.SequenceMatcher` ratio on the concatenated text of matched tables [unstructured/metrics/table/table_eval.py:63-81](), [unstructured/metrics/table/table_eval.py:98-131]().

#### Table Alignment Algorithms
The `TableAlignment` class implements cell-level matching:

1.  **Table-Level Alignment**: Uses `difflib.get_close_matches` on concatenated table text to find the best match in ground truth for each predicted table [unstructured/metrics/table/table_alignment.py:27-49]().
2.  **Element-Level Alignment**:
    *   Matches individual cells by text content using `difflib.get_close_matches` with a configurable `cutoff` (default 0.8) [unstructured/metrics/table/table_alignment.py:114-119]().
    *   Handles duplicate cell content by tracking `used_indices` [unstructured/metrics/table/table_alignment.py:126-141]().
    *   Computes `col_index_acc` and `row_index_acc` based on whether the matched cells share the same coordinates [unstructured/metrics/table/table_alignment.py:150-161]().
    *   Calculates content accuracy using `compare_contents_as_df` to compute token ratios [unstructured/metrics/table/table_alignment.py:95-100]().

Sources: [unstructured/metrics/table/table_eval.py:39-131](), [unstructured/metrics/table/table_alignment.py:27-161]()

### Composite Metrics
The `TableEvaluation` dataclass computes a `composite_structure_acc` which averages the column index accuracy, row index accuracy, and the average of column/row content accuracies [unstructured/metrics/table/table_eval.py:39-60]().

Sources: [unstructured/metrics/table/table_eval.py:39-60]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chroma-test-helpers/create-and-check-chroma.sh](scripts/chroma-test-helpers/create-and-check-chroma.sh)
- [test_unstructured/unit_utils.py](test_unstructured/unit_utils.py)
- [test_unstructured_ingest/check-diff-expected-output.sh](test_unstructured_ingest/check-diff-expected-output.sh)
- [test_unstructured_ingest/check-num-dirs-output.sh](test_unstructured_ingest/check-num-dirs-output.sh)
- [test_unstructured_ingest/check-num-files-expected-output.sh](test_unstructured_ingest/check-num-files-expected-output.sh)
- [test_unstructured_ingest/check-num-files-output.sh](test_unstructured_ingest/check-num-files-output.sh)
- [test_unstructured_ingest/src/mongodb.sh](test_unstructured_ingest/src/mongodb.sh)
- [test_unstructured_ingest/test-ingest-dest.sh](test_unstructured_ingest/test-ingest-dest.sh)
- [test_unstructured_ingest/test-ingest-src.sh](test_unstructured_ingest/test-ingest-src.sh)

</details>



## Purpose and Scope

This document describes the comprehensive testing infrastructure used to validate document partitioning accuracy, ingestion pipelines, and connector functionality in the `unstructured` repository. The testing system ensures quality control through fixture-based regression testing, parallel execution, and automated evaluation metrics.

For information about the evaluation metrics calculations themselves, see [Metrics and Evaluation](#9). For details on CI/CD workflows and build infrastructure, see [Build System and CI/CD](#11.2).

---

## Test Organization and Structure

The testing infrastructure is organized into three primary test suites with distinct purposes:

**Source Connector Tests** validate document ingestion from various sources (S3, Azure, local files, etc.) and verify that partitioned output matches expected fixtures.

**Destination Connector Tests** validate writing processed documents to various destinations (MongoDB, Elasticsearch, vector databases, etc.).

**Evaluation Metrics Tests** calculate quantitative quality metrics (text extraction accuracy, element type detection, table structure) against ground truth datasets.

### Directory Structure

```mermaid
graph TB
    TestRoot["test_unstructured_ingest/"]
    
    TestRoot --> SrcScripts["src/<br/>Source test scripts"]
    TestRoot --> DestScripts["dest/<br/>Destination test scripts"]
    TestRoot --> ExpectedJSON["expected-structured-output/<br/>JSON fixtures"]
    TestRoot --> ExpectedText["expected-text-output/<br/>Text fixtures"]
    TestRoot --> WorkDir["workdir/<br/>Processing artifacts"]
    TestRoot --> Download["download/<br/>Downloaded source files"]
    TestRoot --> Output["structured-output/<br/>Test output"]
    
    SrcScripts --> LocalSH["local.sh"]
    SrcScripts --> AzureSH["azure.sh"]
    SrcScripts --> S3SH["s3-minio.sh"]
    
    DestScripts --> MongoSH["mongodb.sh"]
    DestScripts --> ElasticSH["elasticsearch.sh"]
    
    ExpectedJSON --> LocalFixtures["local/<br/>layout-parser-paper.pdf.json"]
    ExpectedText --> TextFixtures["local/<br/>layout-parser-paper.pdf.txt"]
    
    style TestRoot stroke-dasharray: 5 5
    style ExpectedJSON stroke-dasharray: 5 5
    style ExpectedText stroke-dasharray: 5 5
```

**Sources:**
- [test_unstructured_ingest/test-ingest-src.sh:1-91]()
- [test_unstructured_ingest/test-ingest-dest.sh:1-92]()

---

## Fixture Management System

Test fixtures are pre-generated expected outputs stored in version control. The system uses these to detect regressions by comparing current run results against "known good" outputs.

### Comparison and Validation Logic

The `check-diff-expected-output.sh` script serves as the primary validator for ingestion tests. It handles both direct JSON comparison and fallback text-based comparison.

| Component | Description |
|-----------|-------------|
| `OVERWRITE_FIXTURES` | Env var that, when not "false", causes the script to copy current outputs into the `expected-structured-output` directory [test_unstructured_ingest/check-diff-expected-output.sh:4-5](). |
| `json-to-clean-text-folder.sh` | Converts JSON output to plain text for a more stable comparison when minor JSON structure changes occur [test_unstructured_ingest/check-diff-expected-output.sh:49-50](). |
| `diffstat` | Used to provide a summary of changes if differences are detected [test_unstructured_ingest/check-diff-expected-output.sh:54](). |

### Output Verification Helpers

The infrastructure includes specialized scripts to verify the integrity of the output directory structure:
- **`check-num-files-output.sh`**: Validates the count of files created matches the expected integer [test_unstructured_ingest/check-num-files-output.sh:3-7]().
- **`check-num-dirs-output.sh`**: Ensures the directory hierarchy matches the expected count [test_unstructured_ingest/check-num-dirs-output.sh:3-7]().
- **`check-num-files-expected-output.sh`**: Sanity check for the fixtures themselves, ensuring they aren't empty or truncated [test_unstructured_ingest/check-num-files-expected-output.sh:3-8]().

**Sources:**
- [test_unstructured_ingest/check-diff-expected-output.sh:1-69]()
- [test_unstructured_ingest/check-num-files-output.sh:1-24]()
- [test_unstructured_ingest/check-num-dirs-output.sh:1-28]()
- [test_unstructured_ingest/check-num-files-expected-output.sh:1-31]()

---

## Test Orchestration Scripts

### Source Orchestration: test-ingest-src.sh

The `test-ingest-src.sh` script automates the execution of the entire source connector suite. It includes logic to handle environment-specific skips and logging.

```mermaid
graph TD
    subgraph "Orchestration Logic (test-ingest-src.sh)"
        Start["Start Loop"] --> RunScript["./test_unstructured_ingest/src/$test"]
        RunScript --> RC8{"rc == 8?"}
        RC8 -- "Yes (Missing Env)" --> LogSkip["Log to skipped-files.txt"]
        RC8 -- "No" --> CheckIgnore{"In tests_to_ignore?"}
        CheckIgnore -- "Yes" --> Continue["Continue Loop"]
        CheckIgnore -- "No" --> FailCheck{"rc != 0?"}
        FailCheck -- "Yes" --> Exit["exit $rc"]
        FailCheck -- "No" --> Continue
    end
```

**Key Execution Parameters:**
- **`OMP_THREAD_LIMIT=1`**: Exported to limit Tesseract to a single thread, ensuring reproducible OCR output across different environments [test_unstructured_ingest/test-ingest-src.sh:18]().
- **`all_eval`**: After connector tests, the script triggers `evaluation-metrics.sh` for `text-extraction` and `element-type` [test_unstructured_ingest/test-ingest-src.sh:81-90]().

**Sources:**
- [test_unstructured_ingest/test-ingest-src.sh:17-32]()
- [test_unstructured_ingest/test-ingest-src.sh:52-77]()

### Destination Orchestration: test-ingest-dest.sh

The `test-ingest-dest.sh` script manages tests for writing to external databases. It includes a version-gating mechanism to optimize CI runtimes.

- **Python Version Gating**: Only a subset of tests (`full_python_matrix_tests`) runs on all Python versions (3.11, 3.12, 3.13). Others only run on Python 3.10 [test_unstructured_ingest/test-ingest-dest.sh:72-77]().
- **Matrix Tests**: Includes `azure.sh`, `gcs.sh`, and `s3.sh` [test_unstructured_ingest/test-ingest-dest.sh:42-46]().

**Sources:**
- [test_unstructured_ingest/test-ingest-dest.sh:17-40]()
- [test_unstructured_ingest/test-ingest-dest.sh:70-91]()

---

## Unit Testing Utilities

For low-level testing, `test_unstructured/unit_utils.py` provides helpers for document manipulation and mock management.

### Key Utilities
- **`assert_round_trips_through_JSON`**: Validates that elements can be serialized and deserialized without data loss [test_unstructured/unit_utils.py:44-66]().
- **`example_doc_path`**: Resolves absolute paths to the `example-docs` corpus used in tests [test_unstructured/unit_utils.py:86-90]().
- **Mocking Fixtures**: Provides type-safe wrappers for `unittest.mock` including `class_mock`, `function_mock`, and `instance_mock` [test_unstructured/unit_utils.py:119-190]().

**Sources:**
- [test_unstructured/unit_utils.py:1-213]()

---

## Child Pages

For more granular details on specific parts of the testing system, refer to the following:

- **[Unit and Integration Tests](#10.1)**: Details on the internal pytest structure, organization of the `expected-structured-output` directory, and how complex documents like the LayoutParser paper are analyzed across formats.
- **[Ingest Test Orchestration](#10.2)**: Deep dive into the shell-based orchestration, including how `OVERWRITE_FIXTURES` workflow functions and how evaluation metrics are integrated into the pipeline.

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/pdf/figure-overlay-text.pdf](example-docs/pdf/figure-overlay-text.pdf)
- [example-docs/rotated-page-90.pdf](example-docs/rotated-page-90.pdf)
- [scripts/check-licenses.sh](scripts/check-licenses.sh)
- [test_unstructured/unit_utils.py](test_unstructured/unit_utils.py)
- [test_unstructured_ingest/expected-structured-output-html/biomed-api/65/11/main.PMC6312790.pdf.html](test_unstructured_ingest/expected-structured-output-html/biomed-api/65/11/main.PMC6312790.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/biomed-api/75/29/main.PMC6312793.pdf.html](test_unstructured_ingest/expected-structured-output-html/biomed-api/75/29/main.PMC6312793.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/google-drive/recalibrating-risk-report.pdf.html](test_unstructured_ingest/expected-structured-output-html/google-drive/recalibrating-risk-report.pdf.html)
- [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html](test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html)
- [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.html](test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.html)
- [test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md](test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md)
- [test_unstructured_ingest/expected-structured-output/azure/Core-Skills-for-Biomedical-Data-Scientists-2-pages.pdf.json](test_unstructured_ingest/expected-structured-output/azure/Core-Skills-for-Biomedical-Data-Scientists-2-pages.pdf.json)
- [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json](test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json)
- [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.png.json](test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.png.json)
- [test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json)
- [test_unstructured_ingest/expected-structured-output/biomed-api/75/29/main.PMC6312793.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-api/75/29/main.PMC6312793.pdf.json)
- [test_unstructured_ingest/expected-structured-output/biomed-path/07/07/sbaa031.073.PMC7234218.pdf.json](test_unstructured_ingest/expected-structured-output/biomed-path/07/07/sbaa031.073.PMC7234218.pdf.json)
- [test_unstructured_ingest/expected-structured-output/box/handbook-1p.docx.json](test_unstructured_ingest/expected-structured-output/box/handbook-1p.docx.json)
- [test_unstructured_ingest/expected-structured-output/box/nested-1/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/box/nested-1/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/box/nested-1/nested-2/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/box/nested-1/nested-2/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/box/science-exploration-1p.pptx.json](test_unstructured_ingest/expected-structured-output/box/science-exploration-1p.pptx.json)
- [test_unstructured_ingest/expected-structured-output/dropbox/handbook-1p.docx.json](test_unstructured_ingest/expected-structured-output/dropbox/handbook-1p.docx.json)
- [test_unstructured_ingest/expected-structured-output/dropbox/nested-1/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/dropbox/nested-1/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/dropbox/nested-2/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/dropbox/nested-2/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/dropbox/science-exploration-1p.pptx.json](test_unstructured_ingest/expected-structured-output/dropbox/science-exploration-1p.pptx.json)
- [test_unstructured_ingest/expected-structured-output/gcs/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/gcs/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/gcs/nested-1/nested/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/gcs/nested-1/nested/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/gcs/nested-2/nested/ideas-page.html.json](test_unstructured_ingest/expected-structured-output/gcs/nested-2/nested/ideas-page.html.json)
- [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json](test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json)
- [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json](test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json)

</details>



## Purpose and Scope

This page documents the unit and integration testing infrastructure for the `unstructured` repository, focusing on test structure, fixture management, and validation approaches. The testing system employs a fixture-based approach where partitioning results are compared against expected "golden file" outputs stored in the repository. This ensures consistency across code changes and provides comprehensive validation of element extraction, metadata generation, and serialization formats across JSON, HTML, and Markdown.

For information about test orchestration scripts and connector testing workflows, see [10.2 Ingest Test Orchestration](). For information about quality metrics and evaluation, see [9.1 Evaluation Framework]().

## Test Structure and Organization

The test infrastructure follows a hierarchical directory structure that separates fixtures by connector type and output format. The `test_unstructured/unit_utils.py` file provides the foundational mocking and assertion logic used throughout the suite [[test_unstructured/unit_utils.py:1-41]]().

### Repository Test Data Flow

The diagram below illustrates how source documents from `example-docs` are processed and validated against the various "expected" output directories.

```mermaid
graph TD
    subgraph "Natural Language Space (Source Documents)"
        ExampleDocs["example-docs/"]
        PDF["layout-parser-paper.pdf"]
        JPG["layout-parser-paper-with-table.jpg"]
        DOCX["handbook-1p.docx"]
    end

    subgraph "Code Entity Space (Validation Suite)"
        direction TB
        JSON_Dir["expected-structured-output/"]
        HTML_Dir["expected-structured-output-html/"]
        MD_Dir["expected-structured-output-markdown/"]
        
        UnitUtils["test_unstructured/unit_utils.py"]
        JSON_RoundTrip["assert_round_trips_through_JSON()"]
        HashID["assign_hash_ids()"]
    end

    PDF --> JSON_Dir
    PDF --> HTML_Dir
    PDF --> MD_Dir
    
    JPG --> JSON_Dir
    JPG --> HTML_Dir
    
    JSON_Dir -.-> JSON_RoundTrip
    UnitUtils --> JSON_RoundTrip
    UnitUtils --> HashID
```

**Sources:** [test_unstructured/unit_utils.py:1-41](), [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json:1-10](), [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.html:1-10](), [test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md:1-12]()

## Fixture-Based Golden File Testing

The primary testing approach uses "golden files" — pre-validated expected outputs. Tests partition documents and compare results against these fixtures to detect regressions in element classification or metadata.

### Unit Test Utilities
The codebase provides `assert_round_trips_through_JSON` to ensure that elements can be serialized to JSON and deserialized back into identical `Element` objects without data loss [[test_unstructured/unit_utils.py:44-66]](). It also includes `assign_hash_ids` to deterministically update element IDs for comparison by hashing content and index [[test_unstructured/unit_utils.py:68-72]]().

### Output Format Validation

| Output Format | Directory | Key Implementation Details |
|--------------|-----------|----------------------------|
| **JSON** | `expected-structured-output/` | Contains full metadata, including `data_source`, `coordinates`, and `links` [[test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json:10-18]](). |
| **HTML** | `expected-structured-output-html/` | Validates tag mapping (e.g., `Title` to `<h1>`, `NarrativeText` to `<p>`) and `text_as_html` for tables [[test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html:10-16]](). |
| **Markdown** | `expected-structured-output-markdown/` | Validates text-only representation and heading levels [[test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md:12-18]](). |

**Sources:** [test_unstructured/unit_utils.py:44-72](), [test_unstructured_ingest/expected-structured-output-html/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.html:10-16](), [test_unstructured_ingest/expected-structured-output-markdown/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.md:1-18]()

## Core Test Documents (Corpus)

### LayoutParser Paper Analysis
The paper "LayoutParser: A Unified Toolkit for Deep Learning Based Document Image Analysis" is used extensively to test complex document analysis.
- **Table Extraction:** The JPG version (`layout-parser-paper-with-table.jpg`) is used to validate `text_as_html` metadata in tables [[test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json:47-51]]().
- **Complex Layouts:** The PDF version validates multi-page handling and element classification for `Title`, `NarrativeText`, and `Header` [[test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json:91-248]]().

### Government and Scientific Documents
- **IRS Form 3115:** Used to test structured forms in PDF, PNG, and JPG formats [[test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json:5]](), [[test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.png.json:5]]().
- **Biomedical Papers:** Files like `main.PMC6312790.pdf` validate link extraction and complex metadata like `links` within scientific headers [[test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json:10-21]]().

**Sources:** [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper-with-table.jpg.json:47-51](), [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json:1-10](), [test_unstructured_ingest/expected-structured-output/biomed-api/65/11/main.PMC6312790.pdf.json:10-21]()

## Metadata and Data Source Validation

Tests verify that metadata is correctly context-aware based on the connector or source.

### Data Source Mapping

```mermaid
graph LR
    subgraph "Metadata Entity"
        DS["DataSourceMetadata"]
    end

    subgraph "Local Implementation"
        LocalJSON["layout-parser-paper.pdf.json"]
        LPath["record_locator.path"]
        LPerm["permissions_data.mode"]
    end

    subgraph "Cloud Implementation (Azure/Dropbox)"
        AzureJSON["IRS-form-1987.pdf.json"]
        RUrl["url (abfs://...)"]
        RVer["version"]
        RProt["record_locator.protocol"]
    end

    DS --- LocalJSON
    LocalJSON --> LPath
    LocalJSON --> LPerm
    
    DS --- AzureJSON
    AzureJSON --> RUrl
    AzureJSON --> RVer
    AzureJSON --> RProt
```

| Source Type | Key Metadata Fields | Fixture Reference |
|-------------|---------------------|-------------------|
| **Local** | `path`, `mode` | [[test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json:14-18]]() |
| **Azure** | `url`, `version`, `protocol` | [[test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json:13-17]]() |
| **Dropbox** | `url`, `file_id`, `date_modified` | [[test_unstructured_ingest/expected-structured-output/dropbox/handbook-1p.docx.json:13-21]]() |

**Sources:** [test_unstructured_ingest/expected-structured-output/local-single-file-with-pdf-infer-table-structure/layout-parser-paper.pdf.json:12-21](), [test_unstructured_ingest/expected-structured-output/azure/IRS-form-1987.pdf.json:12-21](), [test_unstructured_ingest/expected-structured-output/dropbox/handbook-1p.docx.json:12-23]()

## Mocking and Test Utilities

The `test_unstructured/unit_utils.py` file contains several helper functions to facilitate clean unit testing:

- **Mocking Fixtures:** Functions like `class_mock`, `function_mock`, and `method_mock` provide type-safe patching of system components using `unittest.mock` [[test_unstructured/unit_utils.py:119-210]]().
- **Instance Mocking:** `instance_mock` creates an autospec'd mock of a class instance [[test_unstructured/unit_utils.py:174-189]]().
- **Path Resolution:** `example_doc_path` and `input_path` allow tests to reliably locate test documents regardless of the execution environment [[test_unstructured/unit_utils.py:86-108]]().
- **Round-Trip Testing:** `assert_round_trips_through_JSON` validates the integrity of the serialization/deserialization pipeline by ensuring `elements -> JSON -> elements` is idempotent [[test_unstructured/unit_utils.py:44-66]]().

**Sources:** [test_unstructured/unit_utils.py:44-210]()

---

# Page: Ingest Test Orchestration

# Ingest Test Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chroma-test-helpers/create-and-check-chroma.sh](scripts/chroma-test-helpers/create-and-check-chroma.sh)
- [scripts/ingest-test-fixtures-update.sh](scripts/ingest-test-fixtures-update.sh)
- [scripts/kafka-test-helpers/create-kafka-instance.sh](scripts/kafka-test-helpers/create-kafka-instance.sh)
- [test_unstructured_ingest/check-diff-expected-output.sh](test_unstructured_ingest/check-diff-expected-output.sh)
- [test_unstructured_ingest/check-num-dirs-output.sh](test_unstructured_ingest/check-num-dirs-output.sh)
- [test_unstructured_ingest/check-num-files-expected-output.sh](test_unstructured_ingest/check-num-files-expected-output.sh)
- [test_unstructured_ingest/check-num-files-output.sh](test_unstructured_ingest/check-num-files-output.sh)
- [test_unstructured_ingest/src/azure.sh](test_unstructured_ingest/src/azure.sh)
- [test_unstructured_ingest/src/elasticsearch.sh](test_unstructured_ingest/src/elasticsearch.sh)
- [test_unstructured_ingest/src/gcs.sh](test_unstructured_ingest/src/gcs.sh)
- [test_unstructured_ingest/src/google-drive.sh](test_unstructured_ingest/src/google-drive.sh)
- [test_unstructured_ingest/src/kafka-local.sh](test_unstructured_ingest/src/kafka-local.sh)
- [test_unstructured_ingest/src/local-single-file-with-encoding.sh](test_unstructured_ingest/src/local-single-file-with-encoding.sh)
- [test_unstructured_ingest/src/local-single-file-with-pdf-infer-table-structure.sh](test_unstructured_ingest/src/local-single-file-with-pdf-infer-table-structure.sh)
- [test_unstructured_ingest/src/local-single-file.sh](test_unstructured_ingest/src/local-single-file.sh)
- [test_unstructured_ingest/src/mongodb.sh](test_unstructured_ingest/src/mongodb.sh)
- [test_unstructured_ingest/src/opensearch.sh](test_unstructured_ingest/src/opensearch.sh)
- [test_unstructured_ingest/src/pdf-fast-reprocess.sh](test_unstructured_ingest/src/pdf-fast-reprocess.sh)
- [test_unstructured_ingest/src/s3-minio.sh](test_unstructured_ingest/src/s3-minio.sh)
- [test_unstructured_ingest/src/s3.sh](test_unstructured_ingest/src/s3.sh)
- [test_unstructured_ingest/src/sftp.sh](test_unstructured_ingest/src/sftp.sh)
- [test_unstructured_ingest/src/sharepoint-with-permissions.sh](test_unstructured_ingest/src/sharepoint-with-permissions.sh)
- [test_unstructured_ingest/src/sharepoint.sh](test_unstructured_ingest/src/sharepoint.sh)
- [test_unstructured_ingest/test-ingest-dest.sh](test_unstructured_ingest/test-ingest-dest.sh)
- [test_unstructured_ingest/test-ingest-src.sh](test_unstructured_ingest/test-ingest-src.sh)

</details>



## Purpose and Scope

This document describes the shell-based test orchestration system for validating ingestion pipelines in the `unstructured` repository. The orchestration scripts execute end-to-end tests against various data source and destination connectors, verify output correctness via fixture comparison, and generate evaluation metrics.

For unit and integration test infrastructure, see [Unit and Integration Tests](#10.1). For the actual partitioning and connector implementations being tested, see [Core Partitioning System](#2) and [Document Format Processors](#4).

## Overview

The ingest test orchestration consists of two primary shell scripts that coordinate the execution of connector-specific test scripts:

- `test-ingest-src.sh`: Orchestrates testing of source connectors (reading from data sources). [test_unstructured_ingest/test-ingest-src.sh:1-91]()
- `test-ingest-dest.sh`: Orchestrates testing of destination connectors (writing to targets). [test_unstructured_ingest/test-ingest-dest.sh:1-92]()

Both scripts follow a similar pattern: iterate through test script arrays, execute each test, handle errors, track skipped tests, and optionally run evaluation metrics.

### System Orchestration Diagram

```mermaid
graph TB
    subgraph "Test Orchestration Entry Points"
        SrcScript["test-ingest-src.sh"]
        DestScript["test-ingest-dest.sh"]
    end
    
    subgraph "Source Connector Tests (src/)"
        S3Minio["s3-minio.sh"]
        AzureSrc["azure.sh"]
        LocalSingle["local-single-file.sh"]
        PDFReprocess["pdf-fast-reprocess.sh"]
        MongoSrc["mongodb.sh"]
    end
    
    subgraph "Destination Connector Tests (dest/)"
        AstraDB["astradb.sh"]
        Chroma["chroma.sh"]
        Elasticsearch["elasticsearch.sh"]
        S3Dest["s3.sh"]
        Weaviate["weaviate.sh"]
    end
    
    subgraph "Validation & Fixtures"
        CheckDiff["check-diff-expected-output.sh"]
        CheckNum["check-num-files-output.sh"]
        ExpectedOutput["expected-structured-output/"]
    end
    
    subgraph "Evaluation Integration"
        EvalMetrics["evaluation-metrics.sh"]
        TextExtraction["text-extraction metrics"]
        ElementType["element-type metrics"]
    end
    
    SrcScript --> S3Minio
    SrcScript --> AzureSrc
    SrcScript --> LocalSingle
    SrcScript --> PDFReprocess
    SrcScript --> MongoSrc
    
    DestScript --> AstraDB
    DestScript --> Chroma
    DestScript --> Elasticsearch
    DestScript --> S3Dest
    DestScript --> Weaviate
    
    LocalSingle --> CheckDiff
    CheckDiff --> ExpectedOutput
    
    SrcScript --> EvalMetrics
    EvalMetrics --> TextExtraction
    EvalMetrics --> ElementType
```

**Sources:** [test_unstructured_ingest/test-ingest-src.sh:1-91](), [test_unstructured_ingest/test-ingest-dest.sh:1-92](), [test_unstructured_ingest/src/local-single-file.sh:41-42]()

## Source Connector Testing

### Test Script Organization

The source connector orchestration script [test_unstructured_ingest/test-ingest-src.sh]() manages execution of individual test scripts located in `test_unstructured_ingest/src/`. 

**All Tests Array:**
The `all_tests` array defines the suite of source tests to be executed. Note that `pdf-fast-reprocess.sh` is specifically placed after tests that save downloaded files to ensure cache availability. [test_unstructured_ingest/test-ingest-src.sh:20-32]()

**Environment Configuration:**
The orchestration script sets up the test environment before execution:

| Variable | Value | Purpose |
|----------|-------|---------|
| `OMP_THREAD_LIMIT` | 1 | Limits Tesseract threads for reproducible OCR outputs [test_unstructured_ingest/test-ingest-src.sh:18]() |
| `SKIPPED_FILES_LOG` | `skipped-files.txt` | Tracks tests skipped due to environment or configuration [test_unstructured_ingest/test-ingest-src.sh:6]() |
| `EVAL_OUTPUT_ROOT` | `$SCRIPT_DIR` | Root for evaluation output [test_unstructured_ingest/test-ingest-src.sh:15]() |

### Test Execution and Skip Logic

The orchestration implements specific logic for handling failures and missing dependencies:

1. **Missing Env Vars (RC 8)**: If a test returns exit code 8 (often due to missing credentials like `MONGODB_URI`), it is logged as "skipped due to missing env var" and does not fail the CI run. [test_unstructured_ingest/test-ingest-src.sh:58-60](), [test_unstructured_ingest/src/mongodb.sh:18-21]()
2. **Ignore List**: Certain tests in `tests_to_ignore` (e.g., `notion.sh`, `hubspot.sh`) are allowed to fail without stopping the orchestration. [test_unstructured_ingest/test-ingest-src.sh:46-50](), [test_unstructured_ingest/test-ingest-src.sh:70-71]()
3. **Hard Failures**: Any other non-zero return code results in an immediate `exit $rc`. [test_unstructured_ingest/test-ingest-src.sh:73]()

**Sources:** [test_unstructured_ingest/test-ingest-src.sh:52-77](), [test_unstructured_ingest/src/mongodb.sh:18-21]()

## Destination Connector Testing

The destination orchestration script [test_unstructured_ingest/test-ingest-dest.sh]() tests the ability of the system to write processed data to various targets.

### Python Version Matrix Strategy

To optimize CI runtime, `test-ingest-dest.sh` implements a version-based filtering strategy:

- **Python 3.10**: Runs the complete test suite. [test_unstructured_ingest/test-ingest-dest.sh:74]()
- **Other Versions**: Only run tests explicitly listed in `full_python_matrix_tests` (e.g., `azure.sh`, `gcs.sh`, `s3.sh`). [test_unstructured_ingest/test-ingest-dest.sh:42-46](), [test_unstructured_ingest/test-ingest-dest.sh:74]()

```mermaid
graph TD
    Start["Iterate all_tests"] --> GetVer["Get python --version"]
    GetVer --> Is310{"Is Python 3.10?"}
    Is310 -->|Yes| RunTest["Execute ./test_unstructured_ingest/dest/$test"]
    Is310 -->|No| InMatrix{"In full_python_matrix_tests?"}
    InMatrix -->|Yes| RunTest
    InMatrix -->|No| SkipTest["Skip Script"]
    RunTest --> HandleRC["Check Return Code (RC)"]
    HandleRC --> RC8["RC=8: Log Skip"]
    HandleRC --> RC0["RC=0: Success"]
    HandleRC --> RCOther["RC=Other: Exit if not in tests_to_ignore"]
```

**Sources:** [test_unstructured_ingest/test-ingest-dest.sh:60-91]()

## Fixture Management and Overwrite Workflow

The system uses a fixture-based validation approach where current output is compared against "golden" files.

### check-diff-expected-output.sh

This script is the primary validator for structured output. [test_unstructured_ingest/check-diff-expected-output.sh:1-69]()

- **Standard Mode**: It performs a recursive `diff` between the current `structured-output` and the `expected-structured-output`. [test_unstructured_ingest/check-diff-expected-output.sh:48]()
- **Text-Only Fallback**: If JSON diffs fail, it converts JSON to clean text using `json-to-clean-text-folder.sh` and performs a text-based diff to provide more readable error reports. [test_unstructured_ingest/check-diff-expected-output.sh:49-54]()

### OVERWRITE_FIXTURES Workflow

When changes to the partitioning logic result in acceptable output changes (e.g., Tesseract version updates), developers can update the fixtures.

1. **Manual Override**: Set `export OVERWRITE_FIXTURES=true` and rerun the test. The script copies the new `OUTPUT_DIR` to the `expected-structured-output` directory. [test_unstructured_ingest/check-diff-expected-output.sh:41-47]()
2. **Automated Batch Update**: The `ingest-test-fixtures-update.sh` script automates this by building a Docker image that matches CI (Ubuntu/x86_64) and running multiple ingest tests with `OVERWRITE_FIXTURES=true`. [scripts/ingest-test-fixtures-update.sh:1-58]()

### Validation Helpers

Additional scripts provide specific validations:
- `check-num-files-output.sh`: Validates the exact count of files produced. [test_unstructured_ingest/check-num-files-output.sh:1-24]()
- `check-num-dirs-output.sh`: Validates the directory structure of the output. [test_unstructured_ingest/check-num-dirs-output.sh:1-28]()

**Sources:** [test_unstructured_ingest/check-diff-expected-output.sh:16-47](), [test_unstructured_ingest/check-num-files-output.sh:11-23](), [scripts/ingest-test-fixtures-update.sh:49-58]()

## Evaluation Integration

The `test-ingest-src.sh` script integrates with the evaluation framework to provide quality metrics after functional tests complete.

### Evaluation Workflow

```mermaid
graph LR
    subgraph "Orchestration"
        SrcOrch["test-ingest-src.sh"]
    end
    
    subgraph "Evaluation Execution"
        EvalScript["evaluation-metrics.sh"]
        TextExt["text-extraction"]
        ElemType["element-type"]
    end
    
    subgraph "Output"
        MetricsTSV["metrics-tmp/*.tsv"]
    end
    
    SrcOrch -->|Calls| EvalScript
    EvalScript --> TextExt
    EvalScript --> ElemType
    TextExt --> MetricsTSV
    ElemType --> MetricsTSV
```

The orchestration runs two types of evaluation:
1. **text-extraction**: Measures the accuracy of the text content extracted from documents. [test_unstructured_ingest/test-ingest-src.sh:82]()
2. **element-type**: Measures the accuracy of element classification (e.g., Title vs NarrativeText). [test_unstructured_ingest/test-ingest-src.sh:83]()

**Sources:** [test_unstructured_ingest/test-ingest-src.sh:81-90]()

## Connector Test Implementation Details

Individual connector tests (e.g., `s3-minio.sh`, `mongodb.sh`, `kafka-local.sh`) often follow a standard setup/run/cleanup lifecycle.

| Test Component | Implementation |
|--- |--- |
| **Setup** | Often uses Docker Compose to spin up local instances (Minio, OpenSearch, Kafka). [test_unstructured_ingest/src/s3-minio.sh:25](), [test_unstructured_ingest/src/opensearch.sh:23](), [test_unstructured_ingest/src/kafka-local.sh:36]() |
| **Execution** | Calls the `unstructured-ingest` CLI with connector-specific arguments. [test_unstructured_ingest/src/s3-minio.sh:38-53](), [test_unstructured_ingest/src/mongodb.sh:31-45]() |
| **Metadata Exclusion** | Excludes non-deterministic fields like `date_processed`, `filesize_bytes`, or `last_modified` to prevent diff noise. [test_unstructured_ingest/src/s3-minio.sh:42](), [test_unstructured_ingest/src/kafka-local.sh:70]() |
| **Validation** | Invokes `check-diff-expected-output.sh` to compare against fixtures. [test_unstructured_ingest/src/local-single-file.sh:41]() |
| **Cleanup** | Uses a `trap cleanup EXIT` pattern to remove containers and work directories. [test_unstructured_ingest/src/s3-minio.sh:31](), [test_unstructured_ingest/src/local-single-file.sh:25]() |

**Sources:** [test_unstructured_ingest/src/s3-minio.sh:25-56](), [test_unstructured_ingest/src/mongodb.sh:31-45](), [test_unstructured_ingest/src/kafka-local.sh:36-79](), [test_unstructured_ingest/src/local-single-file.sh:25-41]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [scripts/performance/benchmark-local.sh](scripts/performance/benchmark-local.sh)
- [scripts/performance/benchmark.sh](scripts/performance/benchmark.sh)
- [scripts/performance/get-stats-name.sh](scripts/performance/get-stats-name.sh)
- [scripts/setup_al2.sh](scripts/setup_al2.sh)
- [scripts/setup_ubuntu.sh](scripts/setup_ubuntu.sh)
- [scripts/shellcheck.sh](scripts/shellcheck.sh)
- [scripts/version-sync.sh](scripts/version-sync.sh)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)

</details>



## Purpose and Scope

This document provides an overview of the development, build, and deployment infrastructure for the `unstructured` repository. It covers the dependency management system using `uv`, build automation via `Makefile`, CI/CD pipelines implemented in GitHub Actions, and the Docker containerization strategy. For detailed information on specific topics, see:

*   **[Dependency Management](#11.1)** — `pyproject.toml` structure, core vs. optional dependencies (extras system), `uv.lock` for reproducibility, and `requires_dependencies` decorator.
*   **[Build System and CI/CD](#11.2)** — `Makefile` targets, GitHub Actions workflows (setup, lint, test matrices), Python version testing, and evaluation-metrics integration.
*   **[Docker and Deployment](#11.3)** — `Dockerfile` structure with `wolfi-base`, `docker-build`/`docker-test` scripts, `docker-smoke-test` validation, multi-arch builds, and Quay.io publishing.
*   **[Environment Setup Scripts](#11.4)** — `setup_ubuntu.sh` and `setup_al2.sh` for provisioning development environments with `pyenv`, Tesseract, LibreOffice, and other system dependencies.

## Infrastructure Architecture

The development infrastructure consists of interconnected layers that support local development, automated testing, and production deployment. The system uses `uv` for fast dependency resolution and locking [Makefile:15-21](), comprehensive testing across Python versions 3.11, 3.12, and 3.13 [.github/workflows/ci.yml:17-19](), and automated multi-architecture Docker builds [.github/workflows/docker-publish.yml:23-31]().

**Infrastructure Architecture Diagram**

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        MAKE["Makefile targets"]
        UV["uv package manager"]
        VENV[".venv/ virtual environment"]
        
        MAKE --> UV
        UV --> VENV
    end
    
    subgraph DepMgmt["Dependency Management"]
        PYPROJECT["pyproject.toml"]
        UV_LOCK["uv.lock"]
        EXTRAS["optional-dependencies"]
        
        PYPROJECT --> UV_LOCK
        PYPROJECT --> EXTRAS
    end
    
    subgraph CICD["CI/CD Pipeline (.github/workflows/ci.yml)"]
        SETUP_JOB["setup"]
        LINT_JOB["lint (ruff)"]
        TEST_UNIT["test_unit"]
        TEST_EXTRAS["test_unit_dependency_extras"]
        TEST_INGEST["test_ingest_src"]
        
        SETUP_JOB --> LINT_JOB
        LINT_JOB --> TEST_UNIT
        LINT_JOB --> TEST_INGEST
        TEST_UNIT --> TEST_EXTRAS
    end
    
    subgraph DockerEnv["Docker & Deployment"]
        DOCKERFILE["Dockerfile (Wolfi-base)"]
        QUAY["quay.io/unstructured-io/unstructured"]
        SMOKE["docker-smoke-test.sh"]
        
        DOCKERFILE --> SMOKE
        SMOKE --> QUAY
    end
    
    UV_LOCK --> MAKE
    MAKE --> DOCKERFILE
```

**Sources:** [Makefile:1-201](), [.github/workflows/ci.yml:1-110](), [Dockerfile:1-119](), [.github/workflows/docker-publish.yml:9-11]()

## Dependency Management with uv

The project utilizes `uv` for high-performance dependency management. All requirements are defined in `pyproject.toml`. The system differentiates between core requirements, optional extras (e.g., `pdf`, `docx`, `xlsx`), and specialized test groups. CI workflows use `uv sync --locked` to ensure environment reproducibility across different matrix jobs [.github/workflows/ci.yml:135-136]().

**Dependency and Build Entity Mapping**

```mermaid
graph TD
    subgraph ConfigFiles["Configuration Files"]
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
        RENOVATE["renovate.json5"]
    end

    subgraph BuildCommands["Build Commands (Makefile)"]
        INSTALL["make install (uv sync)"]
        LOCK["make lock (uv lock --upgrade)"]
    end

    subgraph CI_Actions["CI Actions"]
        BASE_CACHE[".github/actions/base-cache"]
        UV_SETUP["astral-sh/setup-uv"]
    end

    PYPROJ --> UVLOCK
    UVLOCK --> INSTALL
    RENOVATE --> PYPROJ
    UV_SETUP --> BASE_CACHE
    BASE_CACHE --> INSTALL
```

**Sources:** [Makefile:13-22](), [.github/actions/base-cache/action.yml:10-22](), [.github/workflows/ci.yml:123-136]()

For details, see **[Dependency Management](#11.1)**.

## Build System and CI/CD

The `Makefile` serves as the primary interface for development tasks, wrapping `uv` commands for installation, linting, and testing [Makefile:13-134](). The CI pipeline in `.github/workflows/ci.yml` executes these targets across a matrix of Python versions and dependency configurations [.github/workflows/ci.yml:73-77]().

### Key Makefile Targets
*   `make install`: Synchronizes the environment with all extras and groups [Makefile:15-16]().
*   `make test`: Runs the full suite using `pytest -n auto` for parallelism [Makefile:32-36]().
*   `make check`: Executes `ruff` for linting and formatting, and verifies version synchronization [Makefile:94-95]().
*   `make version-sync`: Updates `unstructured/__version__.py` based on `CHANGELOG.md` [Makefile:125-128]().

**Sources:** [Makefile:1-134](), [.github/workflows/ci.yml:41-101](), [scripts/version-sync.sh:1-172]()

For details, see **[Build System and CI/CD](#11.2)**.

## Docker and Deployment

The project provides a production-ready `Dockerfile` based on `cgr.dev/chainguard/wolfi-base` [Dockerfile:1](). It includes system dependencies like `tesseract`, `poppler`, and `libreoffice` [Dockerfile:17-19](). A significant optimization involves replacing standard OpenCV wheels with a custom build to mitigate CVEs [Dockerfile:80-114]().

### Deployment Workflow
1.  **Build**: `scripts/docker-build.sh` creates the image using BuildKit with platform support [scripts/docker-build.sh:7-15]().
2.  **Verify**: `scripts/docker-smoke-test.sh` starts the container and runs local ingest tests to ensure runtime stability [scripts/docker-smoke-test.sh:17-47]().
3.  **Publish**: Multi-arch manifests (amd64/arm64) are pushed to Quay.io, tagged with the short SHA and package version [.github/workflows/docker-publish.yml:99-107]().

**Sources:** [Dockerfile:1-119](), [scripts/docker-build.sh:1-19](), [scripts/docker-smoke-test.sh:1-48](), [.github/workflows/docker-publish.yml:1-108]()

For details, see **[Docker and Deployment](#11.3)**.

## Environment Setup Scripts

To facilitate onboarding, the repository includes shell scripts to provision system-level dependencies on various Linux distributions. These scripts install necessary binary packages such as `libmagic`, `poppler-utils`, and `tesseract-ocr` [scripts/setup_ubuntu.sh:82-95]().

*   `scripts/setup_ubuntu.sh`: Configures Ubuntu environments, including `pyenv` for Python version management and PPA repositories for Tesseract 5 [scripts/setup_ubuntu.sh:50-77, 91]().
*   `scripts/setup_al2.sh`: Provides similar provisioning for Amazon Linux 2 environments.
*   `scripts/initialize-libreoffice.sh`: A helper used during Docker builds to ensure `soffice` works correctly for non-root users [Dockerfile:64-66]().

**Sources:** [scripts/setup_ubuntu.sh:1-101](), [Dockerfile:46, 64-66]()

For details, see **[Environment Setup Scripts](#11.4)**.

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [renovate.json5](renovate.json5)
- [scripts/renovate-security-bump.sh](scripts/renovate-security-bump.sh)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/test_utils.py](test_unstructured/test_utils.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [unstructured/utils.py](unstructured/utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes how the `unstructured` repository manages its Python dependencies, including the modular extras system, dependency resolution with `uv`, and testing strategies that ensure proper isolation between optional dependencies. This system allows the library to support a vast array of document formats while maintaining a lightweight core installation.

---

## Dependency Architecture

The repository uses a modular dependency architecture defined in `pyproject.toml` that separates core functionality from optional document-type-specific processors and advanced features.

### Core Dependencies

The base installation requires a minimal set of dependencies for text processing, HTML parsing, and API client functionality. These are always installed when `unstructured` is added to a project.

```toml
dependencies = [
    "beautifulsoup4>=4.14.3, <5.0.0",
    "charset-normalizer>=3.4.4, <4.0.0",
    "emoji>=2.15.0, <3.0.0",
    "filetype>=1.2.0, <2.0.0",
    "html5lib>=1.1, <2.0.0",
    "langdetect>=1.0.9, <2.0.0",
    "lxml>=5.0.0, <7.0.0",
    "nh3>=0.3.0, <1.0.0",
    "spacy>=3.7.0, <4.0.0",
    "installer>=0.7.0, <1.0.0",
    "numba>=0.60.0, <1.0.0",
    "numpy>=1.26.0, <3.0.0",
    "psutil>=7.2.2, <8.0.0",
    "python-iso639>=2026.1.31, <2027.0.0",
    "python-magic>=0.4.27, <1.0.0",
    "python-oxmsg>=0.0.2, <1.0.0",
    "rapidfuzz>=3.14.3, <4.0.0",
    "regex>=2024.0.0, <2027.0.0",
    "requests>=2.32.5, <3.0.0",
    "tqdm>=4.67.3, <5.0.0",
    "typing-extensions>=4.15.0, <5.0.0",
    "unstructured-client>=0.25.9, <1.0.0",
    "wrapt>=2.1.1, <3.0.0",
    "filelock>=3.12.0,<4.0.0",
]
```

Sources: [pyproject.toml:23-48]()

### Optional Extras System

The repository defines optional dependencies to avoid "dependency bloat" for users who only need specific formats.

**Document Type Extras** - Enable processing of specific file formats:

| Extra | Dependencies | Partitioner Enabled |
|-------|-------------|---------------------|
| `csv` | pandas | `partition_csv`, `partition_tsv` |
| `docx` | python-docx | `partition_docx` |
| `epub` | pypandoc-binary | `partition_epub` |
| `image` | pdf2image, pi-heif, pikepdf, pypdf, unstructured-inference, unstructured-pytesseract, google-cloud-vision | `partition_image` |
| `md` | markdown | `partition_md` |
| `odt` | pypandoc-binary, python-docx | `partition_odt` |
| `org` | pypandoc-binary | `partition_org` |
| `pdf` | `unstructured[image]` | `partition_pdf` |
| `pptx` | python-pptx | `partition_pptx` |
| `rtf` | pypandoc-binary | `partition_rtf` |
| `rst` | pypandoc-binary | `partition_rst` |
| `xlsx` | msoffcrypto-tool, networkx, openpyxl, pandas, xlrd | `partition_xlsx` |

**Feature Extras** - Enable advanced capabilities:

| Extra | Dependencies | Feature Enabled |
|-------|-------------|-----------------|
| `chunking-tokens` | tiktoken | Token-based chunking strategies |
| `huggingface` | sentencepiece, torch, transformers | Huggingface model support |
| `paddleocr` | paddlepaddle, unstructured-paddleocr | PaddleOCR agent support |
| `ingest` | `unstructured-ingest[...]` | Connectors for S3, Slack, etc. |
| `local-inference` | `unstructured[all-docs]` | Full local processing suite |

Sources: [pyproject.toml:50-143]()

### Dependency Groups

Development and testing dependencies are organized into groups using the PEP 735 standard supported by `uv`:

```toml
[dependency-groups]
test = [
    "coverage>=7.13.3, <8.0.0",
    "freezegun>=1.5.5, <2.0.0",
    "pytest>=9.0.2, <10.0.0",
    "pytest-cov>=7.0.0, <8.0.0",
    "pytest-mock>=3.15.1, <4.0.0",
    "pytest-xdist>=3.8.0, <4.0.0",
    "unstructured-pytesseract>=0.3.15, <1.0.0",
]
lint = ["ruff>=0.15.0, <1.0.0"]
dev = ["pre-commit>=4.5.1, <5.0.0"]
release = ["twine>=6.0.0, <7.0.0"]
```

Sources: [pyproject.toml:164-192]()

---

## Dependency Structure Diagram

This diagram maps the relationships between the `pyproject.toml` extras and the document partitioning logic.

```mermaid
graph TB
    subgraph "Base Installation"
        Core["Core Dependencies<br/>(beautifulsoup4, lxml, spacy, nh3, etc.)"]
    end
    
    subgraph "Document Type Extras"
        CSV["csv extra<br/>(pandas)"]
        DOCX["docx extra<br/>(python-docx)"]
        PDF["pdf extra<br/>→ image extra"]
        Image["image extra<br/>(pdf2image, pikepdf, pypdf,<br/>unstructured-inference, unstructured-pytesseract)"]
        XLSX["xlsx extra<br/>(openpyxl, pandas, networkx, xlrd)"]
        PPTX["pptx extra<br/>(python-pptx)"]
        MD["md extra<br/>(markdown)"]
        Pypandoc["pypandoc extras<br/>(epub, odt, org, rtf, rst)<br/>→ pypandoc-binary"]
    end
    
    subgraph "Feature Extras"
        Chunking["chunking-tokens<br/>(tiktoken)"]
        HF["huggingface<br/>(torch, transformers)"]
        Paddle["paddleocr<br/>(paddlepaddle)"]
        Ingest["ingest<br/>(unstructured-ingest)"]
    end
    
    Core --> CSV
    Core --> DOCX
    Core --> PDF
    Core --> Image
    Core --> XLSX
    Core --> PPTX
    Core --> MD
    Core --> Pypandoc
    Core --> Chunking
    Core --> HF
    Core --> Paddle
    Core --> Ingest
    
    PDF --> Image
```

Sources: [pyproject.toml:50-143]()

---

## Dependency Resolution with uv

The repository uses [uv](https://github.com/astral-sh/uv) as its primary dependency resolver and package manager, ensuring extremely fast and reproducible installations.

### Lock File Management

The `uv.lock` file pins the entire dependency tree. It includes `resolution-markers` and `required-markers` to handle cross-platform differences (e.g., Windows vs Linux) and Python version-specific requirements.

```toml
# Example from uv.lock
version = 1
revision = 3
requires-python = ">=3.11, <3.14"

[[package]]
name = "unstructured"
version = "0.1.0"
source = { editable = "." }
dependencies = [
    { name = "beautifulsoup4" },
    { name = "lxml" },
    # ...
]
```

Sources: [uv.lock:1-48]()

### Constraint Dependencies

To prevent installation of known incompatible versions or versions with missing wheels for specific architectures, the repository defines constraints in `pyproject.toml`:

```toml
[tool.uv]
required-environments = [
    "sys_platform == 'linux' and platform_machine == 'x86_64'",
    "sys_platform == 'linux' and platform_machine == 'aarch64'",
    "sys_platform == 'darwin' and platform_machine == 'arm64'",
    "sys_platform == 'win32'",
]
constraint-dependencies = [
    { name = "adlfs", specifier = "==2026.2.0" },
    { name = "deltalake", specifier = "<1.3.0" },
    { name = "protobuf", specifier = ">=6.30.0" },
]
```

Sources: [pyproject.toml:194-203](), [uv.lock:24-34]()

---

## Graceful Degradation and Lazy Loading

The system uses a decorator pattern to handle missing optional dependencies. When a user attempts to use a partitioner without the necessary extra, the system raises a clear `ImportError`.

### requires_dependencies Decorator

The `requires_dependencies` decorator is the primary mechanism for enforcing dependency checks at runtime. It wraps functions and checks if the required modules can be imported using `importlib.import_module`.

```python
# unstructured/utils.py:80-117
def requires_dependencies(
    dependencies: str | list[str],
    extras: Optional[str] = None,
) -> Callable[[Callable[_P, _T]], Callable[_P, _T]]:
    # ... implementation details ...
```

### Dependency Logic Flow

This diagram illustrates how a call to a function decorated with `requires_dependencies` triggers the validation logic.

```mermaid
sequenceDiagram
    participant User
    participant Func as "Decorated Function<br/>(e.g. partition_pdf)"
    participant Wrapper as "requires_dependencies.wrapper"
    participant Check as "dependency_exists"
    
    User->>Func: call(*args, **kwargs)
    Func->>Wrapper: intercept call
    Wrapper->>Check: dependency_exists("pdf2image")
    Check-->>Wrapper: True/False
    alt Dependencies Missing
        Wrapper-->>User: raise ImportError("Please install... [pdf]")
    else Dependencies Present
        Wrapper->>Func: execute original function
        Func-->>User: return Elements
    end
```

Sources: [unstructured/utils.py:80-128]()

---

## Automated Updates with Renovate

The repository uses Renovate for automated dependency management, configured in `renovate.json5`. 

### Security Bump Workflow

For vulnerability alerts, Renovate is configured to run a specialized script `scripts/renovate-security-bump.sh`. This script:
1. Detects the current version from `unstructured/__version__.py` [scripts/renovate-security-bump.sh:18]().
2. Bumps the patch version or strips the `-dev` suffix [scripts/renovate-security-bump.sh:22-41]().
3. Updates the `CHANGELOG.md` with a "Security update" entry under a new version header [scripts/renovate-security-bump.sh:88-194]().

Sources: [renovate.json5:1-22](), [scripts/renovate-security-bump.sh:1-203]()

---

## Testing Dependency Isolation

To ensure that the "extras" system actually works and that core code doesn't accidentally depend on an optional package, the CI runs a tiered testing strategy.

### CI Testing Matrix

| Tier | Purpose | Target |
|------|---------|--------|
| **Unit Tests** | Full suite with all dependencies. | `make test` |
| **No Extras** | Validates core remains lightweight. | `make test-no-extras` |
| **Isolated Extras** | Installs exactly one extra and runs tests. | `make test-extra-<name>` |

Sources: [pyproject.toml:164-183](), [unstructured/utils.py:46-90]() (Test implementation logic)

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/build-opencv-wheels.yml](.github/workflows/build-opencv-wheels.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.github/workflows/partition-benchmark.yaml](.github/workflows/partition-benchmark.yaml)
- [.github/workflows/release-version-alert.yml](.github/workflows/release-version-alert.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [scripts/check-new-release-version.sh](scripts/check-new-release-version.sh)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [scripts/performance/benchmark_partition.py](scripts/performance/benchmark_partition.py)
- [scripts/performance/compare_benchmark.py](scripts/performance/compare_benchmark.py)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)

</details>



## Purpose and Scope

This document describes the build system infrastructure and continuous integration/continuous deployment (CI/CD) pipeline for the `unstructured` library. The repository utilizes a modern Python stack centered around `uv` for high-performance dependency resolution and GitHub Actions for automated quality gates.

**Key Components:**
1.  **uv Package Manager**: Replaces traditional `pip` and `pip-tools` for faster, reproducible installs using `uv.lock` [uv.lock:1-30]().
2.  **Makefile Orchestration**: Standardizes developer workflows across local and CI environments [Makefile:1-201]().
3.  **Multi-Matrix CI**: Validates the codebase across Python 3.11, 3.12, and 3.13 [ .github/workflows/ci.yml:19]().
4.  **Isolated Dependency Testing**: Ensures that optional "extras" (e.g., `pdf`, `docx`) function correctly when installed in isolation [ .github/workflows/ci.yml:138-161]().
5.  **Containerized Delivery**: Uses Wolfi-based Docker images for secure, minimal production deployments [Dockerfile:1-4]().

**Sources:** [Makefile:1-201](), [.github/workflows/ci.yml:1-203](), [uv.lock:1-30](), [Dockerfile:1-120]()

---

## Build System Architecture

The build system is structured to ensure that every Makefile target can be executed both locally by a developer and remotely by a GitHub Actions runner.

### Code Entity to Build System Mapping

The following diagram maps high-level build concepts to specific files and tools used in the repository.

Title: Build System Entity Mapping
```mermaid
graph TD
    subgraph "Project Configuration"
        PYP["pyproject.toml<br/>(Metadata & Extras)"]
        UVL["uv.lock<br/>(Pinned Dependencies)"]
    end

    subgraph "Orchestration"
        MK["Makefile<br/>(Entry Points)"]
    end

    subgraph "CI/CD Workflows"
        CI_YML[".github/workflows/ci.yml<br/>(Main Pipeline)"]
        DP_YML[".github/workflows/docker-publish.yml<br/>(CD Pipeline)"]
    end

    subgraph "Execution Tools"
        UV["uv<br/>(Installer)"]
        PYT["pytest<br/>(Test Runner)"]
        RUF["ruff<br/>(Linter/Formatter)"]
    end

    CI_YML -- "calls" --> MK
    DP_YML -- "calls" --> MK
    MK -- "invokes" --> UV
    UV -- "reads" --> PYP
    UV -- "reads" --> UVL
    MK -- "runs" --> PYT
    MK -- "runs" --> RUF
```
**Sources:** [Makefile:13-119](), [.github/workflows/ci.yml:1-15](), [Dockerfile:9-10]()

---

## Makefile Target Reference

The `Makefile` serves as the primary interface for the build system. It leverages `uv` to manage environments and execute tools without manual virtualenv activation.

### Installation and Environment Management
-   **`install`**: Synchronizes the local environment with all extras and groups enabled using `uv sync --locked --all-extras --all-groups` [Makefile:15-16]().
-   **`lock`**: Upgrades all dependencies and updates the `uv.lock` file [Makefile:20-21]().

### Quality Control (Linting & Formatting)
-   **`check`**: Runs `ruff` for linting and formatting, and validates the package version [Makefile:94-95]().
-   **`tidy`**: Automatically applies `ruff` formatting and safe fixes to the codebase [Makefile:115-118]().
-   **`check-licenses`**: Executes `scripts/check-licenses.sh` to ensure all third-party dependencies comply with project licensing [Makefile:104-105]().
-   **`check-version`**: Ensures the version in `CHANGELOG.md` matches the package version in `unstructured/__version__.py` using `scripts/version-sync.sh` [Makefile:108-112]().

### Testing Suite
The testing targets are designed for granularity, allowing developers to test specific document processors:
-   **`test`**: Runs the full suite using `uv run --no-sync pytest -n auto` for parallel execution [Makefile:33-36]().
-   **`test-no-extras`**: Runs a subset of tests (text, email, html, xml) that require no optional dependencies [Makefile:39-46]().
-   **Format-Specific Targets**: Targets like `test-extra-pdf-image` [Makefile:73-74]() or `test-extra-xlsx` [Makefile:90-91]() isolate testing to specific modules by running only relevant test files.

**Sources:** [Makefile:15-133]()

---

## Continuous Integration (CI) Pipeline

The CI pipeline in `.github/workflows/ci.yml` is the primary gatekeeper for code quality.

### Workflow Execution Logic

Title: CI Workflow Logic and Code Association
```mermaid
graph LR
    subgraph "Phase 1: Setup"
        S1["setup job<br/>.github/actions/base-cache"]
    end

    subgraph "Phase 2: Static Analysis"
        L1["lint job<br/>'make check'"]
        L2["shellcheck<br/>ludeeus/action-shellcheck"]
        L3["check-licenses<br/>'make check-licenses'"]
    end

    subgraph "Phase 3: Dynamic Analysis"
        T1["test_unit job<br/>'make test'"]
        T2["test_unit_no_extras<br/>'make test-no-extras'"]
        T3["test_unit_dependency_extras<br/>(Extra Matrix)"]
    end

    subgraph "Phase 4: Integration"
        I1["test_ingest_src<br/>test-ingest-src.sh"]
    end

    S1 --> L1
    S1 --> L2
    S1 --> L3
    L1 --> T1
    L1 --> T2
    T2 --> T3
    L1 --> I1
```
**Sources:** [.github/workflows/ci.yml:15-203]()

### Dependency Isolation Testing
A critical feature of the CI is the `test_unit_dependency_extras` job. It uses a matrix to install only specific extras (e.g., `csv`, `docx`, `pdf-image`) and run the corresponding `make test-extra-*` target [ .github/workflows/ci.yml:138-161](). This prevents "dependency bleed" where a feature accidentally relies on a package not listed in its specific extra group.

### System Dependencies in CI
Since partitioning often relies on system-level binaries, the CI runners install several non-Python packages:
-   `libmagic-dev`: For file type detection [ .github/workflows/ci.yml:102]().
-   `poppler-utils`: For PDF rendering [ .github/workflows/ci.yml:102]().
-   `libreoffice`: For Office document conversion [ .github/workflows/ci.yml:102]().
-   `tesseract-ocr` (pinned to v5.5.1): For OCR operations [ .github/workflows/ci.yml:86-111]().

**Sources:** [.github/workflows/ci.yml:84-114](), [.github/workflows/ci.yml:175-195]()

---

## Docker Build and Publishing

The project uses a multi-stage Docker build process defined in the `Dockerfile` and automated via `.github/workflows/docker-publish.yml`.

### Dockerfile Strategy
-   **Base Stage**: Uses `cgr.dev/chainguard/wolfi-base` for a reduced attack surface [Dockerfile:1]().
-   **System Provisioning**: Installs `tesseract`, `libreoffice`, and `poppler` via `apk` [Dockerfile:14-31]().
-   **Optimization**: Uses `uv sync` with `--no-group dev --no-group lint --no-group test` to keep the production image small [Dockerfile:75]().
-   **Model Pre-caching**: Runs `initialize()` and `UnstructuredTableTransformerModel` initialization during the build to bake ML models into the image layer [Dockerfile:77-78]().
-   **Security Hardening**: Replaces standard OpenCV wheels with a source-built variant to avoid vulnerable `ffmpeg` versions [Dockerfile:80-114]().

### Multi-Arch Publishing
The `docker-publish.yml` workflow builds and pushes images for both `linux/amd64` and `linux/arm64` [ .github/workflows/docker-publish.yml:28-31](). It uses a two-step process:
1.  **Build & Test**: Builds the image and runs `make docker-test` and `make docker-smoke-test` to ensure container integrity [ .github/workflows/docker-publish.yml:64-65]().
2.  **Manifest Creation**: Combines the architecture-specific images into a single multi-arch manifest pushed to `quay.io/unstructured-io/unstructured` [ .github/workflows/docker-publish.yml:101-107]().

**Sources:** [Dockerfile:1-120](), [.github/workflows/docker-publish.yml:1-108](), [Makefile:144-171]()

---

## Security and Performance Analysis

### Security Scanning
The repository utilizes CodeQL for static analysis, targeting the Python language to detect vulnerabilities and errors [ .github/workflows/codeql-analysis.yml:12-77]().

### Performance Benchmarking
Automated benchmarking is integrated into the CI flow via `scripts/performance/benchmark_partition.py` and `scripts/performance/compare_benchmark.py` to track partitioning speed and resource usage across versions [ .github/workflows/partition-benchmark.yaml]().

### Ingest Test Fixtures
To maintain consistency in data extraction, the `Ingest Test Fixtures Update PR` workflow allows manual triggering of fixture updates. It runs the ingest suite with `OVERWRITE_FIXTURES="true"` and automatically creates a PR with updated expected outputs in `test_unstructured_ingest/expected-structured-output` [ .github/workflows/ingest-test-fixtures-update-pr.yml:78-123]().

**Sources:** [.github/workflows/codeql-analysis.yml:12-77](), [.github/workflows/ingest-test-fixtures-update-pr.yml:1-131](), [Makefile:192-201]()

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/build-opencv-wheels.yml](.github/workflows/build-opencv-wheels.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)

</details>



## Purpose and Scope

This page documents the Docker containerization and deployment infrastructure for the `unstructured` repository. It covers the `Dockerfile` configuration, build processes, multi-architecture image publishing, testing strategies, and container registry workflows.

For information about dependency management within the container, see [11.1 Dependency Management](). For CI/CD workflows that consume Docker images, see [11.2 Build System and CI/CD](). For system-level environment setup outside containers, see [11.4 Environment Setup Scripts]().

---

## Dockerfile Architecture

The `unstructured` repository uses a multi-stage Dockerfile based on **Chainguard's wolfi-base** image, which provides a minimal, security-focused Linux distribution.

### Base Image and System Dependencies

```mermaid
graph TB
    subgraph "Base Image Layer"
        WolfiBase["cgr.dev/chainguard/wolfi-base:latest<br/>Minimal Linux distribution"]
    end
    
    subgraph "System Packages"
        WolfiBase --> APK["apk package manager"]
        APK --> CorePkgs["Core packages<br/>python-3.12, libxml2, glib"]
        APK --> DocProcessing["Document processing<br/>poppler-utils, libreoffice"]
        APK --> OCR["OCR tools<br/>tesseract + tessdata"]
        APK --> BuildTools["Build tools<br/>cmake, bash, libmagic, wget, git"]
        APK --> Fonts["Fonts<br/>font-ubuntu, fontconfig"]
    end
    
    subgraph "Tesseract Configuration"
        OCR --> TessData["Clone tessdata repo<br/>Copy *.traineddata"]
        OCR --> TessConfigs["Clone tessconfigs repo<br/>Copy configs/"]
        TessData --> TessPrefix["TESSDATA_PREFIX=/usr/local/share/tessdata"]
    end
    
    subgraph "LibreOffice Setup"
        DocProcessing --> Symlinks["Symlinks<br/>/usr/bin/libreoffice<br/>/usr/bin/soffice"]
        DocProcessing --> InitScript["initialize-libreoffice.sh<br/>Non-root user config"]
    end
```

**Sources:** [Dockerfile:1-37]()

The `Dockerfile` installs system dependencies through the `apk` package manager with retry logic [Dockerfile:14-22](). Key components include:

- **Python 3.12** as the primary runtime [Dockerfile:3]().
- **Poppler** and **LibreOffice** for document conversion [Dockerfile:19]().
- **Tesseract** for OCR, with full language data and configurations cloned from GitHub [Dockerfile:23-30]().
- Font packages (`font-ubuntu`, `fontconfig`) for proper rendering [Dockerfile:35-36]().

### User Configuration and Permissions

```mermaid
graph TB
    subgraph "User Setup"
        Root["Root user<br/>Initial setup"] --> CreateUser["adduser notebook-user<br/>UID=1000, GID=1000"]
        CreateUser --> ChownApp["chown -R notebook-user:notebook-user /app"]
        ChownApp --> SwitchUser["USER notebook-user<br/>Switch to non-root"]
    end
    
    subgraph "LibreOffice Initialization"
        SwitchUser --> InitLO["initialize-libreoffice.sh<br/>Run as notebook-user"]
        InitLO --> LOConfig["~/.config/libreoffice<br/>User-specific config"]
    end
    
    subgraph "Security Model"
        Root --> RootInstall["System package installation"]
        RootInstall --> HandOff["Hand off /app ownership"]
        HandOff --> NonRoot["All runtime as notebook-user"]
    end
```

**Sources:** [Dockerfile:39-66]()

The container follows security best practices by:
1. Creating a non-root user `notebook-user` with UID/GID 1000 [Dockerfile:41-42]().
2. Transferring ownership of `/app` before switching users [Dockerfile:59]().
3. Running all application code as the non-root user [Dockerfile:61]().
4. Initializing LibreOffice config as the non-root user via `initialize-libreoffice.sh` to avoid permission issues [Dockerfile:64-66]().

### Python Environment and OpenCV CVE Workaround

The Python environment is managed by `uv` [Dockerfile:55](). A critical security step involves replacing standard OpenCV wheels to mitigate CVEs associated with bundled FFmpeg versions.

```mermaid
graph TB
    subgraph "UV Installation"
        UVBinary["Copy uv binary from<br/>ghcr.io/astral-sh/uv:latest"] --> UVSystem["/usr/local/bin/uv<br/>System-wide availability"]
    end
    
    subgraph "Python Dependency Installation"
        CopyFiles["COPY pyproject.toml uv.lock README.md"]
        CopyFiles --> UVSync["uv sync --locked --all-extras<br/>--no-group dev/lint/test/release"]
    end
    
    subgraph "OpenCV CVE Workaround"
        UVSync --> DetectArch["Detect ARCH (uname -m)"]
        DetectArch --> FetchWheel["wget source-built wheel<br/>WITH_FFMPEG=OFF"]
        FetchWheel --> VerifySHA["Verify SHA256 Hash"]
        VerifySHA --> UninstallCV["uv pip uninstall all opencv variants"]
        UninstallCV --> InstallCustom["uv pip install custom wheel"]
    end
    
    subgraph "Model Initialization"
        InstallCustom --> TokenizeInit["Initialize spaCy model<br/>unstructured.nlp.tokenize._get_nlp"]
        TokenizeInit --> InitModels["Initialize partition models<br/>unstructured.partition.model_init.initialize"]
    end
```

**Sources:** [Dockerfile:54-115]()

Key aspects of the environment setup:
1. **UV Sync**: Uses `uv sync --locked` for reproducible builds [Dockerfile:75]().
2. **OpenCV Mitigation**: Replaces PyPI wheels (containing vulnerable FFmpeg 5.1.x) with a source-built `opencv-contrib-python-headless` wheel compiled with `WITH_FFMPEG=OFF` [Dockerfile:80-92]().
3. **SHA-256 Validation**: The custom wheel is verified against architecture-specific hashes (`OPENCV_SHA256_aarch64` and `OPENCV_SHA256_x86_64`) before installation [Dockerfile:102-109]().
4. **Pre-downloaded Models**: Triggers model initialization for spaCy and table transformers during build to ensure they are available offline [Dockerfile:76-78]().

---

## Build Process

### docker-build.sh Script

The primary build script provides a consistent interface for building Docker images with caching and multi-platform support.

```mermaid
graph LR
    subgraph "Build Configuration"
        EnvVars["Environment Variables<br/>DOCKER_REPOSITORY<br/>DOCKER_IMAGE<br/>DOCKER_BUILD_PLATFORM"]
    end
    
    subgraph "Build Command Construction"
        EnvVars --> BaseCmd["docker buildx build --load<br/>-f Dockerfile"]
        BaseCmd --> BuildKit["--build-arg BUILDKIT_INLINE_CACHE=1"]
        BuildKit --> Cache["--cache-from $DOCKER_REPOSITORY:latest"]
        Cache --> Tag["-t $DOCKER_IMAGE"]
    end
    
    subgraph "Platform Selection"
        Tag --> CheckPlatform{"DOCKER_BUILD_PLATFORM set?"}
        CheckPlatform -->|Yes| AddPlatform["--platform=$DOCKER_BUILD_PLATFORM"]
        CheckPlatform -->|No| NoPlatform["Build for current platform"]
    end
    
    subgraph "Execution"
        AddPlatform --> Execute["DOCKER_BUILDKIT=1<br/>Execute build command"]
        NoPlatform --> Execute
    end
```

**Sources:** [scripts/docker-build.sh:1-19]()

The script [scripts/docker-build.sh]() implements:
- **BuildKit inline caching** to speed up subsequent builds [scripts/docker-build.sh:8]().
- **Layer caching** from the latest production image [scripts/docker-build.sh:10]().
- **Optional platform targeting** via `DOCKER_BUILD_PLATFORM` [scripts/docker-build.sh:14-16]().

### Makefile Docker Targets

The `Makefile` provides convenient targets for Docker operations in local development.

| Target | Purpose | Implementation |
|--------|---------|----------------|
| `docker-build` | Builds the image using `scripts/docker-build.sh` | [Makefile:144-145]() |
| `docker-start-bash` | Starts an interactive bash shell in the container | [Makefile:148-149]() |
| `docker-start-dev` | Mounts local directory for live development | [Makefile:152-155]() |
| `docker-test` | Runs `pytest` suite inside container with volume mounts | [Makefile:158-167]() |
| `docker-smoke-test` | Executes `scripts/docker-smoke-test.sh` | [Makefile:170-171]() |

The `docker-test` target [Makefile:162-167]() mounts `test_unstructured` as a volume and runs `uv sync` inside the container to ensure the test environment is synchronized before running `pytest`.

---

## Multi-Architecture Publishing

### GitHub Actions Workflow

The repository publishes Docker images to Quay.io for both AMD64 and ARM64 architectures through a multi-stage workflow in `docker-publish.yml`.

```mermaid
graph TB
    subgraph "Trigger"
        PushMain["git push to main<br/>OR workflow_dispatch"]
    end
    
    subgraph "set-short-sha Job"
        PushMain --> ShortSHA["Extract short SHA<br/>github.sha | cut -c1-7"]
    end
    
    subgraph "build-images Job"
        ShortSHA --> Matrix["Matrix strategy<br/>linux/amd64 on opensource-linux-8core<br/>linux/arm64 on ubuntu-24.04-arm"]
        
        Matrix --> BuildArch["Build architecture image<br/>docker buildx build --platform"]
        BuildArch --> TestArch["Test image<br/>make docker-test<br/>make docker-smoke-test"]
        TestArch --> PushBuildRepo["Push to build repository<br/>arch-SHORT_SHA"]
    end
    
    subgraph "publish-images Job"
        PushBuildRepo --> PullImages["Pull both architecture images"]
        PullImages --> TagCache["Tag cache images<br/>amd64, arm64"]
        TagCache --> CreateManifest["Create multi-arch manifests"]
        
        CreateManifest --> Latest[":latest"]
        CreateManifest --> SHATag[":SHORT_SHA"]
        CreateManifest --> VersionTag[":VERSION from __version__.py"]
    end
```

**Sources:** [.github/workflows/docker-publish.yml:1-108]()

### Image Tagging and Manifests

The `publish-images` job pulls the architecture-specific images from the build repository and creates a multi-arch manifest [.github/workflows/docker-publish.yml:101-107](). It tags the images with `latest`, the short git commit SHA, and the version string extracted from `unstructured/__version__.py` [.github/workflows/docker-publish.yml:105-106]().

---

## Testing and Validation

### docker-smoke-test.sh

The smoke test provides fast validation that the container can perform basic partitioning operations.

```mermaid
graph TB
    subgraph "Test Orchestration"
        SetImage["DOCKER_IMAGE=${DOCKER_IMAGE:-unstructured:dev}"]
        SetImage --> StartContainer["docker run -dt --rm<br/>--name unstructured-smoke-test"]
        StartContainer --> AwaitRunning["Wait for container status=='running'"]
    end
    
    subgraph "Test Execution"
        AwaitRunning --> CopyTests["docker cp test_unstructured_ingest<br/>Copy test directory"]
        CopyTests --> ChownTests["docker exec -u root<br/>chown notebook-user"]
        ChownTests --> RunLocalIngest["docker exec<br/>/app/test_unstructured_ingest/src/local.sh"]
    end
    
    subgraph "Cleanup"
        RunLocalIngest --> StopContainer["trap stop_container EXIT<br/>Ensure cleanup on failure"]
    end
```

**Sources:** [scripts/docker-smoke-test.sh:1-48]()

The script starts the container in detached mode [scripts/docker-smoke-test.sh:19](), copies the ingest test suite into it [scripts/docker-smoke-test.sh:42](), and executes the local ingest test script [scripts/docker-smoke-test.sh:44]().

### CI Integration

Docker is used in multiple CI workflows:
- **`ci.yml`**: The `test_unit` and `test_ingest_src` jobs use Docker containers to run isolated tests [.github/workflows/ci.yml:72-226]().
- **`docker-publish.yml`**: Validates images using `docker-smoke-test` before pushing to Quay.io [.github/workflows/docker-publish.yml:65]().

**Sources:** [.github/workflows/ci.yml:72-226](), [.github/workflows/docker-publish.yml:65](), [scripts/docker-smoke-test.sh:1-48]()

---

# Page: Environment Setup Scripts

# Environment Setup Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/performance/.gitignore](scripts/performance/.gitignore)
- [scripts/performance/README.md](scripts/performance/README.md)
- [scripts/performance/benchmark-local.sh](scripts/performance/benchmark-local.sh)
- [scripts/performance/benchmark.sh](scripts/performance/benchmark.sh)
- [scripts/performance/get-stats-name.sh](scripts/performance/get-stats-name.sh)
- [scripts/performance/profile.sh](scripts/performance/profile.sh)
- [scripts/performance/requirements.txt](scripts/performance/requirements.txt)
- [scripts/performance/run_partition.py](scripts/performance/run_partition.py)
- [scripts/setup_al2.sh](scripts/setup_al2.sh)
- [scripts/setup_ubuntu.sh](scripts/setup_ubuntu.sh)
- [scripts/shellcheck.sh](scripts/shellcheck.sh)
- [scripts/version-sync.sh](scripts/version-sync.sh)

</details>



## Purpose and Scope

This document describes the environment setup scripts that provision development environments for the `unstructured` repository. These scripts install all system-level dependencies required to develop, test, and run the document processing pipeline on Ubuntu and Amazon Linux 2 systems. It also covers utility scripts for version synchronization and performance profiling.

For Docker-based environment setup and deployment, see [Docker and Deployment](#11.3). For dependency management within Python (via `pyproject.toml` and `uv`), see [Dependency Management](#11.1).

---

## Overview

The repository provides two primary environment setup scripts that automate the installation of system dependencies:

| Script | Target OS | Package Manager | Primary Use Case |
|--------|-----------|----------------|------------------|
| `setup_ubuntu.sh` | Ubuntu (Debian-based) | `apt` | Development environments, CI/CD |
| `setup_al2.sh` | Amazon Linux 2 | `yum` | AWS EC2 instances, Amazon-specific deployments |

Both scripts require a username parameter and perform similar functions:
- Install Python via `pyenv`
- Install OCR dependencies (Tesseract)
- Install document processing tools (LibreOffice, poppler-utils)
- Configure the user's shell environment

**Sources:** [scripts/setup_ubuntu.sh:1-101](), [scripts/setup_al2.sh:1-113]()

---

## Setup Workflow and Architecture

The following diagram illustrates the high-level workflow of both setup scripts:

### System Provisioning Flow
```mermaid
flowchart TD
    Start["Script Invocation<br/>./setup_ubuntu.sh USERNAME<br/>./setup_al2.sh USERNAME"]
    
    CheckUser{"User parameter<br/>provided?"}
    Start --> CheckUser
    CheckUser -->|No| Error["Exit with usage message"]
    CheckUser -->|Yes| CheckRoot
    
    CheckRoot{"Running as root?"}
    CheckRoot -->|Yes| NoSudo["Set sudo=''"]
    CheckRoot -->|No| HasSudo{"sudo available?"}
    HasSudo -->|No| SudoError["Exit: Install sudo"]
    HasSudo -->|Yes| UseSudo["Set sudo='sudo'"]
    
    NoSudo --> UpdatePkg
    UseSudo --> UpdatePkg
    
    UpdatePkg["Update package manager<br/>apt/yum update -y"]
    UpdatePkg --> InstallUtils["Install build utilities<br/>gcc, wget, make, etc."]
    
    InstallUtils --> InstallGit["Install git"]
    InstallGit --> InstallPyenv
    
    subgraph PyenvSetup["Python Environment Setup"]
        InstallPyenv["Install Python build deps<br/>zlib, ssl, readline, etc."]
        InstallPyenv --> DownloadPyenv["Download pyenv via curl"]
        DownloadPyenv --> ConfigureBashrc["Configure .bashrc<br/>PYENV_ROOT, PATH, init"]
        ConfigureBashrc --> InstallPython["pyenv install 3.12"]
    end
    
    InstallPython --> OCRDeps
    
    subgraph OCRSetup["OCR Dependencies"]
        OCRDeps["Install OpenCV deps<br/>libgl1/mesa-libGL"]
        OCRDeps --> Poppler["Install poppler-utils<br/>PDF rendering"]
        Poppler --> InstallTess
        
        InstallTess{"Ubuntu or AL2?"}
        InstallTess -->|Ubuntu| TessUbuntu["Add PPA repo<br/>Install tesseract-ocr 5"]
        InstallTess -->|AL2| TessAL2["Build from source<br/>leptonica → tesseract"]
        
        TessUbuntu --> TessLang["Install language data<br/>tesseract-ocr-rus"]
        TessAL2 --> TessLangAL2["Clone tessdata<br/>Copy to /usr/local/share"]
    end
    
    TessLang --> Office
    TessLangAL2 --> Office
    
    Office["Install LibreOffice & pandoc<br/>Document conversion"]
    Office --> Libmagic["Install libmagic<br/>File type detection"]
    
    Libmagic --> UbuntuCleanup{"Ubuntu?"}
    UbuntuCleanup -->|Yes| Needrestart["Remove needrestart override"]
    UbuntuCleanup -->|No| Complete
    Needrestart --> Complete["Setup Complete"]
```

**Sources:** [scripts/setup_ubuntu.sh:1-101](), [scripts/setup_al2.sh:1-113]()

---

## Ubuntu Setup Script (`setup_ubuntu.sh`)

### Script Invocation and Permission Management

The Ubuntu setup script begins with parameter validation and sudo configuration:

[scripts/setup_ubuntu.sh:4-23]()

The script detects whether it's running as root and sets the `sudo` variable accordingly. It also installs sudo if running as root but sudo is not present.

### Package Update with Interactive Service Restart Handling

A unique feature of the Ubuntu script is handling the `needrestart` service, which can block unattended upgrades by prompting for user input:

[scripts/setup_ubuntu.sh:28-37]()

The script temporarily disables interactive mode by creating a configuration file at `/etc/needrestart/conf.d/99z_temp_disable.conf` that sets `$nrconf{restart} = 'a'` (automatic restart). This configuration is removed at the end of the script [scripts/setup_ubuntu.sh:98-100]().

### Python Environment Setup via pyenv

The script installs Python via `pyenv` in a user-specific installation:

### Ubuntu Python Setup Logic
```mermaid
flowchart LR
    InstallDeps["Install Python<br/>build dependencies<br/>line 49"]
    
    InstallDeps --> RunAsUser["Execute as target user<br/>sudo -u USER_ACCOUNT -i<br/>line 51"]
    
    RunAsUser --> CheckPyenv{"~/.pyenv<br/>exists?"}
    
    CheckPyenv -->|No| Download["curl https://pyenv.run<br/>line 54"]
    CheckPyenv -->|Yes| Skip["Skip installation"]
    
    Download --> ModifyBashrc["Remove old pyenv config<br/>lines 56-64"]
    ModifyBashrc --> AddConfig["Add fresh config<br/>PYENV_ROOT, PATH, init<br/>lines 67-72"]
    AddConfig --> InstallPy["pyenv install 3.12<br/>line 75"]
    
    InstallPy --> Complete["Python ready"]
    Skip --> Complete
```

**Sources:** [scripts/setup_ubuntu.sh:48-77]()

The script uses a here-document (`<<'EOF'`) to execute commands as the target user, ensuring pyenv is installed in their home directory rather than root's.

### OCR and Document Processing Dependencies

The Ubuntu script installs Tesseract OCR version 5 from a PPA repository:

[scripts/setup_ubuntu.sh:89-92]()

This approach is simpler than building from source and provides a recent Tesseract version (5.x) with language data packages (e.g., `tesseract-ocr-rus` for Russian).

---

## Amazon Linux 2 Setup Script (`setup_al2.sh`)

### Building Tesseract from Source

The AL2 script includes a multi-step build process for Tesseract because recent versions are not available in standard AL2 repositories:

### AL2 Tesseract Build Pipeline
```mermaid
flowchart TD
    Start["Install build dependencies<br/>opencv, perl-core, libpng, etc.<br/>line 86"]
    
    Start --> Leptonica["Build leptonica 1.75.1<br/>Tesseract dependency"]
    
    subgraph LeptonicaBuild["Leptonica Build"]
        Leptonica --> LeptDL["wget leptonica-1.75.1.tar.gz<br/>line 88"]
        LeptDL --> LeptExtract["tar -xzvf<br/>line 89"]
        LeptExtract --> LeptConfigure["./configure && make<br/>line 91"]
        LeptInstall["sudo make install<br/>line 91"]
    end
    
    LeptInstall --> AutoconfArchive["Build autoconf-archive<br/>Tesseract dependency"]
    
    subgraph AutoconfBuild["Autoconf Archive Build"]
        AutoconfArchive --> AutoconfDL["wget autoconf-archive-2017.09.28<br/>line 94"]
        AutoconfDL --> AutoconfExtract["tar -xvf<br/>line 95"]
        AutoconfExtract --> AutoconfConfigure["./configure && make<br/>line 97"]
        AutoconfInstall["sudo make install<br/>line 97"]
        CopyM4["Copy m4 macros to /usr/share/aclocal<br/>line 98"]
    end
    
    CopyM4 --> Tesseract["Build Tesseract"]
    
    subgraph TesseractBuild["Tesseract Build"]
        Tesseract --> TessClone["git clone tesseract-ocr<br/>depth 1<br/>line 101"]
        TessClone --> SetPKG["export PKG_CONFIG_PATH<br/>line 103"]
        SetPKG --> Autogen["./autogen.sh<br/>line 104"]
        Autogen --> TessConfigure["./configure && make<br/>line 105"]
        TessInstall["sudo make install<br/>line 105"]
    end
    
    TessInstall --> Tessdata["Install language data"]
    
    subgraph TessdataInstall["Language Data"]
        Tessdata --> CloneTess["git clone tessdata repo<br/>line 108"]
        CloneTess --> CopyData["Copy all .traineddata files<br/>to /usr/local/share/tessdata<br/>line 109"]
    end
    
    CopyData --> Complete["Tesseract ready"]
```

**Sources:** [scripts/setup_al2.sh:84-110]()

---

## Version Synchronization (`version-sync.sh`)

The `version-sync.sh` script ensures that version strings across the codebase remain consistent with the `CHANGELOG.md` source of truth.

### Functionality and Regex
The script uses three primary regex patterns to identify versions:
- `RE_SEMVER_FULL`: Matches full semantic versions including pre-releases and build metadata [scripts/version-sync.sh:68]().
- `RE_RELEASE`: Matches standard `x.x.x` release versions [scripts/version-sync.sh:69]().
- `RE_API_RELEASE`: Matches `vx.x.x` versions used in API routes [scripts/version-sync.sh:70]().

### Workflow
1. **Source Extraction**: It pulls the latest version from `CHANGELOG.md` [scripts/version-sync.sh:72-74]().
2. **Main Comparison**: It fetches `origin/main` to compare the current version against the published version to prevent duplicate release commits [scripts/version-sync.sh:108-111]().
3. **Replacement**: It uses `sed` (requiring version >= 4.3) to update target files [scripts/version-sync.sh:143-147]().
4. **Validation**: The `-c` flag allows running in "check" mode, which exits with code 1 if files are out of sync without modifying them [scripts/version-sync.sh:148-157]().

**Sources:** [scripts/version-sync.sh:1-171]()

---

## Performance Profiling and Benchmarking

The repository includes tools for both high-level benchmarking and deep-dive profiling of the partitioning logic.

### Performance Benchmarking (`benchmark.sh`)

The benchmarking suite executes partitioning against a standard set of documents to track execution time across different architectures and git hashes.

- **Orchestration**: `benchmark.sh` handles environment setup (Docker or local) and publishes results to S3 if `PUBLISH_RESULTS=true` [scripts/performance/benchmark.sh:35-67]().
- **Execution**: `benchmark-local.sh` iterates through files in `scripts/performance/docs/`, applying specific strategies (e.g., `hi_res` for layout-parser papers) and recording average times [scripts/performance/benchmark-local.sh:16-39]().
- **System Stats**: `get-stats-name.sh` generates a string representing the CPU, GPU (via `nvidia-smi`), and Memory of the test machine [scripts/performance/get-stats-name.sh:8-21]().

### Profiling System (`profile.sh`)

The profiling script provides interactive visualization of how time and memory are spent.

| Tool | Purpose | Output Format |
|------|---------|---------------|
| `cProfile` | Time profiling | `.prof` files |
| `memray` | Memory profiling | `.bin` files, HTML flamegraphs |
| `flameprof` | Visualization | SVG flamegraphs |
| `snakeviz` | Visualization | Interactive browser view |
| `speedscope` | Visualization | `.speedscope` files |

**Execution Logic:**
- **Run Mode**: Executes `run_partition.py` (which calls `unstructured.partition.auto.partition`) under the selected profiler [scripts/performance/run_partition.py:17]().
- **View Mode**: Provides options to view existing results. In headless contexts, it defaults to `memray tree`, `summary`, or `stats` [scripts/performance/profile.sh:78-115]().

**Sources:** [scripts/performance/benchmark.sh:1-68](), [scripts/performance/benchmark-local.sh:1-43](), [scripts/performance/profile.sh:1-211](), [scripts/performance/run_partition.py:1-20]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/embed/test_openai.py](test_unstructured/embed/test_openai.py)
- [test_unstructured/embed/test_voyageai.py](test_unstructured/embed/test_voyageai.py)
- [test_unstructured/staging/test_datasaur.py](test_unstructured/staging/test_datasaur.py)
- [test_unstructured/test_utils.py](test_unstructured/test_utils.py)
- [test_unstructured_ingest/src/local-embed-octoai.sh](test_unstructured_ingest/src/local-embed-octoai.sh)
- [test_unstructured_ingest/src/local-embed-vertexai.sh](test_unstructured_ingest/src/local-embed-vertexai.sh)
- [test_unstructured_ingest/src/local-embed-voyageai.sh](test_unstructured_ingest/src/local-embed-voyageai.sh)
- [unstructured/embed/__init__.py](unstructured/embed/__init__.py)
- [unstructured/embed/bedrock.py](unstructured/embed/bedrock.py)
- [unstructured/embed/huggingface.py](unstructured/embed/huggingface.py)
- [unstructured/embed/interfaces.py](unstructured/embed/interfaces.py)
- [unstructured/embed/octoai.py](unstructured/embed/octoai.py)
- [unstructured/embed/openai.py](unstructured/embed/openai.py)
- [unstructured/embed/vertexai.py](unstructured/embed/vertexai.py)
- [unstructured/embed/voyageai.py](unstructured/embed/voyageai.py)
- [unstructured/staging/datasaur.py](unstructured/staging/datasaur.py)
- [unstructured/utils.py](unstructured/utils.py)

</details>



## Purpose and Scope

This document covers the general-purpose utility functions and helper classes provided by the `unstructured` library. These utilities support core partitioning operations across all document types, providing reusable functionality for spatial analysis, data extraction, file handling, embedding generation, and text processing.

For information about bounding box operations and spatial analysis, see [Bounding Box Analysis](#12.1). For details on regular expression patterns and data extraction functions, see [Data Extraction Patterns](#12.2).

## Utility Categories

The utilities in the codebase are organized into several functional categories:

| Category | Primary Modules | Purpose |
|----------|----------------|---------|
| **Spatial Analysis** | `unstructured.utils` | Bounding box operations, overlap detection, coordinate validation. |
| **Data Extraction** | `unstructured.cleaners.extract`, `unstructured.nlp.patterns` | Pattern-based extraction of structured data (emails, IPs, phone numbers). |
| **File Operations** | `unstructured.utils` | JSONL serialization, thread-safe file handling, temp file detection. |
| **Dependency Management** | `unstructured.utils` | Runtime dependency checking with `@requires_dependencies` decorator. |
| **Embedding Encoders** | `unstructured.embed.*` | Interfaces and implementations for OpenAI, HuggingFace, Bedrock, VertexAI, and VoyageAI. |
| **Staging Adapters** | `unstructured.staging.*` | Format conversion for downstream tools like Datasaur. |
| **Functional Utilities** | `unstructured.utils` | Lazy property evaluation, iterable helpers (`first`, `only`). |

## Integration with Core Systems

The following diagram illustrates how various utility modules interact with the partitioning and embedding entry points.

### System Utility Architecture
```mermaid
graph TB
    subgraph "Partitioning & Embedding"
        PDF["partition_pdf"]
        Embed["BaseEmbeddingEncoder"]
        Stage["stage_for_datasaur"]
    end
    
    subgraph "unstructured.utils"
        BBox["Bounding Box Functions<br/>Box TypeAlias<br/>calculate_overlap_percentage"]
        Text["Text Analysis<br/>ngrams<br/>calculate_shared_ngram_percentage"]
        File["File Utilities<br/>save_as_jsonl<br/>FileHandler<br/>is_temp_file_path"]
        Deps["requires_dependencies<br/>decorator"]
        Iter["Iterable Helpers<br/>first<br/>only"]
    end
    
    subgraph "unstructured.embed"
        OpenAI["OpenAIEmbeddingEncoder"]
        HF["HuggingFaceEmbeddingEncoder"]
        Voyage["VoyageAIEmbeddingEncoder"]
    end
    
    PDF --> BBox
    PDF --> Text
    PDF --> Deps
    PDF --> File
    
    Embed --> OpenAI
    Embed --> HF
    Embed --> Voyage
    
    OpenAI --> Deps
    HF --> Deps
    Voyage --> Deps
    
    Stage --> Text
```

**Sources:** [unstructured/utils.py:1-218](), [unstructured/embed/interfaces.py:15-40](), [unstructured/staging/datasaur.py:6-24]()

## Type Definitions and Coordinates

The utilities module defines foundational type aliases for spatial coordinates used throughout the codebase:

```python
# From unstructured/utils.py
Box: TypeAlias = Tuple[float, float, float, float]  # [x_bl, y_bl, x_tr, y_tr]
Point: TypeAlias = Tuple[float, float]
Points: TypeAlias = Tuple[Point, ...]
```

These types represent bounding boxes in a bottom-left/top-right format [unstructured/utils.py:36-39](). The consistent use of these type aliases ensures proper coordinate handling across all document processors.

**Sources:** [unstructured/utils.py:36-39]()

## Dependency Management

The `@requires_dependencies` decorator [unstructured/utils.py:80-117]() provides runtime validation of optional dependencies, enabling graceful degradation when document-specific dependencies (like `langchain_openai` or `voyageai`) are not installed.

### Dependency Resolution Flow
```mermaid
graph LR
    subgraph "Decorator Application"
        Func["@requires_dependencies<br/>extras='openai'"]
        Wrapper["wrapper / wrapper_async"]
        Check["dependency_exists<br/>cached with lru_cache"]
        Import["importlib.import_module"]
    end
    
    Func --> Wrapper
    Wrapper --> Check
    Check --> Import
    
    Import -->|Success| Execute["Execute function"]
    Import -->|ImportError| Raise["Raise ImportError<br/>with pip install instructions"]
```

This decorator is used extensively to protect embedding encoders [unstructured/embed/openai.py:21-21]() and format-specific partitioners.

**Sources:** [unstructured/utils.py:80-128](), [test_unstructured/test_utils.py:46-90]()

## Embedding Encoders

The `unstructured.embed` sub-package provides a standardized interface for generating vector embeddings from document elements. All encoders inherit from `BaseEmbeddingEncoder` [unstructured/embed/interfaces.py:15-15]().

### Supported Providers
*   **OpenAI**: Uses `langchain_openai` to access models like `text-embedding-ada-002` [unstructured/embed/openai.py:17-30]().
*   **HuggingFace**: Local execution using `sentence-transformers` via `langchain_huggingface` [unstructured/embed/huggingface.py:17-32]().
*   **VoyageAI**: Features automatic batching based on token limits [unstructured/embed/voyageai.py:88-129]() and support for contextualized models [unstructured/embed/voyageai.py:144-160]().
*   **Bedrock & VertexAI**: Cloud-native embedding services from AWS and GCP [unstructured/embed/bedrock.py:17-39](), [unstructured/embed/vertexai.py:20-40]().

**Sources:** [unstructured/embed/interfaces.py:1-40](), [unstructured/embed/__init__.py:11-19]()

## File and Serialization Operations

### JSONL Serialization
The utilities provide efficient JSONL (JSON Lines) serialization for element collections, commonly used for exporting results [unstructured/utils.py:70-78]().

### Temporary File Detection
`is_temp_file_path()` [unstructured/utils.py:61-67]() determines if a path resides in the system's temporary directory, which is critical for internal cleanup logic.

### Telemetry
The library includes a lightweight telemetry ping [unstructured/utils.py:181-211]() that can be opted into via `UNSTRUCTURED_TELEMETRY_ENABLED=true` [unstructured/utils.py:173-179]().

**Sources:** [unstructured/utils.py:61-211](), [test_unstructured/test_utils.py:34-43]()

## Staging Adapters

Staging utilities convert `unstructured` elements into formats required by external labeling or storage tools. For example, `stage_for_datasaur` [unstructured/staging/datasaur.py:6-24]() maps elements and optional entities into the specific dictionary structure expected by the Datasaur platform.

**Sources:** [unstructured/staging/datasaur.py:1-36]()

---

# Page: Bounding Box Analysis

# Bounding Box Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/partition/utils/test_sorting.py](test_unstructured/partition/utils/test_sorting.py)
- [unstructured/partition/pdf_image/analysis/__init__.py](unstructured/partition/pdf_image/analysis/__init__.py)
- [unstructured/partition/pdf_image/analysis/bbox_visualisation.py](unstructured/partition/pdf_image/analysis/bbox_visualisation.py)
- [unstructured/partition/pdf_image/analysis/layout_dump.py](unstructured/partition/pdf_image/analysis/layout_dump.py)
- [unstructured/partition/pdf_image/analysis/processor.py](unstructured/partition/pdf_image/analysis/processor.py)
- [unstructured/partition/pdf_image/analysis/tools.py](unstructured/partition/pdf_image/analysis/tools.py)
- [unstructured/partition/utils/sorting.py](unstructured/partition/utils/sorting.py)
- [unstructured/partition/utils/xycut.py](unstructured/partition/utils/xycut.py)

</details>



## Purpose and Scope

This document describes the bounding box analysis utilities in the `unstructured` repository. These functions provide spatial relationship detection between document elements by analyzing their coordinate boundaries. The system identifies nested elements, overlapping regions, and calculates precise overlap metrics to support quality assurance, layout analysis, and sorting.

The bounding box utilities are primarily used for:
- Detecting overlapping or nested elements in document layouts [unstructured/utils.py:673-680]().
- Calculating spatial overlap percentages between elements [unstructured/utils.py:403-408]().
- Classifying overlap types based on spatial and textual characteristics [unstructured/utils.py:452-460]().
- Sorting elements based on their spatial position using XY-cut or basic coordinate sorting [unstructured/partition/utils/sorting.py:99-104]().
- Visualizing layout detection results for debugging and analysis [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:48-60]().

**Sources:** [unstructured/utils.py:375-746](), [unstructured/partition/utils/sorting.py:17-187](), [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:57-60]()

---

## Coordinate System and Box Format

The bounding box analysis system uses standardized coordinate representations defined at the module level.

### Type Definitions

The system defines core type aliases and dataclasses for spatial coordinates:

```python
# Box format: [x_bottom_left, y_bottom_left, x_top_right, y_top_right]
Box: TypeAlias = Tuple[float, float, float, float]
Point: TypeAlias = Tuple[float, float]
Points: TypeAlias = Tuple[Point, ...]

@dataclass
class BBox:
    points: tuple[int, int, int, int]
    labels: Optional[BboxLabels] = None
```

**Sources:** [unstructured/utils.py:38-41](), [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:57-60]()

### Coordinate System

The bounding box system uses a Cartesian coordinate system where:
- `Box` format stores two diagonal corners: `[x1, y1, x2, y2]` where `(x1, y1)` is bottom-left and `(x2, y2)` is top-right [unstructured/utils.py:38-39]().
- `Points` format typically stores four corner coordinates in clockwise order starting from bottom-left [unstructured/partition/utils/sorting.py:29-32]().
- Visualization utilities use `(left, top, right, bottom)` integer tuples for rendering on page images [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:80-84]().

The `CoordinatesMetadata` object stores these points and the coordinate system (e.g., `PixelSpace`) [unstructured/partition/utils/sorting.py:17-32]().

```mermaid
graph TB
    subgraph CoordinateSystem["Coordinate System"]
        direction TB
        Origin["(0,0)<br/>Bottom-Left Origin"]
        XAxis["X-axis →"]
        YAxis["Y-axis ↑"]
    end
    
    subgraph BoxFormat["Box Representation"]
        BoxType["Box = (x1, y1, x2, y2)"]
        BoxType --> BottomLeft["(x1, y1): Bottom-left"]
        BoxType --> TopRight["(x2, y2): Top-right"]
    end
    
    subgraph PointsFormat["Points Representation"]
        PointsType["Points = ((x1,y1), (x1,y2), (x2,y2), (x2,y1))"]
        PointsType --> P1["Point 0: Bottom-left"]
        PointsType --> P2["Point 1: Top-left"]
        PointsType --> P3["Point 2: Top-right"]
        PointsType --> P4["Point 3: Bottom-right"]
    end
    
    CoordinateSystem -.-> BoxFormat
    CoordinateSystem -.-> PointsFormat
```

**Sources:** [unstructured/utils.py:38-41](), [unstructured/partition/utils/sorting.py:29-32]()

---

## Core Functions Overview

The bounding box analysis system consists of primary functions that build upon each other hierarchically for analysis and sorting.

```mermaid
graph TB
    subgraph AnalysisLogic["High-Level Analysis"]
        CatchFunc["catch_overlapping_and_nested_bboxes()<br/>Analyzes all element pairs in document"]
        SortPage["sort_page_elements()<br/>Applies XY-cut or Basic sorting"]
    end
    
    subgraph MidLevel["Mid-Level Classification"]
        IdentifyOrNest["identify_overlapping_or_nesting_case()<br/>Determines if overlap or nesting exists"]
        IdentifyOverlap["identify_overlapping_case()<br/>Classifies overlap type with text analysis"]
    end
    
    subgraph LowLevel["Low-Level Primitives"]
        CalcOverlap["calculate_overlap_percentage()<br/>Computes spatial overlap metrics"]
        IsParent["is_parent_box()<br/>Tests if one box contains another"]
        CoordToBbox["coordinates_to_bbox()<br/>Converts Metadata to (L,T,R,B)"]
        ShrinkBbox["shrink_bbox()<br/>Reduces box size for XY-cut"]
    end
    
    CatchFunc --> IdentifyOrNest
    IdentifyOrNest --> IsParent
    IdentifyOrNest --> CalcOverlap
    IdentifyOrNest --> IdentifyOverlap
    SortPage --> CoordToBbox
    SortPage --> ShrinkBbox
```

**Sources:** [unstructured/utils.py:375-746](), [unstructured/partition/utils/sorting.py:99-187]()

---

## Nesting Detection: is_parent_box

The `is_parent_box()` function determines whether a child bounding box is fully contained within a parent bounding box [unstructured/utils.py:375-377]().

### Function Signature

```python
def is_parent_box(parent_target: Box, child_target: Box, add: float = 0.0) -> bool
```

### Algorithm

The function implements containment logic with optional tolerance:
1. **Tolerance Adjustment**: If `add > 0`, expands the parent box by `add` pixels on all sides [unstructured/utils.py:382-385]().
2. **Full Box Containment**: If `child_target` has 4 coordinates, checks if all child boundaries are within parent boundaries [unstructured/utils.py:387-393]().
3. **Point Containment**: If `child_target` has 2 coordinates (single point), checks if point is within parent [unstructured/utils.py:395-398]().

**Sources:** [unstructured/utils.py:375-400]()

---

## Overlap Calculation: calculate_overlap_percentage

The `calculate_overlap_percentage()` function computes the spatial overlap between two bounding boxes using different reference area methods [unstructured/utils.py:403-408]().

### Intersection Ratio Methods

The function supports three different overlap calculation methods:

| Method | Denominator | Use Case |
|--------|-------------|----------|
| `"parent"` | `max_area` | Percentage of larger element covered by intersection [unstructured/utils.py:441-442]() |
| `"partial"` | `min_area` | Percentage of smaller element covered by intersection [unstructured/utils.py:443-444]() |
| `"total"` | `area1 + area2 - intersection` | IoU (Intersection over Union) metric [unstructured/utils.py:445-446]() |

**Sources:** [unstructured/utils.py:403-449]()

---

## Overlap Classification: identify_overlapping_case

The `identify_overlapping_case()` function classifies the type of overlap between two elements by combining spatial analysis with text content comparison [unstructured/utils.py:452-460]().

### Overlap Categories

| Category | Condition | Description |
|----------|-----------|-------------|
| **Small partial overlap** | `overlap% < sm_overlap_threshold` | Minimal spatial overlap [unstructured/utils.py:493-495]() |
| **Partial overlap with empty content** | One element has no text | Spatial overlap with missing content [unstructured/utils.py:497-511]() |
| **Partial overlap with duplicate text** | `text1 in text2` or vice versa | Same text content in overlapping region [unstructured/utils.py:513-521]() |
| **Partial overlap sharing X% of text** | Shared n-grams | Quantified text similarity [unstructured/utils.py:523-541]() |

**Sources:** [unstructured/utils.py:452-550]()

---

## Sorting Utilities: sort_page_elements

The `sort_page_elements()` function organizes document elements based on their physical location on the page [unstructured/partition/utils/sorting.py:99-104]().

### Sorting Modes

1.  **SORT_MODE_XY_CUT**: Sorts elements based on the recursive XY-cut algorithm. It applies a `shrink_factor` (default 0.9) to bounding boxes to handle overlapping edges before sorting [unstructured/partition/utils/sorting.py:155-172]().
2.  **SORT_MODE_BASIC**: Sorts elements primarily by their top coordinate (y), then by their left coordinate (x). Elements without coordinates are pushed to the end [unstructured/partition/utils/sorting.py:174-183]().

### XY-Cut Implementation

The XY-cut algorithm is implemented in `unstructured/partition/utils/xycut.py`. It uses recursive projection profiling to segment a page into a reading order [unstructured/partition/utils/xycut.py:96-154]().

- **Projection**: `projection_by_bboxes` creates a 1D histogram of box presence along an axis [unstructured/partition/utils/xycut.py:17-40]().
- **Splitting**: `split_projection_profile` identifies gaps in the histogram to find partition points [unstructured/partition/utils/xycut.py:48-93]().
- **Recursion**: `recursive_xy_cut` (Y-first) and `recursive_xy_cut_swapped` (X-first) alternate axes to build the element sequence [unstructured/partition/utils/xycut.py:96-210]().

### Bounding Box Shrinking

To improve XY-cut performance, `shrink_bbox()` reduces the width and height of a box while maintaining its top-left origin [unstructured/partition/utils/sorting.py:35-59]().

```mermaid
graph LR
    subgraph ShrinkLogic["BBox Shrinking"]
        InputBbox["Original BBox<br/>(L, T, R, B)"]
        Factor["Shrink Factor<br/>(e.g. 0.9)"]
        CalcSize["new_width = width * factor<br/>new_height = height * factor"]
        Result["Shrunken BBox<br/>(L, T, L+new_w, T+new_h)"]
    end
    
    InputBbox --> CalcSize
    Factor --> CalcSize
    CalcSize --> Result
```

**Sources:** [unstructured/partition/utils/sorting.py:35-59](), [unstructured/partition/utils/xycut.py:17-210]()

---

## Visualization and Analysis Tools

The repository provides tools to visualize bounding boxes and dump layout analysis for debugging.

### BBox Visualization

The `AnalysisDrawer` and specialized subclasses in `bbox_visualisation.py` render bounding boxes onto page images [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:7-14]().

- **Dynamic Sizing**: `get_bbox_thickness` and `get_bbox_text_size` calculate optimal rendering parameters based on the ratio of the box to the page size [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:134-176]().
- **Contrast**: `get_text_color` ensures labels are readable by choosing black or white text based on background brightness [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:179-199]().

### Layout Dumping

The `LayoutDumper` hierarchy converts internal layout structures into serializable dictionaries [unstructured/partition/pdf_image/analysis/layout_dump.py:23-30]().

- **ObjectDetectionLayoutDumper**: Captures boxes from models like YOLOX or Detectron2 [unstructured/partition/pdf_image/analysis/layout_dump.py:63-80]().
- **ExtractedLayoutDumper**: Captures text regions from PDFMiner [unstructured/partition/pdf_image/analysis/layout_dump.py:106-114]().
- **FinalLayoutDumper**: Captures the final processed elements after merging and filtering [unstructured/partition/pdf_image/analysis/layout_dump.py:162-183]().

```mermaid
graph TD
    subgraph VisualizationFlow["Visualization Flow"]
        DUMP["LayoutDumper.dump()"]
        DRAW["LayoutDrawer (via AnalysisDrawer)"]
        IMG["PIL.Image (Page)"]
        
        DUMP -->|JSON Data| DRAW
        DRAW -->|Draw BBoxes| IMG
    end

    subgraph Entities["Code Entities"]
        ObjectDetectionLayoutDumper["ObjectDetectionLayoutDumper"]
        FinalLayoutDumper["FinalLayoutDumper"]
        AnalysisDrawer["AnalysisDrawer"]
        get_bbox_thickness["get_bbox_thickness()"]
    end

    ObjectDetectionLayoutDumper -.-> DUMP
    FinalLayoutDumper -.-> DUMP
    AnalysisDrawer -.-> DRAW
```

**Sources:** [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:134-199](), [unstructured/partition/pdf_image/analysis/layout_dump.py:23-183](), [unstructured/partition/pdf_image/analysis/tools.py:25-44]()

---

## Document-Level Analysis: catch_overlapping_and_nested_bboxes

The `catch_overlapping_and_nested_bboxes()` function performs comprehensive overlap and nesting analysis across all elements in a document, processing each page independently [unstructured/utils.py:673-680]().

### Implementation Details

- **Per-Page Analysis**: It groups elements by page number to avoid comparing elements across page boundaries [unstructured/utils.py:686-694]().
- **Combinatorial Analysis**: Uses `itertools.combinations()` to generate all unique pairs of elements on each page for comparison [unstructured/utils.py:706-708]().
- **Result Aggregation**: Returns a flag indicating if any overlap was found and a detailed list of the specific cases identified [unstructured/utils.py:745-746]().

**Sources:** [unstructured/utils.py:673-746]()

---

## Summary of Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `is_parent_box` | `unstructured/utils.py` | Detects if one box contains another [unstructured/utils.py:375]() |
| `calculate_overlap_percentage` | `unstructured/utils.py` | Computes intersection ratios [unstructured/utils.py:403]() |
| `identify_overlapping_case` | `unstructured/utils.py` | Classifies overlap via text and space [unstructured/utils.py:452]() |
| `catch_overlapping_and_nested_bboxes` | `unstructured/utils.py` | Batch analysis of document elements [unstructured/utils.py:673]() |
| `sort_page_elements` | `unstructured/partition/utils/sorting.py` | Spatial ordering of elements [unstructured/partition/utils/sorting.py:99]() |
| `recursive_xy_cut` | `unstructured/partition/utils/xycut.py` | Page segmentation algorithm [unstructured/partition/utils/xycut.py:96]() |
| `get_bbox_thickness` | `unstructured/partition/pdf_image/analysis/bbox_visualisation.py` | Adaptive line width for rendering [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:154]() |

**Sources:** [unstructured/utils.py:375-746](), [unstructured/partition/utils/sorting.py:17-187](), [unstructured/partition/utils/xycut.py:96-154](), [unstructured/partition/pdf_image/analysis/bbox_visualisation.py:154-176]()

---

# Page: Data Extraction Patterns

# Data Extraction Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/cleaners/test_core.py](test_unstructured/cleaners/test_core.py)
- [test_unstructured/cleaners/test_extract.py](test_unstructured/cleaners/test_extract.py)
- [test_unstructured/file_utils/test_encoding.py](test_unstructured/file_utils/test_encoding.py)
- [test_unstructured/nlp/test_tokenize.py](test_unstructured/nlp/test_tokenize.py)
- [test_unstructured/partition/test_text_type.py](test_unstructured/partition/test_text_type.py)
- [unstructured/cleaners/core.py](unstructured/cleaners/core.py)
- [unstructured/cleaners/extract.py](unstructured/cleaners/extract.py)
- [unstructured/file_utils/encoding.py](unstructured/file_utils/encoding.py)
- [unstructured/nlp/patterns.py](unstructured/nlp/patterns.py)
- [unstructured/nlp/tokenize.py](unstructured/nlp/tokenize.py)
- [unstructured/partition/text_type.py](unstructured/partition/text_type.py)

</details>



This document describes the regular expression patterns and extraction utilities used throughout the `unstructured` library to identify and extract structured data from unstructured text. These patterns enable the detection of emails, phone numbers, IP addresses, dates, and other structured entities embedded in document content.

For information about text classification heuristics (determining if text is narrative, title, etc.), see [Text Classification and NLP](). For information about spatial coordinate analysis, see [Bounding Box Analysis]().

## Overview

The data extraction system provides two layers of functionality:

1.  **Pattern definitions** - Regular expressions defined in [unstructured/nlp/patterns.py]() that capture common data formats.
2.  **Extraction functions** - Higher-level utilities in [unstructured/cleaners/extract.py]() that apply patterns to text and return structured results.
3.  **Cleaning utilities** - Core cleaning functions in [unstructured/cleaners/core.py]() that use these patterns to normalize text.

These utilities are used throughout the codebase, particularly in email processing, metadata extraction, and content cleaning operations.

**Sources:** [unstructured/nlp/patterns.py:1-144](), [unstructured/cleaners/extract.py:1-144](), [unstructured/cleaners/core.py:1-250]()

## Pattern Categories and Definitions

### Pattern Architecture

```mermaid
graph TB
    subgraph "Pattern Definitions - patterns.py"
        EmailPat["EMAIL_ADDRESS_PATTERN<br/>Line 107"]
        PhonePat["US_PHONE_NUMBERS_PATTERN<br/>Lines 7-10"]
        IPPat["IP_ADDRESS_PATTERN_RE<br/>Lines 90-94"]
        DatePat["EMAIL_DATETIMETZ_PATTERN_RE<br/>Lines 102-105"]
        StructPat["Document Structure<br/>Bullets, paragraphs"]
    end
    
    subgraph "Compiled Regex Objects"
        EmailRE["EMAIL_ADDRESS_PATTERN_RE"]
        PhoneRE["US_PHONE_NUMBERS_RE"]
        IPRE["IP_ADDRESS_PATTERN_RE"]
        DateRE["EMAIL_DATETIMETZ_PATTERN_RE"]
    end
    
    subgraph "Extraction Functions - extract.py"
        ExtractEmail["extract_email_address()<br/>Line 61"]
        ExtractPhone["extract_us_phone_number()<br/>Lines 87-101"]
        ExtractIP["extract_ip_address()<br/>Lines 65-66"]
        ExtractDate["extract_datetimetz()<br/>Lines 79-84"]
    end
    
    subgraph "Usage in Codebase"
        EmailPartition["Email Partitioning<br/>partition_email"]
        MetadataExtract["Metadata Extraction<br/>ElementMetadata"]
        ContentClean["Content Cleaning<br/>cleaners module"]
    end
    
    EmailPat --> EmailRE --> ExtractEmail
    PhonePat --> PhoneRE --> ExtractPhone
    IPPat --> IPRE --> ExtractIP
    DatePat --> DateRE --> ExtractDate
    
    ExtractEmail --> EmailPartition
    ExtractIP --> EmailPartition
    ExtractDate --> EmailPartition
    ExtractPhone --> MetadataExtract
    ExtractEmail --> MetadataExtract
```

**Sources:** [unstructured/nlp/patterns.py:1-144](), [unstructured/cleaners/extract.py:1-144]()

## Communication and Contact Patterns

### Email Address Pattern

The `EMAIL_ADDRESS_PATTERN` regex captures standard email addresses in the format `user@domain.tld`:

| Pattern Component | Definition | Line Reference |
| :--- | :--- | :--- |
| Pattern | `[a-z0-9\.\-+_]+@[a-z0-9\.\-+_]+\.[a-z]+` | [unstructured/nlp/patterns.py:107]() |
| Compiled Regex | `EMAIL_ADDRESS_PATTERN_RE` | [unstructured/nlp/patterns.py:108]() |
| Extraction Function | `extract_email_address(text: str) -> List[str]` | [unstructured/cleaners/extract.py:61-62]() |

The extraction function lowercases input before matching to ensure case-insensitive detection [unstructured/cleaners/extract.py:62]().

**Example Usage:**
```python
# From test_unstructured/cleaners/test_extract.py:32-34
text = "Im Rabn <Im.Rabn@npf.gov.nr>"
extract_email_address(text)  # Returns: ["im.rabn@npf.gov.nr"]
```

**Sources:** [unstructured/nlp/patterns.py:107-108](), [unstructured/cleaners/extract.py:61-62](), [test_unstructured/cleaners/test_extract.py:32-34]()

### US Phone Number Pattern

The phone number pattern handles multiple US formats including area codes, extensions, and various separators:

```python
# Pattern from unstructured/nlp/patterns.py:7-10
US_PHONE_NUMBERS_PATTERN = (
    r"(?:\+?(\d{1,3}))?[-. (]*(\d{3})?[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?\s*$"
)
```

This pattern captures:
*   Optional country code: `(?:\+?(\d{1,3}))?` [unstructured/nlp/patterns.py:8]()
*   Optional area code: `[-. (]*(\d{3})?[-. )]*` [unstructured/nlp/patterns.py:8]()
*   Required 7-digit number: `(\d{3})[-. ]*(\d{4})` [unstructured/nlp/patterns.py:8]()
*   Optional extension: `(?: *x(\d+))?` [unstructured/nlp/patterns.py:8]()

The extraction function `extract_us_phone_number` returns the matched phone number as a string, or an empty string if no match is found [unstructured/cleaners/extract.py:95-101]().

**Sources:** [unstructured/nlp/patterns.py:7-10](), [unstructured/cleaners/extract.py:87-101](), [test_unstructured/cleaners/test_extract.py:71-82]()

## Network and System Patterns

### IP Address Patterns

```mermaid
graph LR
    subgraph "IP Pattern Types"
        IPv4["IPv4 Pattern<br/>25[0-5] | 2[0-4]\\d | ..."]
        IPv6["IPv6 Pattern<br/>[a-z0-9]{4}::[...]"]
    end
    
    subgraph "Pattern Components"
        IPv4Octet["IPv4 Octet<br/>0-255 range"]
        IPv6Hex["IPv6 Hex Segments<br/>4-digit groups"]
    end
    
    subgraph "Related Patterns"
        IPName["IP_ADDRESS_NAME_PATTERN<br/>Domain names"]
        MapiID["MAPI_ID_PATTERN<br/>Exchange IDs"]
    end
    
    IPv4Octet --> IPv4
    IPv6Hex --> IPv6
    IPv4 --> Extract["IP_ADDRESS_PATTERN_RE<br/>Combined pattern"]
    IPv6 --> Extract
    
    Extract --> ExtractFunc["extract_ip_address()"]
    IPName --> ExtractName["extract_ip_address_name()"]
    MapiID --> ExtractMapi["extract_mapi_id()"]
```

**Sources:** [unstructured/nlp/patterns.py:89-99]()

#### IPv4 and IPv6 Pattern Details

The `IP_ADDRESS_PATTERN` tuple contains two patterns that are combined into `IP_ADDRESS_PATTERN_RE`:

| Type | Pattern | Example Match | Lines |
| :--- | :--- | :--- | :--- |
| IPv4 | `(?:25[0-5]\|2[0-4]\d\|1\d{2}\|[1-9]?\d)(?:\.(?:25[0-5]\|2[0-4]\d\|1\d{2}\|[1-9]?\d)){3}` | `68.183.71.12` | [unstructured/nlp/patterns.py:91]() |
| IPv6 | `[a-z0-9]{4}::[a-z0-9]{4}:[a-z0-9]{4}:[a-z0-9]{4}:[a-z0-9]{4}%?[0-9]*` | `ba23::58b5:2236:45g2:88h2` | [unstructured/nlp/patterns.py:92]() |

**IPv4 Octet Matching Logic:**
*   `25[0-5]` - Matches 250-255
*   `2[0-4]\d` - Matches 200-249
*   `1\d{2}` - Matches 100-199
*   `[1-9]?\d` - Matches 0-99

**Sources:** [unstructured/nlp/patterns.py:90-94](), [test_unstructured/cleaners/test_extract.py:37-41]()

#### Associated Network Patterns

```python
# Domain name pattern - unstructured/nlp/patterns.py:96
IP_ADDRESS_NAME_PATTERN = r"[a-zA-Z0-9-]*\.[a-zA-Z]*\.[a-zA-Z]*"

# MAPI ID pattern (Exchange Server) - unstructured/nlp/patterns.py:99
MAPI_ID_PATTERN = r"[0-9]*\.[0-9]*\.[0-9]*\.[0-9]*;"
```

These patterns extract:
*   **Domain names**: Multi-level domain names like `ABC.DEF.local` [unstructured/nlp/patterns.py:96]().
*   **MAPI IDs**: Microsoft Exchange message identifiers like `32.88.5467.123` [unstructured/nlp/patterns.py:99]().

**Sources:** [unstructured/nlp/patterns.py:96-99](), [unstructured/cleaners/extract.py:69-76]()

## Temporal and DateTime Patterns

### Email DateTime with Timezone

The `EMAIL_DATETIMETZ_PATTERN` captures RFC 2822 style dates commonly found in email headers:

```python
# Pattern from unstructured/nlp/patterns.py:102-104
EMAIL_DATETIMETZ_PATTERN = (
    r"[A-Za-z]{3},\s\d{1,2}\s[A-Za-z]{3}\s\d{4}\s\d{2}:\d{2}:\d{2}\s[+-]\d{4}"
)
```

**Format:** `Day, DD Mon YYYY HH:MM:SS ±TZTZ`
**Example:** `Fri, 26 Mar 2021 11:04:09 +1200`

The extraction function `extract_datetimetz` parses this into a Python `datetime.datetime` object with timezone information using `strptime` [unstructured/cleaners/extract.py:82]().

**Sources:** [unstructured/nlp/patterns.py:102-105](), [unstructured/cleaners/extract.py:79-84](), [test_unstructured/cleaners/test_extract.py:55-68]()

## Document Structure Patterns

### Bullet and List Patterns

```mermaid
graph TB
    subgraph "Unicode Bullet Patterns"
        UnicodeList["UNICODE_BULLETS<br/>List of bullet chars<br/>Lines 29-53"]
        BulletPattern["BULLETS_PATTERN<br/>Joined with |"]
        UnicodeRE["UNICODE_BULLETS_RE<br/>With lookahead"]
        ZeroWidth["UNICODE_BULLETS_RE_0W<br/>Zero-width lookahead"]
    end
    
    subgraph "Enumerated List Patterns"
        EnumBullet["ENUMERATED_BULLETS_RE<br/>1. or a. style"]
        OrderedExt["extract_ordered_bullets()<br/>Multi-level support"]
    end
    
    subgraph "Special Bullets"
        EBullet["E_BULLET_PATTERN<br/>Lines starting with 'e'"]
        RefPattern["REFERENCE_PATTERN<br/>[1] [a] [i] style"]
    end
    
    UnicodeList --> BulletPattern
    BulletPattern --> UnicodeRE
    BulletPattern --> ZeroWidth
    
    EnumBullet --> OrderedExt
```

**Sources:** [unstructured/nlp/patterns.py:29-64]()

#### Unicode Bullet Characters

The `UNICODE_BULLETS` list defines 23 different bullet point characters, ranging from standard symbols like `\u2022` (•) to decorative characters like `\u2765` (❥) [unstructured/nlp/patterns.py:29-53]().

The compiled patterns serve different purposes:
*   `UNICODE_BULLETS_RE`: Matches bullets with a negative lookahead to avoid double-matching consecutive bullets [unstructured/nlp/patterns.py:55]().
*   `UNICODE_BULLETS_RE_0W`: Uses a zero-width positive lookahead so bullet characters are not removed when splitting text [unstructured/nlp/patterns.py:57]().
*   `E_BULLET_PATTERN`: Specifically matches lines starting with 'e' followed by whitespace, often an OCR artifact for bullets [unstructured/nlp/patterns.py:58]().

**Sources:** [unstructured/nlp/patterns.py:29-58]()

#### Ordered Bullet Extraction

The `extract_ordered_bullets()` function parses hierarchical numbering schemes into a tuple of `(section, sub_section, sub_sub_section)` [unstructured/cleaners/extract.py:104-139]().

**Supported Formats:**
*   Single level: `1.`, `a.`
*   Two levels: `1.1`, `a.2`
*   Three levels: `1.1.1`, `5.3.1`, `2.b.1`

**Sources:** [unstructured/cleaners/extract.py:104-139](), [test_unstructured/cleaners/test_extract.py:84-106]()

### Paragraph and Line Break Patterns

| Pattern Name | Purpose | Definition |
| :--- | :--- | :--- |
| `PARAGRAPH_PATTERN` | Split text by paragraphs | `r"\s*\n\s*"` [unstructured/nlp/patterns.py:73]() |
| `PARAGRAPH_PATTERN_RE` | Paragraph splitting with bullets | Combines bullets and paragraph patterns [unstructured/nlp/patterns.py:75-77]() |
| `DOUBLE_PARAGRAPH_PATTERN_RE` | Double newline detection | `"(" + PARAGRAPH_PATTERN + "){2}"` [unstructured/nlp/patterns.py:78]() |
| `LINE_BREAK_RE` | Split on newlines preserving breaks | `r"(?<=\n)"` [unstructured/nlp/patterns.py:82-83]() |

**Sources:** [unstructured/nlp/patterns.py:71-83]()

## Specialized Content Patterns

### URL and Image Patterns

```python
# Image URL pattern - unstructured/nlp/patterns.py:133-138
IMAGE_URL_PATTERN = (
    r"(?i)https?://"                              # Protocol
    r"(?:[a-z0-9$_@.&+!*\\(\\),%-])+"            # Domain/path chars
    r"(?:/[a-z0-9$_@.&+!*\\(\\),%-]*)*"          # Path segments
    r"\.(?:jpg|jpeg|png|gif|bmp|heic)"           # Image extensions
)
```

The `IMAGE_URL_PATTERN` handles protocol detection, complex path segments including URL-encoded characters, and common image extensions in a case-insensitive manner [unstructured/nlp/patterns.py:133-138]().

**Sources:** [unstructured/nlp/patterns.py:133-138](), [unstructured/cleaners/extract.py:142-143]()

### JSON and Code Patterns

```python
# JSON detection - unstructured/nlp/patterns.py:127
JSON_PATTERN = r"(?s)\{(?=.*:).*?(?:\}|$)|\[(?s:.*?)\](?:$|,|\])"

# Valid JSON characters - unstructured/nlp/patterns.py:131
VALID_JSON_CHARACTERS = r"[,:{}\[\]0-9.\-+Eaeflnr-u \n\r\t]"
```

These patterns are used to detect embedded JSON objects or arrays within text, even if they are truncated [unstructured/nlp/patterns.py:118-131]().

**Sources:** [unstructured/nlp/patterns.py:118-131]()

## Extraction Function Utilities

### Generic Pattern Matching Functions

The extraction module provides utility functions for positional text extraction:

```mermaid
graph LR
    subgraph "Input Text"
        Text["'Teacher: BLAH BLAH; Student: BLAH!'"]
    end
    
    subgraph "Pattern-Based Extraction"
        GetMatch["_get_indexed_match()<br/>Find pattern occurrence<br/>Lines 16-28"]
        ExtractBefore["extract_text_before()<br/>Get text before pattern<br/>Lines 31-43"]
        ExtractAfter["extract_text_after()<br/>Get text after pattern<br/>Lines 46-58"]
    end
    
    subgraph "Output"
        Before["'Teacher: BLAH'"]
        After["'Student: BLAH BLAH BLAH!'"]
    end
    
    Text --> ExtractBefore
    Text --> ExtractAfter
    GetMatch --> ExtractBefore
    GetMatch --> ExtractAfter
    ExtractBefore --> Before
    ExtractAfter --> After
```

**Sources:** [unstructured/cleaners/extract.py:16-58](), [test_unstructured/cleaners/test_extract.py:22-29]()

#### _get_indexed_match Implementation

The internal function `_get_indexed_match` iterates through all matches of a pattern using `re.finditer` and returns the specific instance requested by the `index` parameter [unstructured/cleaners/extract.py:16-28]().

**Sources:** [unstructured/cleaners/extract.py:16-28]()

## Integration with Text Classification

Data extraction patterns are heavily utilized by the text classification system in [unstructured/partition/text_type.py]() to determine the semantic type of an element.

| Heuristic Function | Patterns Used | Purpose |
| :--- | :--- | :--- |
| `is_bulleted_text` | `UNICODE_BULLETS_RE` | Identifies `ListItem` elements [unstructured/partition/text_type.py:165-167]() |
| `contains_us_phone_number` | `US_PHONE_NUMBERS_RE` | Identifies contact info [unstructured/partition/text_type.py:170-177]() |
| `is_possible_narrative_text` | `EMAIL_ADDRESS_PATTERN_RE`, `NUMBERED_LIST_RE` | Disqualifies structured segments from being narrative [unstructured/partition/text_type.py:12-19]() |
| `is_possible_title` | `ENDS_IN_PUNCT_RE` | Validates heading structure [unstructured/partition/text_type.py:125]() |

**Sources:** [unstructured/partition/text_type.py:12-20](), [unstructured/partition/text_type.py:165-178]()

## Testing and Validation

Comprehensive validation of these patterns is found in the `test_unstructured/cleaners/` and `test_unstructured/partition/` directories.

*   **Email/Network Tests**: [test_unstructured/cleaners/test_extract.py:32-68]() validates IP and email extraction.
*   **Phone Number Tests**: [test_unstructured/partition/test_text_type.py:133-149]() validates various US phone formats.
*   **Bullet Tests**: [test_unstructured/partition/test_text_type.py:151-182]() ensures 23+ unicode bullets are correctly identified at the start of strings.
*   **Encoding Tests**: [test_unstructured/file_utils/test_encoding.py:15-72]() validates encoding detection and memory safety during decode failures.

**Sources:** [test_unstructured/cleaners/test_extract.py:1-157](), [test_unstructured/partition/test_text_type.py:133-182](), [test_unstructured/file_utils/test_encoding.py:1-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [test_unstructured/chunking/test_base.py](test_unstructured/chunking/test_base.py)
- [test_unstructured/chunking/test_basic.py](test_unstructured/chunking/test_basic.py)
- [test_unstructured/chunking/test_table_isolation.py](test_unstructured/chunking/test_table_isolation.py)
- [test_unstructured/chunking/test_title.py](test_unstructured/chunking/test_title.py)
- [test_unstructured/cleaners/test_core.py](test_unstructured/cleaners/test_core.py)
- [test_unstructured/cleaners/test_extract.py](test_unstructured/cleaners/test_extract.py)
- [test_unstructured/common/test_html_table.py](test_unstructured/common/test_html_table.py)
- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/test_ontology_to_unstructured_parsing.py](test_unstructured/documents/test_ontology_to_unstructured_parsing.py)
- [test_unstructured/documents/unstructured_json_output/example.json](test_unstructured/documents/unstructured_json_output/example.json)
- [test_unstructured/documents/unstructured_json_output/example_full_doc.json](test_unstructured/documents/unstructured_json_output/example_full_doc.json)
- [test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json](test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json)
- [test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json](test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/nlp/test_tokenize.py](test_unstructured/nlp/test_tokenize.py)
- [test_unstructured/partition/html/test_html_to_ontology_parsing.py](test_unstructured/partition/html/test_html_to_ontology_parsing.py)
- [test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py](test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py)
- [test_unstructured/partition/html/test_partition_v2.py](test_unstructured/partition/html/test_partition_v2.py)
- [test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py](test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/partition/test_text_type.py](test_unstructured/partition/test_text_type.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/chunking/base.py](unstructured/chunking/base.py)
- [unstructured/chunking/basic.py](unstructured/chunking/basic.py)
- [unstructured/chunking/dispatch.py](unstructured/chunking/dispatch.py)
- [unstructured/chunking/title.py](unstructured/chunking/title.py)
- [unstructured/cleaners/core.py](unstructured/cleaners/core.py)
- [unstructured/cleaners/extract.py](unstructured/cleaners/extract.py)
- [unstructured/common/html_table.py](unstructured/common/html_table.py)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/documents/ontology.py](unstructured/documents/ontology.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/nlp/patterns.py](unstructured/nlp/patterns.py)
- [unstructured/nlp/tokenize.py](unstructured/nlp/tokenize.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/html/transformations.py](unstructured/partition/html/transformations.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/text_type.py](unstructured/partition/text_type.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural jargon used throughout the `unstructured` repository. It serves as a technical reference for onboarding engineers to understand the mapping between document processing concepts and their implementation in code.

## Core Domain Concepts

### Partitioning
The process of breaking a raw document (PDF, HTML, DOCX, etc.) into a standardized list of `Element` objects. This is the primary entry point for the library.

*   **`partition()`**: The universal entry point that detects file types and routes to specific partitioners [unstructured/partition/auto.py:30-57]().
*   **Partitioner**: A format-specific function (e.g., `partition_pdf`, `partition_docx`) that implements the extraction logic for a specific `FileType` [unstructured/partition/auto.py:27]().

### Elements
The fundamental data unit in the library. Every document is transformed into a sequence of elements like `Title`, `NarrativeText`, or `Table`.

*   **`Element`**: The base class for all extracted units [unstructured/documents/elements.py:284]().
*   **`Text`**: A subclass for elements containing string content [unstructured/documents/elements.py:353]().
*   **`Table`**: A specialized element that may include structured `text_as_html` metadata [unstructured/documents/elements.py:461]().

### Strategies
Specific algorithms used during partitioning, primarily for PDF and Image files, to balance speed and accuracy.

*   **`hi_res`**: Uses layout detection models (like YOLOX) and OCR to identify document structure [unstructured/partition/pdf.py:161-162]().
*   **`fast`**: Extracts text directly from the document's underlying metadata/stream (e.g., using `pdfminer`) without computer vision [unstructured/partition/pdf.py:164-165]().
*   **`ocr_only`**: Ignores embedded text and runs optical character recognition on the entire page [unstructured/partition/pdf.py:163-164]().
*   **`auto`**: The default strategy that attempts `fast` and falls back to `hi_res` if text extraction fails or the document is "complex" [unstructured/partition/pdf.py:165-166]().

**Sources:** [unstructured/partition/auto.py:30-143](), [unstructured/partition/pdf.py:127-152](), [unstructured/documents/elements.py:284-461]()

---

## Technical Jargon & Abbreviations

### Layout Detection & OCR
The "Hi-Res" pipeline involves several specialized components for computer vision tasks.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Inferred Layout** | Layout elements identified by a computer vision model (e.g., YOLOX). | [unstructured/partition/pdf.py:85]() |
| **Extracted Layout** | Layout elements identified by parsing the PDF source (e.g., PDFMiner). | [unstructured/partition/pdf.py:62-67]() |
| **OCR Agent** | A wrapper for OCR engines like Tesseract or PaddleOCR. | [unstructured/partition/pdf.py:72-76]() |
| **AcroForm** | Fillable PDF form fields recovered during partitioning. | [unstructured/partition/pdf.py:39-40]() |
| **DPI** | Dots Per Inch; used to control the resolution of images rendered from PDFs for OCR. | [unstructured/partition/pdf.py:110-111]() |

### Chunking
The process of grouping `Elements` into larger "chunks" for LLM consumption, often respecting semantic boundaries like titles.

*   **Pre-chunk**: An intermediate grouping of elements before they are split or combined based on character/token limits [unstructured/chunking/base.py:128-133]().
*   **Hard Max**: The strict limit (`max_characters`) that a chunk cannot exceed [unstructured/chunking/base.py:90-92]().
*   **Soft Max**: The target limit (`new_after_n_chars`) where the chunker attempts to break the chunk if a semantic boundary is found [unstructured/chunking/base.py:97-103]().
*   **Overlap**: Context-preserving mechanism where the "tail" of one chunk is prefixed to the next [unstructured/chunking/base.py:117-120]().

**Sources:** [unstructured/partition/pdf.py:39-111](), [unstructured/chunking/base.py:85-145](), [unstructured/chunking/title.py:23-39]()

---

## System Architecture Diagrams

### From Natural Language Space to Code Entity Space: Partitioning Flow
This diagram maps the conceptual "Document Processing" to the specific classes and functions that handle the data.

```mermaid
graph TD
    subgraph "Natural Language Space (Conceptual)"
        DOC["User Document (PDF/Image/Docx)"]
        TYPE["Document Format Identification"]
        EXTRACT["Content Extraction"]
        STRAT["Processing Strategy (Fast vs Hi-Res)"]
    end

    subgraph "Code Entity Space (Implementation)"
        P_AUTO["partition() in unstructured/partition/auto.py"]
        DET_FT["detect_filetype() in unstructured/file_utils/filetype.py"]
        FT_ENUM["FileType Enum in unstructured/file_utils/model.py"]
        P_PDF["partition_pdf() in unstructured/partition/pdf.py"]
        D_STRAT["determine_pdf_or_image_strategy() in unstructured/partition/strategies.py"]
    end

    DOC --> P_AUTO
    TYPE --> DET_FT
    DET_FT --> FT_ENUM
    P_AUTO --> P_PDF
    STRAT --> D_STRAT
    P_PDF --> D_STRAT
```
**Sources:** [unstructured/partition/auto.py:30-57](), [unstructured/file_utils/filetype.py:67-113](), [unstructured/partition/pdf.py:127-152]()

### Data Model Mapping: Elements and Metadata
This diagram shows how document components are represented as structured code objects.

```mermaid
graph LR
    subgraph "Physical Document Structure"
        PARA["Paragraph"]
        HEAD["Header"]
        TAB["Data Table"]
        LOC["Spatial Position (x,y)"]
    end

    subgraph "Code Entities (unstructured/documents/elements.py)"
        NT["NarrativeText Class"]
        TIT["Title Class"]
        TBL["Table Class"]
        EM["ElementMetadata Class"]
        CM["CoordinatesMetadata Class"]
    end

    PARA --> NT
    HEAD --> TIT
    TAB --> TBL
    LOC --> CM
    NT --> EM
    TIT --> EM
    TBL --> EM
    EM --> CM
```
**Sources:** [unstructured/documents/elements.py:150-200](), [unstructured/documents/elements.py:353-461](), [unstructured/documents/elements.py:56-87]()

---

## Codebase-Specific Implementation Details

### Metadata and Provenance
*   **`enrichment_origins`**: A serialized field mapping attribute names (e.g., `text`, `embeddings`) to a list of models/providers that authored them [unstructured/documents/elements.py:171-175]().
*   **`ConsolidationStrategy`**: Defines how metadata fields are merged during chunking, such as `DICT_LIST_UNIQUE` for provenance records [unstructured/documents/elements.py:228-232]().
*   **`is_continuation`**: A boolean flag indicating a chunk is a continuation of text from a previous chunk that was split mid-element [unstructured/documents/elements.py:188]().

### File Type Detection Logic
The `_FileTypeDetector` uses a prioritized sequence of strategies:
1.  **Asserted Content-Type**: Using the `content_type` argument provided by the user [unstructured/file_utils/filetype.py:80-82]().
2.  **MIME Guessing**: Guessing via `libmagic` or the `filetype` package [unstructured/file_utils/filetype.py:13-15]().
3.  **Extension Mapping**: Mapping the file extension to a `FileType` member [unstructured/file_utils/filetype.py:15]().
4.  **Differentiators**: Specialized logic for ambiguous types like `application/x-ole-storage` (DOC, PPT, XLS, MSG) or ZIP-based formats [unstructured/file_utils/filetype.py:23-27]().

### Table Processing
*   **`text_as_html`**: A metadata field containing the structured HTML representation of a `Table` element [unstructured/partition/pdf.py:170-172]().
*   **`isolate_table`**: A chunking option that ensures `Table` elements are staged alone in pre-chunks to prevent merging with surrounding text [unstructured/chunking/base.py:128-133]().

**Sources:** [unstructured/file_utils/filetype.py:1-27](), [unstructured/documents/elements.py:150-232](), [unstructured/chunking/base.py:85-145]()