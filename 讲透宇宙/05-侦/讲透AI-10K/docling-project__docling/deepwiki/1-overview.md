<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [MAINTAINERS.md](MAINTAINERS.md)
- [README.md](README.md)
- [docling/__init__.py](docling/__init__.py)
- [docling/backend/__init__.py](docling/backend/__init__.py)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [packages/docling-client/pyproject.toml](packages/docling-client/pyproject.toml)
- [packages/docling/pyproject.toml](packages/docling/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_version.py](tests/test_version.py)
- [uv.lock](uv.lock)

</details>



Docling is a modular SDK and CLI for parsing a wide variety of document formats — including PDF, DOCX, PPTX, XLSX, HTML, images, audio, video, and more — into a unified, expressive `DoclingDocument` representation [pyproject.toml:5-20](), [README.md:29-58](). This representation is designed for powering downstream workflows such as Retrieval-Augmented Generation (RAG), structured data extraction, and multimodal AI/ML applications. Docling supports advanced document understanding features like layout analysis, OCR, table structure recognition, formula and code detection, image classification and description, and automatic speech recognition (ASR) for audio/video documents [pyproject.toml:5-20](), [README.md:29-58]().

This page provides a high-level introduction to Docling’s purpose, architecture, and key components. As a parent page, it keeps technical details high-level and directs you to child pages for specifics:
- For installation instructions and optional dependencies, see [Installation](#1.1).
- For quick usage examples using the CLI and Python API, see [Quick Start](#1.2).

---

## Purpose and Scope

Docling simplifies the complexity of document processing by providing:

- A unified parser SDK and CLI that supports many input formats [README.md:29-47]()
- Powerful pipelines integrating OCR, layout models, table structure recognition, and VLMs (Vision Language Models) [README.md:33-46]()
- A flexible architecture for backend parsers and configurable pipelines [pyproject.toml:5-20]()
- Seamless export to multiple formats (Markdown, HTML, JSON, DocTags, DocLang, LaTeX, and more) [README.md:37-39]()
- Integrations with AI frameworks like LangChain, LlamaIndex, and Haystack [README.md:41]()

Its goal is to enable reliable extraction of semantic content from diverse document types for sophisticated AI workflows with minimal setup and maximum extensibility [README.md:29-58](), [pyproject.toml:5-35]().

Sources: [pyproject.toml:5-35](), [README.md:29-58]()

---

## Core Concepts

### Document Processing Flow

Docling processes input in a staged flow:

1. **Format Detection** — Determine document format via MIME type, file extension, or binary/content analysis [docling/document_converter.py:1-208]().
2. **Backend Selection** — Choose a format-specific backend parser responsible for low-level extraction from the raw input [docling/document_converter.py:95-240]().
3. **Pipeline Processing** — Orchestrate a multi-stage pipeline applying OCR, layout detection, table structure recognition, enrichment, and optionally VLM-based analysis [docling/datamodel/pipeline_options.py:77-126]().
4. **DoclingDocument Construction** — Build the structured, unified document representation capturing content, reading order, hierarchy, layout, and provenance [docling/datamodel/document.py:27-35]().
5. **Export** — Serialize results to Markdown, HTML, JSON, or other supported formats for downstream use [README.md:29-58]().

### Supported Input Formats

Docling supports a broad spectrum of file types. Key formats with typical backends are:

| Format               | Extensions              | Typical Backend                         |
|----------------------|-------------------------|---------------------------------------|
| PDF                  | `.pdf`                  | `DoclingParseDocumentBackend`         |
| Microsoft Word       | `.docx`, `.doc`         | `MsWordDocumentBackend`                |
| PowerPoint           | `.pptx`, `.ppt`         | `MsPowerpointDocumentBackend`         |
| Excel                | `.xlsx`, `.xls`         | `MsExcelDocumentBackend`               |
| HTML / MHTML         | `.html`, `.htm`, `.mhtml` | `HTMLDocumentBackend`                |
| Markdown / Plain Text | `.md`, `.txt`           | `MarkdownDocumentBackend`              |
| Image files          | `.jpg`, `.png`, `.tiff` | `ImageDocumentBackend`                 |
| Audio / Video        | `.wav`, `.mp3`, `.mp4`  | `AsrPipeline` / `VideoPipeline`       |
| LaTeX                | `.tex`                  | `LatexDocumentBackend`                 |
| OpenDocument Format  | `.odt`, `.ods`, `.odp`  | `OdtDocumentBackend` & others          |
| XBRL (Financial XML) | `.xbrl`, `.xml`         | `XBRLDocumentBackend`                  |

These formats are mapped to corresponding pipelines and backends transparently for the user [docling/datamodel/base_models.py:94-172](), [docling/document_converter.py:99-240]().

Sources: [docling/document_converter.py:1-240](), [docling/datamodel/base_models.py:94-172](), [docling/datamodel/document.py:27-35]()

---

## System Architecture

### Overview Diagram: Natural Language to Code Entities

This diagram bridges natural language concepts to specific code components to clarify how Docling's architecture connects.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_CLI[""CLI Runner""]
        NL_Python[""Python Library API""]
        NL_Pipeline[""Processing Pipelines""]
        NL_Backend[""Document Parsers""]
        NL_Output[""Unified Document""]
    end

    subgraph "Code Entity Space"
        CLI[""CLI<br/>`docling.cli.main:app`""]
        PythonAPI[""Python API<br/>`DocumentConverter`""]
        DC[""DocumentConverter Orchestrator<br/>`docling.document_converter:131`""]
        StandardPDF[""StandardPdfPipeline<br/>`docling.pipeline.standard_pdf_pipeline`""]
        SimplePipe[""SimplePipeline<br/>`docling.pipeline.simple_pipeline`""]
        DoclingParse[""DoclingParseDocumentBackend<br/>`docling.backend.docling_parse_backend`""]
        MsWord[""MsWordDocumentBackend<br/>`docling.backend.msword_backend`""]
        ConvResult[""ConversionResult<br/>`docling.datamodel.document:70`""]
        DoclingDoc[""DoclingDocument<br/>`docling_core.types.doc:30`""]
    end

    NL_CLI --> CLI
    NL_Python --> PythonAPI
    CLI --> DC
    PythonAPI --> DC
    DC --> StandardPDF
    DC --> SimplePipe
    StandardPDF --> DoclingParse
    SimplePipe --> MsWord
    DoclingParse --> ConvResult
    MsWord --> ConvResult
    ConvResult --> DoclingDoc
```

Sources: [docling/document_converter.py:84-240](), [docling/datamodel/document.py:27-70](), [pyproject.toml:5-35]()

### Format Routing Architecture

The system detects input formats via extensions or MIME types and routes them through `FormatOption` definitions to the appropriate backend and pipeline.

```mermaid
graph LR
    subgraph "Input Routing"
        File[""Input File or Stream""]
        Mime[""MimeTypeToFormat Mapping<br/>`docling.datamodel.base_models`""]
        InputFormatEnum[""InputFormat Enum<br/>`docling.datamodel.base_models:94-126`""]
    end

    subgraph "Converter Routing"
        DC_Init[""DocumentConverter.__init__<br/>`docling.document_converter:250`""]
        PdfRoute[""PdfFormatOption<br/>StandardPdfPipeline""]
        WordRoute[""WordFormatOption<br/>SimplePipeline""]
    end

    File --> Mime
    Mime --> InputFormatEnum
    InputFormatEnum --> DC_Init
    DC_Init -->|"PDF"| PdfRoute
    DC_Init -->|"DOCX"| WordRoute
```

Sources: [docling/datamodel/base_models.py:94-228](), [docling/document_converter.py:99-250]()

---

## Entry Points

### Python SDK

The core programmatic interface is the `DocumentConverter` class, which orchestrates format detection, pipeline execution, and returns `ConversionResult` wrappers containing `DoclingDocument` instances [docling/document_converter.py:131-250]().

- `DocumentConverter` — main orchestrator class [docling/document_converter.py:131]()
- `ConversionResult` — status and output wrapper [docling/datamodel/document.py:70]()
- `DoclingDocument` — core structured document model [docling/datamodel/document.py:27]()

Example Python usage:

```python
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("https://arxiv.org/pdf/2408.09869")
print(result.document.export_to_markdown())
```

Sources: [docling/document_converter.py:131-250](), [README.md:95-101]()

### Command Line Interface (CLI)

Docling provides a Typer-based CLI script `docling` for terminal conversions [pyproject.toml:71-74](), [docling/cli/main.py:16-33]().

```bash
docling https://arxiv.org/pdf/2206.01062
```

For model downloads and helper utilities, `docling-tools` is also provided [pyproject.toml:71-74]().

Sources: [pyproject.toml:70-74](), [docling/cli/main.py:16-33](), [README.md:78-90]()

---

## Configuration and Options

Docling’s configuration system is hierarchical:
- **Pipeline Options**: Settings for pipeline execution and ML models (e.g., `PdfPipelineOptions`, `VlmPipelineOptions`) [docling/datamodel/pipeline_options.py:77-126]().
- **Backend Options**: Configure low-level parser behaviors [docling/datamodel/backend_options.py:48-58]().
- **Format Options**: Bind input formats to pipelines and backends [docling/document_converter.py:95-240]().

Sources: [docling/document_converter.py:95-240](), [docling/datamodel/pipeline_options.py:77-126](), [docling/datamodel/backend_options.py:48-58]()

---

## Machine Learning Models Ecosystem

Docling integrates a robust set of machine learning models for document intelligence:
- **OCR Engines**: Support for Tesseract, RapidOCR, EasyOCR, OCRMac, and NemotronOCR [pyproject.toml:196-230]().
- **Layout Detection**: Object detection models identifying structural page elements [docling/datamodel/layout_model_specs.py:30-40]().
- **Table Structure**: TableFormer and GraniteVision models for table recognition [docling/datamodel/pipeline_options.py:110-163]().
- **Vision Language Models (VLMs)**: Inline and API-based multimodal models (e.g., GraniteDocling, SmolDocling) [docling/datamodel/vlm_model_specs.py:60-70]().
- **ASR**: Whisper-based speech recognition models for audio and video transcription [docling/datamodel/asr_model_specs.py:50-95]().

Sources: [README.md:33-58](), [pyproject.toml:189-250](), [docling/datamodel/pipeline_options.py:31-68](), [docling/datamodel/asr_model_specs.py:53-95]()

---

## Where to Go Next

For detailed installation instructions, platform dependencies, and fine-grained package extras, see [Installation](#1.1).
For quick start examples using both the CLI and Python API, see [Quick Start](#1.2).

Sources: [mkdocs.yml:63-65](), [README.md:65-104]()

---

