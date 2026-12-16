<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/settings.py](marker/settings.py)
- [pyproject.toml](pyproject.toml)

</details>



Marker is a high-speed document conversion system that transforms PDFs, images, and various office formats into structured, machine-readable outputs like Markdown, JSON, HTML, and RAG-friendly chunks. It utilizes the Surya OCR suite for layout detection and text recognition, offering a modular pipeline that can be optionally enhanced with Large Language Models (LLMs) for superior accuracy in complex structural extraction.

Marker is designed for technical performance, offering two primary modes: `balanced` (optimized for GPU with high-quality VLM layout and full-page OCR) and `fast` (optimized for CPU using lightweight `rf-detr` detectors and surgical block-level OCR). [README.md:102-105](), [marker/converters/pdf.py:75-81]()

## What Marker Does

Marker converts documents to structured formats by understanding document semantics rather than just extracting raw text strings. It preserves formatting, reconstructs tables, and handles mathematical notation through a multi-stage processing pipeline.

### Supported Formats

Marker supports a wide range of input formats through its provider system. While PDF and images are core, additional formats are supported via optional dependencies. [pyproject.toml:39-46]()

| Format Category | Supported Formats | Core Provider / Requirement |
|----------------|-------------------|---------------|
| **PDF Documents** | Native PDFs, scanned PDFs | `PdfProvider` |
| **Images** | PNG, JPG, TIFF, BMP | `ImageProvider` |
| **PowerPoint** | PPTX | `python-pptx` |
| **Word** | DOCX | `mammoth` |
| **Spreadsheets** | XLSX | `openpyxl` |
| **Web/Ebook** | HTML, EPUB | `weasyprint`, `ebooklib` |

**Sources:** [README.md:23-32](), [pyproject.toml:39-46]()

### Core Capabilities

*   **High-Speed Conversion**: Optimized for batch processing with GPU/MPS acceleration. [README.md:31](), [README.md:41-50]()
*   **Layout Analysis**: Detects headers, footers, sidebars, and multi-column flows using `LayoutBuilder`. [README.md:28](), [marker/builders/layout.py:21-24]()
*   **Table & Form Extraction**: Reconstructs complex tables and forms into structured Markdown/JSON, optionally enhanced by `LLMTableProcessor`. [README.md:26](), [marker/converters/pdf.py:96-99]()
*   **Equation Handling**: Converts inline and block math into LaTeX format via `EquationProcessor` and `LLMEquationProcessor`. [README.md:26](), [marker/converters/pdf.py:88-103]()
*   **LLM Hybrid Mode**: Optionally uses models like Gemini, Claude, or OpenAI to merge tables across pages, handle handwriting, or fix OCR errors. [README.md:51-54](), [marker/converters/pdf.py:71-74]()

## High-Level Architecture

Marker follows a **Provider → Builder → Processor → Renderer** pattern. The system is orchestrated by a `Converter` class which manages the lifecycle of a `Document` object.

### System Entity Map
The following diagram bridges the conceptual system components to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Configuration & Models"
        SETTINGS["Settings<br/>marker/settings.py"]
        MODELS["create_model_dict()<br/>marker/models.py"]
    end

    subgraph "The Orchestrator"
        PDF_CONV["PdfConverter<br/>marker/converters/pdf.py"]
        BASE_CONV["BaseConverter<br/>marker/converters/base.py"]
    end

    subgraph "The Pipeline"
        PROVIDERS["Providers<br/>marker/providers/registry.py"]
        BUILDERS["Builders<br/>marker/builders/"]
        PROCESSORS["Processors<br/>marker/processors/"]
        RENDERERS["Renderers<br/>marker/renderers/"]
    end

    SETTINGS --> PDF_CONV
    MODELS --> PDF_CONV
    BASE_CONV --> PDF_CONV

    PDF_CONV --> PROVIDERS
    PDF_CONV --> BUILDERS
    PDF_CONV --> PROCESSORS
    PDF_CONV --> RENDERERS

    subgraph "Data Model"
        DOC_OBJ["Document<br/>marker/schema/document.py"]
        PAGE_GRP["PageGroup<br/>marker/schema/groups/page.py"]
        BLOCK_BASE["Block<br/>marker/schema/blocks/base.py"]
    end

    BUILDERS -. "Constructs" .-> DOC_OBJ
    DOC_OBJ *-- PAGE_GRP
    PAGE_GRP *-- BLOCK_BASE
```
**Sources:** [marker/settings.py:10-52](), [marker/models.py:8-61](), [marker/converters/pdf.py:59-111](), [marker/schema/document.py:3-5]()

## Document Processing Pipeline

The pipeline transforms raw bytes into a structured `Document` object and finally into the desired output format using specialized renderers.

### Data Flow and Code Entities
This diagram illustrates how data moves through specific classes and functions during a conversion.

```mermaid
graph LR
    INPUT["Raw File"] --> PROVIDER["provider_from_filepath()<br/>marker/providers/registry.py"]
    
    subgraph "Document Construction (Builders)"
        PROVIDER --> LAYOUT["LayoutBuilder<br/>marker/builders/layout.py"]
        LAYOUT --> LINE["LineBuilder<br/>marker/builders/line.py"]
        LINE --> STRUC["StructureBuilder<br/>marker/builders/structure.py"]
    end

    subgraph "Content Enhancement (Processors)"
        STRUC --> TABLE_PROC["TableProcessor<br/>marker/processors/table.py"]
        TABLE_PROC --> SEC_PROC["SectionHeaderProcessor<br/>marker/processors/sectionheader.py"]
        SEC_PROC --> LLM_PROC["LLMTableProcessor<br/>(Optional)"]
    end

    subgraph "Output Generation (Renderers)"
        LLM_PROC --> MD_REND["MarkdownRenderer<br/>marker/renderers/markdown.py"]
        MD_REND --> FINAL["Markdown/JSON/HTML"]
    end
```
**Sources:** [marker/converters/pdf.py:16-45](), [marker/builders/layout.py:95-109](), [marker/processors/llm/__init__.py:37-58]()

## Key Components

### Machine Learning Models
Marker loads several thin-client predictors via `create_model_dict` to handle different aspects of document vision without overloading worker processes. [marker/models.py:8-42]()
*   **Layout Model**: `LayoutPredictor` identifies regions like `Text`, `Table`, and `Picture`. [marker/models.py:46]()
*   **Fast Layout Model**: `FastLayoutPredictor` (rf-detr) for CPU-optimized layout detection. [marker/models.py:53]()
*   **Recognition Model**: `RecognitionPredictor` performs OCR via a shared VLM server. [marker/models.py:54]()
*   **OCR Error Model**: `OCRErrorPredictor` (DistilBert) detects issues in extracted text. [marker/models.py:60]()

### Settings and Hardware
Marker automatically detects the best available hardware device (CUDA, MPS, or CPU) via `pydantic-settings`.
*   **Device Selection**: Controlled by `TORCH_DEVICE_MODEL`. [marker/settings.py:33-45]()
*   **Path Management**: Defines default directories for outputs, fonts, and debug data. [marker/settings.py:12-18]()
*   **LLM Configuration**: Supports various providers via `BaseService` implementations like `GoogleGeminiService`. [marker/converters/pdf.py:112-161]()

## Entry Points

Marker provides several CLI entry points defined in the project configuration:
*   `marker`: Main CLI for batch conversion. [pyproject.toml:49]()
*   `marker_single`: CLI for converting a single document. [pyproject.toml:50]()
*   `marker_gui`: Launches a Streamlit-based interactive UI. [pyproject.toml:51]()
*   `marker_server`: Runs a FastAPI server for remote conversion. [pyproject.toml:52]()

**Sources:** [pyproject.toml:48-53](), [marker/settings.py:10-52](), [marker/models.py:8-61]()

---

