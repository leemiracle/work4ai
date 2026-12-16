<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 7 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/examples/batch_convert.py](docs/examples/batch_convert.py)
- [docs/examples/custom_convert.py](docs/examples/custom_convert.py)
- [docs/examples/develop_formula_understanding.py](docs/examples/develop_formula_understanding.py)
- [docs/examples/develop_picture_enrichment.py](docs/examples/develop_picture_enrichment.py)
- [docs/examples/export_figures.py](docs/examples/export_figures.py)
- [docs/examples/export_tables.py](docs/examples/export_tables.py)
- [docs/examples/full_page_ocr.py](docs/examples/full_page_ocr.py)
- [docs/examples/run_with_accelerator.py](docs/examples/run_with_accelerator.py)
- [docs/examples/run_with_formats.py](docs/examples/run_with_formats.py)
- [docs/examples/tesseract_lang_detection.py](docs/examples/tesseract_lang_detection.py)
- [docs/examples/translate.py](docs/examples/translate.py)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/test_input_doc.py](tests/test_input_doc.py)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of using Docling as a Python library via its SDK. It covers the primary orchestration classes, format-to-pipeline routing structures, conversion workflows, and error handling mechanisms. 

Because this is a parent page, deep technical dives into specific API signatures, advanced configurations, and code implementations are delegated to child pages:
- For comprehensive API details on the orchestrator, see [DocumentConverter API](#7.1).
- For programmatic pipeline tuning, stage presets, and format options, see [Pipeline Configuration API](#7.2).
- For practical code samples covering batch execution, GPU acceleration, and custom converters, see [Usage Examples](#7.3).

Sources: [docling/document_converter.py:210-250](), [docling/datamodel/base_models.py:74-95]()

---

## Core Architecture and Entry Points

The Docling Python SDK centers around the `DocumentConverter` class, which serves as the primary entry point for parsing diverse input documents into a unified `DoclingDocument` representation [docling/document_converter.py:210-250](), [docling/datamodel/document.py:30-38](). 

Title: Architecture and SDK Entry Points
```mermaid
graph TB
    subgraph "Natural Language Space: User & Application"
        UserReq["Document Conversion Request"]
    end

    subgraph "Code Entity Space: SDK & Orchestration"
        DC["DocumentConverter<br/>docling/document_converter.py:210"]
        FO["FormatOption<br/>docling/document_converter.py:135"]
        CR["ConversionResult<br/>docling/datamodel/document.py"]
        DD["DoclingDocument<br/>docling/datamodel/document.py:30"]
    end

    subgraph "Code Entity Space: Pipelines & Backends"
        Pipe["BasePipeline<br/>docling/pipeline/base_pipeline.py"]
        Backend["AbstractDocumentBackend<br/>docling/backend/abstract_backend.py:54"]
    end

    UserReq -->|"invokes convert()"| DC
    DC -->|"configures via"| FO
    FO -->|"selects"| Pipe
    FO -->|"parses via"| Backend
    Pipe -->|"produces"| DD
    DC -->|"wraps in"| CR
```

For detailed class methods, input validation rules, and return structures, see [DocumentConverter API](#7.1).

Sources: [docling/document_converter.py:210-250](), [docling/datamodel/document.py:30-100](), [docling/backend/abstract_backend.py:54-60]()

---

## Configuration Hierarchy and Format Routing

Docling employs a modular configuration hierarchy powered by `FormatOption` subclasses [docling/document_converter.py:135-150](). These options bind specific input formats (such as PDF, Word, or Markdown) to corresponding document backends and processing pipelines [docling/document_converter.py:152-206]().

Title: Configuration Hierarchy and Format Routing
```mermaid
graph LR
    subgraph "Natural Language Space: Configuration Settings"
        ConfigReq["Pipeline & Format Options"]
    end

    subgraph "Code Entity Space: Format Options"
        FO["FormatOption<br/>docling/document_converter.py:135"]
        PdfOpt["PdfFormatOption<br/>docling/document_converter.py:221"]
        WordOpt["WordFormatOption<br/>docling/document_converter.py:168"]
    end

    subgraph "Code Entity Space: Options & Models"
        PO["PipelineOptions<br/>docling/datamodel/pipeline_options.py"]
        BO["BackendOptions<br/>docling/datamodel/backend_options.py"]
    end

    ConfigReq --> FO
    FO --> PdfOpt
    FO --> WordOpt
    PdfOpt --> PO
    PdfOpt --> BO
```

For programmatic configuration patterns, custom backend options, and stage model presets, see [Pipeline Configuration API](#7.2).

Sources: [docling/document_converter.py:135-206](), [docling/datamodel/pipeline_options.py:1-50](), [docling/datamodel/backend_options.py:54-70]()

---

## Conversion Workflows and Methods

The `DocumentConverter` supports both single-document conversion via `convert()` and high-throughput batch processing via `convert_all()` [docling/document_converter.py:447-602](). Inputs can be supplied as local filesystem paths, remote URLs, or in-memory `DocumentStream` objects [docling/datamodel/document.py:160-198]().

Results are wrapped in a `ConversionResult` object containing execution status, error logs, and the resulting `DoclingDocument` [docling/datamodel/document.py:420-435](). For practical implementation examples and code patterns, see [Usage Examples](#7.3).

Sources: [docling/document_converter.py:447-602](), [docling/datamodel/document.py:160-198]()

---

## Pipeline Caching and Thread Safety

To minimize overhead during batch processing, Docling implements a thread-safe pipeline cache [docling/document_converter.py:99-113](). Instantiated pipelines are cached globally using a unique hash derived from the pipeline class and its serialized options [docling/document_converter.py:287-335](). This mechanism ensures that identical configurations reuse existing model weights without redundant initialization.

Sources: [docling/document_converter.py:99-113](), [docling/document_converter.py:287-335]()

---

## Error Handling and Output Export

Conversion outcomes are tracked via the `ConversionStatus` enumeration (supporting states such as `SUCCESS`, `PARTIAL_SUCCESS`, and `FAILURE`) [docling/datamodel/base_models.py:88-95](). Detailed failure diagnostics are captured in `ErrorItem` lists [docling/datamodel/document.py:66-79]().

Once successfully converted, the `DoclingDocument` can be exported into multiple target representations including Markdown, JSON, HTML, DocTags, and LaTeX [docs/usage/supported_formats.md:55-68]().

Sources: [docling/datamodel/base_models.py:88-95](), [docling/datamodel/document.py:66-79](), [docs/usage/supported_formats.md:55-68]()

---

