# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [packages/docling-client/pyproject.toml](packages/docling-client/pyproject.toml)
- [packages/docling/pyproject.toml](packages/docling/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)
- [uv.lock](uv.lock)

</details>



This section provides technical guidance for installing Docling, covering both the full package installation and the modular `docling-slim` package [pyproject.toml:1-58](), [packages/docling/pyproject.toml:1-55](). It details how to include optional feature-specific dependencies such as OCR engines, Vision-Language Models (VLM), ASR support, document format handlers, hardware acceleration options, and platform-specific considerations.

---

## Modular Package Structure

Docling employs a modular packaging strategy that balances usability and lightweight installation. You can install the full `docling` meta-package or the lower-level `docling-slim` package with granular extras for a more customized footprint [pyproject.toml:1-58](), [packages/docling/pyproject.toml:1-55]().

- **`docling-slim`**  
  - The core Python package delivering the `docling` namespace module, CLI apps, and minimal essential dependencies (~50MB) [pyproject.toml:6-8](), [pyproject.toml:48-59](), [pyproject.toml:71-73]().  
  - Includes entry points for model plugins under the `docling_defaults` group, enabling the plugin system [pyproject.toml:67-68]().  
  - Supports fine-grained optional extras for OCR engines, VLM models, audio/video support, and diverse format parsers for PDF, Office, HTML, Markdown, etc [pyproject.toml:75-230]().  
  - Suitable for users who want precise control over installed dependencies.

- **`docling` (Meta-package)**  
  - Installs `docling-slim` plus a standard set of extras that include common backends, OCR engines, and model packages [packages/docling/pyproject.toml:53-55]().  
  - Provides a plug-and-play experience with batteries included for pipelines, CLI, and format support such as PDF parsing with `docling-parse` and `pypdfium2` [packages/docling/pyproject.toml:53-55]().  
  - Pulls in Office, web formats, and RapidOCR OCR engine by default.

### Installation Commands

To install the full Docling environment with default extras and CLI, simply run:

```bash
pip install docling
```

If you use the `uv` workspace tool, add Docling with:

```bash
uv add docling
```

This installs the `docling-slim` package with `standard` extras enabled, including core format backends and default OCR support [packages/docling/pyproject.toml:53-55]().

For lightweight installs without heavy AI/ML dependencies or OCR engines (and without the CLI), execute:

```bash
pip install docling-slim
```

Note:
- CLI commands require installing the `cli` extra on `docling-slim`.
- Add extras individually for features like OCR, VLM, or format supports as needed [pyproject.toml:75-230]().

Sources: [pyproject.toml:1-73](), [packages/docling/pyproject.toml:1-55]()

---

## Installation Extras Matrix

Docling uses Python package "extras" to modularize optional dependencies by feature. This enables you to install just what you need with fine-grained control. The extras are defined primarily in `docling-slim`'s `pyproject.toml` and re-exported by the `docling` meta-package [pyproject.toml:75-230](), [packages/docling/pyproject.toml:76-87]().

| Extra Name            | Feature Area           | Main Dependencies / Notes                                                   |
|-----------------------|-----------------------|-----------------------------------------------------------------------------|
| `feat-ocr-easyocr`    | OCR engine            | `easyocr`, `scikit-image` [pyproject.toml:210-216]()                      |
| `feat-ocr-tesserocr`  | OCR engine            | Tesseract bindings (`tesserocr`), `pandas` [pyproject.toml:218-221]()       |
| `feat-ocr-mac`        | OCR engine            | Native macOS OCR via Apple Vision framework (`ocrmac`) [pyproject.toml:223-225]() |
| `feat-ocr-rapidocr`   | OCR engine            | `rapidocr` + `onnxruntime` [pyproject.toml:199-208]()                     |
| `feat-ocr-nemotron`   | OCR engine            | NVIDIA Nemotron OCR (Linux x86_64, Python 3.12, CUDA 13.x only) [pyproject.toml:227-229]() |
| `format-audio`        | ASR pipeline          | `openai-whisper`, `mlx-whisper`, `numba`, `whisper-s2t-reborn` [pyproject.toml:180-185]() |
| `format-video`        | Video processing      | Audio dependencies plus `resemblyzer`, `soundfile`, `librosa` [pyproject.toml:187-194]() |
| `format-html-render`  | HTML page rendering   | `playwright` for headless browser support [pyproject.toml:176-178]()         |
| `format-xml-xbrl`     | XBRL document support | `arelle-release` package for processing XBRL [pyproject.toml:172-174]()      |

### Example: Installing Core + PDF + EasyOCR

To install a minimal converter setup that supports PDF with Docling's parsing backends and EasyOCR, run:

```bash
pip install "docling-slim[convert-core,format-pdf,feat-ocr-easyocr]"
```

This installs the core converter stack (`numpy`, `pillow`, `rtree`, `scipy`), PDF input format support (`pypdfium2`, `docling-parse`), and EasyOCR engine dependencies [pyproject.toml:79-105](), [pyproject.toml:210-216]().

Sources: [pyproject.toml:75-230](), [packages/docling/pyproject.toml:76-87]()

---

## Hardware Acceleration

Docling supports hardware acceleration configurations for CPU, CUDA-enabled NVIDIA GPUs, and Apple Silicon devices (MPS/MLX). This allows ML models (OCR, layout, VLM) to run efficiently on appropriate device backends [uv.lock:31-46]().

### Accelerator Configuration Flow

Users control device selection via the `AcceleratorOptions` data classes defined in `docling.datamodel.accelerator_options`. The main `DocumentConverter` class consumes these and passes settings to pipeline options (e.g. `PdfPipelineOptions`, `VlmPipelineOptions`) which instantiate the underlying ML models accordingly.

Diagram: Accelerator Configuration Flow
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserReq["User specifies hardware preferences"]
    end

    subgraph "CodeEntitySpace"
        AccOpts["AcceleratorOptions"]
        AccDev["AcceleratorDevice"]
        PipeOpts["PdfPipelineOptions"]
        DocConv["DocumentConverter"]
        VlmOpts["VlmPipelineOptions"]
    end

    UserReq --> AccOpts
    AccOpts --> AccDev
    AccOpts --> PipeOpts
    PipeOpts --> DocConv
    DocConv --> VlmOpts
```

- `AcceleratorDevice` enumerates `"cpu"`, `"cuda"` (with device ID support), and `"mps"` for Apple GPUs.  
- The device configuration transparently enables model loading and execution on compatible hardware backends.

### CUDA GPU Support

- The internal ML models rely on `torch` version `>=2.2.2,<3.0.0` for GPU acceleration [uv.lock:31-46]().  
- CUDA-enabled PyTorch wheels can be installed following official instructions for your platform (Linux and Windows supported).  

### Apple Silicon (MPS / MLX) Support

- Native Apple Silicon acceleration uses Metal Performance Shaders (`mps`) and MLX frameworks.  
- VLM and ASR-related extras rely on `mlx-vlm` and `mlx-whisper` for accelerated CPU/GPU workloads on M1/M2 chips [pyproject.toml:180-185]().

Sources: [uv.lock:31-46](), [pyproject.toml:180-185]()

---

## System Dependencies

### Tesseract OCR

To utilize Tesseract-based OCR engines (`tesserocr`), installing the native Tesseract runtime and language models on your system is mandatory. You must also define the `TESSDATA_PREFIX` environment variable to point to the Tesseract language data directory [docs/getting_started/installation.md:126-157]().

- **macOS (Homebrew):**

```bash
brew install tesseract leptonica pkg-config
export TESSDATA_PREFIX=/opt/homebrew/share/tessdata/
```

- **Debian/Ubuntu:**

```bash
apt-get install tesseract-ocr tesseract-ocr-eng libtesseract-dev libleptonica-dev pkg-config
export TESSDATA_PREFIX=$(dpkg -L tesseract-ocr-eng | grep tessdata$)
```

- **RHEL/CentOS:**

```bash
dnf install tesseract tesseract-devel tesseract-langpack-eng tesseract-osd leptonica-devel
export TESSDATA_PREFIX=/usr/share/tesseract/tessdata/
```

Correctly setting `TESSDATA_PREFIX` is crucial for `tesserocr` to find language data files [docs/getting_started/installation.md:126-157]().

Sources: [docs/getting_started/installation.md:126-157]()

---

## Development Setup with `uv` Tool

Docling developers use the `uv` workspace tool to manage dependencies and workspace synchronization. To set up a development environment with all workspace members:

```bash
uv sync --all-extras
```

This command pulls all relevant packages and extras into the workspace, including `docling-slim`, `docling`, and `docling-client`, alongside their dependencies for complete feature coverage [uv.lock:23-28]().

Sources: [uv.lock:23-28]()

---

## Installation Architecture: User Choices to Core Code

This diagram connects user installation decisions to the main code entities and configuration classes governing installation, runtime options, and pipeline setup.

Diagram: Installation Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User selects installation bundle and extras"]
    end

    subgraph "CodeEntitySpace"
        DoclingSlim["docling-slim package pyproject.toml"]
        DoclingMeta["docling meta-package packages/docling/pyproject.toml"]
        DocumentConverter["DocumentConverter"]
        PdfPipelineOptions["PdfPipelineOptions"]
        OcrOptions["OcrOptions"]
        TesseractOcrOptions["TesseractOcrOptions"]
        EasyOcrOptions["EasyOcrOptions"]
    end

    User --> DoclingMeta
    DoclingMeta --> DoclingSlim
    User --> DoclingSlim
    DoclingSlim --> DocumentConverter
    DocumentConverter --> PdfPipelineOptions
    PdfPipelineOptions --> OcrOptions
    OcrOptions --> TesseractOcrOptions
    OcrOptions --> EasyOcrOptions
```

This shows how the choice of package and extras manifests in the core runtime classes and options used during document conversion.

Sources: [pyproject.toml:1-58](), [packages/docling/pyproject.toml:1-55]()

---

## Platform-Specific Installation Notes

### macOS Intel (x86_64)

- PyTorch versions from 2.6.0 onward do not offer wheels for Intel Macs [docs/getting_started/installation.md:49-55]().  
- To run Docling on Intel macOS, install with compatible PyTorch pinning or use `uv`:

```bash
uv add torch==2.2.2 torchvision==0.17.2 docling
```

Note: Python 3.13+ is not supported with this pinned setup for Intel Mac users [docs/getting_started/installation.md:49-66]().

### Linux CPU-Only

- For Linux servers without GPU support, install Docling with the CPU-only PyTorch wheels by specifying the extra-index URL [docs/getting_started/installation.md:19-25]():

```bash
pip install docling --extra-index-url https://download.pytorch.org/whl/cpu
```

- For `uv` users, add the PyTorch CPU index to the `pyproject.toml` and pin `torch` to it to ensure CPU builds are selected [docs/getting_started/installation.md:27-47]().

Sources: [docs/getting_started/installation.md:1-66]()

---

# Summary

- To install a full-featured Docling environment with default extras and CLI, run:  
  `pip install docling` [packages/docling/pyproject.toml:1-55]()
- For minimal installs, use `docling-slim` and add extras precisely as needed (OCR, VLM, formats):  
  `pip install docling-slim[feat-ocr-easyocr,format-pdf]` [pyproject.toml:1-230]()
- System dependencies like Tesseract must be installed independently if you use OCR engines requiring native binaries [docs/getting_started/installation.md:126-157]().
- Configure model and hardware acceleration via pipeline options and `DocumentConverter` parameters for optimal performance [docs/getting_started/installation.md:1-166]().
- Follow platform-specific recommendations for macOS Intel and Linux CPU-only environments [docs/getting_started/installation.md:1-66]().
- Use `uv sync --all-extras` to set up development or comprehensive workspace environments efficiently [uv.lock:23-28]().

Sources: [pyproject.toml:1-230](), [packages/docling/pyproject.toml:1-55](), [docs/getting_started/installation.md:1-166](), [uv.lock:23-28]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/examples/legacy/minimal_vlm_pipeline_legacy.py](docs/examples/legacy/minimal_vlm_pipeline_legacy.py)
- [docs/examples/minimal_vlm_pipeline.py](docs/examples/minimal_vlm_pipeline.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [docs/usage/index.md](docs/usage/index.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



## Overview and Purpose

This page provides quick examples showing basic document conversion using the Docling command-line interface (CLI) and Python API. Docling parses diverse document formats into a unified, structured representation for downstream AI/ML applications [docling/.agents/skills/docling/SKILL.md:26-29]().

Sources: [docling/.agents/skills/docling/SKILL.md:26-29]()

---

## Basic Conversion Flow and Data Model

Docling converts input documents into a `DoclingDocument` data model that can be further exported into multiple output formats such as Markdown, JSON, HTML, or DocTags markup [docs/usage/index.md:10-20](). The core orchestrator of this process is the `DocumentConverter` class [docling/.agents/skills/docling/references/python-sdk.md:5-7]().

```mermaid
%% title: "Document Conversion Data Flow"
graph LR
    subgraph "Natural Language Space"
        NL_Input["Input Document File or URL"]
        NL_Output["Structured Output Markdown or JSON"]
    end

    subgraph "Code Entity Space"
        DC["docling.document_converter.DocumentConverter"]
        CR["docling.document_converter.ConversionResult"]
        DD["docling_core.types.doc.document.DoclingDocument"]
        
        DC_conv["DocumentConverter.convert()"]
        DD_exp["DoclingDocument.export_to_markdown()"]
    end
    
    NL_Input --> DC_conv
    DC_conv --> CR
    CR -- ".document" --> DD
    DD --> DD_exp
    DD_exp --> NL_Output
```

Sources: [docs/usage/index.md:10-20](), [docling/.agents/skills/docling/references/python-sdk.md:5-22]()

---

## Using the CLI

The Docling CLI provides simple access to document conversion without writing code [docling/.agents/skills/docling/SKILL.md:33-36](). It supports multiple pipelines, backends, and output format options [docling/.agents/skills/docling/SKILL.md:45-47]().

### Basic CLI Commands

```bash
# Convert a local PDF to Markdown (default output)
docling myfile.pdf

# Convert from a URL
docling https://arxiv.org/pdf/2408.09869

# Convert to JSON output
docling myfile.pdf --to json

# Convert to both Markdown and HTML
docling myfile.pdf --to md --to html

# Use the Vision-Language Model (VLM) pipeline with a granite_docling model
docling --pipeline vlm --vlm-model granite_docling https://arxiv.org/pdf/2206.01062
```

Sources: [docs/usage/index.md:26-38](), [docling/.agents/skills/docling/SKILL.md:33-47]()

---

## Using the Python API

The `DocumentConverter` class is the main SDK entry point for programmatic conversion [docling/.agents/skills/docling/references/python-sdk.md:5-7](). It provides methods like `.convert()` for single conversions [docling/.agents/skills/docling/references/python-sdk.md:13-15]() and `.convert_all()` for batch processing.

### Simple Conversion Example

```python
from docling.document_converter import DocumentConverter

# Initialize the converter with default options
converter = DocumentConverter()

# Convert a remote PDF document (URL or local path)
source = "https://arxiv.org/pdf/2408.09869"
result = converter.convert(source)

# The document is contained in the ConversionResult.document property
docling_doc = result.document

# Export the document to Markdown format
print(docling_doc.export_to_markdown())
```

The `.convert()` method returns a `ConversionResult` instance that bundles the parsed document as well as status and error information [docling/.agents/skills/docling/references/python-sdk.md:21-23]().

Sources: [docling/.agents/skills/docling/references/python-sdk.md:8-23](), [docs/usage/index.md:13-20]()

---

## Configuring the Conversion Pipeline

Docling supports rich configuration for each supported format, specifying how pipelines and backends behave via `PipelineOptions` subclasses [docling/.agents/skills/docling/references/python-sdk.md:5-7]().

```mermaid
%% title: "Pipeline Configuration and Orchestration Flow"
graph TD
    subgraph "Natural Language Space"
        NL_Config["Pipeline Preferences OCR Tables VLM Presets"]
        NL_Parsed["Structured Document Output"]
    end

    subgraph "Code Entity Space"
        P_Opts["docling.datamodel.pipeline_options.PdfPipelineOptions"]
        F_Opt["docling.document_converter.PdfFormatOption"]
        V_Opts["docling.datamodel.pipeline_options.VlmConvertOptions"]
        V_Pipe["docling.pipeline.vlm_pipeline.VlmPipeline"]
        DC_Init["DocumentConverter(format_options=...)"]
        
        NL_Config --> P_Opts
        NL_Config --> V_Opts
        P_Opts --> F_Opt
        V_Opts --> V_Pipe
        F_Opt --> DC_Init
        V_Pipe --> DC_Init
        DC_Init --> NL_Parsed
    end
```

Sources: [docling/.agents/skills/docling/references/python-sdk.md:24-56](), [docs/examples/minimal_vlm_pipeline.py:64-73]()

### Enabling OCR and Pipeline Options

```python
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

pipeline_options = PdfPipelineOptions(
    do_ocr=True,                  # OCR scanned regions
    do_table_structure=True,      # Detect table structure
    generate_page_images=False,   # Keep page raster images
)

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
    }
)
result = converter.convert("report.pdf")
```

Sources: [docling/.agents/skills/docling/references/python-sdk.md:37-56]()

---

## VLM Pipeline Example

Docling supports pipelines powered by Vision-Language Models (VLMs) such as Granite Docling using preset configurations [docs/examples/minimal_vlm_pipeline.py:41-78]().

```python
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    VlmConvertOptions,
    VlmPipelineOptions,
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.pipeline.vlm_pipeline import VlmPipeline

source = "https://arxiv.org/pdf/2501.17887"

vlm_options = VlmConvertOptions.from_preset("granite_docling")

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
    }
)

doc = converter.convert(source=source).document
print(doc.export_to_markdown())
```

Sources: [docs/examples/minimal_vlm_pipeline.py:59-78]()

---

## Summary Table of Quick Start Code Entities

| Name                     | Role                                                         |
|--------------------------|--------------------------------------------------------------|
| `DocumentConverter`      | Main orchestration class, drives conversion and backend selection [docling/.agents/skills/docling/SKILL.md:54-54]() |
| `ConversionResult`       | Encapsulates conversion output, status, and errors [docling/.agents/skills/docling/references/python-sdk.md:21-23]() |
| `DoclingDocument`        | Structured document data model with export methods [docling/.agents/skills/docling/SKILL.md:26-29]() |
| `InputFormat`            | Enum for supported input formats [docling/.agents/skills/docling/references/python-sdk.md:26-31]() |
| `PdfFormatOption`        | Configuration wrapper for PDF pipeline options [docling/.agents/skills/docling/references/python-sdk.md:26-31]() |
| `PdfPipelineOptions`     | Options class controlling OCR, table extraction, and postprocessing [docling/.agents/skills/docling/references/python-sdk.md:42-48]() |
| `VlmPipeline`            | Vision-Language Model-based pipeline [docs/examples/minimal_vlm_pipeline.py:36-36]() |
| `VlmConvertOptions`      | Model presets and runtime options for VLM pipelines [docs/examples/minimal_vlm_pipeline.py:28-30]() |

Sources: [docling/.agents/skills/docling/SKILL.md:54-54](), [docling/.agents/skills/docling/references/python-sdk.md:21-48](), [docs/examples/minimal_vlm_pipeline.py:28-36]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/integrations/apify.md](docs/integrations/apify.md)
- [docs/reference/docling_document.md](docs/reference/docling_document.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [docs/v2.md](docs/v2.md)
- [tests/test_e2e_ocr_conversion.py](tests/test_e2e_ocr_conversion.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)
- [tests/test_verify_utils.py](tests/test_verify_utils.py)
- [tests/verify_utils.py](tests/verify_utils.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Docling's architecture, covering the main components, their interactions, and the core design patterns that enable flexible document processing across a broad range of input formats including PDF, Office documents, HTML, Markdown, images, audio, and video.

Since this is a parent page, it focuses on architectural organization and high-level boundaries. For detailed subsystem coverage, please refer to the following child pages:

- [Document Conversion Flow](#2.1) — Detail the end-to-end flow from input documents through format detection, backend selection, pipeline processing, to `DoclingDocument` output.
- [DoclingDocument Data Model](#2.2) — Document the `DoclingDocument` schema including body/furniture layers, content items (text, tables, pictures), groups, and provenance tracking.
- [Configuration and Pipeline Options](#2.3) — Explain the hierarchical configuration system including `PipelineOptions`, `FormatOptions`, backend options, model presets, and global settings.
- [Format Detection and Routing](#2.4) — Describe how Docling detects input formats using MIME types, extensions, and content analysis, then routes to appropriate backends.
- [Plugin System](#2.5) — Explain the pluggy-based plugin architecture and factories for extending OCR, layout, table structure, and inference engine models.

Sources: [docling/document_converter.py:131-350](), [docling/datamodel/document.py:125-225]()

---

## High-Level Architecture

Docling adopts a modular, layered architecture that separates concerns between format-specific parsing (backends), orchestrated processing (pipelines with AI/ML models), and unified representation (`DoclingDocument`).

### Architecture Layers and Components

Title: Docling System Architecture and Code Entities

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        CLI["docling.cli.main:app<br/>Typer CLI application"]
        SDK["DocumentConverter class<br/>convert() / convert_all()"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        DC["DocumentConverter<br/>format_to_options: dict[InputFormat, FormatOption]<br/>initialized_pipelines: dict<br/>_get_pipeline()"]
        DCI["_DocumentConversionInput<br/>_guess_format() → InputFormat<br/>docs() → Iterator[InputDocument]"]
        INDOC["InputDocument<br/>file: PurePath<br/>document_hash: str<br/>_backend: AbstractDocumentBackend"]
    end
    
    subgraph BackendLayer["Backend Layer (docling/backend/)"]
        PDF_DLPV4["ThreadedDoclingParseDocumentBackend"]
        PDF_PYP["PyPdfiumDocumentBackend"]
        OFF_WORD["MsWordDocumentBackend<br/>python-docx"]
        OFF_EXCEL["MsExcelDocumentBackend<br/>openpyxl"]
        OFF_PPT["MsPowerpointDocumentBackend<br/>python-pptx"]
        WEB_HTML["HTMLDocumentBackend<br/>BeautifulSoup"]
        WEB_MD["MarkdownDocumentBackend<br/>marko"]
        IMG_BACK["ImageDocumentBackend<br/>Pillow"]
        AUD_BACK["NoOpBackend for ASR"]
        VIDEO_BACK["NoOpBackend for Video"]
        EMAIL_BACK["EmailDocumentBackend<br/>mailparser / oxmsg"]
        LATEX_BACK["LatexDocumentBackend<br/>pylatexenc"]
        JATS_BACK["JatsDocumentBackend<br/>BeautifulSoup"]
        USPTO_BACK["PatentUsptoDocumentBackend<br/>BeautifulSoup"]
        XBRL_BACK["XBRLDocumentBackend<br/>lxml"]
        ODT_BACK["OdtDocumentBackend<br/>odfpy"]
        ODS_BACK["OdsDocumentBackend<br/>odfpy"]
        ODP_BACK["OdpDocumentBackend<br/>odfpy"]
        IWORK_BACK["IWorkPagesDocumentBackend<br/>iwork-extractor"]
        EBCDIC_BACK["EbcdicDocumentBackend<br/>cobol-parser"]
        METS_GBS_BACK["MetsGbsDocumentBackend<br/>tarfile, zipfile"]
        BOXNOTE_BACK["BoxNoteDocumentBackend"]
        VTT_BACK["WebVTTDocumentBackend"]
        DCLX_BACK["DocLangArchiveBackend"]
        JSON_DOCLING_BACK["DoclingJSONBackend"]
    end
    
    subgraph PipelineLayer["Pipeline Layer (docling/pipeline/)"]
        PIPE_STD["StandardPdfPipeline<br/>ThreadedStandardPdfPipeline"]
        PIPE_VLM["VlmPipeline"]
        PIPE_SMP["SimplePipeline"]
        PIPE_ASR["AsrPipeline"]
        PIPE_VID["VideoPipeline"]
    end
    
    subgraph ModelLayer["Model Layer (docling/models/)"]
        MDL_LAYOUT["Layout detection models<br/>Heron/RT-DETR/Egret"]
        MDL_OCR["OCR models<br/>RapidOCR/EasyOCR/Tesseract"]
        MDL_TABLE["Table structure model<br/>TableFormer"]
        MDL_VLM["Vision-language models<br/>GraniteDocling/SmolDocling"]
        MDL_ASR["ASR models<br/>Whisper / MLX-Whisper"]
    end
    
    subgraph OutputLayer["Output Layer"]
        DLDOC["DoclingDocument<br/>docling_core.types.doc"]
        CRES["ConversionResult<br/>document: DoclingDocument<br/>status: ConversionStatus<br/>errors: list[ErrorItem]<br/>timings: dict[str, ProfilingItem]"]
    end
    
    CLI --> DC
    SDK --> DC
    
    DC --> DCI
    DCI --> INDOC
    
    INDOC --> PDF_DLPV4
    INDOC --> PDF_PYP
    INDOC --> OFF_WORD
    INDOC --> OFF_EXCEL
    INDOC --> OFF_PPT
    INDOC --> WEB_HTML
    INDOC --> WEB_MD
    INDOC --> IMG_BACK
    INDOC --> AUD_BACK
    INDOC --> VIDEO_BACK
    INDOC --> EMAIL_BACK
    INDOC --> LATEX_BACK
    INDOC --> JATS_BACK
    INDOC --> USPTO_BACK
    INDOC --> XBRL_BACK
    INDOC --> ODT_BACK
    INDOC --> ODS_BACK
    INDOC --> ODP_BACK
    INDOC --> IWORK_BACK
    INDOC --> EBCDIC_BACK
    INDOC --> METS_GBS_BACK
    INDOC --> BOXNOTE_BACK
    INDOC --> VTT_BACK
    INDOC --> DCLX_BACK
    INDOC --> JSON_DOCLING_BACK
    
    PDF_DLPV4 --> PIPE_STD
    PDF_PYP --> PIPE_STD
    IMG_BACK --> PIPE_STD
    PDF_DLPV4 --> PIPE_VLM
    
    OFF_WORD --> PIPE_SMP
    OFF_EXCEL --> PIPE_SMP
    OFF_PPT --> PIPE_SMP
    WEB_HTML --> PIPE_SMP
    WEB_MD --> PIPE_SMP
    EMAIL_BACK --> PIPE_SMP
    LATEX_BACK --> PIPE_SMP
    JATS_BACK --> PIPE_SMP
    USPTO_BACK --> PIPE_SMP
    XBRL_BACK --> PIPE_SMP
    ODT_BACK --> PIPE_SMP
    ODS_BACK --> PIPE_SMP
    ODP_BACK --> PIPE_SMP
    IWORK_BACK --> PIPE_SMP
    EBCDIC_BACK --> PIPE_SMP
    METS_GBS_BACK --> PIPE_SMP
    BOXNOTE_BACK --> PIPE_SMP
    VTT_BACK --> PIPE_SMP
    DCLX_BACK --> PIPE_SMP
    JSON_DOCLING_BACK --> PIPE_SMP
    
    AUD_BACK --> PIPE_ASR
    VIDEO_BACK --> PIPE_VID
    
    PIPE_STD --> MDL_LAYOUT
    PIPE_STD --> MDL_OCR
    PIPE_STD --> MDL_TABLE
    PIPE_VLM --> MDL_VLM
    PIPE_ASR --> MDL_ASR
    PIPE_VID --> MDL_ASR
    
    PIPE_STD --> DLDOC
    PIPE_VLM --> DLDOC
    PIPE_SMP --> DLDOC
    PIPE_ASR --> DLDOC
    PIPE_VID --> DLDOC
    
    DLDOC --> CRES
```

Sources: [docling/document_converter.py:131-350](), [docling/datamodel/document.py:125-225](), [docling/datamodel/document.py:417-434]()

---

## Key Components

### DocumentConverter

The `DocumentConverter` class is the primary orchestrator facilitating document conversion [docling/document_converter.py:135-150](). It accepts arbitrary inputs, detects formats, routes to backends, selects pipelines, and returns conversion results [docling/document_converter.py:21-67]().

Title: DocumentConverter Pipeline Resolution and Caching

```mermaid
graph TB
    subgraph PublicAPI["Public API Methods"]
        INIT["__init__()<br/>allowed_formats: list[InputFormat]<br/>format_options: dict[InputFormat, FormatOption]"]
        CONVERT["convert()<br/>source: Path | str | DocumentStream → ConversionResult"]
        CONVERTALL["convert_all()<br/>sources: Iterable → Iterator[ConversionResult]"]
        INITPIPE["initialize_pipeline()<br/>format: InputFormat"]
    end
    
    subgraph InternalState["Internal State"]
        FMTOPT["format_to_options<br/>dict[InputFormat, FormatOption]"]
        PIPECACHE["initialized_pipelines<br/>dict[tuple[Type[BasePipeline], str], BasePipeline]"]
        CACHELOCK["_PIPELINE_CACHE_LOCK<br/>threading.Lock()"]
    end
    
    subgraph InternalMethods["Internal Methods"]
        GETPIPE["_get_pipeline()<br/>doc_format: InputFormat → BasePipeline"]
        OPTHASH["_get_pipeline_options_hash()<br/>pipeline_options: PipelineOptions → str (MD5)"]
        CONVERTINT["_convert()<br/>conv_input: _DocumentConversionInput → Iterator[ConversionResult]"]
    end
    
    INIT --> FMTOPT
    CONVERT --> CONVERTALL
    CONVERTALL --> CONVERTINT
    INITPIPE --> GETPIPE
    CONVERTINT --> GETPIPE
    GETPIPE --> OPTHASH
    GETPIPE --> PIPECACHE
    GETPIPE --> CACHELOCK
```

Sources: [docling/document_converter.py:131-283]()

---

### Document Backends

Backends implement format-specific parsing, providing content extraction and metadata acquisition via `AbstractDocumentBackend`, `PaginatedDocumentBackend`, and `DeclarativeDocumentBackend` [docling/backend/abstract_backend.py:10-62]().

For further details, see format-specific routing and backend documentation in [Format Detection and Routing](#2.4).

Sources: [docling/datamodel/document.py:50-57](), [docling/backend/abstract_backend.py:10-62]()

---

### InputDocument and ConversionResult

The document processing lifecycle flows through `InputDocument` (which handles initialization, size limits, and backend instantiation) and `ConversionResult` (which wraps the resulting `DoclingDocument`, status, and profiling metrics) [docling/datamodel/document.py:125-210](), [docling/datamodel/document.py:417-434]().

Sources: [docling/datamodel/document.py:125-210](), [docling/datamodel/document.py:417-434]()

---

### Processing Pipelines

Pipelines coordinate the sequence of steps from backend parsing through model inference to assembling the final `DoclingDocument` [docling/pipeline/base_pipeline.py:49-146](). Subclasses include `SimplePipeline`, `StandardPdfPipeline`, `VlmPipeline`, `AsrPipeline`, and `VideoPipeline` [docling/document_converter.py:121-126]().

Sources: [docling/pipeline/base_pipeline.py:49-146](), [docling/document_converter.py:121-126]()

---

## Configuration System

Docling uses a hierarchical configuration system based on Pydantic models supporting type-safe options such as `PipelineOptions`, `PdfPipelineOptions`, and `AcceleratorOptions` [docling/datamodel/pipeline_options.py:122-488]().

For details, see [Configuration and Pipeline Options](#2.3).

Sources: [docling/datamodel/pipeline_options.py:122-488](), [docling/datamodel/base_models.py:43-55]()

---

## Thread Safety and Concurrency

Docling manages concurrent access via thread locks and executor pools [docling/document_converter.py:92](), [docling/utils/locks.py:6]().

| Lock | Purpose | Location |
| :--- | :------ | :------- |
| `_PIPELINE_CACHE_LOCK` | Protects pipeline cache during lazy initialization | [docling/document_converter.py:92]() |
| `pypdfium2_lock` | Ensures thread safety when accessing `pypdfium2` library | [docling/utils/locks.py:6](), [docling/utils/pdf_outline.py:111]() |

Sources: [docling/document_converter.py:92](), [docling/utils/locks.py:1-6](), [docling/utils/pdf_outline.py:105-120]()

---

## Summary

Docling's architecture provides a robust foundation for multi-format document conversion. For detailed deep-dives into each subsystem, consult the following child pages:

- [Document Conversion Flow](#2.1)
- [DoclingDocument Data Model](#2.2)
- [Configuration and Pipeline Options](#2.3)
- [Format Detection and Routing](#2.4)
- [Plugin System](#2.5)

Sources: [docling/document_converter.py:1-350]()

---

# Page: Document Conversion Flow

# Document Conversion Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)
- [tests/test_options.py](tests/test_options.py)

</details>



This page details the end-to-end technical flow of document conversion within Docling, tracing how input documents progress from raw sources through format detection, backend selection, and pipeline processing into a unified `DoclingDocument` output [docling/document_converter.py:246-372](), [docling/pipeline/base_pipeline.py:81-126]().

---

## 1. System Entry Points

Docling ingests documents through three primary interfaces, all of which delegate execution to `DocumentConverter` or its underlying orchestration components:

| Interface | Primary Class / Entrypoint | Code Reference | Use Case |
| :--- | :--- | :--- | :--- |
| **Python API** | `DocumentConverter` | `[docling/document_converter.py:246-350]()` | Programmatic single or batch conversion |
| **Command Line Interface** | `docling.cli.convert` | CLI wrapper around `DocumentConverter` | Terminal execution and batch shell scripts |
| **Service Client SDK** | `DoclingServiceClient` | Remote client SDK | Asynchronous remote serving via `docling-serve` |

Sources: `[docling/document_converter.py:246-350]()`

---

## 2. High-Level Conversion Flow Architecture

The conversion orchestrator (`DocumentConverter`) manages the lifecycle of a conversion request through several distinct phases. The diagram below maps this natural language processing flow directly to the codebase entities responsible for each stage.

### Diagram: End-to-End Conversion Flow to Code Entities

```mermaid
flowchart TD
    UserInput["User Input<br/>(Path | URL | DocumentStream)"]
    Converter["DocumentConverter<br/>convert() / convert_all()<br/>[docling/document_converter.py:246]()"]
    ConversionInput["_DocumentConversionInput<br/>Format Detection & Wrapping<br/>[docling/datamodel/document.py:586]()"]
    InputDoc["InputDocument<br/>Hash, Limits, & Backend Init<br/>[docling/datamodel/document.py:130]()"]
    Backend["AbstractDocumentBackend<br/>(e.g. ThreadedDoclingParseDocumentBackend)<br/>[docling/backend/abstract_backend.py:19]()"]
    PipelineSelect{"Pipeline Selection<br/>FormatOption.pipeline_cls<br/>[docling/document_converter.py:135]()"}
    PipelineExec["BasePipeline.execute()<br/>_build_document() -> _assemble_document() -> _enrich_document()<br/>[docling/pipeline/base_pipeline.py:81]()"]
    ConvResult["ConversionResult<br/>status, document, pages, errors, timings<br/>[docling/datamodel/document.py:98]()"]

    UserInput --> Converter
    Converter --> ConversionInput
    ConversionInput --> InputDoc
    InputDoc --> Backend
    Backend --> PipelineSelect
    PipelineSelect --> PipelineExec
    PipelineExec --> ConvResult
```
Sources: `[docling/document_converter.py:135-246](), [docling/datamodel/document.py:98-130](), [docling/pipeline/base_pipeline.py:81-126]()`

---

## 3. Input Processing and Format Detection

When a path, URL, or stream is passed to `DocumentConverter.convert()`, Docling wraps and analyzes the input using `_DocumentConversionInput` [docling/datamodel/document.py:586-699]() and `InputDocument` [docling/datamodel/document.py:130-225]().

### Format Detection Logic

Docling determines the `InputFormat` [docling/datamodel/base_models.py:97-136]() using a tiered inspection strategy:
1. **Magic Byte Inspection:** Evaluates file headers using `filetype.guess_mime()` [docling/datamodel/document.py:590-620]().
2. **Extension Fallback:** Matches file suffixes against known extensions via `FormatToExtensions` [docling/datamodel/base_models.py:153-190]().
3. **Content Heuristics:** Runs specialized sniffers (e.g., `_detect_html_xhtml`, `_detect_csv`, `_detect_office_zip`) for ambiguous payloads [docling/datamodel/document.py:621-699]().

Once identified, an `InputDocument` instance is instantiated, calculating a stable content hash (`document_hash`), verifying page limits and file size constraints, and binding the appropriate document backend [docling/datamodel/document.py:130-225]().

### Diagram: Input Resolution and Format Detection

```mermaid
flowchart TD
    Source["Raw Source<br/>(Path | URL | DocumentStream)"]
    Resolve["resolve_source_to_stream()<br/>[docling_core.utils.file]"]
    GuessFormat["_DocumentConversionInput._guess_format()<br/>[docling/datamodel/document.py:586]()"]
    MagicBytes["filetype.guess_mime()<br/>[filetype]"]
    Extension["FormatToExtensions lookup<br/>[docling/datamodel/base_models.py:153]()"]
    ContentSniff["Content Inspection<br/>_detect_html_xhtml() / _detect_office_zip()"]
    FormatEnum["InputFormat Enum<br/>[docling/datamodel/base_models.py:97]()"]
    InitInputDoc["InputDocument.__init__()<br/>Hash calculation & Limits check<br/>[docling/datamodel/document.py:158]()"]

    Source --> Resolve
    Resolve --> GuessFormat
    GuessFormat --> MagicBytes
    MagicBytes --> Extension
    Extension --> ContentSniff
    ContentSniff --> FormatEnum
    FormatEnum --> InitInputDoc
```
Sources: `[docling/datamodel/document.py:130-225,586-699](), [docling/datamodel/base_models.py:97-190]()`

---

## 4. Backend Selection and Initialization

Docling delegates raw document parsing to modular backend classes implementing `AbstractDocumentBackend` [docling/backend/abstract_backend.py:19-87](). Format options associate each `InputFormat` with a specific backend and pipeline class [docling/document_converter.py:135-220]().

### Backend Families

- **Paginated Backends (`PaginatedDocumentBackend`):** Used for paginated formats such as PDF (`ThreadedDoclingParseDocumentBackend`, `PyPdfiumDocumentBackend`) and images (`ImageDocumentBackend`) [docling/backend/abstract_backend.py:54-63](), [docling/document_converter.py:36-43](). They allow random or sequential page access and lazy loading.
- **Declarative Backends (`DeclarativeDocumentBackend`):** Used for structured formats like Word (`MsWordDocumentBackend`), Excel (`MsExcelDocumentBackend`), HTML (`HTMLDocumentBackend`), and Markdown (`MarkdownDocumentBackend`) [docling/backend/abstract_backend.py:66-87](), [docling/document_converter.py:33-65](). These parse the entire document tree in a single pass.

Sources: `[docling/backend/abstract_backend.py:19-87](), [docling/document_converter.py:33-220]()`

---

## 5. Pipeline Routing and Execution

Pipelines orchestrate model execution, structural assembly, and post-processing. All concrete pipelines inherit from `BasePipeline` [docling/pipeline/base_pipeline.py:62-126]().

### Pipeline Execution Lifecycle

The core execution method `BasePipeline.execute()` executes the following sequential lifecycle [docling/pipeline/base_pipeline.py:81-126]():

1. **Build Phase (`_build_document`)**: Ingests raw content or page streams from the backend (e.g., text cells, bounding boxes, embedded images).
2. **Assemble Phase (`_assemble_document`)**: Assembles raw primitives into a structured `DoclingDocument` hierarchy (paragraphs, tables, section headers, pictures).
3. **Enrich Phase (`_enrich_document`)**: Runs AI/ML enrichment models (e.g., OCR, layout detection, table structure recognition, picture classification, chart extraction via `ChartExtractionVlmEngineModel`) [docling/models/stages/chart_extraction/granite_vision.py:65-111]().
4. **Status Determination & Cleanup**: Sets `ConversionStatus` (`SUCCESS`, `PARTIAL_SUCCESS`, or `FAILURE`), records profiling metrics, and unloads backend resources [docling/pipeline/base_pipeline.py:105-122]().

### Standard Pipelines

- `StandardPdfPipeline`: Multi-stage pipeline for PDFs and images utilizing threading queues and OCR/layout models [docling/pipeline/standard_pdf_pipeline.py:4-16]().
- `SimplePipeline`: Lightweight pipeline for declarative document formats (`MsWordDocumentBackend`, `HTMLDocumentBackend`, etc.) that translate directly to `DoclingDocument` [docling/document_converter.py:152-198]().
- `AsrPipeline`: Specialized pipeline for audio/video transcription using Whisper models [docling/document_converter.py:121-126]().

Sources: `[docling/pipeline/base_pipeline.py:62-175](), [docling/pipeline/standard_pdf_pipeline.py:4-16](), [docling/models/stages/chart_extraction/granite_vision.py:65-111]()`

---

## 6. Batch Processing and Concurrency

For multi-document workloads, `DocumentConverter.convert_all()` partitions input sources into batches and processes them concurrently using a `ThreadPoolExecutor` [docling/document_converter.py:336-372](). Pipeline instances and underlying ML models are cached thread-safely per thread worker or shared read-only across execution contexts, minimizing initialization overhead [docling/document_converter.py:226-243]().

Sources: `[docling/document_converter.py:226-243,336-372]()`

---

## 7. Error Handling and Status Determination

Docling captures failures gracefully without crashing batch conversions:
- **Conversion Status:** Tracks outcomes via the `ConversionStatus` enum (`SUCCESS`, `PARTIAL_SUCCESS`, `FAILURE`, `SKIPPED`) [docling/datamodel/base_models.py:88-95](). If a document completes with non-fatal page timeouts or partial failures, its status is marked as `PARTIAL_SUCCESS` [docling/pipeline/base_pipeline.py:108-109](), [tests/test_options.py:168-186]().
- **Error Items:** Exceptions are wrapped into `ErrorItem` records containing component types, module names, failure categories (e.g., `INFERENCE_FAILURE`, `TIMEOUT`), and page numbers [docling/pipeline/standard_pdf_pipeline.py:115-130]().
- **Strict Exceptions:** When `raises_on_error=True` is passed to `convert()`, pipeline exceptions are raised immediately [docling/pipeline/base_pipeline.py:110-120]().

Sources: `[docling/datamodel/base_models.py:88-95](), [docling/pipeline/base_pipeline.py:108-120](), [docling/pipeline/standard_pdf_pipeline.py:115-130](), [tests/test_options.py:168-186]()`

---

# Page: DoclingDocument Data Model

# DoclingDocument Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/assets/picture_annotations.png](docs/assets/picture_annotations.png)
- [docs/assets/visual_grounding.png](docs/assets/visual_grounding.png)
- [docs/concepts/docling_document.md](docs/concepts/docling_document.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [docs/integrations/metaxy.md](docs/integrations/metaxy.md)
- [docs/integrations/opencontracts.md](docs/integrations/opencontracts.md)
- [docs/integrations/semantica.md](docs/integrations/semantica.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/test_input_doc.py](tests/test_input_doc.py)

</details>



This page documents the `DoclingDocument` data model, which serves as Docling's unified representation for structured documents. It is the core output schema produced by all conversion pipelines, regardless of input format.

## Overview and Scope

The `DoclingDocument` schema represents documents as a hierarchical structure enriched with semantic annotations, spatial provenance, and organized content layers. Each successful document conversion produces a `DoclingDocument` instance that preserves:

- **Document structure:** Hierarchical organization of content items through `body` and `furniture` trees, distinguishing main content from structural elements.
- **Semantic labels:** Classification of content such as headings, paragraphs, tables, figures, using standardized labels (`DocItemLabel`).
- **Spatial provenance:** Detailed page numbers, bounding boxes, and character spans that link content back to source document locations.
- **Content separation:** A clear distinction between the main body content and furniture elements (headers, footers, footnotes).
- **Internal references:** Relationships between content items encoded as JSON pointers, allowing flexible trees referencing flat collections of items.

The schema is implemented as Pydantic datatypes within the `docling-core` package, ensuring strong validation and consistency. Its design unifies heterogeneous document formats (PDF, Office, HTML, images, etc.) into a consistent, richly annotated representation for downstream AI/ML workflows.

**Sources:**  
[docling/datamodel/document.py:27-39]()  
[docs/concepts/docling_document.md:1-10]()

---

## Schema Structure

The `DoclingDocument` data model uses a hybrid structure, combining:

- **Flat collections:** Lists of content items grouped by type (`texts`, `tables`, `pictures`, `groups`, `key_value_items`). These store the document elements themselves.
- **Hierarchical trees:** Two root `NodeItem` trees, named `body` and `furniture`, which organize content items logically by referencing them via JSON pointers.

```mermaid
graph TB
    Schema["DoclingDocument"]
    Name["name: str"]
    Origin["origin: DocumentOrigin metadata"]

    subgraph "Hierarchy Nodes"
        Furniture["furniture: GroupItem"]
        Body["body: GroupItem"]
    end

    subgraph "Content Collections"
        Texts["texts: list of TextItem"]
        Tables["tables: list of TableItem"]
        Pictures["pictures: list of PictureItem"]
        Groups["groups: list of GroupItem"]
        KV["key_value_items: list of KeyValueItem"]
    end

    Schema --> Name
    Schema --> Origin
    Schema --> Furniture
    Schema --> Body
    Schema --> Texts
    Schema --> Tables
    Schema --> Pictures
    Schema --> Groups
    Schema --> KV
```

The `body` tree encodes the main reading order and content hierarchy, while `furniture` holds peripheral or non-body elements (page headers, footers, footnotes). The use of JSON pointers enables compact references without duplication.

**Sources:**  
[docs/concepts/docling_document.md:23-44]()  
[docling/datamodel/document.py:27-39]()

---

## Document Origin and Input Tracking

The class `InputDocument` manages metadata, validation, and provenance info of documents prior to conversion:

| Field           | Type                 | Description                                         |
|-----------------|----------------------|-----------------------------------------------------|
| `file`          | `PurePath`           | Input document path or name.                        |
| `document_hash` | `str`                | Stable cryptographic hash of file or stream bytes.  |
| `format`        | `InputFormat`        | Detected document format enum (e.g., PDF, DOCX).    |
| `filesize`      | `int` (optional)     | Size in bytes of the input document.                |
| `limits`        | `DocumentLimits`     | Constraints like max file size, max page count.     |
| `valid`         | `bool`               | Flag indicating input validity (size, pages, etc.). |

The hash is computed on initialization by `create_file_hash()`. If the document exceeds limits, an invalid flag is set, which prevents further processing in pipelines. The backend used for parsing is also tracked internally.

```mermaid
graph TB
    InputDoc["InputDocument"]
    InputDoc --> FilePath["file: PurePath"]
    InputDoc --> Hash["document_hash: str"]
    InputDoc --> Format["format: InputFormat"]
    InputDoc --> Filesize["filesize: int"]
    InputDoc --> Limits["limits: DocumentLimits"]
    InputDoc --> Valid["valid: bool"]
```

This tracking ensures reliable input validation and source metadata propagation through the conversion process.

**Sources:**  
[docling/datamodel/document.py:130-203]()  
[docling/datamodel/settings.py:65-81]()

---

## Content Layers: Body vs Furniture

The document content is partitioned into two main layers:

### Body Layer

- Contains the main semantic document content including paragraphs, headings, lists, tables, images.
- Represented under the `body` root node (`GroupItem`).
- Children reference various content items via JSON pointers: `TextItem` subtree, `TableItem`s, `PictureItem`s, and nested groups.
- This layer serves as the main reading order and logical flow of content.

### Furniture Layer

- Contains peripheral or structural content not part of the main narrative.
- Includes headers, footers, page numbers, footnotes, captions, disclaimers.
- Represented under the `furniture` root node (`GroupItem`).
- Keeps side content separated for clarity and processing distinction.

```mermaid
graph TB
    Root["DoclingDocument"]
    Root --> BodyNode["body GroupItem"]
    Root --> FurnitureNode["furniture GroupItem"]

    BodyNode --> B1["ref: texts_0 Title"]
    BodyNode --> B2["ref: texts_1 SectionHeader"]
    BodyNode --> B3["ref: groups_0 ListGroup"]

    FurnitureNode --> F1["ref: texts_50 PageFooter"]
```

Separating furniture from body content helps preserve the logical reading flow and aids downstream tasks like layout analysis and document summarization.

**Sources:**  
[docling/datamodel/document.py:27-39]()  
[docs/concepts/docling_document.md:34-39]()

---

## Content Item Types

`DoclingDocument`'s content items derive from the base `DocItem` class and include the following major categories:

### TextItem

- Represents textual content elements such as paragraphs, section headings, code blocks, formulas.
- Includes subclasses like `SectionHeaderItem`, `ParagraphItem`, `CodeItem`, `FormulaItem`.
- Holds normalized text, style, and label metadata indicating semantic role.
- Examples of labels: `title`, `paragraph`, `section_header`, `code`, `equation`.

| Attribute   | Type           | Description                      |
|-------------|----------------|---------------------------------|
| `text`      | `str`          | Normalized plain text content   |
| `label`     | `DocItemLabel` | Semantic classification         |

### TableItem

- Encapsulates tabular content extracted from documents.
- Contains detailed structure: number of rows, columns, and a list of `TableCell` objects.
- `TableCell` objects store content references, row and column spans, and bounding box info.

### PictureItem

- Represents embedded pictures, figures, or graphical objects.
- Can include captions and annotations.
- Stores image data as a subtype of `PictureDataType` (including bytes, NumPy arrays, or PIL images).

Together, these types cover the vast majority of document content across formats.

**Sources:**  
[docling/datamodel/document.py:27-39]()  
[docling/datamodel/base_models.py:11-18]()

---

## Provenance Tracking

Provenance information links content items back to their original document location, vital for traceability and visual grounding. Each `DocItem` may have zero or more provenance entries representing physical locations in source pages.

- A provenance entry (`Prov`) includes:
  - `page_no`: The 1-based page number in the source document.
  - `bbox`: A bounding box (`BoundingBox`) with left, top, right, bottom coordinates denoting the spatial extent on the page.

```mermaid
graph TD
    DocItem["DocItem"]
    DocItem --> ProvList["provenance list"]

    ProvList --> ProvItem["Prov"]
    ProvItem --> PageNo["page_no: int"]
    ProvItem --> BBox["bbox: BoundingBox"]

    BBox --> L["left"]
    BBox --> T["top"]
    BBox --> R["right"]
    BBox --> B["bottom"]
```

This information supports spatial reasoning and layout-aware AI workflows.

**Sources:**  
[docling/datamodel/base_models.py:11-14]()  
[docling/datamodel/document.py:27-34]()

---

## Internal Data Flow and Conversion Result

During conversion, document input flows from the `InputDocument` into pipelines within `DocumentConverter`. The pipeline outputs a fully constructed `DoclingDocument` wrapped inside a `ConversionResult`.

```mermaid
graph LR
    InputDoc["InputDocument"] --> Converter["DocumentConverter"]
    Converter --> Pipeline["BasePipeline"]
    Pipeline --> Doc["DoclingDocument"]
    Doc --> Result["ConversionResult"]
```

### ConversionResult

- Holds the input document and output `DoclingDocument`.
- Tracks conversion status with `ConversionStatus` enum (`SUCCESS`, `FAILURE`, `PARTIAL_SUCCESS`, etc.).
- Captures error items for diagnostics.
- Stores confidence reports reflecting quality metrics like layout and OCR confidence.

| Field       | Description                                   |
|-------------|-----------------------------------------------|
| `input`     | The `InputDocument` instance.                  |
| `document`  | The converted `DoclingDocument`.               |
| `status`    | Conversion processing state (success/failure).|
| `errors`    | List of `ErrorItem` encountered during convert.|
| `confidence`| Quantitative confidence and quality metrics.  |

This robust data flow supports traceable, auditable, and recoverable document conversions.

**Sources:**  
[docling/datamodel/document.py:130-203]()  
[docling/datamodel/base_models.py:85-94]()  
[docling/document_converter.py:1-113]()

---

## Serialization and Export

The `DoclingDocument` supports multiple export formats facilitating integration with AI pipelines and external tools:

| Export Format | Description                                                  |
|---------------|--------------------------------------------------------------|
| Markdown      | Human- and machine-readable text output with markup          |
| JSON          | Full fidelity JSON schema serialization                       |
| DocTags       | Compact markup encoding of content plus layout features      |
| HTML          | Structural HTML export supporting images and layout          |
| DocLang XML   | XML serialization following DocLang metadata schema          |
| Plain Text    | Simple text content only (no markup)                          |
| WebVTT        | Web video text track format for timed text                    |
| Chunks (JSONL)| Chunked document segments tailored for RAG/LLM workflows     |
| LaTeX         | LaTeX document output with placeholders for images            |

These are defined in the `OutputFormat` enum and are accessible via document export APIs.

**Sources:**  
[docling/datamodel/base_models.py:138-151]()  
[docs/usage/supported_formats.md:55-68]()

---

# Appendix: Natural Language to Code Entity Mapping

The following diagrams map Docling system concepts to code entities for easy navigation and comprehension.

### 1. Docling Document Conversion Components

```mermaid
graph LR
    InputDoc["InputDocument<br/>docling/datamodel/document.py"] --> Converter["DocumentConverter<br/>docling/document_converter.py"]
    Converter --> Pipeline["BasePipeline<br/>docling/pipeline/base_pipeline.py"]
    Pipeline --> DoclingDoc["DoclingDocument<br/>docling_core.types.doc.document"]
    DoclingDoc --> Result["ConversionResult<br/>docling/datamodel/document.py"]
```
**Sources:**  
[docling/datamodel/document.py:130-203]()  
[docling/document_converter.py:1-113]()  

### 2. DoclingDocument Internals and Content Classes

```mermaid
graph TB
    DoclingDocument["DoclingDocument<br/>docling_core.types.doc.document"] --> Body["body: GroupItem"]
    DoclingDocument --> Furniture["furniture: GroupItem"]
    DoclingDocument --> Texts["texts: list TextItem"]
    DoclingDocument --> Tables["tables: list TableItem"]
    DoclingDocument --> Pictures["pictures: list PictureItem"]
    DoclingDocument --> Groups["groups: list GroupItem"]

    Texts --> SectionHeader["SectionHeaderItem"]
    Tables --> TableCell["TableCell<br/>docling_core.types.doc.base"]
    Pictures --> PictureData["PictureDataType"]

    DocItem["DocItem"] -->|inherits| TextItem["TextItem"]
    DocItem --> TableItem["TableItem"]
    DocItem --> PictureItem["PictureItem"]
    DocItem --> GroupItem["GroupItem"]
```
**Sources:**  
[docling/datamodel/document.py:27-39]()  
[docling/datamodel/base_models.py:11-18]()  

---

This page detailed the internal schema and data flow for `DoclingDocument` in Docling, describing how the unified document representation integrates multilayered content, semantic labels, and provenance for AI-ready structured documents.

**Sources:**  
- [docling/datamodel/document.py:1-268]()  
- [docling/datamodel/base_models.py:1-54]()  
- [docling/document_converter.py:1-113]()  
- [docs/concepts/docling_document.md:1-70]()  
- [docs/usage/supported_formats.md:1-68]()

---

# Page: Configuration and Pipeline Options

# Configuration and Pipeline Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/settings.py](docling/datamodel/settings.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/pipeline/threaded_standard_pdf_pipeline.py](docling/pipeline/threaded_standard_pdf_pipeline.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_settings_load.py](tests/test_settings_load.py)
- [tests/test_threaded_pipeline.py](tests/test_threaded_pipeline.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



This page documents the hierarchical configuration system in Docling, which controls the processing of documents through pipelines, backends, and AI/ML models. The configuration system is structured into several layers enabling fine-grained control from input format handling down to individual model parameters and hardware acceleration settings.

---

## 1. Configuration Hierarchy Overview

Docling's configuration system is organized into three primary layers, implemented as Pydantic models inheriting from `BaseModel` or `BaseOptions` `[docling/datamodel/pipeline_options.py:91-106]`. This hierarchy guarantees modularity, type validation, and extensibility across different document formats and pipeline execution stages.

```mermaid
graph TB
    subgraph "Tier_1_Format_Configuration"
        FormatOption["FormatOption<br/>(docling/document_converter.py:130-180)"]
        PdfFormatOption["PdfFormatOption<br/>(docling/document_converter.py:140-160)"]
        WordFormatOption["WordFormatOption<br/>(docling/document_converter.py:170-190)"]
    end

    subgraph "Tier_2_Pipeline_Configuration"
        PipelineOptions["BasePipeline<br/>(docling/pipeline/base_pipeline.py:50-80)"]
        PdfPipelineOptions["PdfPipelineOptions<br/>(docling/datamodel/pipeline_options.py:390-460)"]
        VlmPipelineOptions["VlmPipelineOptions<br/>(docling/datamodel/pipeline_options.py:470-530)"]
    end

    subgraph "Tier_3_Model_And_Engine_Configuration"
        OcrOptions["OcrOptions<br/>(docling/datamodel/pipeline_options.py:188-273)"]
        TableStructureOptions["TableStructureOptions<br/>(docling/datamodel/pipeline_options.py:154-177)"]
        InlineVlmOptions["InlineVlmOptions<br/>(docling/datamodel/pipeline_options_vlm_model.py:138-155)"]
        VlmEngineOptions["TransformersVlmEngineOptions<br/>(docling/datamodel/vlm_engine_options.py:61-99)"]
    end

    FormatOption -->|"contains"| PipelineOptions
    PdfFormatOption -->|"uses"| PdfPipelineOptions
    WordFormatOption -->|"uses"| PipelineOptions

    PdfPipelineOptions -->|"configures"| OcrOptions
    PdfPipelineOptions -->|"configures"| TableStructureOptions
    VlmPipelineOptions -->|"configures"| InlineVlmOptions
    InlineVlmOptions -->|"executes_via"| VlmEngineOptions
```

Sources:
- `[docling/datamodel/pipeline_options.py:91-106]()`
- `[docling/datamodel/pipeline_options_vlm_model.py:138-155]()`
- `[docling/datamodel/vlm_engine_options.py:61-99]()`

---

## 2. FormatOption Layer and Initialization Flow

The `FormatOption` class hierarchy links user-facing input formats (`InputFormat`) with specific document backend classes (`AbstractDocumentBackend`) and pipeline orchestrators (`BasePipeline`).

### Key FormatOption Subclasses

| FormatOption Class | Pipeline Class | Backend Class | Description |
|-------------------|----------------|---------------|-------------|
| `PdfFormatOption` | `StandardPdfPipeline` | `DoclingParseDocumentBackend` | PDF parsing with multi-stage AI models |
| `WordFormatOption` | `SimplePipeline` | `MsWordDocumentBackend` | Microsoft Word document support |
| `ExcelFormatOption` | `SimplePipeline` | `MsExcelDocumentBackend` | Microsoft Excel support |
| `PowerpointFormatOption` | `SimplePipeline` | `MsPowerpointDocumentBackend` | Microsoft PowerPoint support |
| `HTMLFormatOption` | `SimplePipeline` | `HTMLDocumentBackend` | HTML document parsing |
| `MarkdownFormatOption` | `SimplePipeline` | `MarkdownDocumentBackend` | Markdown parsing |
| `AudioFormatOption` | `AsrPipeline` | `NoOpBackend` | Audio/video transcription via ASR |

### Initialization Bridge Diagram

The following diagram bridges the natural language conceptual space to specific code entities within `DocumentConverter` and format mapping classes:

```mermaid
graph LR
    UserSpace["User_Input_Parameters<br/>(DocumentConverter.__init__)"] --> CodeEntity["format_to_options<br/>(docling/document_converter.py:130-180)"]
    CodeEntity --> PdfOpt["PdfFormatOption<br/>(docling/document_converter.py)"]
    PdfOpt --> PipeClass["StandardPdfPipeline<br/>(docling/pipeline/standard_pdf_pipeline.py)"]
    PdfOpt --> BackendClass["DoclingParseDocumentBackend<br/>(docling/backend/docling_parse_backend.py)"]
    PdfOpt --> OptionsClass["PdfPipelineOptions<br/>(docling/datamodel/pipeline_options.py:390-460)"]
```

Sources:
- `[docling/document_converter.py:130-180]()`
- `[docling/pipeline/standard_pdf_pipeline.py:1-40]()`

---

## 3. PipelineOptions Hierarchy

`PipelineOptions` control the execution behavior of pipelines such as `StandardPdfPipeline` [docling/pipeline/standard_pdf_pipeline.py:1-50]() or `VlmPipeline` [docling/pipeline/vlm_pipeline.py:89-100]().

### Base Class: `BaseOptions`

Every option model inherits from `BaseOptions` [docling/datamodel/pipeline_options.py:91-106], which mandates a `kind` `ClassVar[str]` serving as a polymorphic discriminator for Pydantic serialization and union resolution.

### PDF Pipeline Options: `PdfPipelineOptions`

`PdfPipelineOptions` configures multi-stage PDF conversion parameters:
- `do_ocr`: Toggles the optical character recognition stage.
- `do_layout_object_detection`: Toggles layout element detection (paragraphs, tables, pictures).
- `do_table_structure`: Toggles table structure extraction (TableFormer / TableFormer V2).
- `ocr_options`: Configuration instance of `OcrOptions` [docling/datamodel/pipeline_options.py:188-273].
- `table_structure_options`: Configuration instance of `BaseTableStructureOptions` [docling/datamodel/pipeline_options.py:142-153].
- `accelerator_options`: Hardware allocation settings via `AcceleratorOptions` [docling/datamodel/accelerator_options.py:20-70].

### VLM Pipeline Options: `VlmPipelineOptions`

`VlmPipelineOptions` configures vision-language model execution for full-page parsing (`VlmConvertOptions`) or picture description:
- `vlm_options`: Polymorphic configuration using either `InlineVlmOptions`, `ApiVlmOptions`, or `VlmConvertOptions` [docling/datamodel/pipeline_options_vlm_model.py:138-209].
- `generate_page_images`: Controls whether intermediate page rasterization is retained `[docling/pipeline/vlm_pipeline.py:156-156]`.

Sources:
- `[docling/datamodel/pipeline_options.py:91-273]()`
- `[docling/datamodel/pipeline_options_vlm_model.py:138-209]()`
- `[docling/pipeline/vlm_pipeline.py:89-168]()`

---

## 4. Model Presets and Engine Options

Docling separates model architecture specifications (`VlmModelSpec`, `StageModelPreset`) from execution engine runtimes (`BaseVlmEngineOptions`) `[docling/datamodel/stage_model_specs.py:1-10]`.

### VLM Inference Engines

The engine configuration classes determine how models are loaded and executed locally or remotely:
- `AutoInlineVlmEngineOptions`: Automatically picks the optimal local engine based on hardware (MLX on Apple Silicon, vLLM/Transformers on CUDA) `[docling/datamodel/vlm_engine_options.py:31-55]`.
- `TransformersVlmEngineOptions`: Configures HuggingFace Transformers execution with 8-bit quantization (`load_in_8bit`), Torch data types (`torch_dtype`), and model compilation (`compile_model`) `[docling/datamodel/vlm_engine_options.py:61-99]`.
- `MlxVlmEngineOptions`: Configures Apple MLX execution on macOS `[docling/datamodel/vlm_engine_options.py:105-124]`.
- `VllmVlmEngineOptions`: Configures high-throughput vLLM serving with tensor parallelism and CUDA graph capture modes (`VllmCudaGraphMode`) `[docling/datamodel/vlm_engine_options.py:130-195]`.
- `ApiVlmEngineOptions`: Configures remote endpoints compatible with OpenAI, Ollama, and LM Studio `[tests/test_vlm_presets_and_runtime_options.py:95-120]`.

Sources:
- `[docling/datamodel/stage_model_specs.py:1-40]()`
- `[docling/datamodel/vlm_engine_options.py:31-195]()`
- `[tests/test_vlm_presets_and_runtime_options.py:95-120]()`

---

## 5. Backend Options

Document backends accept dedicated option classes to control parsing fidelity:
- `PdfBackendOptions`: Governs password protection and remote fetch permissions `[tests/test_threaded_pipeline.py:120-125]`.
- `HTMLBackendOptions`: Configures headless browser rendering (`render_page`), resolution (`render_dpi`), and resource fetching (`fetch_images`) `[docling/datamodel/backend_options.py:80-180]`.
- `ThreadedDoclingParseBackendOptions`: Configures native multi-threaded PDF parsing (`parser_threads`) `[tests/test_threaded_pipeline.py:120-125]`.

Sources:
- `[docling/datamodel/backend_options.py:80-180]()`
- `[tests/test_threaded_pipeline.py:120-125]()`

---

## 6. Global Settings and Environment Variables

Global application settings are managed via `pydantic-settings` in `AppSettings` [docling/datamodel/settings.py:61-74], supporting environment variable prefixing (`DOCLING_`) and nested delimiters (`_`).

| Setting | Environment Variable | Default | Description |
|---|---|---|---|
| `perf.page_batch_size` | `DOCLING_PERF_PAGE_BATCH_SIZE` | 4 | Number of pages processed per batch |
| `perf.elements_batch_size` | `DOCLING_PERF_ELEMENTS_BATCH_SIZE` | 16 | Elements processed in enrichment batches |
| `artifacts_path` | `DOCLING_ARTIFACTS_PATH` | None | Directory containing model artifact caches |
| `inference.compile_torch_models` | `DOCLING_INFERENCE_COMPILE_TORCH_MODELS` | False | Enables `torch.compile` globally |

Temporary overrides can be applied using the `scoped()` context manager:
```python
from docling.datamodel.settings import scoped, DebugSettings

with scoped(debug=DebugSettings(visualize_layout=True)):
    # Conversion executed with layout visualization enabled
    pass
```

Sources:
- `[docling/datamodel/settings.py:61-111]()`

---

---

# Page: Format Detection and Routing

# Format Detection and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/test_input_doc.py](tests/test_input_doc.py)

</details>



This page documents how Docling detects input document formats and routes them to appropriate backends and processing pipelines. Format detection identifies the document type (PDF, DOCX, HTML, etc.), while routing selects the correct backend parser and processing pipeline for that format.

## Overview

Format detection and routing operate in two distinct phases:

1. **Format Detection**: Automatically identifies the document format using MIME types, file extensions, and content inspection.
2. **Routing**: Maps the detected format to a specific backend and pipeline combination for processing.

The system supports a wide range of input formats (PDF, Office documents, Markdown, images, audio, etc.) and ensures each format is processed by the appropriate backend and pipeline.

Sources: [docling/datamodel/document.py:130-206](), [docling/datamodel/base_models.py:97-190]()

---

## Format Detection Process

Format detection is primarily handled by the `_DocumentConversionInput` class (in `docling/datamodel/document.py`), which processes input sources and determines their formats before creating `InputDocument` instances.

### Detection Flow

Title: Format Detection Flow from Input Source to InputDocument

```mermaid
graph TB
    Input["InputSource<br/>(Path/URL/Stream)"]
    Resolver["resolve_source_to_stream<br/>docling_core.utils.file"]
    GuessFormat["_guess_format()<br/>docling/datamodel/document.py"]
    
    MIME["MIMETypeDetection<br/>filetype.guess_mime"]
    Extension["ExtensionMapping<br/>FormatToExtensions<br/>docling/datamodel/base_models.py"]
    Content["ContentInspection<br/>_guess_from_content()<br/>docling/datamodel/document.py"]
    Special["SpecialDetection<br/>_detect_html_xhtml<br/>_detect_csv<br/>_detect_mets_gbs<br/>_detect_afp"]
    
    Lookup["MimeTypeToFormat<br/>docling/datamodel/base_models.py"]
    Format["InputFormat<br/>docling/datamodel/base_models.py"]
    InputDoc["InputDocument<br/>docling/datamodel/document.py"]
    
    Input --> Resolver
    Resolver --> GuessFormat
    
    GuessFormat --> MIME
    GuessFormat --> Extension
    MIME --> Lookup
    Extension --> Lookup
    
    Lookup --> Content
    Content --> Special
    Special --> Format
    
    Format --> InputDoc
```

Sources: [docling/datamodel/document.py:130-206](), [docling/datamodel/base_models.py:97-190]()

### MIME Type Detection

Docling uses the `filetype` library to guess MIME types based on file content and metadata. For file path inputs, it attempts to guess MIME type first via extension or content inspection of initial bytes (up to ~1 KB). This guess helps classify the format early.

The guessed MIME type is then mapped to an `InputFormat` using the `MimeTypeToFormat` dictionary. If the MIME type is generic like `application/octet-stream`, further heuristics are triggered.

Sources: [docling/datamodel/document.py:130-206](), [docling/datamodel/base_models.py:192-220]()

### Extension-Based Detection

If MIME detection is inconclusive, Docling falls back on extension-based detection. The mapping `FormatToExtensions` associates file extensions to `InputFormat` values.

Some key mappings include:

| Extensions                      | InputFormat               | Description                   |
|--------------------------------|---------------------------|-------------------------------|
| `.pdf`                         | `InputFormat.PDF`         | Portable Document Format       |
| `.docx`, `.dotx`               | `InputFormat.DOCX`        | Office Open XML Word docs      |
| `.pptx`, `.potx`, `.ppsx`      | `InputFormat.PPTX`        | Office Open XML PowerPoint     |
| `.xlsx`, `.xlsm`               | `InputFormat.XLSX`        | Office Open XML Excel          |
| `.md`, `.markdown`, `.txt`     | `InputFormat.MD`          | Markdown/Text based            |
| `.html`, `.htm`, `.xhtml`      | `InputFormat.HTML`        | HTML / XHTML documents         |
| `.mhtml`                      | `InputFormat.MHTML`       | MIME HTML Archive              |
| `.csv`                         | `InputFormat.CSV`         | Comma-separated values         |
| `.eml`, `.msg`                 | `InputFormat.EMAIL`       | Email messages                |
| Image formats: `.jpg`, `.png`  | `InputFormat.IMAGE`       | Various image types            |

Sources: [docling/datamodel/base_models.py:153-190]()

### Content-Based Detection

When MIME and extension heuristics are insufficient or ambiguous, Docling executes content-based detection via internal sniffing methods.

Key heuristics:
- **XML-based Format Detection:** Inspects XML root tags and namespaces to identify specialized XML formats like USPTO patent XML, JATS journal articles, DocLang XML, XBRL financial reports, etc.
- **Office Open XML Inside ZIPs:** Inspects ZIP contents for specific files like `word/document.xml`, `xl/workbook.xml`, or `ppt/presentation.xml` to differentiate DOCX, XLSX, and PPTX formats.
- **AFP Print Stream Detection:** The method `_detect_afp()` checks for AFP/MODCA headers (`\x5a\x00\x08...`) to identify IBM Advanced Function Presentation print stream files [tests/test_input_doc.py:174-183]().

Sources: [docling/datamodel/document.py:130-206](), [tests/test_input_doc.py:174-211]()

---

## Routing Architecture

After format detection, Docling routes documents to their corresponding backend parsers and processing pipelines via the `DocumentConverter` class, which maintains a central routing configuration.

### Routing Entities and Relations

Title: Routing Architecture and Component Hierarchy

```mermaid
graph TD
    DC["DocumentConverter<br/>docling/document_converter.py"]
    
    subgraph RoutingConfig["Routing Configuration"]
        FTO["format_to_options<br/>docling/document_converter.py"]
        GDO["_get_default_options()<br/>docling/document_converter.py"]
    end
    
    subgraph FormatOptionEntities["FormatOption and Related Entities"]
        FO["FormatOption<br/>docling/document_converter.py"]
        B["AbstractDocumentBackend<br/>docling/backend/abstract_backend.py"]
        P["BasePipeline<br/>docling/pipeline/base_pipeline.py"]
    end
    
    DC --> FTO
    FTO --> GDO
    GDO --> FO
    FO --> B
    FO --> P
```

Sources: [docling/document_converter.py:135-200](), [docling/backend/abstract_backend.py:21-45]()

### FormatOption Class

The `FormatOption` class encapsulates the routing logic for each input format:
- `pipeline_cls`: The pipeline class (a subclass of `BasePipeline`) that processes this format.
- `backend`: The backend class (a subclass of `AbstractDocumentBackend`) that parses the raw input document.
- `backend_options`: Optional configuration instance for the backend.
- Method `backend_options_for_input(source)` yields backend options customized per input source.

Sources: [docling/document_converter.py:135-150](), [docling/datamodel/base_models.py:74-86]()

### Pipeline Caching Mechanism

`DocumentConverter` caches pipeline instances keyed by a hash of their options for reuse across conversions. This cache is guarded by a threading lock `_PIPELINE_CACHE_LOCK` to ensure thread safety across concurrent operations.

Sources: [docling/document_converter.py:115-133]()

---

## Supported Input Formats and Default Routing

Docling supports many input formats with assigned default backend and pipeline classes:

| InputFormat       | Default Backend                           | Default Pipeline            |
|-------------------|-----------------------------------------|-----------------------------|
| `PDF`             | `ThreadedDoclingParseDocumentBackend`  | `StandardPdfPipeline`       |
| `IMAGE`           | `ImageDocumentBackend`                   | `StandardPdfPipeline`       |
| `DOCX`            | `MsWordDocumentBackend`                  | `SimplePipeline`            |
| `DOC`             | `MsWordDocumentBackend`                  | `SimplePipeline`            |
| `PPTX`            | `MsPowerpointDocumentBackend`            | `SimplePipeline`            |
| `PPT`             | `MsPowerpointDocumentBackend`            | `SimplePipeline`            |
| `XLSX`            | `MsExcelDocumentBackend`                  | `SimplePipeline`            |
| `XLS`             | `MsExcelDocumentBackend`                  | `SimplePipeline`            |
| `HTML`            | `HTMLDocumentBackend`                     | `SimplePipeline`            |
| `MD`              | `MarkdownDocumentBackend`                 | `SimplePipeline`            |
| `AUDIO`           | `NoOpBackend`                            | `AsrPipeline`               |
| `VIDEO`           | `NoOpBackend`                            | `VideoPipeline`             |
| `LATEX`           | `LatexDocumentBackend`                    | `SimplePipeline`            |
| `EMAIL`           | `EmailDocumentBackend`                    | `SimplePipeline`            |
| `EPUB`            | `EpubDocumentBackend`                     | `SimplePipeline`            |
| `XML_DOCLANG`     | `DocLangDocumentBackend`                  | `SimplePipeline`            |
| `METS_GBS`        | `MetsGbsDocumentBackend`                  | `StandardPdfPipeline`       |
| `CSV`             | `CsvDocumentBackend`                      | `SimplePipeline`            |
| `BOXNOTE`         | `BoxNoteDocumentBackend`                  | `SimplePipeline`            |
| `EBCDIC`          | `EbcdicDocumentBackend`                   | `SimplePipeline`            |
| `AFP`             | `AfpDocumentBackend`                      | `SimplePipeline`            |

Sources: [docling/document_converter.py:32-67](), [docs/usage/supported_formats.md:7-54]()

---

## Error Handling and Validation

During the instantiation of `InputDocument`, validation steps ensure format/backend compatibility and document size constraints:
- The `InputDocument` constructor verifies the backend supports the format and can open the document without error.
- File size limits (`max_file_size`) and page count limits (`max_num_pages`) are checked early to preempt excessive processing.
- Input rejections are captured as `InputRejection` instances, detailing the failure reason and underlying exceptions.
- Conversion status is tracked via the `ConversionStatus` enum (`FAILURE`, `SUCCESS`, `PARTIAL_SUCCESS`, etc.).

Sources: [docling/datamodel/document.py:113-204](), [docling/datamodel/base_models.py:88-95]()

---

## Summary Diagrams

### From Natural Language Concepts to Code Entities

Title: Natural Language Space to Code Entity Mapping for Format Detection and Routing

```mermaid
graph LR
    NL_InputFormats["Input Formats (PDF, DOCX, HTML, etc.)"]
    FormatDetection["_DocumentConversionInput<br/>docling/datamodel/document.py"]
    MIMETypeDetection["filetype.guess_mime<br/>3rd-party library"]
    ExtensionDetection["FormatToExtensions<br/>docling/datamodel/base_models.py"]
    ContentInspection["_guess_from_content<br/>docling/datamodel/document.py"]

    FormatOptionMap["format_to_options<br/>docling/document_converter.py"]
    BackendClasses["AbstractDocumentBackend<br/>docling/backend/abstract_backend.py"]
    Pipelines["BasePipeline<br/>docling/pipeline/base_pipeline.py"]
    DocumentConverter["DocumentConverter<br/>docling/document_converter.py"]

    NL_InputFormats --> FormatDetection
    FormatDetection --> MIMETypeDetection
    FormatDetection --> ExtensionDetection
    ExtensionDetection --> ContentInspection
    ContentInspection --> FormatOptionMap
    FormatOptionMap --> BackendClasses
    FormatOptionMap --> Pipelines
    BackendClasses --> DocumentConverter
    Pipelines --> DocumentConverter
```

Sources: [docling/datamodel/document.py:130-204](), [docling/datamodel/base_models.py:148-233](), [docling/document_converter.py:135-200]()

### FormatOption Class Role in Routing

Title: FormatOption Class Attributes and Routing Integration

```mermaid
graph TB
    FO["FormatOption<br/>docling/document_converter.py"]
    pipeline_cls["pipeline_cls<br/>BasePipeline subclass"]
    backend_cls["backend<br/>AbstractDocumentBackend subclass"]
    backend_opts["backend_options<br/>BackendOptions subclass"]
    backend_opts_method["backend_options_for_input()<br/>docling/document_converter.py"]

    UsageContext["DocumentConverter<br/>docling/document_converter.py"]

    FO --> pipeline_cls
    FO --> backend_cls
    FO --> backend_opts
    FO --> backend_opts_method
    FO --> UsageContext
```

Sources: [docling/document_converter.py:135-150](), [docling/datamodel/base_models.py:74-86]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/image_classification_engine_options.py](docling/datamodel/image_classification_engine_options.py)
- [docling/datamodel/object_detection_engine_options.py](docling/datamodel/object_detection_engine_options.py)
- [docling/models/inference_engines/common/kserve_v2_types.py](docling/models/inference_engines/common/kserve_v2_types.py)
- [docling/models/inference_engines/image_classification/onnxruntime_engine.py](docling/models/inference_engines/image_classification/onnxruntime_engine.py)
- [docling/models/inference_engines/object_detection/onnxruntime_engine.py](docling/models/inference_engines/object_detection/onnxruntime_engine.py)
- [docling/models/plugins/defaults.py](docling/models/plugins/defaults.py)

</details>



## Purpose and Scope

Docling’s plugin system implements an extensible architecture that enables dynamically loadable and configurable AI/ML components for document parsing. This system focuses on modular extension points for OCR, layout detection, table structure recognition, and inference engines for vision-language processing. Developers can contribute custom models or leverage existing implementations via a standardized plugin interface without needing to alter the core pipeline orchestration.

The system is built upon the `pluggy` Python library, providing hook management with runtime discovery of plugin entry points registered via packaging metadata. This architecture fosters a rich ecosystem supporting local models (Transformers, ONNX Runtime) and remote inference endpoints (KServe v2, OpenAI-style APIs). It decouples model implementations from usage, supporting consistent factory-level integration with configurable pipeline options.

Sources: [docling/models/plugins/defaults.py:1-84]()

---

## Architecture Overview

The plugin system leverages Python’s packaging entry points and `pluggy` for plugin discovery and registration. At startup, the `pluggy.PluginManager` loads all declared plugins under the `docling` entry point group, including the built-in `docling_defaults` which exposes the default implementations.

Module-level factory functions categorize plugins by domain — e.g., OCR engines, layout engines, table structure engines, and picture description models. These factories return lists of implementation classes, which are registered in internal maps keyed by string identifiers. Pipelines and `DocumentConverter` reference these registry entries to dynamically instantiate the appropriate model class based on user configuration (`PipelineOptions`).

### High-Level System Interaction Diagram

```mermaid
graph TB
    subgraph "Entry_Point_System"
        EP["project.entry-points.docling<br/>(pyproject.toml)"]
        DP["docling_defaults<br/>(docling.models.plugins.defaults)"]
    end
    
    subgraph "Plugin_Registry"
        PM["pluggy.PluginManager"]
        Registry["Model Registry<br/>(Internal Maps)"]
    end
    
    subgraph "Factories"
        OCR_F["ocr_engines()"]
        LY_F["layout_engines()"]
        TB_F["table_structure_engines()"]
        PD_F["picture_description()"]
    end
    
    subgraph "Pipeline_Execution"
        SPP["StandardPdfPipeline"]
        DC["DocumentConverter"]
    end
    
    EP --> PM
    DP --> PM
    PM --> Registry
    
    Registry --> OCR_F
    Registry --> LY_F
    Registry --> TB_F
    Registry --> PD_F
    
    OCR_F --> SPP
    LY_F --> SPP
    TB_F --> SPP
    DC --> SPP
```

Sources: [docling/models/plugins/defaults.py:1-84](), [docling/models/factories/base_factory.py:10-134]()

---

## Extension Points and Implementations

Docling exposes defined extension points for major model categories, each implemented as a Python class following a specific interface and registered via the plugin system.

### OCR Engine Plugins

OCR engine plugins implement the `BaseOcrModel` interface, responsible for extracting text and bounding box information from document images. They support core methods like `get_ocr_rects()` for OCR bounding boxes and optional methods like `post_process_cells()` for merging OCR blocks with text cells.

Docling’s default OCR engines provided by the `ocr_engines()` factory function include [docling/models/plugins/defaults.py:5-25]():

- `OcrAutoModel`: Automatic selection among available OCR backends.
- `EasyOcrModel`: Integration with the EasyOCR library.
- `KserveV2OcrModel`: Remote inference using the KServe v2 protocol.
- `NemotronOcrModel`: NVIDIA Nemotron OCR for specialized hardware.
- `OcrMacModel`: macOS Vision framework OCR integration.
- `RapidOcrModel`: High-performance ONNX Runtime-based OCR.
- `TesseractOcrModel`: Native Python Tesseract OCR wrapper.
- `TesseractOcrCliModel`: Uses Tesseract OCR CLI via subprocess calls.

### Layout and Table Structure Plugins

Layout detection identifies paragraphs, regions, titles, and other structural objects within documents.

- The `layout_engines()` factory returns classes like `LayoutObjectDetectionModel`, `LayoutModel`, and experimental `TableCropsLayoutModel` [docling/models/plugins/defaults.py:49-64]().

Table structure engines analyze the internal organization of tables into rows, columns, and cells.

- The `table_structure_engines()` factory exposes multiple classes, e.g. the original `TableStructureModel`, the newer `TableStructureModelV2`, and `GraniteVisionTableStructureModel`, a VLM-based approach [docling/models/plugins/defaults.py:67-84]().

Sources: [docling/models/plugins/defaults.py:1-84]()

---

## Inference Engine Integration and Factory Models

Docling abstracts different runtime environments for model inference through engine option classes and inference engine implementations, allowing seamless switching between backends like ONNX Runtime, Transformers, and remote APIs.

### Mapping Table Structure Models (Natural Language to Code Space)

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        TSM["TableStructureModel"]
        TSMV2["TableStructureModelV2"]
        GVTSM["GraniteVisionTableStructureModel"]
        TSO["TableStructureOptions"]
        GVSO["GraniteVisionTableStructureOptions"]
    end
    
    subgraph "Natural_Language_Space"
        TableFormerV1["TableFormer (accurate mode)"]
        TableFormerV2["TableFormer V2"]
        GraniteVision["Granite Vision (VLM)"]
    end
    
    TableFormerV1 -- "implemented by" --> TSM
    TableFormerV2 -- "implemented by" --> TSMV2
    GraniteVision -- "implemented by" --> GVTSM
    
    TSM -. "configured by" .-> TSO
    TSMV2 -. "configured by" .-> TSO
    GVTSM -. "configured by" .-> GVSO
```

Sources: [docling/models/plugins/defaults.py:67-84](), [docling/datamodel/pipeline_options.py:129-186]()

---

## Model Factories and Lifecycle

Core to plugin management are factory classes that handle registration, discovery, and instantiation of model implementations.

### Base Factory Class

The `BaseFactory` in `docling/models/factories/base_factory.py` implements:

- Plugin loading via `pluggy.PluginManager`.
- Maintaining mappings from `BaseOptions` subclasses to model classes.
- Creating model instances with `create_instance(options, **kwargs)`.
- Creating option instances with `create_options(kind, *args, **kwargs)`.
- Registering classes along with plugin metadata.
- Controlling plugin loading from local or external sources with an allowlist approach.

### Concrete Factories

Derived factory classes specialize the base for their model domain:

| Factory Class             | Model Base Class                  | Plugin attribute name  | Location                                  |
|---------------------------|---------------------------------|-----------------------|-------------------------------------------|
| `OcrFactory`              | `BaseOcrModel`                  | `"ocr_engines"`        | `docling/models/factories/ocr_factory.py`            |
| `PictureDescriptionFactory` | `PictureDescriptionBaseModel`  | `"picture_description"` | `docling/models/factories/picture_description_factory.py` |

Registration occurs by loading from discovered plugin modules with an expected attribute returning a dictionary mapping from plugin attribute name to list of model classes, e.g., `ocr_engines()` returns a dict with key `"ocr_engines"` and a list of OCR model classes [docling/models/factories/base_factory.py:28-134](), [docling/models/factories/ocr_factory.py:5-14](), [docling/models/factories/picture_description_factory.py:1-14]().

### Default Plugin Implementations

The built-in `docling_defaults` plugin in `docling.models.plugins.defaults` contains the reference list of default implementations for each category, used by the factory loading system [docling/models/plugins/defaults.py:1-84]().

Sources: [docling/models/plugins/defaults.py:1-84](), [docling/models/factories/base_factory.py:28-134]()

---

## Picture Description Model Hierarchy

Picture description models provide textual captions or descriptions for images in documents.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        PD_VLM_ENG["PictureDescriptionVlmEngineModel"]
        PD_VLM["PictureDescriptionVlmModel"]
        PD_API["PictureDescriptionApiModel"]
    end

    subgraph "Natural_Language_Space"
        PIC_DESC_LOCAL["Local VLM Description Model"]
        PIC_DESC_REMOTE["Remote API-based Description Model"]
    end

    PIC_DESC_LOCAL --> PD_VLM_ENG
    PIC_DESC_LOCAL --> PD_VLM
    PIC_DESC_REMOTE --> PD_API
```

Sources: [docling/models/plugins/defaults.py:29-46]()

---

## ONNX Runtime Inference Engines

Docling integrates ONNX Runtime as a key backend for efficient inference, supporting both object detection and image classification models.

### Object Detection Engine

Defined in `docling/models/inference_engines/object_detection/onnxruntime_engine.py`, this engine class:

- Extends a HuggingFace base class `HfObjectDetectionEngineBase`.
- Resolves model artifacts from cache or HuggingFace Hub.
- Initializes an ONNX Runtime session configured with options such as execution providers (CPU, CUDA) and optimization levels.
- Uses HuggingFace AutoImageProcessor for preprocessing ensuring consistent input handling.
- Performs batched inference via the `predict_batch()` method.
- Supports accelerator settings via `AcceleratorOptions`.
- Configuration driven by `OnnxRuntimeObjectDetectionEngineOptions` specifying model filename, providers, and optimization [docling/models/inference_engines/object_detection/onnxruntime_engine.py:36-187](), [docling/datamodel/object_detection_engine_options.py:20-78]().

### Image Classification Engine

Located at `docling/models/inference_engines/image_classification/onnxruntime_engine.py`, this engine:

- Inherits from `HfImageClassificationEngineBase`.
- Resolves model path, initializes ONNX Runtime session similarly.
- Extracts input/output tensor names from loaded model graph.
- Uses HuggingFace preprocessor and label map.
- Configurable via `OnnxRuntimeImageClassificationEngineOptions`.
- Executes batch inference via ONNX Runtime's session run method [docling/models/inference_engines/image_classification/onnxruntime_engine.py:36-179](), [docling/datamodel/image_classification_engine_options.py:20-76]().

Sources: [docling/models/inference_engines/object_detection/onnxruntime_engine.py:36-187](), [docling/models/inference_engines/image_classification/onnxruntime_engine.py:36-179](), [docling/datamodel/object_detection_engine_options.py:20-78](), [docling/datamodel/image_classification_engine_options.py:20-76]()

---

## Summary

Docling’s plugin system, built on `pluggy`, creates a robust infrastructure for dynamically discovering, registering, and instantiating AI/ML models across OCR, layout, table structure, and inference domains. Factories group registered implementations for easy integration into pipelines and facilitate evolving capabilities through user-supplied or third-party plugins. With unified configuration abstractions and runtime engine wrappers (like ONNX Runtime and remote inference), the system balances usability, extensibility, and performance.

Sources: [docling/models/plugins/defaults.py:1-84]()

---

# Page: Document Backends

# Document Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/abstract_backend.py](docling/backend/abstract_backend.py)
- [docling/backend/docling_parse_backend.py](docling/backend/docling_parse_backend.py)
- [docling/backend/docling_parse_v2_backend.py](docling/backend/docling_parse_v2_backend.py)
- [docling/backend/docling_parse_v4_backend.py](docling/backend/docling_parse_v4_backend.py)
- [docling/backend/pypdfium2_backend.py](docling/backend/pypdfium2_backend.py)
- [docling/utils/locks.py](docling/utils/locks.py)
- [tests/test_backend_docling_parse.py](tests/test_backend_docling_parse.py)
- [tests/test_backend_pdfium.py](tests/test_backend_pdfium.py)
- [tests/test_backend_pdfium_rotation.py](tests/test_backend_pdfium_rotation.py)

</details>



## Purpose and Scope

Document backends are responsible for parsing and extracting raw content from various input document formats. Each backend implements format-specific logic to read files and produce structured data that can be processed by Docling's pipelines. Backends operate at the lowest level of the conversion stack, providing a uniform interface for different document formats.

This page covers the backend architecture, backend types, and their implementations. For information about how backends are used within processing pipelines, see [Processing Pipelines](#5). For configuration options passed to backends, see [Configuration and Pipeline Options](#2.3).

**Sources:** [docling/backend/abstract_backend.py:1-87](), [docling/backend/docling_parse_backend.py:1-45]()

## Backend Architecture

Docling backends follow a three-tier class hierarchy:

```mermaid
classDiagram
    class "AbstractDocumentBackend" {
        <<abstract>>
        +file: PurePath
        +path_or_stream: Union[BytesIO, Path]
        +document_hash: str
        +input_format: InputFormat
        +options: BaseBackendOptions
        +__init__(in_doc, path_or_stream, options)*
        +is_valid() bool*
        +supports_pagination() bool*
        +supported_formats() set[InputFormat]*
        +unload()
    }

    class "PaginatedDocumentBackend" {
        <<abstract>>
        +page_count() int*
    }

    class "DeclarativeDocumentBackend" {
        <<abstract>>
        +convert() DoclingDocument*
    }

    AbstractDocumentBackend <|-- PaginatedDocumentBackend
    AbstractDocumentBackend <|-- DeclarativeDocumentBackend
```
**Sources:** [docling/backend/abstract_backend.py:4-89]()

### AbstractDocumentBackend

The base class for all document backends [docling/backend/abstract_backend.py:22](). It defines the minimal interface every backend must implement:

- `is_valid()`: Validates document load success [docling/backend/abstract_backend.py:36]().  
- `supports_pagination()`: Indicates if format supports page-level operations [docling/backend/abstract_backend.py:40]().  
- `supported_formats()`: Returns the set of supported document input formats [docling/backend/abstract_backend.py:51]().  
- `unload()`: Frees resources like closing streams [docling/backend/abstract_backend.py:45]().

All backends are constructed with:

- `in_doc`: The `InputDocument` metadata wrapper [docling/backend/abstract_backend.py:26]().  
- `path_or_stream`: The input file path or byte stream [docling/backend/abstract_backend.py:27]().  
- `options`: Format-specific backend options (default to `BaseBackendOptions`) [docling/backend/abstract_backend.py:28]().

**Sources:** [docling/backend/abstract_backend.py:22-55]()

### PaginatedDocumentBackend

Extends `AbstractDocumentBackend` for multi-page documents like PDFs or TIFFs, requiring explicit page count awareness and page-by-page processing [docling/backend/abstract_backend.py:57](). These backends implement `page_count()` and enable incremental page processing pipelines.

**Sources:** [docling/backend/abstract_backend.py:57-67]()

### DeclarativeDocumentBackend

Extends `AbstractDocumentBackend` for backends that convert documents directly to `DoclingDocument` in one step without multi-stage recognition pipelines [docling/backend/abstract_backend.py:69](). Typical for office, web, and other declarative formats.

**Sources:** [docling/backend/abstract_backend.py:69-89]()

## PDF Backend Architecture

PDF backends implement a document-level and page-level backend interface, allowing efficient, flexible page-wise processing important for threaded and large-scale pipelines.

### Bridge: Natural Language Space to Code Entity Space for PDF Backends

```mermaid
graph TB
    subgraph "Document Level Backends"
        DoclingParseDocumentBackend["ThreadedDoclingParseDocumentBackend"]
        PyPdfiumDocumentBackend["PyPdfiumDocumentBackend"]
        PdfDocumentBackend["PdfDocumentBackend"]
    end

    subgraph "Page Level Backends"
        ThreadedDoclingParsePageBackend["ThreadedDoclingParsePageBackend"]
        PyPdfiumPageBackend["PyPdfiumPageBackend"]
        PdfPageBackend["PdfPageBackend"]
    end

    subgraph "External Libraries"
        DoclingThreadedPdfParser["DoclingThreadedPdfParser"]
        PdfiumPdfDocument["PdfDocument"]
        PdfiumPdfPage["PdfPage"]
    end

    PdfDocumentBackend --> DoclingParseDocumentBackend
    PdfDocumentBackend --> PyPdfiumDocumentBackend

    PdfPageBackend --> ThreadedDoclingParsePageBackend
    PdfPageBackend --> PyPdfiumPageBackend

    DoclingParseDocumentBackend --> ThreadedDoclingParsePageBackend
    DoclingParseDocumentBackend --> DoclingThreadedPdfParser
    ThreadedDoclingParsePageBackend --> DoclingThreadedPdfParser

    PyPdfiumDocumentBackend --> PyPdfiumPageBackend
    PyPdfiumDocumentBackend --> PdfiumPdfDocument
    PyPdfiumPageBackend --> PdfiumPdfPage
```
**Sources:** [docling/backend/docling_parse_backend.py:20-177](), [docling/backend/pdf_backend.py:10-115](), [docling/backend/pypdfium2_backend.py:10-162]()

### PdfPageBackend Interface

The `PdfPageBackend` abstract interface enumerates required operations for page-level manipulation:

| Method | Purpose |
|---|---|
| `is_valid()` | Check if page is loaded without errors |
| `get_text_in_rect(bbox)` | Extract text within a bounding box |
| `get_text_cells()` | Retrieve all text cells on the page |
| `get_segmented_page()` | Structured segmented page representation |
| `get_visible_text_cells()` | Text cells that paint ink (exclude invisible text rendering) |
| `get_bitmap_rects(scale)` | Bounding boxes for embedded bitmap images |
| `get_shape_lines(horizontal, vertical)` | Bounding boxes for visible stroked shapes |
| `get_connected_shape_bounding_boxes()` | Bounding boxes merging visible shapes connected by overlaps |
| `get_page_image(scale, cropbox)` | Render page image with optional scale and crop |
| `get_size()` | Page dimensions in 72-DPI points |
| `unload()` | Release page resources |

**Sources:** [docling/backend/pdf_backend.py:21-110]()

### ThreadedDoclingParseDocumentBackend

The default and most feature-rich PDF backend:

- Uses `docling_parse`'s threaded parser for multi-threaded page decoding.
- Provides detailed content including characters, words, lines, shapes, and bitmaps.
- Normalizes coordinates to top-left origin to align with Docling's geometry.
- Extracts PDF outlines/bookmarks.
- Supports on-demand page loading for flexible memory usage.

For details, see [PDF Processing Backends](#3.1).

**Sources:** [docling/backend/docling_parse_backend.py:120-201](), [tests/test_backend_docling_parse.py:15-138]()

### PyPdfiumDocumentBackend

Alternative PDF backend wrapping `pypdfium2`:

- Uses PDFium APIs for fast text extraction and rendering.
- Provides `PdfDocumentBackend` and `PdfPageBackend` implementations for paginated processing.
- Applies heuristics to merge fragmented text cells improving output structure.
- Supports shape detection and bitmap extraction.
- Ensures thread safety with explicit locking on PDFium calls.

For details, see [PDF Processing Backends](#3.1).

**Sources:** [docling/backend/pypdfium2_backend.py:10-201](), [tests/test_backend_pdfium.py:10-125]()

### Deprecated PDF Backends

Legacy wrappers around the threaded backend emit deprecation warnings:

- `DoclingParseV2DocumentBackend` [docling/backend/docling_parse_v2_backend.py:16]()
- `DoclingParseV4DocumentBackend` [docling/backend/docling_parse_v4_backend.py:16]()

Users should migrate to `ThreadedDoclingParseDocumentBackend`.

**Sources:** [docling/backend/docling_parse_v2_backend.py:10-31](), [docling/backend/docling_parse_v4_backend.py:10-31]()

## Declarative Backends

Declarative backends directly convert input documents to a `DoclingDocument` without needing staged OCR or layout pipelines. Common use cases include Office, Web, Image, and other structured formats.

### Office Document Backends

Handle Microsoft Office formats (`.docx`, `.xlsx`, `.pptx`), covering table detection, list numbering, chart extraction, and OMML-to-LaTeX equation conversion.

For details, see [Office Document Backends](#3.2).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

### Web and Markup Backends

Support HTML, MHTML, Markdown, and AsciiDoc with BeautifulSoup parsing, optional Playwright rendering, and marko AST traversal.

For details, see [Web and Markup Backends](#3.3).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

### Image and Other Backends

Cover raster images, LaTeX, CSV, XML formats (USPTO, JATS, XBRL), email, EPUB, audio/video, BoxNote, WebVTT, METS/GBS, AFP/EBCDIC, iWork, and OpenDocument backends.

For details, see [Image and Other Backends](#3.4).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

## Backend Selection and Routing

In Docling, the `DocumentConverter` routes input documents to backends based on detected input formats using configured mappings of format to backend class.

```mermaid
graph TD
    A["InputDocument"] --> B{"Detect InputFormat"};
    B -- "PDF" --> C["PdfFormatOptions"];
    B -- "DOCX" --> D["WordFormatOptions"];
    B -- "HTML" --> E["HTMLFormatOptions"];
    B -- "IMAGE" --> F["ImageFormatOptions"];

    C --> G["ThreadedDoclingParseDocumentBackend"];
    D --> H["MsWordDocumentBackend"];
    E --> I["HTMLDocumentBackend"];
    F --> J["ImageDocumentBackend"];

    G --> K["PaginatedDocumentBackend"];
    H --> L["DeclarativeDocumentBackend"];
    I --> L;
    J --> K;
```
**Sources:** [docling/backend/abstract_backend.py:50-87](), [docling/backend/pdf_backend.py:117-147]()

---

For details on each backend family, see the child pages:
- [PDF Processing Backends](#3.1)
- [Office Document Backends](#3.2)
- [Web and Markup Backends](#3.3)
- [Image and Other Backends](#3.4)

---

# Page: PDF Processing Backends

# PDF Processing Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/abstract_backend.py](docling/backend/abstract_backend.py)
- [docling/backend/docling_parse_backend.py](docling/backend/docling_parse_backend.py)
- [docling/backend/docling_parse_v2_backend.py](docling/backend/docling_parse_v2_backend.py)
- [docling/backend/docling_parse_v4_backend.py](docling/backend/docling_parse_v4_backend.py)
- [docling/backend/docx/drawingml/utils.py](docling/backend/docx/drawingml/utils.py)
- [docling/backend/email_backend.py](docling/backend/email_backend.py)
- [docling/backend/pypdfium2_backend.py](docling/backend/pypdfium2_backend.py)
- [docling/utils/locks.py](docling/utils/locks.py)
- [docling/utils/pdf_outline.py](docling/utils/pdf_outline.py)
- [tests/data/email/sources/msg_simple.msg](tests/data/email/sources/msg_simple.msg)
- [tests/data/email/sources/msg_with_attachment.msg](tests/data/email/sources/msg_with_attachment.msg)
- [tests/data/pdf/bookmark_sample.pdf](tests/data/pdf/bookmark_sample.pdf)
- [tests/test_backend_docling_parse.py](tests/test_backend_docling_parse.py)
- [tests/test_backend_email.py](tests/test_backend_email.py)
- [tests/test_backend_optional_dependencies.py](tests/test_backend_optional_dependencies.py)
- [tests/test_backend_pdfium.py](tests/test_backend_pdfium.py)
- [tests/test_backend_pdfium_rotation.py](tests/test_backend_pdfium_rotation.py)
- [tests/test_drawingml_utils.py](tests/test_drawingml_utils.py)
- [tests/test_heading_hierarchy_bookmarks.py](tests/test_heading_hierarchy_bookmarks.py)
- [tests/test_pdf_outline.py](tests/test_pdf_outline.py)

</details>



This page details the PDF processing backends in Docling, which are responsible for loading PDF documents and extracting low-level content such as text cells, shapes, images, page geometry, and outlines. PDF backends implement a two-tier architecture: document-level backends manage the entire PDF file and provide page enumeration, while page-level backends handle operations on individual pages like text extraction, shape detection, and image rendering.

This page covers the primary PDF backends included in Docling:

- `ThreadedDoclingParseDocumentBackend` (default)
- `PyPdfiumDocumentBackend`

It also details page-level processing, text and shape extraction methods, extraction of PDF outlines (bookmarks), handling of password-protected PDFs, and thread safety considerations relevant to concurrent usage.

For a broader view of how PDF backends integrate with Docling pipelines, see [Standard Pipeline]() (or [Standard PDF Pipeline]()).

---

## Architecture Overview

PDF backends in Docling follow a two-tier design pattern that separates document-level and page-level operations. This separation allows for efficient resource management, lazy page loading, and thread-safe concurrent processing of pages.

### Document and Page Backend Hierarchy

The diagram below maps natural language architectural concepts to their corresponding code entities in the codebase, bridging natural language space to code entity space.

```mermaid
graph TB
    subgraph "Abstract Interfaces [abstract_backend.py]"
        AbstractBackend["AbstractDocumentBackend<br/>(abstract_backend.py)"]
        PaginatedBackend["PaginatedDocumentBackend<br/>(abstract_backend.py)"]
    end

    subgraph "PDF Document Base [pdf_backend.py]"
        PdfDocBackend["PdfDocumentBackend<br/>(pdf_backend.py)"]
    end

    subgraph "Managed & Concrete Backends [docling_parse_backend.py & pypdfium2_backend.py]"
        ManagedPdfiumDoc["ManagedPdfiumDocumentBackend<br/>(managed_pdfium_backend.py)"]
        ThreadedDoclingParseDoc["ThreadedDoclingParseDocumentBackend<br/>(docling_parse_backend.py)"]
        PyPdfiumDoc["PyPdfiumDocumentBackend<br/>(pypdfium2_backend.py)"]
    end

    subgraph "Page-Level Backends [pdf_backend.py & docling_parse_backend.py]"
        PdfPageBackend["PdfPageBackend<br/>(pdf_backend.py)"]
        ThreadedDoclingParsePage["ThreadedDoclingParsePageBackend<br/>(docling_parse_backend.py)"]
        PyPdfiumPage["PyPdfiumPageBackend<br/>(pypdfium2_backend.py)"]
    end

    AbstractBackend --> PaginatedBackend
    PaginatedBackend --> PdfDocBackend
    PdfDocBackend --> ManagedPdfiumDoc
    ManagedPdfiumDoc --> ThreadedDoclingParseDoc
    ManagedPdfiumDoc --> PyPdfiumDoc
    
    PdfPageBackend --> ThreadedDoclingParsePage
    PdfPageBackend --> PyPdfiumPage
    
    ThreadedDoclingParseDoc -.->|"load_page()"| ThreadedDoclingParsePage
    PyPdfiumDoc -.->|"load_page()"| PyPdfiumPage
```

This hierarchy demonstrates:

- `AbstractDocumentBackend` and `PaginatedDocumentBackend` define the backend interfaces and base implementations (`[docling/backend/abstract_backend.py:22-67]()`).
- `PdfDocumentBackend` specializes for PDF files (`[docling/backend/pdf_backend.py:21-90]()`).
- Intermediate managed classes unify common details for PDFium-related backends.
- Concrete backends (`ThreadedDoclingParseDocumentBackend` and `PyPdfiumDocumentBackend`) implement specific parsing engines.

Sources:  
[docling/backend/abstract_backend.py:22-67](),  
[docling/backend/pdf_backend.py:21-90](),  
[docling/backend/docling_parse_backend.py:126-200](),  
[docling/backend/pypdfium2_backend.py:30-45]()

---

## Backend Responsibilities and Interfaces

| Backend Level       | Responsibilities                                         | Key Methods / Classes                       |
|---------------------|----------------------------------------------------------|---------------------------------------------|
| **Document Backend** | Load PDF file, manage lifecycle, provide page count, instantiate page backends | `__init__()`, `page_count()`, `load_page()`, `is_valid()`, `unload()` (`[docling/backend/pdf_backend.py:21-90]()`) |
| **Page Backend**     | Extract text cells, render page image, provide bitmap bounds, shape detection, text extraction, geometry | `get_text_cells()`, `get_page_image()`, `get_bitmap_rects()`, `get_text_in_rect()`, `get_size()`, `has_content_in()` (`[docling/backend/docling_parse_backend.py:126-200]()`) |

PDF page backends expose several querying methods for fine-grained document content access:

- `get_text_cells()` returns detailed text cells representing lines or words.
- `get_visible_text_cells()` filters text cells to exclude invisible rendering modes (`[docling/backend/docling_parse_backend.py:71-78]()`).
- `get_text_in_rect(bbox)` returns the concatenated text overlapping a bounding box (`[docling/backend/docling_parse_backend.py:142-156]()`).
- `get_bitmap_rects(scale)` enumerates embedded image rectangular areas on the page (`[docling/backend/docling_parse_backend.py:185-198]()`).

Sources: [docling/backend/pdf_backend.py:21-91](), [docling/backend/docling_parse_backend.py:105-200]()

---

## ThreadedDoclingParseDocumentBackend (Default)

The `ThreadedDoclingParseDocumentBackend` is Docling's default PDF backend, leveraging the `docling-parse` library with threading for efficient concurrent parsing and rich layout extraction (`[docling/backend/docling_parse_backend.py:126-200]()`).

### Initialization and Data Flow

```mermaid
graph LR
    Input["InputDocument + PDF bytes/path"]
    ThreadedBackend["ThreadedDoclingParseDocumentBackend.__init__()<br/>(docling_parse_backend.py)"]
    ManagedPdfiumDoc["ManagedPdfiumDocumentBackend.__init__()<br/>(managed_pdfium_backend.py)"]
    PdfDocBackend["PdfDocumentBackend.__init__()<br/>(pdf_backend.py)"]
    PyPdfiumDoc["pdfium.PdfDocument (pypdfium2)"]
    ThreadedParser["DoclingThreadedPdfParser (docling-parse)"]

    Input --> ThreadedBackend
    ThreadedBackend --> ManagedPdfiumDoc
    ManagedPdfiumDoc --> PdfDocBackend
    PdfDocBackend --> PyPdfiumDoc
    ThreadedBackend --> ThreadedParser

    ThreadedBackend -.->|stores| PyPdfiumDoc
    ThreadedBackend -.->|stores| ThreadedParser
```

**Details:**

- The constructor loads the PDF via `pypdfium2` to support rendering.
- Simultaneously, it initializes a `DoclingThreadedPdfParser` instance with a `ThreadedPdfParserConfig` controlling memory management and font enforcement for multi-threaded decode.

Sources: [docling/backend/docling_parse_backend.py:60-92]()

### Page Processing and Lazy Parsing

Pages are represented by `ThreadedDoclingParsePageBackend` instances. These page backends pull parse results lazily from the thread-safe parser.

```mermaid
graph TB
    subgraph "Code Entity Invocation Flow [docling_parse_backend.py]"
        LoadPage["ThreadedDoclingParseDocumentBackend.load_page()"]
        PageBackend["ThreadedDoclingParsePageBackend.__init__()"]
        GetSegmentedPage["ThreadedDoclingParsePageBackend.get_segmented_page()"]
        GetTextCells["ThreadedDoclingParsePageBackend.get_text_cells()"]
        GetTextInRect["ThreadedDoclingParsePageBackend.get_text_in_rect()"]
        GetBitmapRects["ThreadedDoclingParsePageBackend.get_bitmap_rects()"]
    end

    LoadPage --> PageBackend
    PageBackend --> GetSegmentedPage
    GetSegmentedPage --> GetTextCells
    GetSegmentedPage --> GetTextInRect
    GetSegmentedPage --> GetBitmapRects
```

- The actual `SegmentedPdfPage` is decoded on-demand via `_result.get_page()` (`[docling/backend/docling_parse_backend.py:161-162]()`).
- Coordinates of text lines, words, and characters are converted to a top-left origin coordinate system (`[docling/backend/docling_parse_backend.py:163-170]()`).
- Text extraction from rectangular regions uses overlap thresholds (`[docling/backend/docling_parse_backend.py:150-151]()`).

Sources: [docling/backend/docling_parse_backend.py:105-200]()

### Key Classes and Configurations

- `ThreadedPdfParserConfig` sets parameters for concurrent parsing sessions (`[docling/backend/docling_parse_backend.py:49]()`).
- `ContentConfig` defines which content is computed or materialized (`[docling/backend/docling_parse_backend.py:94-123]()`).
- `ThreadedDoclingParsePageBackend` implements the `PdfPageBackend` interface (`[docling/backend/docling_parse_backend.py:126-172]()`).

Sources: [docling/backend/docling_parse_backend.py:42-123]()

---

## PyPdfiumDocumentBackend

The `PyPdfiumDocumentBackend` relies solely on `pypdfium2` for all PDF handling, including rendering and text extraction (`[docling/backend/pypdfium2_backend.py:111-418]()`).

### Text Cell Extraction and Merging

`pypdfium2` produces very fine-grained text rectangles which often require merging for usable text lines or words (`[docling/backend/pypdfium2_backend.py:40-96]()`). The backend groups text cells horizontally and vertically to form structured `TextCell` items.

Sources: [docling/backend/pypdfium2_backend.py:40-96]()

---

## PDF Outline Extraction

Docling extracts PDF outlines (bookmarks, TOC) from backends capable of providing them:

- `PyPdfiumDocumentBackend` uses `extract_outline_from_pdfium()` (`[docling/utils/pdf_outline.py]`).
- `ThreadedDoclingParseDocumentBackend` extracts outlines using native docling-parse annotations via `extract_outline_from_docling_parse()` (`[docling/utils/pdf_outline.py:30]()`).

Sources: [docling/utils/pdf_outline.py:20-178](), [docling/backend/docling_parse_backend.py:28-31]()

---

## Password Handling

Both primary backends support password-protected PDFs by forwarding password arguments during document initialization to `pypdfium2` and `docling-parse`. Errors in loading raise `DocumentLoadError` (`[docling/exceptions.py]()`).

Sources: [docling/exceptions.py]()

---

## Thread Safety and Concurrency

Docling's PDF backends must be thread-safe to support concurrent page processing in `ThreadedPipelineStage`:

- The `pypdfium2` C library is not thread-safe; therefore the global lock `pypdfium2_lock` guards all calls into `pypdfium2` that touch document or page objects (`[docling/utils/locks.py]`).
- `ThreadedDoclingParseDocumentBackend` manages the threaded parser from `docling-parse`, which is designed for multi-threaded page parsing internally.

Sources: [docling/utils/locks.py:1-6](), [docling/backend/pypdfium2_backend.py:36]()

---

# Page: Office Document Backends

# Office Document Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/docx/latex/latex_dict.py](docling/backend/docx/latex/latex_dict.py)
- [docling/backend/docx/latex/omml.py](docling/backend/docx/latex/omml.py)
- [docling/backend/msexcel_backend.py](docling/backend/msexcel_backend.py)
- [docling/backend/mspowerpoint_backend.py](docling/backend/mspowerpoint_backend.py)
- [docling/backend/msword_backend.py](docling/backend/msword_backend.py)
- [docling/backend/utils/charts.py](docling/backend/utils/charts.py)
- [docling/backend/utils/image.py](docling/backend/utils/image.py)
- [tests/data/docx/groundtruth/docx_list_blank_spacer.docx.itxt](tests/data/docx/groundtruth/docx_list_blank_spacer.docx.itxt)
- [tests/data/docx/groundtruth/docx_list_blank_spacer.docx.json](tests/data/docx/groundtruth/docx_list_blank_spacer.docx.json)
- [tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.itxt](tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.itxt)
- [tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.json](tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.json)
- [tests/data/docx/groundtruth/docx_lists.docx.itxt](tests/data/docx/groundtruth/docx_lists.docx.itxt)
- [tests/data/docx/groundtruth/docx_lists.docx.json](tests/data/docx/groundtruth/docx_lists.docx.json)
- [tests/data/docx/groundtruth/unit_test_formatting.docx.itxt](tests/data/docx/groundtruth/unit_test_formatting.docx.itxt)
- [tests/data/docx/groundtruth/unit_test_formatting.docx.json](tests/data/docx/groundtruth/unit_test_formatting.docx.json)
- [tests/data/docx/groundtruth/unit_test_headers_numbered.docx.itxt](tests/data/docx/groundtruth/unit_test_headers_numbered.docx.itxt)
- [tests/data/docx/groundtruth/unit_test_headers_numbered.docx.json](tests/data/docx/groundtruth/unit_test_headers_numbered.docx.json)
- [tests/data/xlsx/groundtruth/xlsx_01.xlsx.json](tests/data/xlsx/groundtruth/xlsx_01.xlsx.json)
- [tests/data/xlsx/groundtruth/xlsx_01.xlsx.md](tests/data/xlsx/groundtruth/xlsx_01.xlsx.md)
- [tests/data/xlsx/groundtruth/xlsx_03_chartsheet.xlsx.json](tests/data/xlsx/groundtruth/xlsx_03_chartsheet.xlsx.json)
- [tests/data/xlsx/groundtruth/xlsx_03_chartsheet.xlsx.md](tests/data/xlsx/groundtruth/xlsx_03_chartsheet.xlsx.md)
- [tests/data/xlsx/groundtruth/xlsx_04_inflated.xlsx.json](tests/data/xlsx/groundtruth/xlsx_04_inflated.xlsx.json)
- [tests/data/xlsx/groundtruth/xlsx_04_inflated.xlsx.md](tests/data/xlsx/groundtruth/xlsx_04_inflated.xlsx.md)
- [tests/test_backend_msexcel.py](tests/test_backend_msexcel.py)
- [tests/test_backend_msword.py](tests/test_backend_msword.py)
- [tests/test_backend_msword_lists.py](tests/test_backend_msword_lists.py)
- [tests/test_backend_pptx.py](tests/test_backend_pptx.py)
- [tests/test_office_image_modes.py](tests/test_office_image_modes.py)

</details>



This page documents the backend implementations for Microsoft Office formats in Docling, specifically Word (`DOCX`), PowerPoint (`PPTX`), and Excel (`XLSX`). These backends parse declarative document formats based on the Office Open XML (OOXML) standard into the universal `DoclingDocument` representation.

## Overview

Office document backends process structured XML-based files. Unlike PDF documents that require AI/ML models for layout analysis, office documents are parsed directly through their XML structure, relationships, and metadata using specialized libraries like `python-docx` [docling/backend/msword_backend.py:68-83](), `python-pptx` [docling/backend/mspowerpoint_backend.py:79-90](), and `openpyxl` [docling/backend/msexcel_backend.py:82-101](). All office backends inherit from `DeclarativeDocumentBackend` and typically use the `SimplePipeline` [docling/backend/msword_backend.py:49](), [docling/backend/mspowerpoint_backend.py:57-60](), [docling/backend/msexcel_backend.py:47-50]().

### Backend Architecture Overview

Title: "Office Backend System Architecture"
```mermaid
graph TB
    subgraph "Input_Formats"
        DOCX["DOCXFiles"]
        PPTX["PPTXFiles"]
        XLSX["XLSXFiles"]
        Legacy["LegacyFormats"]
    end
    
    subgraph "Backend_Implementations"
        MsWordBackend["MsWordDocumentBackend"]
        MsPowerPointBackend["MsPowerpointDocumentBackend"]
        MsExcelBackend["MsExcelDocumentBackend"]
    end
    
    subgraph "Base_Classes"
        DeclarativeBackend["DeclarativeDocumentBackend"]
        PaginatedBackend["PaginatedDocumentBackend"]
    end
    
    subgraph "External_Libraries"
        PythonDocx["python-docx"]
        PythonPptx["python-pptx"]
        OpenPyXL["openpyxl"]
        LibreOffice["LibreOffice(soffice)"]
    end
    
    subgraph "Processing_Pipeline"
        SimplePipeline["SimplePipeline"]
        DoclingDoc["DoclingDocument"]
    end
    
    DOCX --> MsWordBackend
    PPTX --> MsPowerPointBackend
    XLSX --> MsExcelBackend
    Legacy --> LibreOffice
    LibreOffice --> DOCX
    
    MsWordBackend --> DeclarativeBackend
    MsPowerPointBackend --> DeclarativeBackend
    MsPowerPointBackend --> PaginatedBackend
    MsExcelBackend --> DeclarativeBackend
    MsExcelBackend --> PaginatedBackend
    
    MsWordBackend --> PythonDocx
    MsPowerPointBackend --> PythonPptx
    MsExcelBackend --> OpenPyXL
    
    MsWordBackend --> SimplePipeline
    MsPowerPointBackend --> SimplePipeline
    MsExcelBackend --> SimplePipeline
    
    SimplePipeline --> DoclingDoc
```
Sources: [docling/backend/msword_backend.py:46-83](), [docling/backend/mspowerpoint_backend.py:57-90](), [docling/backend/msexcel_backend.py:46-101]()

### Key Characteristics

| Backend | Base Class(es) | Primary Library | Pagination | Key Formats |
| :--- | :--- | :--- | :--- | :--- |
| `MsWordDocumentBackend` | `DeclarativeDocumentBackend` | `python-docx` | No | `InputFormat.DOCX`, legacy DOC converted to DOCX via `convert_to_modern_format` [docling/backend/msword_backend.py:49](), [docling/backend/msword_backend.py:51]() |
| `MsPowerpointDocumentBackend` | `DeclarativeDocumentBackend`, `PaginatedDocumentBackend` | `python-pptx` | Yes, slides as pages | `InputFormat.PPTX`, legacy PPT converted to PPTX [docling/backend/mspowerpoint_backend.py:57-60]() |
| `MsExcelDocumentBackend` | `DeclarativeDocumentBackend`, `PaginatedDocumentBackend` | `openpyxl` | Yes, sheets as pages | `InputFormat.XLSX`, legacy XLS converted to XLSX [docling/backend/msexcel_backend.py:47-50]() |

Sources: [docling/backend/msword_backend.py:49](), [docling/backend/mspowerpoint_backend.py:57-60](), [docling/backend/msexcel_backend.py:47-50]()

---

## Microsoft Word (DOCX) Backend

The `MsWordDocumentBackend` processes DOCX files by traversing the document body linearly [docling/backend/msword_backend.py:35-49](). It supports both modern transitional and strict OOXML variants by transparently rewriting strict to transitional formatting.

### Legacy Format Support

Legacy `.doc` binary files are converted to `.docx` using LibreOffice before further processing. The utility function `convert_to_modern_format` handles this conversion [docling/backend/msword_backend.py:51]() and is invoked upon input format detection.

### Table and List Processing

- **Table Extraction**: Uses `python-docx`'s `Table` objects combined with detailed XML inspection to detect merged cells via `ST_Merge` XML attributes [docling/backend/msword_backend.py:74-78]() and [docling/backend/msword_backend.py:280-350](). Tables are represented using `TableItem` and `TableData` models.
- **List Numbering and Hierarchy**: List paragraphs are analyzed for numbering properties (`numPr` elements). The backend maps numbering IDs and levels to produce nested list structures. The `_manage_list_structure` method maintains item counters and nesting by `numId` and indentation level to reconstruct lists accurately [tests/test_backend_msword_lists.py:34-114]().

### Mathematical Equation Processing (OMML to LaTeX)

Word documents use Office Math Markup Language (OMML) for equations. Docling converts these into LaTeX via:
- The `oMath2Latex` class which recursively traverses OMML XML elements and maps each to LaTeX constructs (fractions, subscripts, superscripts, matrices, integrals, etc.) [docling/backend/docx/latex/omml.py:130-150]().
- Symbol mappings and LaTeX command generation defined in `latex_dict.py` for math characters, operators, and delimiters [docling/backend/docx/latex/latex_dict.py:27-56]().

### Image and Chart Handling

- **Image Extraction**: Embedded images are extracted by reading package relationships and media parts, wrapped as `ImageRef` with normalization utilities [docling/backend/utils/image.py:1-44]().
- **Chart Classification and Rendering**: DrawingML chart elements (e.g., `"barChart"`, `"lineChart"`) are classified using `_CHART_TAGNAME_TO_CLASSIFICATION` mapping to picture labels such as `BAR_CHART`, `LINE_CHART`, `PIE_CHART` [docling/backend/msword_backend.py:111-122](). Chart image rendering is optional and implemented via LibreOffice, controlled by the `render_chart_images` configuration.

Sources: [docling/backend/msword_backend.py:50-122](), [docling/backend/docx/latex/omml.py:130-229](), [tests/test_backend_msword_lists.py:34-114]()

---

## Microsoft PowerPoint (PPTX) Backend

The `MsPowerpointDocumentBackend` processes presentation files by iterating slides as pages with shapes as content items [docling/backend/mspowerpoint_backend.py:57-60]().

### Slide Pagination and Shape Extraction

- Each presentation slide corresponds to a page with specific bounding box dimensions.
- The backend traverses all shapes on slides (`MSO_SHAPE_TYPE`) including placeholders, text frames, tables, images, and groups [docling/backend/mspowerpoint_backend.py:79-88]().
- Spatial ordering and grouping cluster items visually based on coordinate bounds [docling/backend/mspowerpoint_backend.py:181-185]().

### Comments Handling

Comments belong to the `NOTES` content layer:
- Extracted from PPTX relationship parts and comment authors [tests/test_backend_pptx.py:152-202]().
- Comments include author metadata and timestamps, and are attached as groups at the slide level [docling/backend/mspowerpoint_backend.py:166-172]().

### Chart Rendering and Image Processing

- Chart images can be rasterized optionally using LibreOffice converters [docling/backend/mspowerpoint_backend.py:109-114]().
- Embedded images, including Windows Metafile (`WMF`/`EMF`) images, are detected and handled via `_is_metafile` check [docling/backend/mspowerpoint_backend.py:26-27]().

Sources: [docling/backend/mspowerpoint_backend.py:57-185](), [tests/test_backend_pptx.py:152-202]()

---

## Microsoft Excel (XLSX) Backend

The `MsExcelDocumentBackend` leverages `openpyxl` to parse workbooks and their worksheets as paginated pages [docling/backend/msexcel_backend.py:47-101]().

### Data Region Detection and Table Extraction

- Excel sheets are analyzed to identify bounding rectangles of non-empty cells (`DataRegion`) [docling/backend/msexcel_backend.py:112-140]().
- Merged cells are indexed to allow proper table extraction without expanding ranges improperly [tests/test_backend_msexcel.py:48-56]().
- Extracted tables are converted to `TableItem` instances reflecting cell text, spans, styling, and formulas [docling/backend/msexcel_backend.py:37-40]().

### Image Anchoring and Extraction

- Images anchored in sheets via `OneCellAnchor` or `TwoCellAnchor` define spatial positions [docling/backend/msexcel_backend.py:90-94]().
- Embedded images are converted to `PictureItem` instances with associated metadata.
- Charts are classified and optionally rendered as images via LibreOffice [docling/backend/msexcel_backend.py:129-140]().

### Comments and Notes

- Both legacy comments and threaded comments are extracted [docling/backend/msexcel_backend.py:148-184]().
- Threaded comments preserve author names and timestamps, ordered through `_order_comment_thread` [docling/backend/msexcel_backend.py:148-184]().
- Comments are placed in the `NOTES` content layer with cell coordinate associations [tests/test_backend_msexcel.py:107-196]().

Sources: [docling/backend/msexcel_backend.py:47-2104](), [tests/test_backend_msexcel.py:48-196]()

---

## Common Patterns and Code Entities

Title: "Office Backend to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        Word["WordDocument"]
        Excel["ExcelSpreadsheet"]
        PPT["PowerPointPresentation"]
        Math["MathEquation"]
    end
    
    subgraph "Code_Entity_Backend"
        Word --> MsWordBackend["MsWordDocumentBackend"]
        Excel --> MsExcelBackend["MsExcelDocumentBackend"]
        PPT --> MsPPTBackend["MsPowerpointDocumentBackend"]
    end
    
    subgraph "Code_Entity_Logic"
        MsWordBackend --> OMML["oMath2Latex"]
        MsExcelBackend --> DataReg["DataRegion"]
        MsPPTBackend --> PptxObj["Presentation"]
    end
```
Sources: [docling/backend/msword_backend.py:35-49](), [docling/backend/msexcel_backend.py:47-65](), [docling/backend/mspowerpoint_backend.py:57-79](), [docling/backend/docx/latex/omml.py:63-75]()

---

## Implementation Detail Summary

| Feature | Implementation Detail | Source(s) |
| :--- | :--- | :--- |
| Legacy `.doc` to `.docx` | `convert_to_modern_format` via LibreOffice preprocessing | [docling/backend/msword_backend.py:51]() |
| OOXML Strict to Transitional | Transparent ZIP rewriting for strict OOXML compliance | [docling/backend/msword_backend.py:130-185]() |
| OMML-to-LaTeX Conversion | `oMath2Latex` recursively traverses OMML to LaTeX strings | [docling/backend/docx/latex/omml.py:63-75]() |
| Chart Classification | `_CHART_TAGNAME_TO_CLASSIFICATION` dictionary maps OOXML chart nodes | [docling/backend/msword_backend.py:111-122]() |
| List Numbering Hierarchy | `_manage_list_structure` maintains list counters by `numId` and level | [tests/test_backend_msword_lists.py:34-114]() |
| Comment Extraction | Threaded comment sorting via `_order_comment_thread` | [docling/backend/msexcel_backend.py:148-184]() |
| Metafile Detection (PPTX) | Metafile signature inspection for optional rasterization | [docling/backend/mspowerpoint_backend.py:135-138]() |

Sources: [docling/backend/msword_backend.py:51-185](), [docling/backend/docx/latex/omml.py:63-75](), [docling/backend/mspowerpoint_backend.py:135-138](), [docling/backend/msexcel_backend.py:148-184](), [tests/test_backend_msword_lists.py:34-114]()

---

# Page: Web and Markup Backends

# Web and Markup Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/asciidoc_backend.py](docling/backend/asciidoc_backend.py)
- [docling/backend/html_backend.py](docling/backend/html_backend.py)
- [docling/backend/md_backend.py](docling/backend/md_backend.py)
- [docling/backend/utils/markdown_html.py](docling/backend/utils/markdown_html.py)
- [docling/datamodel/backend_options.py](docling/datamodel/backend_options.py)
- [tests/data/asciidoc/groundtruth/asciidoc_01.asciidoc.md](tests/data/asciidoc/groundtruth/asciidoc_01.asciidoc.md)
- [tests/data/asciidoc/groundtruth/asciidoc_02.asciidoc.md](tests/data/asciidoc/groundtruth/asciidoc_02.asciidoc.md)
- [tests/data/asciidoc/groundtruth/asciidoc_03.asciidoc.md](tests/data/asciidoc/groundtruth/asciidoc_03.asciidoc.md)
- [tests/data/asciidoc/groundtruth/asciidoc_04.asciidoc.md](tests/data/asciidoc/groundtruth/asciidoc_04.asciidoc.md)
- [tests/data/asciidoc/groundtruth/asciidoc_05.asciidoc.md](tests/data/asciidoc/groundtruth/asciidoc_05.asciidoc.md)
- [tests/data/asciidoc/sources/asciidoc_05.asciidoc](tests/data/asciidoc/sources/asciidoc_05.asciidoc)
- [tests/data/md/groundtruth/inline_and_formatting.md.md](tests/data/md/groundtruth/inline_and_formatting.md.md)
- [tests/data/md/groundtruth/inline_and_formatting.md.yaml](tests/data/md/groundtruth/inline_and_formatting.md.yaml)
- [tests/data/md/sources/inline_and_formatting.md](tests/data/md/sources/inline_and_formatting.md)
- [tests/test_backend_asciidoc.py](tests/test_backend_asciidoc.py)
- [tests/test_backend_html.py](tests/test_backend_html.py)
- [tests/test_backend_markdown.py](tests/test_backend_markdown.py)
- [tests/test_backend_markdown_images.py](tests/test_backend_markdown_images.py)

</details>



This page documents the HTML, MHTML, Markdown, and AsciiDoc document backends in Docling. These backends parse web and markup formats into the unified `DoclingDocument` representation without requiring heavy AI/ML layout or vision models [docling/backend/html_backend.py:63-65](), [docling/backend/md_backend.py:37-39](), [docling/backend/asciidoc_backend.py:28-29](). For PDF processing backends, see [PDF Processing Backends](3.1). For Office document backends, see [Office Document Backends](3.2).

## Overview

The web and markup backends handle declarative document formats where structure is defined explicitly via tags, syntax trees, or line-oriented markup rather than inferred via computer vision models. All of these backends inherit from `DeclarativeDocumentBackend` [docling/backend/html_backend.py:63-65](), [docling/backend/md_backend.py:37-39](), [docling/backend/asciidoc_backend.py:28-29]() and leverage dedicated parser libraries or robust regular expression engines.

### Architecture Diagram: Web and Markup Backend Hierarchy

```mermaid
graph TB
    InputFormats["Input Formats"]
    BackendLayer["Backend Layer"]
    ParserLibs["Parser Libraries & Code Entities"]
    Output["DoclingDocument Output"]
    
    subgraph InputFormats
        HTML["InputFormat.HTML"]
        MD["InputFormat.MD"]
        ASCIIDOC["InputFormat.ASCIIDOC"]
    end
    
    subgraph BackendLayer
        HTMLBackend["HTMLDocumentBackend<br/>docling/backend/html_backend.py"]
        MDBackend["MarkdownDocumentBackend<br/>docling/backend/md_backend.py"]
        ASCIIdocBackend["AsciiDocBackend<br/>docling/backend/asciidoc_backend.py"]
    end
    
    subgraph ParserLibs
        BS4["BeautifulSoup / html.parser<br/>_walk()"]
        Marko["marko.Markdown & GFM<br/>_parse()"]
        Regex["Line Parser & Regex<br/>_parse()"]
    end
    
    HTML --> HTMLBackend
    MD --> MDBackend
    ASCIIDOC --> ASCIIdocBackend
    
    HTMLBackend --> BS4
    MDBackend --> Marko
    ASCIIdocBackend --> Regex
    
    BS4 --> Output
    Marko --> Output
    Regex --> Output
```

| Component | Format | Parser / Engine | Base Class | File Reference |
|---|---|---|---|---|
| `HTMLDocumentBackend` | HTML / MHTML | BeautifulSoup (`html.parser`) | `DeclarativeDocumentBackend` | [docling/backend/html_backend.py:63-65]() |
| `MarkdownDocumentBackend` | Markdown (`.md`) | `marko` AST & GFM Extension | `DeclarativeDocumentBackend` | [docling/backend/md_backend.py:37-39]() |
| `AsciiDocBackend` | AsciiDoc (`.adoc`) | Line-based Regex Parser | `DeclarativeDocumentBackend` | [docling/backend/asciidoc_backend.py:28-29]() |

**Sources:**  
[docling/backend/html_backend.py:63-65](), [docling/backend/md_backend.py:37-39](), [docling/backend/asciidoc_backend.py:28-29]()

---

## HTML and MHTML Processing Backend

The `HTMLDocumentBackend` processes HTML and MHTML documents by building a DOM tree via BeautifulSoup and recursively walking the elements to emit structured nodes [docling/backend/html_backend.py:63-1300](). 

### Architecture and Data Flow

When `convert()` is invoked [docling/backend/html_backend.py:274-311](), the backend initializes an instance, sanitizes malformed paragraphs using `_fix_invalid_paragraph_structure()`, and traverses the tree using `_walk()`. Inline formatting and text runs are buffered via `AnnotatedTextList` and `AnnotatedText` structures, enabling precise inline styling, links, and code spans.

### Bridge Diagram: HTML Processing to Code Entities

```mermaid
graph TB
    SubHTML["HTML Conversion Request"] --> DocConv["DocumentConverter<br/>docling/document_converter.py"]
    DocConv --> HTMLBackend["HTMLDocumentBackend<br/>docling/backend/html_backend.py"]
    
    subgraph HTMLBackendInternals ["HTML Backend Execution Space"]
        HTMLBackend --> Init["__init__()"]
        Init --> LoadBS["BeautifulSoup(raw, 'html.parser')"]
        LoadBS --> Fix["_fix_invalid_paragraph_structure()"]
        Fix --> Conv["convert()"]
        Conv --> Walk["_walk(element, doc)"]
        
        Walk --> BlockH["_handle_block()"]
        Walk --> HeadH["_handle_heading()"]
        Walk --> ListH["_handle_list()"]
        Walk --> TableP["parse_table_data()"]
        Walk --> ImgEmit["_emit_image()"]
        
        Walk --> AnnotList["AnnotatedTextList"]
    end
    
    HTMLBackendInternals --> DoclingDoc["DoclingDocument<br/>docling_core.types.doc"]
```

### Key Classes, Functions, and Features

- **`HTMLDocumentBackend`**: The core backend class defined in [docling/backend/html_backend.py:63-1300]() handling HTML DOM traversal and element generation.
- **`_walk(element, doc)`**: Recursive traversal function that inspects tag names against `_BLOCK_TAGS` [docling/backend/html_backend.py:146-167]() and inline formatting maps `_FORMAT_TAG_MAP` [docling/backend/html_backend.py:219-234]().
- **Inline Buffering (`AnnotatedTextList` / `AnnotatedText`)**: Collects text runs, links, and formatting flags before emitting concrete `TextItem` or `SectionHeaderItem` nodes. Adjacent runs with matching styles are merged via `simplify_text_elements()` [docling/backend/html_backend.py:1161-1300]().
- **Rich Table Parsing**: Analyzes cell contents (`<td>`, `<th>`) to detect nested elements or inline HTML, generating either simple `TableCell` structures or `RichTableCell` objects enclosing child item trees [docling/backend/html_backend.py:51-57]().
- **Optional Playwright Rendering**: Controlled via `HTMLBackendOptions.render_page` [docling/datamodel/backend_options.py:102-108](), the backend can render HTML inside a headless browser instance to capture page images and layout element bounding boxes.
- **Resource Loading**: Resolves relative URIs against `source_uri` and safely fetches local or remote images using `ImageResourceLoader` with URL safety validation [tests/test_backend_html.py:30-32]().

**Sources:**  
[docling/backend/html_backend.py:63-1300](), [docling/datamodel/backend_options.py:95-194](), [tests/test_backend_html.py:25-46]()

---

## Markdown Processing Backend

The `MarkdownDocumentBackend` parses Markdown files into structured `DoclingDocument` models using the `marko` library AST parser [docling/backend/md_backend.py:37-1228]().

### Architecture and Parsing

The backend activates GitHub-Flavored Markdown (GFM) extensions [docling/backend/md_backend.py:60-98]() for tables, strikethrough (`~~text~~`), and URLs. It uses a creation stack with payload classes (`_HeadingCreationPayload`, `_ListItemCreationPayload`) to defer item instantiation until child nodes are fully resolved [docling/backend/md_backend.py:116-137]().

### Bridge Diagram: Markdown Processing to Code Entities

```mermaid
graph TB
    SubMD["Markdown Input File"] --> MDBackend["MarkdownDocumentBackend<br/>docling/backend/md_backend.py"]
    
    subgraph MDBackendInternals ["Markdown Backend Execution Space"]
        MDBackend --> MarkoParser["marko.Markdown(ext=_GFM_EXTENSION)"]
        MarkoParser --> AST["Marko AST Root Node"]
        AST --> WalkAST["_parse() / Walker"]
        
        WalkAST --> HeadingPayload["_HeadingCreationPayload<br/>_ListItemCreationPayload"]
        WalkAST --> InlineWalk["_only_plain_line_breaks()<br/>_apply_formatting()"]
        WalkAST --> TableParse["GFM Table Element Parser"]
        
        MDBackend -.HTML Block Delegation.-> HTMLDel["MarkdownHTMLDocumentBackend<br/>docling/backend/utils/markdown_html.py"]
    end
    
    MDBackendInternals --> DoclingDoc["DoclingDocument<br/>docling_core.types.doc"]
```

### Key Components and HTML Delegation

- **`MarkdownDocumentBackend`**: Main backend implementation inheriting from `DeclarativeDocumentBackend` [docling/backend/md_backend.py:37-167]().
- **HTML Block Delegation**: When raw HTML blocks are embedded within Markdown, the backend leverages `MarkdownHTMLDocumentBackend` and `serialize_markdown_for_html()` to parse the embedded fragment using HTML processing rules [docling/backend/utils/markdown_html.py:41-44]().
- **Table and Formatting Handling**: Supports GFM tables, cell alignment, bold/italic/strikethrough styles via `_apply_formatting()` [docling/backend/md_backend.py:169-198](), and link destination resolution via `_resolve_link_dest()` [docling/backend/md_backend.py:200-214]().

**Sources:**  
[docling/backend/md_backend.py:37-214](), [docling/backend/utils/markdown_html.py:41-44](), [tests/test_backend_markdown.py:18-26]()

---

## AsciiDoc Processing Backend

The `AsciiDocBackend` parses AsciiDoc (`.adoc`) documents line-by-line using regular expressions without relying on external parsing libraries [docling/backend/asciidoc_backend.py:28-1090]().

### Parsing Logic and Structure

The backend decodes document streams, strips leading byte-order marks (BOM), and iterates through text lines [docling/backend/asciidoc_backend.py:110-115](). 

### Bridge Diagram: AsciiDoc Processing to Code Entities

```mermaid
graph TB
    SubAscii["AsciiDoc Input Stream"] --> AsciiBackend["AsciiDocBackend<br/>docling/backend/asciidoc_backend.py"]
    
    subgraph AsciiBackendInternals ["AsciiDoc Execution Space"]
        AsciiBackend --> Init["__init__() & decode_text()"]
        Init --> Convert["convert()"]
        Convert --> Parse["_parse(doc)"]
        
        Parse --> LineIter["Line Iterator"]
        LineIter --> CommentCheck["_LINE_COMMENT_RE / _CommentBlock"]
        LineIter --> ListCheck["_LIST_ITEM_PATTERN"]
        LineIter --> CellSpec["_CELL_SPEC (Tables)"]
        LineIter --> InlineFmt["_INLINE_FORMAT_RE"]
        
        Parse --> ImgLoader["ImageResourceLoader"]
    end
    
    AsciiBackendInternals --> DoclingDoc["DoclingDocument<br/>docling_core.types.doc"]
```

### Key Features

- **Line-by-Line Regex Engine**: Identifies block titles (`.Title`), section headers (`== Header`), nested lists (`_LIST_ITEM_PATTERN`), tables (`|===`), and literal code blocks [docling/backend/asciidoc_backend.py:44-64]().
- **Comment Handling**: Strips or captures comment lines (`//`) and delimited comment blocks (`////`) into the notes content layer based on options [docling/datamodel/backend_options.py:83-92]().
- **Image Macro Extraction**: Parses AsciiDoc image macros (`image::uri[...]`) into `PictureItem` instances with dimensions and resolved URIs.

**Sources:**  
[docling/backend/asciidoc_backend.py:28-115](), [docling/datamodel/backend_options.py:61-94](), [tests/test_backend_asciidoc.py:20-38]()

---

## Backend Options

Configuration options for web and markup backends are defined as Pydantic models extending `BaseBackendOptions` [docling/datamodel/backend_options.py:24-194]().

### Summary of Backend Options Classes

| Options Class | Target Backend | Key Fields / Parameters | File Reference |
|---|---|---|---|
| `HTMLBackendOptions` | `HTMLDocumentBackend` | `render_page`, `render_wait_until`, `fetch_images`, `source_uri`, `headers`, `add_title`, `infer_furniture` | [docling/datamodel/backend_options.py:95-194]() |
| `MarkdownBackendOptions` | `MarkdownDocumentBackend` | `fetch_images`, `source_uri`, `max_image_data_base64_bytes` | [docling/datamodel/backend_options.py:45-48]() |
| `AsciiDocBackendOptions` | `AsciiDocBackend` | `fetch_images`, `source_uri`, `capture_comments`, `encoding` | [docling/datamodel/backend_options.py:61-94]() |

**Sources:**  
[docling/datamodel/backend_options.py:24-194]()

---

## Common Patterns and Utilities

### Relative Path Resolution and Resource Safety
Web and markup backends resolve relative paths and image URIs against `source_uri` using standard URL joining and local path safety checks [tests/test_backend_html.py:92-155](). Safety validations prevent directory traversal and restrict remote resource fetching to allowed origins and secure URLs.

### Content Layer Management
Documents are segregated into **furniture** (titles, preambles, headers) and **body** content layers [docling/backend/html_backend.py:58](), [docling/backend/md_backend.py:21](). For instance, `HTMLDocumentBackend` transitions from furniture to body content upon encountering the first heading tag.

### Code Language Detection
Code blocks in HTML and AsciiDoc backends are processed via language detection utilities (`detect_code_language` and `normalize_code_language`) to assign standardized `CodeLanguageLabel` metadata [docling/backend/html_backend.py:77-81](), [docling/backend/asciidoc_backend.py:34]().

**Sources:**  
[docling/backend/html_backend.py:77-81](), [docling/backend/asciidoc_backend.py:34](), [tests/test_backend_html.py:92-155]()

---

# Page: Image and Other Backends

# Image and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/afp_backend.py](docling/backend/afp_backend.py)
- [docling/backend/boxnote_backend.py](docling/backend/boxnote_backend.py)
- [docling/backend/csv_backend.py](docling/backend/csv_backend.py)
- [docling/backend/ebcdic_backend.py](docling/backend/ebcdic_backend.py)
- [docling/backend/epub_backend.py](docling/backend/epub_backend.py)
- [docling/backend/iwork/archives.py](docling/backend/iwork/archives.py)
- [docling/backend/iwork/cells.py](docling/backend/iwork/cells.py)
- [docling/backend/iwork/numbers_content.py](docling/backend/iwork/numbers_content.py)
- [docling/backend/iwork/numbers_iwa.py](docling/backend/iwork/numbers_iwa.py)
- [docling/backend/iwork/numbers_xml.py](docling/backend/iwork/numbers_xml.py)
- [docling/backend/iwork_backend.py](docling/backend/iwork_backend.py)
- [docling/backend/json/docling_json_backend.py](docling/backend/json/docling_json_backend.py)
- [docling/backend/latex/backend.py](docling/backend/latex/backend.py)
- [docling/backend/latex/constants.py](docling/backend/latex/constants.py)
- [docling/backend/latex/handlers/environments.py](docling/backend/latex/handlers/environments.py)
- [docling/backend/latex/handlers/macros.py](docling/backend/latex/handlers/macros.py)
- [docling/backend/latex/handlers/math.py](docling/backend/latex/handlers/math.py)
- [docling/backend/latex/utils/table.py](docling/backend/latex/utils/table.py)
- [docling/backend/latex/utils/text.py](docling/backend/latex/utils/text.py)
- [docling/backend/mets_gbs_backend.py](docling/backend/mets_gbs_backend.py)
- [docling/backend/opendocument_backend.py](docling/backend/opendocument_backend.py)
- [docling/backend/utils/image_resource_loader.py](docling/backend/utils/image_resource_loader.py)
- [docling/backend/utils/table_spans.py](docling/backend/utils/table_spans.py)
- [docling/backend/webvtt_backend.py](docling/backend/webvtt_backend.py)
- [docling/backend/xml/jats_backend.py](docling/backend/xml/jats_backend.py)
- [docling/backend/xml/uspto_backend.py](docling/backend/xml/uspto_backend.py)
- [docling/backend/xml/xbrl_backend.py](docling/backend/xml/xbrl_backend.py)
- [docs/reference/document_converter.md](docs/reference/document_converter.md)
- [tests/data/afp/groundtruth/synthetic.afp.json](tests/data/afp/groundtruth/synthetic.afp.json)
- [tests/data/afp/groundtruth/synthetic.afp.md](tests/data/afp/groundtruth/synthetic.afp.md)
- [tests/data/afp/sources/synthetic.afp](tests/data/afp/sources/synthetic.afp)
- [tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.md](tests/data/docx/groundtruth/docx_list_east_asian_num_fmt.docx.md)
- [tests/data/docx/groundtruth/docx_rich_cells.docx.html](tests/data/docx/groundtruth/docx_rich_cells.docx.html)
- [tests/data/docx/sources/docx_list_east_asian_num_fmt.docx](tests/data/docx/sources/docx_list_east_asian_num_fmt.docx)
- [tests/data/ebcdic/README.md](tests/data/ebcdic/README.md)
- [tests/data/ebcdic/groundtruth/311_calls_for_service.ebc.md](tests/data/ebcdic/groundtruth/311_calls_for_service.ebc.md)
- [tests/data/ebcdic/groundtruth/gas_disposition.ebc.md](tests/data/ebcdic/groundtruth/gas_disposition.ebc.md)
- [tests/data/ebcdic/groundtruth/ola013k.ebc.md](tests/data/ebcdic/groundtruth/ola013k.ebc.md)
- [tests/data/jats/groundtruth/elife-56337.nxml.itxt](tests/data/jats/groundtruth/elife-56337.nxml.itxt)
- [tests/data/jats/groundtruth/elife-56337.nxml.json](tests/data/jats/groundtruth/elife-56337.nxml.json)
- [tests/data/jats/groundtruth/elife-56337.nxml.md](tests/data/jats/groundtruth/elife-56337.nxml.md)
- [tests/data/jats/groundtruth/pntd.0008301.nxml.itxt](tests/data/jats/groundtruth/pntd.0008301.nxml.itxt)
- [tests/data/jats/groundtruth/pntd.0008301.nxml.json](tests/data/jats/groundtruth/pntd.0008301.nxml.json)
- [tests/data/jats/groundtruth/pntd.0008301.nxml.md](tests/data/jats/groundtruth/pntd.0008301.nxml.md)
- [tests/data/jats/groundtruth/pone.0234687.nxml.itxt](tests/data/jats/groundtruth/pone.0234687.nxml.itxt)
- [tests/data/jats/groundtruth/pone.0234687.nxml.json](tests/data/jats/groundtruth/pone.0234687.nxml.json)
- [tests/data/jats/groundtruth/pone.0234687.nxml.md](tests/data/jats/groundtruth/pone.0234687.nxml.md)
- [tests/data/latex/groundtruth/1706.03762_main.tex.itxt](tests/data/latex/groundtruth/1706.03762_main.tex.itxt)
- [tests/data/latex/groundtruth/1706.03762_main.tex.json](tests/data/latex/groundtruth/1706.03762_main.tex.json)
- [tests/data/latex/groundtruth/1706.03762_main.tex.md](tests/data/latex/groundtruth/1706.03762_main.tex.md)
- [tests/data/latex/groundtruth/arXiv-2501.01300v2_main.tex.json](tests/data/latex/groundtruth/arXiv-2501.01300v2_main.tex.json)
- [tests/data/latex/groundtruth/arXiv-2501.01300v2_main.tex.md](tests/data/latex/groundtruth/arXiv-2501.01300v2_main.tex.md)
- [tests/data/mets_gbs/sources/32044009881525_missing_coordocr.tar.gz](tests/data/mets_gbs/sources/32044009881525_missing_coordocr.tar.gz)
- [tests/data/numbers/groundtruth/numbers_cell_fills.numbers.json](tests/data/numbers/groundtruth/numbers_cell_fills.numbers.json)
- [tests/data/numbers/groundtruth/numbers_cell_fills.numbers.md](tests/data/numbers/groundtruth/numbers_cell_fills.numbers.md)
- [tests/data/numbers/groundtruth/numbers_cell_pictures.numbers.json](tests/data/numbers/groundtruth/numbers_cell_pictures.numbers.json)
- [tests/data/numbers/groundtruth/numbers_cell_pictures.numbers.md](tests/data/numbers/groundtruth/numbers_cell_pictures.numbers.md)
- [tests/data/numbers/sources/numbers_cell_fills.numbers](tests/data/numbers/sources/numbers_cell_fills.numbers)
- [tests/data/odf/groundtruth/odf_presentation_01.odp.json](tests/data/odf/groundtruth/odf_presentation_01.odp.json)
- [tests/data/xbrl/groundtruth/grve_10q_htm.xml.json](tests/data/xbrl/groundtruth/grve_10q_htm.xml.json)
- [tests/data/xbrl/groundtruth/mlac-20251231.xml.json](tests/data/xbrl/groundtruth/mlac-20251231.xml.json)
- [tests/test_backend_afp.py](tests/test_backend_afp.py)
- [tests/test_backend_boxnote.py](tests/test_backend_boxnote.py)
- [tests/test_backend_csv.py](tests/test_backend_csv.py)
- [tests/test_backend_docling_json.py](tests/test_backend_docling_json.py)
- [tests/test_backend_ebcdic.py](tests/test_backend_ebcdic.py)
- [tests/test_backend_epub.py](tests/test_backend_epub.py)
- [tests/test_backend_iwork_keynote.py](tests/test_backend_iwork_keynote.py)
- [tests/test_backend_iwork_numbers.py](tests/test_backend_iwork_numbers.py)
- [tests/test_backend_iwork_pages.py](tests/test_backend_iwork_pages.py)
- [tests/test_backend_jats.py](tests/test_backend_jats.py)
- [tests/test_backend_jats_sub_articles.py](tests/test_backend_jats_sub_articles.py)
- [tests/test_backend_mets_gbs.py](tests/test_backend_mets_gbs.py)
- [tests/test_backend_opendocument.py](tests/test_backend_opendocument.py)
- [tests/test_backend_patent_uspto.py](tests/test_backend_patent_uspto.py)
- [tests/test_backend_vtt.py](tests/test_backend_vtt.py)
- [tests/test_backend_xbrl.py](tests/test_backend_xbrl.py)
- [tests/test_image_resource_loader.py](tests/test_image_resource_loader.py)
- [tests/test_latex/test_lists.py](tests/test_latex/test_lists.py)
- [tests/test_latex/test_macros.py](tests/test_latex/test_macros.py)

</details>



This page documents the backend implementations for specialized document formats in Docling, including images, LaTeX, CSV, XML (USPTO, JATS, XBRL), EPUB, audio, BoxNote, WebVTT, METS/GBS, AFP/EBCDIC, iWork, and OpenDocument file formats. These backends handle document types beyond traditional PDFs and Office formats, providing dedicated parsing and conversion for various textual, tabular, and multimedia data structures.

## Overview

Docling provides specialized backends designed for formats requiring dedicated parsing:

- **`ImageDocumentBackend`**: Processes standalone image files (JPEG, PNG, TIFF, BMP, WebP). It extracts page frames eagerly for thread-safe parallel processing and provides a `SegmentedPdfPage` interface for consistent integration with pipelines [docling/backend/image_backend.py:26-140]().

- **`LatexDocumentBackend`**: Parses LaTeX/TeX source using the `pylatexenc` library and a modular mixin architecture, handling macros, environments, custom commands, and TikZ graphics with optional rendering integrations [docling/backend/latex/backend.py:30-180](), [docling/backend/latex/handlers/macros.py:55-186](), [docling/backend/latex/handlers/environments.py:62-190]().

- **`CsvDocumentBackend`**: Interprets CSV files as tabular data, detecting dialects using `csv.Sniffer` and loading the content into `TableData` items; it supports UTF-8 BOM removal and warns on inconsistent row lengths [docling/backend/csv_backend.py:17-178]().

- **`JatsDocumentBackend`**: XML backend for JATS scientific article XML, using secure lxml parsing to avoid XXE attacks, mapping JATS tags to internal formats and performing structured metadata and body traversal [docling/backend/xml/jats_backend.py:14-206]().

- **`PatentUsptoDocumentBackend`**: Parses USPTO XML patent grant and application documents with defusedxml for safe parsing, dispatching to several specialized parsers based on detected DOCTYPE [docling/backend/xml/uspto_backend.py:4-181]().

- **`XBRLDocumentBackend`**: Uses the Arelle library to parse financial XBRL reports, building internal graph data representations of facts, with options to control resource fetching [docling/backend/xml/xbrl_backend.py:1-175]().

- **`EpubDocumentBackend`**: Parses EPUB ebooks, preserving metadata and document structure [docling/backend/epub_backend.py:10-60]().

- **`BoxNoteBackend`**: Converts BoxNote JSON formats into structured documents including texts and pictures [docling/backend/boxnote_backend.py:15-65]().

- **`WebVTTDocumentBackend`**: Processes WebVTT video text tracks to extract caption cues with their timing and formatting as linear text items [docling/backend/webvtt_backend.py:15-194]().

- **`MetsGbsDocumentBackend`**: Parses Google Books METS archives (.tar.gz) containing XML, images, and OCR data, linking page image and OCR information into a paginated backend [docling/backend/mets_gbs_backend.py:58-460]().

- **`EBCDICDocumentBackend`**: Decodes EBCDIC-encoded files to UTF-8 and then wraps the text in a `DoclingDocument` [docling/backend/ebcdic_backend.py:15-76]().

- **OpenDocument (ODT, ODS, ODP) Backends**: Support parsing OpenDocument text, spreadsheet, and presentation documents using the `odfdo` library, extracting text, tables, lists, and images [docling/backend/opendocument_backend.py:1-212]().

- **`PagesDocumentBackend`**: Parses Apple Pages documents by extracting XML and images from the underlying ZIP archive, decoding iWork-specific `index.iwa` files via an `iwa` parser [docling/backend/iwork/pages_backend.py:15-80]().

Sources: [docling/backend/image_backend.py:26-140](), [docling/backend/xml/jats_backend.py:14-206](), [docling/backend/xml/uspto_backend.py:110-154](), [docling/backend/xml/xbrl_backend.py:65-175](), [docling/backend/latex/backend.py:51-158](), [docling/backend/csv_backend.py:17-178](), [docling/backend/boxnote_backend.py:15-65](), [docling/backend/webvtt_backend.py:15-194](), [docling/backend/mets_gbs_backend.py:58-460](), [docling/backend/ebcdic_backend.py:15-76](), [docling/backend/opendocument_backend.py:151-212](), [docling/backend/iwork/pages_backend.py:15-80]()

---

## Backend Architecture and Format Routing

The following diagram bridges natural language format routing concepts to concrete backend code entities and methods across Docling's codebase.

### Specialized Format Routing to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Img["Image Files"]
        Csv["CSV Data"]
        Jats["JATS XML Articles"]
        Odt["OpenDocument Text"]
        Latex["LaTeX Source"]
    end
    
    subgraph "CodeEntitySpace"
        ImgClass["ImageDocumentBackend<br/>docling.backend.image_backend"]
        CsvClass["CsvDocumentBackend<br/>docling.backend.csv_backend.CsvDocumentBackend"]
        JatsClass["JatsDocumentBackend<br/>docling.backend.xml.jats_backend.JatsDocumentBackend"]
        OdtClass["OdtDocumentBackend<br/>docling.backend.opendocument_backend.OdtDocumentBackend"]
        LatexClass["LatexDocumentBackend<br/>docling.backend.latex.backend.LatexDocumentBackend"]
    end

    Img --> ImgClass
    Csv --> CsvClass
    Jats --> JatsClass
    Odt --> OdtClass
    Latex --> LatexClass
```

Sources: [docling/backend/image_backend.py:26-140](), [docling/backend/csv_backend.py:51-95](), [docling/backend/xml/jats_backend.py:176-202](), [docling/backend/opendocument_backend.py:1-212](), [docling/backend/latex/backend.py:30-180]()

---

## ImageDocumentBackend

### Implementation Details

The `ImageDocumentBackend` supports commonly-used raster image formats including JPEG, PNG, TIFF, BMP, and WebP by:

- Loading all image frames eagerly at backend initialization to allow multithread-safe page extraction, suitable for multi-frame formats like TIFF and WebP animated images [docling/backend/image_backend.py:127-176]().

- Wrapping each image frame as a page via an internal `_ImagePageBackend` implementing the `SegmentedPdfPage` interface (compatible with pipeline expectations), providing access to page size and bitmap rectangles consistent with image dimensions [docling/backend/image_backend.py:43-72]().

- Treating the entire image page as a single bitmap rectangle; since the source is image-only, no text extraction occurs here (text is produced via subsequent OCR stages in pipelines) [docling/backend/image_backend.py:78-91]().

- Returning empty iterators for text content and text cells because no embedded text is available, deferring textual recognition to OCR stages later [docling/backend/image_backend.py:92-115]().

### Data Flow and Processing

```mermaid
flowchart LR
    ImgInput["Image file (jpg, png, tiff, webp)"]
    ImgLoader["ImageDocumentBackend.__init__ (load frames)"]
    Frame[/"Frames (PIL Images)"/]
    PageBackend["_ImagePageBackend (SegmentedPdfPage)"]
    Pipeline["StandardPdfPipeline"]
    OCRStage["OCR Stage"]
    DoclingDoc["DoclingDocument (with Image pages)"]
    
    ImgInput --> ImgLoader --> Frame --> PageBackend --> Pipeline --> OCRStage --> DoclingDoc
```

Sources: [docling/backend/image_backend.py:26-140](), [docling/backend/image_backend.py:155-176]()

---

## XML Backends: JATS, USPTO, XBRL

### JatsDocumentBackend

- Designed to parse JATS XML documents widely used for scientific articles at repositories like PubMed Central and Springer Nature [docling/backend/xml/jats_backend.py:4-21]().

- Implements secure XML parsing using `lxml.etree.XMLParser` with configuration to disable external entity resolution and network access, mitigating XML External Entity (XXE) and XML bomb attacks [docling/backend/xml/jats_backend.py:9-21]().

- Uses BeautifulSoup for HTML/XML tree traversal and applies mappings of common XML tags (e.g., `<bold>`, `<italic>`, `<strike>`) to internal `Formatting` attributes within Docling's `DoclingDocument` model [docling/backend/xml/jats_backend.py:75-110]().

- Extracts structured article components such as abstracts, author lists, citations, and tables, creating richly annotated Docling documents.

### PatentUsptoDocumentBackend

- Supports USC Patent Office XML formats for both patent grants and applications since 1976 and 2001 respectively [docling/backend/xml/uspto_backend.py:4-8]().

- Configured using `defusedxml.sax.make_parser()` with disabled external entity resolution to prevent XXE attacks, while allowing the necessary DTD declarations needed for USPTO document structure [docling/backend/xml/uspto_backend.py:10-39]().

- Selects subparsers dynamically based on the document DOCTYPE line (e.g., `us-patent-application-v4`, `us-grant-025`) to handle diverse XML versions [docling/backend/xml/uspto_backend.py:137-177]().

- Extracts full text and table content from patents, converting them into Docling's textual and tabular items for downstream processing.

### XBRLDocumentBackend

- Leverages the Arelle XBRL processor to parse financial report XML standards [docling/backend/xml/xbrl_backend.py:4-10]().

- Loads and converts XBRL facts and linkbases into `GraphData` representations with `GraphCell` and `GraphLink` entity types to capture data and relationships in the report [docling/backend/xml/xbrl_backend.py:32-41]().

- Offers backend options to enable or disable local and remote resource fetching to control network activity and increase security/fail-safety [docling/backend/xml/xbrl_backend.py:109-121]().

Sources: [docling/backend/xml/jats_backend.py:14-206](), [docling/backend/xml/uspto_backend.py:4-181](), [docling/backend/xml/xbrl_backend.py:1-175]()

---

## CSV Backend

The `CsvDocumentBackend` parses traditional CSV files and converts them into Docling tables by:

- Using the `csv.Sniffer` utility to detect delimiter characters (comma, semicolon, tab, pipe, colon) from the data's first line or a larger sample if necessary. If detection fails, it defaults to comma [docling/backend/csv_backend.py:23-49]().

- Decoding input streams with UTF-8 and removing byte-order marks that commonly corrupt header text on some exports [docling/backend/csv_backend.py:64-76]().

- Reading the CSV rows through the Python `csv.reader`, converting all non-empty rows and storing them as rows of strings [docling/backend/csv_backend.py:137-152]().

- Warning about inconsistent row lengths indicating possible malformed or corrupted CSVs [docling/backend/csv_backend.py:169-178]().

- Packaging the CSV content into a `DoclingDocument` with a single table represented by `TableData` and `TableCell` objects, preserving the header row [docling/backend/csv_backend.py:156-178]().

### Data Flow

```mermaid
flowchart TD
    CsvFile["CSV File"]
    Decode["decode_text and StringIO"]
    Sniffer["csv.Sniffer (detect dialect)"]
    Reader["csv.reader (parse rows and cells)"]
    DocConstructor["Build DoclingDocument with TableData"]
    
    CsvFile --> Decode --> Sniffer --> Reader --> DocConstructor
```

Sources: [docling/backend/csv_backend.py:17-178]()

---

## LaTeX Backend

The `LatexDocumentBackend` handles LaTeX and TeX source documents by:

- Parsing LaTeX source text into abstract syntax trees using `pylatexenc`'s `LatexWalker` [docling/backend/latex/backend.py:51-162]().

- Applying modular mixin classes such as `MacroHandlerMixin` to detect standard, legacy, and custom macros and process inline formatting (bold, italic, underline, etc.) [docling/backend/latex/handlers/macros.py:55-186]().

- Using `EnvironmentHandlerMixin` for parsing environments like equations, verbatim sections, lists, tables, and TikZ drawings [docling/backend/latex/handlers/environments.py:62-190]().

- Extracting preamble metadata such as document title and author macros during parsing to include in the resulting Docling document.

- Converting content into rich Docling data models for text, formulas, images, and tables, supporting subsequent pipeline stages.

### Architecture Diagram

```mermaid
graph LR
    subgraph "LatexDocumentBackend"
        Parse["pylatexenc LatexWalker.get_latex_nodes"]
        MacroExtract["_extract_custom_macros (MacroHandlerMixin)"]
        NodeProcess["_process_nodes"]
        MacroHandler["MacroHandlerMixin (macros)"]
        EnvHandler["EnvironmentHandlerMixin (environments)"]
        TextHelper["TextHelperMixin"]
        DocUpdate["Update DoclingDocument"]
    end
    
    Parse --> MacroExtract --> NodeProcess
    NodeProcess --> MacroHandler
    NodeProcess --> EnvHandler
    NodeProcess --> TextHelper
    MacroHandler -.-> DocUpdate
    EnvHandler -.-> DocUpdate
    TextHelper -.-> DocUpdate
```

Sources: [docling/backend/latex/backend.py:51-162](), [docling/backend/latex/handlers/macros.py:55-186](), [docling/backend/latex/handlers/environments.py:62-190](), [docling/backend/latex/utils/text.py:39-196]()

---

## WebVTT Backend

The `WebVTTDocumentBackend` processes WebVTT files—text tracks for video captions—by:

- Loading and verifying the UTF-8 WebVTT header signature.

- Parsing individual cues with start and end timestamps, converting cues into sequential `TextItem`s within a `DoclingDocument` [docling/backend/webvtt_backend.py:15-91]().

- Preserving inline styles such as bold, italic, underline, voice annotations, and stripping unsupported or malformed tags [docling/backend/webvtt_backend.py:125-165]().

- Storing timing metadata as `TrackSource` to allow alignment with video playback.

Sources: [docling/backend/webvtt_backend.py:1-194]()

---

## METS/GBS Backend

The `MetsGbsDocumentBackend` handles Google Books METS archives encapsulated in `.tar.gz` files containing:

- A `METS.xml` file describing the metadata and structure.

- Image files representing scanned pages (`_FileInfo` structures) and OCR data files containing recognized text.

- The backend initializes by extracting archive contents to memory and indexing files.

- Each page is represented by a `MetsGbsPageBackend` that combines the image and OCR content via a `SegmentedPdfPage` interface compatible with Docling's pipeline expectations [docling/backend/mets_gbs_backend.py:58-73]().

- Text cells with bounding boxes and confidence scores are parsed from OCR XML to reconstruct text with spatial awareness [docling/backend/mets_gbs_backend.py:290-300]().

- Page images can be cropped or scaled before being passed down the pipeline [docling/backend/mets_gbs_backend.py:153-176]().

Sources: [docling/backend/mets_gbs_backend.py:58-460]()

---

## EBCDIC Backend

The `EBCDICDocumentBackend` manages legacy text files encoded in EBCDIC by:

- Decoding input streams using EBCDIC codecs to UTF-8 via a custom `ebcdic_decode` function [docling/backend/ebcdic_backend.py:15-76]().

- Wrapping the decoded text in a simple `DoclingDocument` without further content structure analysis.

- Providing minimal conversion support since this backend focuses on character set transformation rather than complex document structure [docling/backend/ebcdic_backend.py:15-76]().

Sources: [docling/backend/ebcdic_backend.py:15-76]()

---

## iWork Backends (Apple Pages)

The `PagesDocumentBackend` handles Apple Pages documents (`.pages` format), which are ZIP-based archives with a complex internal structure:

- Extracts and parses an internal `index.xml` for document structure and layout [docling/backend/iwork/pages_backend.py:15-80]().

- Uses the `iwa` Python module to parse binary `index.iwa` files containing the object model of the document [docling/backend/iwork/pages_backend.py:15-80](), [docling/backend/iwork/iwa.py:15-32]().

- Translates Pages internal elements like paragraphs, lists, images, and shape data into Docling's unified document model.

- Extracts images using an image resource loader that handles embedded asset retrieving, caching, and decoding [docling/backend/iwork/pages_backend.py:15-80]().

Sources: [docling/backend/iwork/pages_backend.py:15-80](), [docling/backend/iwork/iwa.py:15-32]()

---

## OpenDocument Backends (ODT, ODS, ODP)

The OpenDocument Format backends leverage the `odfdo` library to parse ODF documents [docling/backend/opendocument_backend.py:4-7]().

- A shared loading helper `_load_odf_document` handles loading, validation, and resource fetching options, verifying the expected ODF type such as text, spreadsheet, or presentation [docling/backend/opendocument_backend.py:190-202]().

- `OdtDocumentBackend` parses OpenDocument Text (ODT) documents, extracting headers, paragraphs, footnotes, lists, tables, images, and sections into corresponding Docling items and groups [docling/backend/opendocument_backend.py:1-212]().

- `OdsDocumentBackend` processes spreadsheets, deriving sheet and cell data into tabular structures; it supports pagination by sheet [docling/backend/opendocument_backend.py:67-170]().

- `OdpDocumentBackend` parses presentation files, extracting slides as pages with text frames and embedded images, also supporting pagination [docling/backend/opendocument_backend.py:1-212]().

- Chart types embedded in these documents are detected and translated into classification labels (`_ODF_CHART_CLASS_TO_PICTURE_CLASSIFICATION`) to enable chart enrichment downstream [docling/backend/opendocument_backend.py:98-104]().

- Rich text styling preservation is currently limited and marked for future improvement [docling/backend/opendocument_backend.py:13-17]().

### OpenDocument Execution Flow

The following diagram details the ODF loading and class execution flow:

```mermaid
graph TD
    Input["BytesIO or Path"] --> LoadFn["_load_odf_document"]
    LoadFn --> OdfDoc["OdfDocument (odfdo)"]
    OdfDoc --> BackendSelect{"Document Type?"}
    BackendSelect -- "Text" --> Odt["OdtDocumentBackend"]
    BackendSelect -- "Spreadsheet" --> Ods["OdsDocumentBackend"]
    BackendSelect -- "Presentation" --> Odp["OdpDocumentBackend"]
    Odt --> DoclingDoc["DoclingDocument"]
    Ods --> DoclingDoc
    Odp --> DoclingDoc
```

Sources: [docling/backend/opendocument_backend.py:1-212](), [tests/test_backend_opendocument.py:1-50]()

---

Sources:  
[docling/backend/image_backend.py:26-140]()  
[docling/backend/latex/backend.py:51-162]()  
[docling/backend/latex/handlers/macros.py:55-186]()  
[docling/backend/latex/handlers/environments.py:62-190]()  
[docling/backend/csv_backend.py:17-178]()  
[docling/backend/xml/jats_backend.py:14-206]()  
[docling/backend/xml/uspto_backend.py:4-181]()  
[docling/backend/xml/xbrl_backend.py:1-175]()  
[docling/backend/epub_backend.py:10-60]()  
[docling/backend/boxnote_backend.py:15-65]()  
[docling/backend/webvtt_backend.py:1-194]()  
[docling/backend/mets_gbs_backend.py:58-460]()  
[docling/backend/ebcdic_backend.py:15-76]()  
[docling/backend/opendocument_backend.py:1-212]()  
[docling/backend/iwork/pages_backend.py:15-80]()  
[docling/backend/iwork/iwa.py:15-32]()

---

# Page: AI and ML Models

# AI and ML Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/image_classification_engine_options.py](docling/datamodel/image_classification_engine_options.py)
- [docling/datamodel/object_detection_engine_options.py](docling/datamodel/object_detection_engine_options.py)
- [docling/experimental/models/table_crops_layout_model.py](docling/experimental/models/table_crops_layout_model.py)
- [docling/models/inference_engines/common/kserve_v2_types.py](docling/models/inference_engines/common/kserve_v2_types.py)
- [docling/models/inference_engines/image_classification/onnxruntime_engine.py](docling/models/inference_engines/image_classification/onnxruntime_engine.py)
- [docling/models/inference_engines/image_classification/transformers_engine.py](docling/models/inference_engines/image_classification/transformers_engine.py)
- [docling/models/inference_engines/object_detection/__init__.py](docling/models/inference_engines/object_detection/__init__.py)
- [docling/models/inference_engines/object_detection/base.py](docling/models/inference_engines/object_detection/base.py)
- [docling/models/inference_engines/object_detection/factory.py](docling/models/inference_engines/object_detection/factory.py)
- [docling/models/inference_engines/object_detection/hf_base.py](docling/models/inference_engines/object_detection/hf_base.py)
- [docling/models/inference_engines/object_detection/onnxruntime_engine.py](docling/models/inference_engines/object_detection/onnxruntime_engine.py)
- [docling/models/inference_engines/object_detection/transformers_engine.py](docling/models/inference_engines/object_detection/transformers_engine.py)
- [docling/models/inference_engines/vlm/base.py](docling/models/inference_engines/vlm/base.py)
- [docling/models/plugins/defaults.py](docling/models/plugins/defaults.py)
- [docling/models/stages/layout/layout_model.py](docling/models/stages/layout/layout_model.py)
- [docling/models/stages/layout/layout_object_detection_model.py](docling/models/stages/layout/layout_object_detection_model.py)

</details>



This page provides a high-level overview of the AI and ML model ecosystem within Docling. It describes the major categories of models used to process documents—including OCR, layout detection, table structure recognition, vision-language models (VLMs), enrichment, and ASR—and explains their roles, interactions, and runtime architecture. Detailed technical aspects and model-specific configurations are covered in the linked child pages.

---

## Overview

Docling's AI/ML ecosystem is designed around modular, stage-based processing. Each document processing stage is backed by specialized models and inference engines that transform raw document data into unified, structured representations for downstream AI workflows.

Models are configured via hierarchical configuration options, including `PipelineOptions`, stage-specific model presets, and `AcceleratorOptions` that manage device and performance settings [docling/datamodel/pipeline_options.py:59-75](). This flexibility supports multiple model families and inference engines per stage, facilitating best-fit deployment on diverse hardware.

### High-Level Configuration to Model Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Configuration)"
        DC["DocumentConverter"]
        DC --> PO["PipelineOptions"]
        PO --> AO["AcceleratorOptions"]
        PO --> MOpts["Model-Specific Options"]
    end

    subgraph "Code Entity Space (Models and Engines)"
        OCRM["BaseOcrModel\n(e.g. OcrAutoModel)"]
        LAYOUTM["LayoutObjectDetectionModel"]
        TABLEM["BaseTableStructureModel\n(e.g. GraniteVisionTableStructureModel)"]
        VLMM["BaseVlmModel\n(e.g. VlmConvertModel)"]
        ENRICHM["BaseItemAndImageEnrichmentModel"]
        ASRM["BaseAsrModel"]

        OCRM --> OCREng["Ocr Engines:\nTesseract, EasyOCR, RapidOCR, ..."]
        LAYOUTM --> ObjectDetEng["Object Detection Engines:\nTransformers, ONNX, KServe"]
        TABLEM --> TableFormer["TableFormer Models\nGraniteVision VLM"]
        VLMM --> VLMEng["VLM Engines:\nInline (Transformers, MLX, vLLM)\nAPI-based (Ollama, LM Studio)"]
        ENRICHM --> EnrichModels["Image Captioning, Chart Extraction,\nCode & Formula Detection"]
        ASRM --> WhisperEng["Whisper-based ASR Engines"]
    end

    MOpts -- "Configures" --> OCRM
    MOpts -- "Configures" --> LAYOUTM
    MOpts -- "Configures" --> TABLEM
    MOpts -- "Configures" --> VLMM
    MOpts -- "Configures" --> ENRICHM
    MOpts -- "Configures" --> ASRM
```

This diagram associates configuration concepts common to users and integrators (`DocumentConverter`, `PipelineOptions`, `AcceleratorOptions`) with the precise code entities implementing model runtimes. Stage models and inference engines encapsulate specific tasks like OCR or layout detection under the hood.

Sources: [docling/datamodel/pipeline_options.py:59-75](), [docling/models/plugins/defaults.py:1-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53]()

---

## Hardware Acceleration and Inference Engines

Docling meticulously manages hardware acceleration and inference runtimes via `AcceleratorOptions`, enabling efficient use of CPU, GPU (CUDA), Apple MPS, and other devices. Accelerator options influence device selection, numerical precision, and threading to optimize throughput [docling/datamodel/accelerator_options.py:13-111]().

Inference engines encapsulate backend-specific implementations for models:
- **Object Detection Engines** support `TransformersObjectDetectionEngine` and `OnnxRuntimeObjectDetectionEngine` runtimes and remote serving via KServe v2 APIs [docling/datamodel/object_detection_engine_options.py:17-76]().
- **Image Classification Engines** use Transformers and ONNX implementations with device-aware optimizations [docling/datamodel/image_classification_engine_options.py:1-74]().
- **VLM Inference Engines** include local inline engines (`transformers`, `mlx`, `vllm`) and remote API engines (`api`, `api_ollama`, `api_lmstudio`, `api_openai`) [docling/models/inference_engines/vlm/base.py:32-48]().

### Inference Engine to Options Relationship

```mermaid
graph LR
    subgraph "Object Detection Engines"
        TR["TransformersObjectDetectionEngine"]
        ORT["OnnxRuntimeObjectDetectionEngine"]
        KSERVE["ApiKserveV2ObjectDetectionEngine"]
    end

    subgraph "Options"
        TROPT["TransformersObjectDetectionEngineOptions"]
        ORTOPT["OnnxRuntimeObjectDetectionEngineOptions"]
        KSOPT["ApiKserveV2ObjectDetectionEngineOptions"]
    end

    TROPT --> TR
    ORTOPT --> ORT
    KSOPT --> KSERVE
```

Sources: [docling/datamodel/accelerator_options.py:13-111](), [docling/datamodel/object_detection_engine_options.py:17-76](), [docling/datamodel/image_classification_engine_options.py:1-74](), [docling/models/inference_engines/vlm/base.py:32-48]()

---

## OCR Models (4.1)

OCR models extract textual content from images and scanned pages. Docling supports multiple OCR engines integrated via a plugin architecture allowing flexible selection and fallbacks:
- Supported engines include Tesseract, EasyOCR, RapidOCR, macOS Vision OCR, NemotronOCR, and KServe v2 OCR [docling/models/plugins/defaults.py:5-26]().
- Auto-selection via `OcrAutoModel` dynamically chooses the best available engine based on the environment.

For details, see [OCR Models](#4.1).

Sources: [docling/models/plugins/defaults.py:5-26]()

---

## Layout and Table Structure Models (4.2)

Layout detection models localize and classify document regions such as paragraphs, headings, tables, and images.
- The primary layout detection stage is backed by `LayoutObjectDetectionModel`, utilizing object detection inference engines [docling/models/stages/layout/layout_object_detection_model.py:33-53]().
- Table structure models reconstruct logical table grid structures, including `TableStructureModel`, `TableStructureModelV2`, and `GraniteVisionTableStructureModel` [docling/models/plugins/defaults.py:67-84]().

For details, see [Layout and Table Structure Models](#4.2).

Sources: [docling/models/plugins/defaults.py:49-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53]()

---

## Vision Language Models (4.3)

Vision Language Models (VLMs) process page images to produce semantically rich structured text or markup outputs that go beyond standard OCR capabilities.
- Supports both inline execution engines (Transformers, MLX, vLLM) and API-based remote engines [docling/models/inference_engines/vlm/base.py:32-67]().
- Models are configured via stage specifications and pipeline options for document understanding tasks.

For details, see [Vision Language Models](#4.3).

Sources: [docling/models/inference_engines/vlm/base.py:32-67]()

---

## Enrichment Models (4.4)

Enrichment models add metadata annotations beyond raw text extraction:
- Picture classification, picture description, chart extraction, and code/formula detection [docling/models/plugins/defaults.py:29-46]().
- These models operate during pipeline enrichment phases after base text and layout extraction.

For details, see [Enrichment Models](#4.4).

Sources: [docling/models/plugins/defaults.py:29-46]()

---

## ASR Models (4.5)

Docling supports Automatic Speech Recognition (ASR) to transcribe speech content from audio and video documents using Whisper-based implementations.

For details, see [ASR Models](#4.5).

Sources: [docling/models/plugins/defaults.py:1-84]()

---

## Summary Table of Core Model Families

| Stage               | Model Family                        | Notable Models / Implementations                        |
|---------------------|-----------------------------------|---------------------------------------------------------|
| OCR                 | Multiple OCR Engines               | `OcrAutoModel`, Tesseract, EasyOCR, RapidOCR, NemotronOCR, KServe OCR [docling/models/plugins/defaults.py:5-26]() |
| Layout Detection     | RT-DETR Object Detection           | `LayoutObjectDetectionModel` [docling/models/stages/layout/layout_object_detection_model.py:33-53]() |
| Table Structure      | TableFormer & Granite Vision VLM  | `TableStructureModelV2`, `GraniteVisionTableStructureModel` [docling/models/plugins/defaults.py:67-84]() |
| Vision Language Model| VLM Inline & API Engines           | `BaseVlmEngine` subclasses [docling/models/inference_engines/vlm/base.py:32-67]() |
| Enrichment           | Picture Classification, Captioning | Picture description and classification engines [docling/models/plugins/defaults.py:29-46]() |
| ASR                 | Whisper-based                     | Audio and video transcription models |

Sources: [docling/models/plugins/defaults.py:5-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/models/inference_engines/vlm/base.py:32-67]()

---

## Cross-References between Natural Language Models and Code Entities

### Layout Detection Model and Engine Mapping

```mermaid
graph LR
    LayoutModel["LayoutObjectDetectionModel\n(docling/models/stages/layout/layout_object_detection_model.py)"]
    InferenceEngine["BaseObjectDetectionEngine (Transformers, ONNX, KServe)"]
    Options["LayoutObjectDetectionOptions\n(docling/datamodel/pipeline_options.py)"]

    PipelineOptions["PipelineOptions"]
    PipelineOptions --> Options
    Options --> LayoutModel
    LayoutModel --> InferenceEngine
```

This diagram maps the layout detection model configuration options to the actual model and its inference engines.

Sources: [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/datamodel/pipeline_options.py:59-75]()

---

# End of Section 4 – AI and ML Models

---

# Page: OCR Models

# OCR Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/cli/engine_options.py](docling/cli/engine_options.py)
- [docling/datamodel/accelerator_options.py](docling/datamodel/accelerator_options.py)
- [docling/datamodel/layout_model_specs.py](docling/datamodel/layout_model_specs.py)
- [docling/datamodel/spatial.py](docling/datamodel/spatial.py)
- [docling/exceptions.py](docling/exceptions.py)
- [docling/models/base_ocr_model.py](docling/models/base_ocr_model.py)
- [docling/models/stages/ocr/auto_ocr_model.py](docling/models/stages/ocr/auto_ocr_model.py)
- [docling/models/stages/ocr/easyocr_model.py](docling/models/stages/ocr/easyocr_model.py)
- [docling/models/stages/ocr/nemotron_ocr_model.py](docling/models/stages/ocr/nemotron_ocr_model.py)
- [docling/models/stages/ocr/ocr_mac_model.py](docling/models/stages/ocr/ocr_mac_model.py)
- [docling/models/stages/ocr/rapid_ocr_model.py](docling/models/stages/ocr/rapid_ocr_model.py)
- [docling/models/stages/ocr/tesseract_ocr_cli_model.py](docling/models/stages/ocr/tesseract_ocr_cli_model.py)
- [docling/models/stages/ocr/tesseract_ocr_model.py](docling/models/stages/ocr/tesseract_ocr_model.py)
- [docling/models/stages/table_structure/table_structure_model.py](docling/models/stages/table_structure/table_structure_model.py)
- [docling/models/stages/table_structure/table_structure_model_v2.py](docling/models/stages/table_structure/table_structure_model_v2.py)
- [docling/utils/accelerator_utils.py](docling/utils/accelerator_utils.py)
- [docling/utils/profiling.py](docling/utils/profiling.py)
- [docs/concepts/OCR.md](docs/concepts/OCR.md)
- [tests/data/ocr/sources/rotated_180_dense_text.png](tests/data/ocr/sources/rotated_180_dense_text.png)
- [tests/data/ocr/sources/rotated_270_dense_text.png](tests/data/ocr/sources/rotated_270_dense_text.png)
- [tests/data/ocr/sources/rotated_90_dense_text.png](tests/data/ocr/sources/rotated_90_dense_text.png)
- [tests/test_document_converter_import_without_convert_core.py](tests/test_document_converter_import_without_convert_core.py)
- [tests/test_e2e_rotated_ocr.py](tests/test_e2e_rotated_ocr.py)
- [tests/test_easyocr_lang.py](tests/test_easyocr_lang.py)
- [tests/test_kserve_v2_ocr_remote_gate.py](tests/test_kserve_v2_ocr_remote_gate.py)
- [tests/test_ocr_engine_language_mapping.py](tests/test_ocr_engine_language_mapping.py)
- [tests/test_ocr_rects_dedup.py](tests/test_ocr_rects_dedup.py)
- [tests/test_rapid_ocr_lang.py](tests/test_rapid_ocr_lang.py)
- [tests/test_rapid_ocr_model.py](tests/test_rapid_ocr_model.py)
- [tests/test_table_structure_model_v2.py](tests/test_table_structure_model_v2.py)
- [tests/test_tesseract_ocr_cli_lang.py](tests/test_tesseract_ocr_cli_lang.py)
- [tests/test_tesseract_ocr_cli_model.py](tests/test_tesseract_ocr_cli_model.py)
- [tests/test_tesseract_ocr_model.py](tests/test_tesseract_ocr_model.py)

</details>



## Purpose and Scope

This page documents the OCR (Optical Character Recognition) engine support in Docling. OCR models extract textual content from scanned images or image-only PDFs that lack programmatic text streams. They act as core components primarily within the `StandardPdfPipeline` to augment text extraction by recognizing text in rasterized page areas.

Docling provides a modular and extensible OCR backend infrastructure, supporting multiple engines including RapidOCR, EasyOCR, Tesseract, OCRMac, NemotronOCR, and remote KServe OCR servers.

**Sources:** [docling/models/base_ocr_model.py:1-191](), [docling/models/stages/ocr/rapid_ocr_model.py:1-186]()

---

## OCR Engine Architecture & Configuration Mapping

Docling uses an abstract base class `BaseOcrModel` [docling/models/base_ocr_model.py:142-191]() to define common OCR behavior, which concrete model wrappers inherit. Users configure OCR engines via typed options classes (`OcrOptions` subclasses) [docling/datamodel/pipeline_options.py]() that map to specific engine implementations.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigName["User Pipeline Options & CLI"]
    end

    subgraph "CodeEntitySpace"
        OcrOptions["OcrOptions (Base)"]
        TessOpt["TesseractCliOcrOptions"]
        EasyOpt["EasyOcrOptions"]
        RapidOpt["RapidOcrOptions"]
        MacOpt["OcrMacOptions"]
        NemotronOpt["NemotronOcrOptions"]
        
        TessModel["TesseractOcrCliModel<br/>[docling/models/stages/ocr/tesseract_ocr_cli_model.py]()"]
        EasyModel["EasyOcrModel<br/>[docling/models/stages/ocr/easyocr_model.py]()"]
        RapidModel["RapidOcrModel<br/>[docling/models/stages/ocr/rapid_ocr_model.py]()"]
        MacModel["OcrMacModel<br/>[docling/models/stages/ocr/ocr_mac_model.py]()"]
        NemotronModel["NemotronOcrModel<br/>[docling/models/stages/ocr/nemotron_ocr_model.py]()"]
    end

    ConfigName --> OcrOptions
    OcrOptions --> TessOpt
    OcrOptions --> EasyOpt
    OcrOptions --> RapidOpt
    OcrOptions --> MacOpt
    OcrOptions --> NemotronOpt

    TessOpt --> TessModel
    EasyOpt --> EasyModel
    RapidOpt --> RapidModel
    MacOpt --> MacModel
    NemotronOpt --> NemotronModel
```

**Sources:** [docling/models/base_ocr_model.py:142-191](), [docling/models/stages/ocr/rapid_ocr_model.py:1-186](), [docling/models/stages/ocr/easyocr_model.py:1-165]()

---

## Available OCR Engines

### RapidOCR
- **Class:** `RapidOcrModel` [docling/models/stages/ocr/rapid_ocr_model.py:50]()
- **Description:** Wraps the RapidOCR engine, supporting multiple inference backends: `onnxruntime`, `torch`, `paddle`, and `openvino`.
- **Language Support:** Maps BCP-47 tags to PP-OCR language codes across PP-OCRv4, v5, and v6 backbones [docling/models/stages/ocr/rapid_ocr_model.py:65-85]().
- **GPU Support:** Supports CUDA device acceleration via engine configuration keys [tests/test_rapid_ocr_model.py:79-96]().

### EasyOCR
- **Class:** `EasyOcrModel` [docling/models/stages/ocr/easyocr_model.py:157]()
- **Description:** Wraps the EasyOCR library using PyTorch.
- **Language Support:** Translates BCP-47 tags into EasyOCR native language codes [docling/models/stages/ocr/easyocr_model.py:113-141]().
- **GPU Support:** Automatically detects CUDA or Apple MPS devices [docling/models/stages/ocr/easyocr_model.py]() via `decide_device()` [docling/utils/accelerator_utils.py:13-137]().

### Tesseract OCR
- **Classes:** `TesseractOcrCliModel` [docling/models/stages/ocr/tesseract_ocr_cli_model.py:50]() and `TesseractOcrModel`
- **Description:** Invokes Tesseract via CLI subprocess or Python wrappers (`pytesseract`).
- **Features:** Supports orientation and script detection (OSD) and secure command/path sanitization [docling/models/stages/ocr/tesseract_ocr_cli_model.py:130-162]().

### OCRMac
- **Class:** `OcrMacModel` [docling/models/stages/ocr/ocr_mac_model.py:59]()
- **Description:** Wraps macOS Vision OCR APIs. Only available on macOS (`sys.platform == "darwin"`) [docling/models/stages/ocr/ocr_mac_model.py:83]().
- **Language Support:** Dynamically queries Vision recognition languages for `fast` or `accurate` levels [docling/models/stages/ocr/ocr_mac_model.py:33-56]().

### Nemotron OCR
- **Class:** `NemotronOcrModel` [docling/models/stages/ocr/nemotron_ocr_model.py:125]()
- **Description:** Wraps NVIDIA's `nemotron-ocr-v2` model [docling/models/stages/ocr/nemotron_ocr_model.py:41](). Requires Linux x86_64 with CUDA support [docling/models/stages/ocr/nemotron_ocr_model.py:157-160]().

### KServe v2 OCR
- **Class:** `KserveV2OcrModel`
- **Description:** Implements remote inference OCR via the KServe v2 protocol supporting gRPC and HTTP transports.

**Sources:** [docling/models/stages/ocr/rapid_ocr_model.py:50-186](), [docling/models/stages/ocr/easyocr_model.py:113-165](), [docling/models/stages/ocr/tesseract_ocr_cli_model.py:50-162](), [docling/models/stages/ocr/ocr_mac_model.py:33-90](), [docling/models/stages/ocr/nemotron_ocr_model.py:41-160]()

---

## OCR Pipeline Logic and Data Flow

The OCR stage uses bitmap coverage heuristics and spatial indexing to prevent duplicate text extraction between programmatic text and OCR text.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["User Conversion Request"]
    end

    subgraph "CodeEntitySpace"
        BaseModel["BaseOcrModel<br/>[docling/models/base_ocr_model.py:142]()"]
        GetRects["get_ocr_rects()<br/>[docling/models/base_ocr_model.py]()"]
        BackendImage["page._backend.get_page_image()<br/>[docling/models/base_ocr_model.py]()"]
        FilterCells["_filter_ocr_cells()<br/>[docling/models/base_ocr_model.py]()"]
        SpatialIndex["BoundingBoxSpatialIndex<br/>[docling/datamodel/spatial.py]()"]
        PageCells["page.parsed_page.textline_cells"]
    end

    UserRequest --> BaseModel
    BaseModel --> GetRects
    GetRects --> BackendImage
    BackendImage --> FilterCells
    FilterCells --> SpatialIndex
    SpatialIndex --> PageCells
```

**Sources:** [docling/models/base_ocr_model.py:121-191](), [docling/datamodel/spatial.py]()

---

## Language Selection and Canonicalization

Docling unifies language selection across engines using `OcrLanguageResolver` and BCP-47 language tags prefixed with `iso:` (e.g., `iso:de`, `iso:zh-Hant`) or engine-native codes (e.g., `deu`, `ch`) [docs/concepts/OCR.md:16-35](). Unsupported languages raise `OcrLanguageNotSupportedError` [docling/exceptions.py:36-68]().

| Engine | Native Code Example | BCP-47 Tag Example (`iso:`) |
|---|---|---|
| RapidOCR | `ch`, `eslav` | `iso:zh-Hans`, `iso:ru` |
| EasyOCR | `ch_sim`, `rs_latin` | `iso:zh-Hans`, `iso:sr-Latn` |
| Tesseract | `eng`, `chi_sim` | `iso:en`, `iso:zh-Hans` |
| OCRMac | `en-US`, `zh-Hans` | `iso:en-US`, `iso:zh-Hans` |
| NemotronOCR | `english`, `multilingual` | `iso:en-Latn`, `iso:zh-Hans` |

**Sources:** [docs/concepts/OCR.md:16-111](), [docling/exceptions.py:36-68]()

---

## Hardware Acceleration and GPU Support

Hardware acceleration is governed by `decide_device()` [docling/utils/accelerator_utils.py:13-137](), which resolves requested devices (`auto`, `cpu`, `cuda:N`, `mps`, `xpu`) against system availability.

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.pipeline_options import PdfPipelineOptions, RapidOcrOptions

pipeline_options = PdfPipelineOptions(
    accelerator_options=AcceleratorOptions(
        device=AcceleratorDevice.CUDA,
    ),
    ocr_options=RapidOcrOptions(
        backend="onnxruntime",
        lang=["iso:en"],
    ),
)
```

**Sources:** [docling/utils/accelerator_utils.py:13-137](), [docling/datamodel/accelerator_options.py]()

---

## Key Classes and Functions Reference

| Class / Function | Role | Location |
|---|---|---|
| `BaseOcrModel` | Abstract base class providing common OCR pipeline hooks | `docling/models/base_ocr_model.py` [docling/models/base_ocr_model.py:142]() |
| `RapidOcrModel` | RapidOCR multi-backend model wrapper | `docling/models/stages/ocr/rapid_ocr_model.py` [docling/models/stages/ocr/rapid_ocr_model.py:50]() |
| `EasyOcrModel` | EasyOCR PyTorch wrapper | `docling/models/stages/ocr/easyocr_model.py` [docling/models/stages/ocr/easyocr_model.py:157]() |
| `TesseractOcrCliModel` | Secure Tesseract CLI invocation | `docling/models/stages/ocr/tesseract_ocr_cli_model.py` [docling/models/stages/ocr/tesseract_ocr_cli_model.py:50]() |
| `OcrMacModel` | macOS Vision framework OCR wrapper | `docling/models/stages/ocr/ocr_mac_model.py` [docling/models/stages/ocr/ocr_mac_model.py:59]() |
| `NemotronOcrModel` | NVIDIA Nemotron OCR wrapper | `docling/models/stages/ocr/nemotron_ocr_model.py` [docling/models/stages/ocr/nemotron_ocr_model.py:125]() |
| `decide_device()` | Accelerator device resolution utility | `docling/utils/accelerator_utils.py` [docling/utils/accelerator_utils.py:13]() |
| `OcrLanguageNotSupportedError` | Exception raised for unhandled languages | `docling/exceptions.py` [docling/exceptions.py:36]() |

**Sources:** [docling/models/base_ocr_model.py:142](), [docling/models/stages/ocr/rapid_ocr_model.py:50](), [docling/models/stages/ocr/easyocr_model.py:157](), [docling/models/stages/ocr/tesseract_ocr_cli_model.py:50](), [docling/models/stages/ocr/ocr_mac_model.py:59](), [docling/models/stages/ocr/nemotron_ocr_model.py:125](), [docling/utils/accelerator_utils.py:13](), [docling/exceptions.py:36]()

---

# Page: Layout and Table Structure Models

# Layout and Table Structure Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.plans/active/mineru2-pro-vlm.md](.plans/active/mineru2-pro-vlm.md)
- [docling/datamodel/extraction_options.py](docling/datamodel/extraction_options.py)
- [docling/datamodel/spatial.py](docling/datamodel/spatial.py)
- [docling/experimental/models/table_crops_layout_model.py](docling/experimental/models/table_crops_layout_model.py)
- [docling/models/base_ocr_model.py](docling/models/base_ocr_model.py)
- [docling/models/extraction/prompt_utils.py](docling/models/extraction/prompt_utils.py)
- [docling/models/inference_engines/image_classification/transformers_engine.py](docling/models/inference_engines/image_classification/transformers_engine.py)
- [docling/models/inference_engines/object_detection/__init__.py](docling/models/inference_engines/object_detection/__init__.py)
- [docling/models/inference_engines/object_detection/base.py](docling/models/inference_engines/object_detection/base.py)
- [docling/models/inference_engines/object_detection/factory.py](docling/models/inference_engines/object_detection/factory.py)
- [docling/models/inference_engines/object_detection/hf_base.py](docling/models/inference_engines/object_detection/hf_base.py)
- [docling/models/inference_engines/object_detection/transformers_engine.py](docling/models/inference_engines/object_detection/transformers_engine.py)
- [docling/models/inference_engines/vlm/base.py](docling/models/inference_engines/vlm/base.py)
- [docling/models/stages/layout/layout_model.py](docling/models/stages/layout/layout_model.py)
- [docling/models/stages/layout/layout_object_detection_model.py](docling/models/stages/layout/layout_object_detection_model.py)
- [docling/models/stages/table_structure/table_structure_model.py](docling/models/stages/table_structure/table_structure_model.py)
- [docling/models/stages/table_structure/table_structure_model_granite_vision.py](docling/models/stages/table_structure/table_structure_model_granite_vision.py)
- [docling/models/stages/table_structure/table_structure_model_v2.py](docling/models/stages/table_structure/table_structure_model_v2.py)
- [docling/utils/granite_vision_utils.py](docling/utils/granite_vision_utils.py)
- [docling/utils/mineru_utils.py](docling/utils/mineru_utils.py)
- [docling/utils/otsl.py](docling/utils/otsl.py)
- [docs/examples/granite_vision_table_structure.py](docs/examples/granite_vision_table_structure.py)
- [tests/test_document_converter_import_without_convert_core.py](tests/test_document_converter_import_without_convert_core.py)
- [tests/test_granite_vision_extraction.py](tests/test_granite_vision_extraction.py)
- [tests/test_mineru2_pro.py](tests/test_mineru2_pro.py)
- [tests/test_ocr_rects_dedup.py](tests/test_ocr_rects_dedup.py)
- [tests/test_otsl_utils.py](tests/test_otsl_utils.py)
- [tests/test_table_structure_granite_vision.py](tests/test_table_structure_granite_vision.py)
- [tests/test_table_structure_model_v2.py](tests/test_table_structure_model_v2.py)

</details>



This page explains the page-level AI models responsible for document layout analysis and table structure recognition in Docling. These models analyze page images to detect document layout elements (such as text blocks, tables, pictures, and section headers) and reconstruct tables into structured data representations.

---

## Overview

Docling integrates multiple families of layout and table structure models as stages within document processing pipelines. They consume page images and produce structured predictions attached to `Page` objects.

**Key points:**

- **Layout detection** relies on `LayoutObjectDetectionModel`, a generic object-detection model wrapper supporting multiple engines such as `TransformersObjectDetectionEngine` [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/models/inference_engines/object_detection/transformers_engine.py:39-44]().

- **Table structure recognition** supports:
  - `TableStructureModelV2` (TableFormerV2): a Transformer-based model producing token sequences in OTSL (Optimized Table Structure Language) plus bounding boxes for table cells [docling/models/stages/table_structure/table_structure_model_v2.py:38-45]().
  - `GraniteVisionTableStructureModel`: a Vision-Language Model using `ibm-granite/granite-vision-4.1-4b` to produce OTSL markup describing tables [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-34]().
  - `TableStructureModel` (legacy TableFormer implementation) [docling/models/stages/table_structure/table_structure_model.py:35-37]().

- **Hardware acceleration** is handled via `AcceleratorOptions`, supporting CPU, CUDA, MPS, and XPU backends [docling/models/inference_engines/object_detection/transformers_engine.py:76-84]().

### Diagram: Model Families and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_LAYOUT["Layout Detection Stage"]
        NL_TABLE["Table Structure Stage"]
    end

    subgraph "CodeEntitySpace"
        LOD["LayoutObjectDetectionModel\n[docling/models/stages/layout/layout_object_detection_model.py]"]
        TOD["TransformersObjectDetectionEngine\n[docling/models/inference_engines/object_detection/transformers_engine.py]"]
        TSV2["TableStructureModelV2\n[docling/models/stages/table_structure/table_structure_model_v2.py]"]
        TSV["GraniteVisionTableStructureModel\n[docling/models/stages/table_structure/table_structure_model_granite_vision.py]"]
        TS["TableStructureModel\n[docling/models/stages/table_structure/table_structure_model.py]"]
    end

    NL_LAYOUT --> LOD
    LOD --> TOD
    NL_TABLE --> TSV2
    NL_TABLE --> TSV
    NL_TABLE --> TS
```

Sources: [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/models/inference_engines/object_detection/transformers_engine.py:39-44](), [docling/models/stages/table_structure/table_structure_model_v2.py:38-45](), [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-34](), [docling/models/stages/table_structure/table_structure_model.py:35-37]()

---

## Layout Detection Models

Docling's layout detection uses generic object detection inference engines encapsulated within `LayoutObjectDetectionModel`.

### 1. LayoutObjectDetectionModel and Engine Integration

`LayoutObjectDetectionModel` initializes an object detection engine via `create_object_detection_engine()` [docling/models/stages/layout/layout_object_detection_model.py:33-53](). It maps string label outputs from the model to `DocItemLabel` enums using `_build_label_map()` [docling/models/stages/layout/layout_object_detection_model.py:58-79]().

During `predict_layout()`, valid page images are batched and passed to the underlying engine [docling/models/stages/layout/layout_object_detection_model.py:84-116](). Bounding boxes are scaled back to page coordinates in `_predictions_to_clusters()` and assigned to `page.predictions.layout` [docling/models/stages/layout/layout_object_detection_model.py:117-142]().

Sources: [docling/models/stages/layout/layout_object_detection_model.py:33-142]()

---

## Table Structure Recognition Models

Docling provides multiple implementations for recognizing table structures from page image crops.

### 1. TableStructureModelV2 (TableFormerV2)

`TableStructureModelV2` is implemented in `docling/models/stages/table_structure/table_structure_model_v2.py` [docling/models/stages/table_structure/table_structure_model_v2.py:38-40](). It loads a `TableFormerV2` model from pretrained artifacts [docling/models/stages/table_structure/table_structure_model_v2.py:79-88](). It uses torchvision transforms to preprocess table images into tensors [docling/models/stages/table_structure/table_structure_model_v2.py:90-96]().

Key cell tokens that generate bounding boxes include `fcel`, `ecel`, `ched`, `rhed`, and `srow` [docling/models/stages/table_structure/table_structure_model_v2.py:44-46]().

Sources: [docling/models/stages/table_structure/table_structure_model_v2.py:38-96]()

### 2. GraniteVisionTableStructureModel

`GraniteVisionTableStructureModel` uses vision-language models (`ibm-granite/granite-vision-4.1-4b`) to predict OTSL markup for tables [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-34]().

During `predict_tables()`, table crops are extracted from layout clusters, formatted into conversational prompts containing `<tables_otsl>`, and processed by the VLM [docling/models/stages/table_structure/table_structure_model_granite_vision.py:122-176]().

### 3. OTSL Parsing Utilities

The text output from VLM-based table recognition is parsed using `parse_otsl_output()` defined in `docling/utils/otsl.py` [docling/utils/otsl.py:24-31](). It extracts content tags (`fcel`, `ecel`, `ched`, `rhed`, `srow`) and span modifiers (`lcel`, `ucel`, `xcel`) to construct a grid of `TableCell` objects with row and column spans [docling/utils/otsl.py:57-89]().

Sources: [docling/utils/otsl.py:24-91](), [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-176]()

### Diagram: OTSL Parsing Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_VLM["VLM Generation Output"]
        NL_GRID["Structured Table Grid"]
    end

    subgraph "CodeEntitySpace"
        GV["GraniteVisionTableStructureModel\n[docling/models/stages/table_structure/table_structure_model_granite_vision.py]"]
        OTSL["parse_otsl_output()\n[docling/utils/otsl.py]"]
        CELL["TableCell\n[docling_core.types.doc]"]
    end

    NL_VLM --> GV
    GV -- "passes raw text string" --> OTSL
    OTSL -- "extracts tokens & tags" --> CELL
    CELL --> NL_GRID
```

Sources: [docling/models/stages/table_structure/table_structure_model_granite_vision.py:122-176](), [docling/utils/otsl.py:24-91]()

---

## Summary

Docling's layout and table structure models provide robust page segmentation and table reconstruction:
- `LayoutObjectDetectionModel` coordinates object detection engines [docling/models/stages/layout/layout_object_detection_model.py:33-53]().
- `TableStructureModelV2` and `GraniteVisionTableStructureModel` extract table grid geometry and cell contents using Transformer and VLM architectures [docling/models/stages/table_structure/table_structure_model_v2.py:38-45](), [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-34]().

Sources: [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/models/stages/table_structure/table_structure_model_v2.py:38-45](), [docling/models/stages/table_structure/table_structure_model_granite_vision.py:29-34]()

---

# Page: Vision Language Models

# Vision Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/vlm_model_specs.py](docling/datamodel/vlm_model_specs.py)
- [docling/models/extraction/nuextract_transformers_model.py](docling/models/extraction/nuextract_transformers_model.py)
- [docling/models/extraction/transformers_extraction_model.py](docling/models/extraction/transformers_extraction_model.py)
- [docling/models/inference_engines/vlm/mlx_engine.py](docling/models/inference_engines/vlm/mlx_engine.py)
- [docling/models/inference_engines/vlm/vllm_engine.py](docling/models/inference_engines/vlm/vllm_engine.py)
- [docling/models/utils/hf_model_download.py](docling/models/utils/hf_model_download.py)
- [docling/models/vlm_pipeline_models/hf_transformers_model.py](docling/models/vlm_pipeline_models/hf_transformers_model.py)
- [docling/models/vlm_pipeline_models/mlx_model.py](docling/models/vlm_pipeline_models/mlx_model.py)
- [docling/models/vlm_pipeline_models/vllm_model.py](docling/models/vlm_pipeline_models/vllm_model.py)
- [docling/utils/chandra_utils.py](docling/utils/chandra_utils.py)
- [docling/utils/deepseekocr_utils.py](docling/utils/deepseekocr_utils.py)
- [docling/utils/dots_utils.py](docling/utils/dots_utils.py)
- [docling/utils/nemotron_parse_utils.py](docling/utils/nemotron_parse_utils.py)
- [docling/utils/nemotron_parse_v3_5_utils.py](docling/utils/nemotron_parse_v3_5_utils.py)
- [docling/utils/paddleocr_vl_utils.py](docling/utils/paddleocr_vl_utils.py)
- [docling/utils/vlm_utils.py](docling/utils/vlm_utils.py)
- [docs/usage/vision_models.md](docs/usage/vision_models.md)
- [tach.toml](tach.toml)
- [tests/test_chandra_vlm.py](tests/test_chandra_vlm.py)
- [tests/test_dots_parser.py](tests/test_dots_parser.py)
- [tests/test_mlx_vlm_engine.py](tests/test_mlx_vlm_engine.py)
- [tests/test_nemotron_formula_exports.py](tests/test_nemotron_formula_exports.py)
- [tests/test_nemotron_parse_v2.py](tests/test_nemotron_parse_v2.py)
- [tests/test_ocr_multiline_blocks.py](tests/test_ocr_multiline_blocks.py)
- [tests/test_paddleocr_vl_utils.py](tests/test_paddleocr_vl_utils.py)
- [tests/test_vlm_heading_exports.py](tests/test_vlm_heading_exports.py)
- [tests/test_vlm_pipeline_streaming.py](tests/test_vlm_pipeline_streaming.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Vision-Language Model (VLM) integration in Docling for end-to-end document understanding. It covers core engine abstractions, configuration systems, presets, response formats, and pipeline roles, while deferring deep technical execution details to the child pages:
- [Inline VLM Models](#4.3.1) — Detail inline VLM execution using HuggingFace Transformers, MLX, and vLLM engines.
- [API-Based VLM Models](#4.3.2) — Explain remote VLM inference using OpenAI-compatible APIs.

**Sources:**  
[docling/datamodel/pipeline_options_vlm_model.py:27-47](), [docling/pipeline/vlm_pipeline.py:76-130]()

---

## Overview

Vision-Language Models integrated in Docling provide a powerful approach for document understanding by directly processing page images to generate structured document representations. This unified representation can replace or augment traditional OCR plus layout pipelines.

Docling supports multiple VLM execution modes:
- **Inline VLMs:** Run locally within the user environment utilizing frameworks such as HuggingFace Transformers, MLX (optimized for Apple Silicon), or vLLM (high-throughput serving on CUDA/XPU) [docs/usage/vision_models.md:73-76]().
- **API-Based VLM Models:** Connect to remote inference servers providing OpenAI-compatible APIs, including LM Studio, Ollama, or custom vLLM servers [docling/datamodel/vlm_model_specs.py:60-78]().

**Sources:**  
[docling/datamodel/vlm_model_specs.py:1-80](), [docs/usage/vision_models.md:73-76]()

---

## Core VLM Engine Architecture

Docling adopts a pluggable inference engine abstraction to encapsulate runtime environments for vision-language models, cleanly separating model definitions from framework-specific execution code.

### VLM Engine Interface Diagram

```mermaid
graph TB
    subgraph "Natural Language Space: Inference Engine Abstractions"
        EngineInterface["Base VLM Engine Interface"]
        TransformersRuntime["Transformers Runtime"]
        MlxRuntime["MLX Apple Silicon Runtime"]
        VllmRuntime["vLLM High-Throughput Runtime"]
        ApiRuntime["Remote API-Compatible Runtime"]
    end

    subgraph "Code Entity Space: Concrete Classes"
        BaseVlmEngine["BaseVlmEngine<br/>docling/models/inference_engines/vlm/base.py"]
        TransformersEngine["TransformersVlmEngine<br/>docling/models/inference_engines/vlm/transformers_engine.py"]
        MlxEngine["MlxVlmEngine<br/>docling/models/inference_engines/vlm/mlx_engine.py"]
        VllmEngine["VllmVlmEngine<br/>docling/models/inference_engines/vlm/vllm_engine.py"]
        ApiEngine["ApiVlmEngine<br/>docling/models/inference_engines/vlm/api_openai_compatible_engine.py"]
    end

    EngineInterface --> BaseVlmEngine
    TransformersRuntime --> TransformersEngine
    MlxRuntime --> MlxEngine
    VllmRuntime --> VllmEngine
    ApiRuntime --> ApiEngine

    BaseVlmEngine -->|implements| TransformersEngine
    BaseVlmEngine -->|implements| MlxEngine
    BaseVlmEngine -->|implements| VllmEngine
    BaseVlmEngine -->|implements| ApiEngine
```
*Figure 1: Relationship between VLM inference concepts and concrete engine classes.*

**Sources:**  
[docling/models/inference_engines/vlm/base.py:1-50](), [docling/models/inference_engines/vlm/mlx_engine.py:68-90](), [docling/models/inference_engines/vlm/vllm_engine.py:35-42]()

### Engine Factory and Selection

The engine factory resolves runtime options and hardware capabilities to instantiate the correct backend engine [docling/models/inference_engines/vlm/auto_inline_engine.py:1-100]().

```mermaid
graph TD
    subgraph "Natural Language Space: Selection Rules"
        HardwareCheck["Hardware Environment Detection"]
        ModelConfig["Model Specification Settings"]
    end

    subgraph "Code Entity Space: Resolution Entities"
        AutoOptions["AutoInlineVlmEngineOptions<br/>docling/datamodel/vlm_engine_options.py"]
        ModelSpec["VlmModelSpec<br/>docling/datamodel/stage_model_specs.py"]
        CreateEngine["create_vlm_engine()<br/>docling/models/inference_engines/vlm/__init__.py"]
        MlxModel["MlxVlmEngine<br/>docling/models/inference_engines/vlm/mlx_engine.py"]
        VllmModel["VllmVlmEngine<br/>docling/models/inference_engines/vlm/vllm_engine.py"]
    end

    HardwareCheck --> AutoOptions
    ModelConfig --> ModelSpec
    AutoOptions --> CreateEngine
    ModelSpec --> CreateEngine
    CreateEngine -->|MPS| MlxModel
    CreateEngine -->|CUDA/XPU| VllmModel
```
*Figure 2: Resolution flow from options to instantiated engine.*

**Sources:**  
[docling/datamodel/vlm_engine_options.py:28-42](), [docling/datamodel/stage_model_specs.py:175-202]()

---

## Configuration System and Presets

Docling maintains preconfigured model specifications in `vlm_model_specs.py`, defining HuggingFace repositories, prompt templates, expected response formats, and generation parameters [docling/datamodel/vlm_model_specs.py:25-75]().

For detailed configuration parameters regarding inline execution, hardware tuning, and prompt overrides, see [Inline VLM Models](#4.3.1). For remote server configurations, see [API-Based VLM Models](#4.3.2).

**Sources:**  
[docling/datamodel/vlm_model_specs.py:25-75]()

---

## Response Formats and Parsing

Outputs generated by VLMs are parsed into structured components (`DoclingDocument`) using specialized handlers:
- **DOCTAGS:** Structured custom tags representing document elements.
- **MARKDOWN / HTML:** Standard markup layouts.
- **Specialized Parsers:** Utilities such as `parse_chandra_html` [docling/utils/chandra_utils.py:4-45](), Nemotron region parsers [docling/utils/nemotron_parse_utils.py:4-40](), and Dots JSON layout extractors [docling/utils/dots_utils.py:4-21]().

**Sources:**  
[docling/utils/chandra_utils.py:4-45](), [docling/utils/dots_utils.py:4-21](), [docling/utils/nemotron_parse_utils.py:4-40]()

---

# Page: Inline VLM Models

# Inline Vlem Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/datamodel/vlm_model_specs.py](docling/datamodel/vlm_model_specs.py)
- [docling/models/extraction/nuextract_transformers_model.py](docling/models/extraction/nuextract_transformers_model.py)
- [docling/models/extraction/transformers_extraction_model.py](docling/models/extraction/transformers_extraction_model.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/mlx_engine.py](docling/models/inference_engines/vlm/mlx_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/models/inference_engines/vlm/vllm_engine.py](docling/models/inference_engines/vlm/vllm_engine.py)
- [docling/models/utils/hf_model_download.py](docling/models/utils/hf_model_download.py)
- [docling/models/vlm_pipeline_models/hf_transformers_model.py](docling/models/vlm_pipeline_models/hf_transformers_model.py)
- [docling/models/vlm_pipeline_models/mlx_model.py](docling/models/vlm_pipeline_models/mlx_model.py)
- [docling/models/vlm_pipeline_models/vllm_model.py](docling/models/vlm_pipeline_models/vllm_model.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [tests/test_falcon_ocr_vlm.py](tests/test_falcon_ocr_vlm.py)
- [tests/test_glmocr_vlm.py](tests/test_glmocr_vlm.py)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_lightonocr_vlm.py](tests/test_lightonocr_vlm.py)
- [tests/test_mlx_vlm_engine.py](tests/test_mlx_vlm_engine.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



## Purpose and Scope

This page details the implementation and configuration of **inline** Vision-Language Models (VLMs) in Docling. Inline VLM models execute locally within the same process utilizing various inference frameworks, notably HuggingFace Transformers, MLX, and vLLM. These engines enable direct local inference on document page images for tasks such as text extraction, layout understanding, and structured conversion without relying on external API services.

We cover the architecture, data flow, core classes, and per-engine details for popular models such as Granite Docling and SmolDocling, alongside their specialized configurations and runtime engine selection logic.

---

## Configuration Overview

Inline VLM models are configured primarily using `InlineVlmOptions`, which extends `BaseVlmOptions` and specifies parameters related to the inference framework, model repository ID, quantization, generation limits, and advanced runtime options [docling/datamodel/pipeline_options_vlm_model.py:30-142]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserConfig["User VLM Settings"]
    end
    subgraph "CodeEntitySpace"
        BaseVlmOptions["BaseVlmOptions\ndocling/datamodel/pipeline_options_vlm_model.py"]
        InlineVlmOptions["InlineVlmOptions\ndocling/datamodel/pipeline_options_vlm_model.py"]
        RepoId["repo_id: str"]
        Framework["inference_framework: InferenceFramework"]
        ResponseFmt["response_format: ResponseFormat"]
        Quantize["load_in_8bit: bool"]
    end

    UserConfig --> InlineVlmOptions
    BaseVlmOptions --> InlineVlmOptions
    InlineVlmOptions --> RepoId
    InlineVlmOptions --> Framework
    InlineVlmOptions --> ResponseFmt
    InlineVlmOptions --> Quantize
```

**Diagram: InlineVlmOptions Configuration Hierarchy bridging User Settings to Code Entities**

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:30-142]()

---

## Supported Inference Frameworks for Inline VLMs

Docling supports three local inference frameworks tailored for distinct hardware architectures and performance profiles [docling/datamodel/pipeline_options_vlm_model.py:120-124]():

| Framework                     | Enum Value                       | Hardware Support      | Remarks                                      |
|-------------------------------|--------------------------------|----------------------|----------------------------------------------|
| HuggingFace Transformers       | `InferenceFramework.TRANSFORMERS` | CPU, CUDA, XPU       | General-purpose, broad model compatibility [docling/models/inference_engines/vlm/transformers_engine.py:87-92]() |
| MLX                           | `InferenceFramework.MLX`        | Apple Silicon (MPS)   | Optimized for Apple M1/M2/M3 devices [docling/models/inference_engines/vlm/mlx_engine.py:68-75]() |
| vLLM                          | `InferenceFramework.VLLM`       | CUDA, XPU            | High-throughput batched inference [docling/models/inference_engines/vlm/vllm_engine.py:35-45]() |

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:120-124](), [docling/models/inference_engines/vlm/transformers_engine.py:87-92](), [docling/models/inference_engines/vlm/mlx_engine.py:68-75]()

---

### Automatic Engine Selection

The `AutoInlineVlmEngine` provides platform-aware automatic selection of the best available inline VLM engine based on hardware capabilities and model support [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]().

Selection logic:
1. On **macOS with Apple Silicon** (Metal Performance Shaders available), selects the **MLX** engine if the model supports MLX.
2. On **CUDA devices** with `prefer_vllm=True`, selects the **vLLM** engine [docling/datamodel/vlm_engine_options.py:31-55]().
3. Defaults to the **Transformers** engine otherwise.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AutoSelection["Auto-Select Local Engine"]
    end
    subgraph "CodeEntitySpace"
        AutoEngine["AutoInlineVlmEngine\ndocling/models/inference_engines/vlm/auto_inline_engine.py"]
        MlxEngine["MlxVlmEngine\ndocling/models/inference_engines/vlm/mlx_engine.py"]
        VllmEngine["VllmVlmEngine\ndocling/models/inference_engines/vlm/vllm_engine.py"]
        TfEngine["TransformersVlmEngine\ndocling/models/inference_engines/vlm/transformers_engine.py"]
    end

    AutoSelection --> AutoEngine
    AutoEngine -->|macOS && MPS| MlxEngine
    AutoEngine -->|CUDA && prefer_vllm| VllmEngine
    AutoEngine -->|Fallback/Default| TfEngine
```

**Diagram: Automatic Engine Routing bridging Selection Intent to Engine Classes**

**Sources:** [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180](), [docling/datamodel/vlm_engine_options.py:31-55]()

---

## Pre-Configured Model Specifications

Docling includes ready-to-use model configuration presets that define repository IDs, framework selections, generation parameters, and response formats specialized for document understanding tasks [docling/datamodel/vlm_model_specs.py:25-143]().

### Granite Docling Models
Optimized for structured document understanding producing `DocTags` output [docling/datamodel/vlm_model_specs.py:25-79]().
- `GRANITEDOCLING_TRANSFORMERS`: Transformers-based configuration for CPU/CUDA/XPU [docling/datamodel/vlm_model_specs.py:26-42]()
- `GRANITEDOCLING_VLLM`: vLLM-based high-throughput configuration [docling/datamodel/vlm_model_specs.py:45-46]()
- `GRANITEDOCLING_MLX`: Apple Silicon optimized configuration using `ibm-granite/granite-docling-258M-mlx` [docling/datamodel/vlm_model_specs.py:48-58]()

### SmolDocling Models
Lightweight DocTags-producing models with MLX, Transformers, and vLLM variants [docling/datamodel/vlm_model_specs.py:101-143]().
- `SMOLDOCLING_MLX`: Apple Silicon MPS target [docling/datamodel/vlm_model_specs.py:102-111]()
- `SMOLDOCLING_TRANSFORMERS`: General-purpose transformers configuration [docling/datamodel/vlm_model_specs.py:113-128]()
- `SMOLDOCLING_VLLM`: CUDA-accelerated high-throughput variant [docling/datamodel/vlm_model_specs.py:130-142]()

**Sources:** [docling/datamodel/vlm_model_specs.py:25-143]()

---

## Runtime Engine Architecture and Data Flow

Docling encapsulates VLM engine behavior behind the abstract interface `BaseVlmEngine`. The `VlmConvertModel` stage orchestrates page processing by invoking the configured engine [docling/models/stages/vlm_convert/vlm_convert_model.py:69-180]().

```mermaid
graph TD
    Pipeline["VlmPipeline\ndocling/pipeline/vlm_pipeline.py"] --> Stage["VlmConvertModel\ndocling/models/stages/vlm_convert/vlm_convert_model.py"]
    Stage --> Engine["BaseVlmEngine\ndocling/models/inference_engines/vlm/base.py"]
    Engine --> Tf["TransformersVlmEngine\ndocling/models/inference_engines/vlm/transformers_engine.py"]
    Engine --> Mlx["MlxVlmEngine\ndocling/models/inference_engines/vlm/mlx_engine.py"]
    Engine --> Vllm["VllmVlmEngine\ndocling/models/inference_engines/vlm/vllm_engine.py"]
```

**Diagram: VlmConvertModel to Engine Execution Mapping**

### Execution Flow
1. `VlmPipeline` feeds batches of `Page` objects to `VlmConvertModel` [docling/models/stages/vlm_convert/vlm_convert_model.py:100-150]().
2. High-resolution images and prompts are generated per page.
3. The selected engine processes the batch via `process_images()` or equivalent framework bindings, returning `VlmEngineOutput` [docling/models/inference_engines/vlm/base.py:50-90]().
4. Predictions are mapped into `VlmPrediction` objects and stored in `page.predictions.vlm_response` [docling/models/vlm_pipeline_models/mlx_model.py:165-167]().

**Sources:** [docling/pipeline/vlm_pipeline.py:89-168](), [docling/models/stages/vlm_convert/vlm_convert_model.py:69-180](), [docling/models/inference_engines/vlm/base.py:50-90]()

---

## Engine Implementations

### 1. Transformers VLM Engine
Implemented via `TransformersVlmEngine`, this backend uses HuggingFace `transformers` for flexible execution across CPU, CUDA, and XPU [docling/models/inference_engines/vlm/transformers_engine.py:87-185]().
- Supports `AutoModel`, `AutoModelForCausalLM`, and `AutoModelForImageTextToText` via `transformers_model_type` [docling/models/inference_engines/vlm/transformers_engine.py:160-165]().
- Handles 8-bit quantization using `BitsAndBytesConfig` [docling/models/inference_engines/vlm/transformers_engine.py:200-240]().
- Supports model compilation (`torch.compile`) when configured in `TransformersVlmEngineOptions` [docling/datamodel/vlm_engine_options.py:94-97]().

**Sources:** [docling/datamodel/vlm_engine_options.py:61-98](), [docling/models/inference_engines/vlm/transformers_engine.py:87-185]()

### 2. MLX VLM Engine
`MlxVlmEngine` provides high-performance inference on Apple Silicon using Metal Performance Shaders [docling/models/inference_engines/vlm/mlx_engine.py:68-144]().
- Because MLX models are **not thread-safe**, a global lock `_MLX_GLOBAL_LOCK` serializes access across threads [docling/models/inference_engines/vlm/mlx_engine.py:38-40]().
- Loads models using `mlx_vlm.load()` and parses configuration via `mlx_vlm.utils.load_config()` [docling/models/inference_engines/vlm/mlx_engine.py:116-118]().
- Converts stopping criteria to explicit `GenerationStopper` instances since MLX does not accept HuggingFace `StoppingCriteria` [docling/models/vlm_pipeline_models/mlx_model.py:102-116]().

**Sources:** [docling/models/inference_engines/vlm/mlx_engine.py:68-144](), [docling/models/vlm_pipeline_models/mlx_model.py:40-116]()

### 3. vLLM VLM Engine
`VllmVlmEngine` utilizes vLLM for high-throughput batched generation on CUDA and XPU devices [docling/datamodel/vlm_engine_options.py:172-195]().
- Configures tensor parallelism, GPU memory utilization, and CUDA graph capture modes (`VllmCudaGraphMode`) [docling/datamodel/vlm_engine_options.py:180-195]().
- Separates engine-level initialization arguments from sampling parameters.

**Sources:** [docling/datamodel/vlm_engine_options.py:130-195](), [docling/models/inference_engines/vlm/vllm_engine.py:35-150]()

---

## Model Artifacts Management

Artifact resolution is managed via helper utilities and `HuggingFaceModelDownloadMixin` [docling/models/inference_engines/vlm/_utils.py:179-184](), [docling/models/utils/hf_model_download.py:10-67]().
- If `artifacts_path` is omitted, models are downloaded automatically from HuggingFace [docling/models/inference_engines/vlm/mlx_engine.py:156-161]().
- If a provided `artifacts_path` lacks the expected repository directory (formatted as `owner--model`), a `FileNotFoundError` is raised with guidance to use `docling-tools` [docling/models/inference_engines/vlm/mlx_engine.py:172-180]().

**Sources:** [docling/models/inference_engines/vlm/_utils.py:179-184](), [docling/models/utils/hf_model_download.py:10-67](), [docling/models/inference_engines/vlm/mlx_engine.py:155-180]()

---

## Summary of Framework Support and Features

| Feature                       | Transformers                     | MLX                          | vLLM                        |
|------------------------------|---------------------------------|------------------------------|-----------------------------|
| Primary Device               | CPU, CUDA, XPU                  | Apple Silicon MPS            | CUDA, XPU                   |
| Quantization Support          | 8-bit via `BitsAndBytesConfig`   | Pre-quantized models         | Native vLLM quantization    |
| Thread Safety                | Yes                             | **No** (uses global lock)    | Yes                         |
| Options Class                | `TransformersVlmEngineOptions`  | `MlxVlmEngineOptions`        | `VllmVlmEngineOptions`      |

**Sources:** [docling/datamodel/vlm_engine_options.py:61-195](), [docling/models/inference_engines/vlm/mlx_engine.py:38-40]()

---

## Key Classes and Functions Appendix

| Class / Function                   | Role / Description                                              | Location |
|----------------------------------|----------------------------------------------------------------|----------|
| `InlineVlmOptions`                | Configuration model for inline VLM execution                   | [docling/datamodel/pipeline_options_vlm_model.py:138-209]() |
| `VlmConvertModel`                 | Pipeline stage driving batch VLM inference                     | [docling/models/stages/vlm_convert/vlm_convert_model.py:69-171]() |
| `BaseVlmEngine`                   | Abstract base class for all VLM engines                        | [docling/models/inference_engines/vlm/base.py:180-216]() |
| `TransformersVlmEngine`           | HuggingFace Transformers engine implementation                 | [docling/models/inference_engines/vlm/transformers_engine.py:87-175]() |
| `MlxVlmEngine`                   | Apple Silicon MLX engine implementation                         | [docling/models/inference_engines/vlm/mlx_engine.py:68-144]() |
| `VllmVlmEngine`                  | vLLM high-throughput inference engine                          | [docling/models/inference_engines/vlm/vllm_engine.py:35-200]() |
| `AutoInlineVlmEngine`            | Auto-selecting wrapper picking the optimal local engine          | [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]() |

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:138-209](), [docling/models/stages/vlm_convert/vlm_convert_model.py:69-171](), [docling/models/inference_engines/vlm/base.py:180-216](), [docling/models/inference_engines/vlm/transformers_engine.py:87-175](), [docling/models/inference_engines/vlm/mlx_engine.py:68-144](), [docling/models/inference_engines/vlm/vllm_engine.py:35-200](), [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]()

---

# Page: API-Based VLM Models

# API-Based VLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/models/inference_engines/vlm/api_openai_compatible_engine.py](docling/models/inference_engines/vlm/api_openai_compatible_engine.py)
- [docling/models/inference_engines/vlm/factory.py](docling/models/inference_engines/vlm/factory.py)
- [docling/models/stages/picture_description/picture_description_api_model.py](docling/models/stages/picture_description/picture_description_api_model.py)
- [docling/models/stages/picture_description/picture_description_vlm_engine_model.py](docling/models/stages/picture_description/picture_description_vlm_engine_model.py)
- [docling/models/stages/vlm_convert/vlm_convert_model.py](docling/models/stages/vlm_convert/vlm_convert_model.py)
- [docling/models/vlm_pipeline_models/api_vlm_model.py](docling/models/vlm_pipeline_models/api_vlm_model.py)
- [docling/utils/api_image_request.py](docling/utils/api_image_request.py)
- [docs/examples/advanced_chunking_and_serialization.ipynb](docs/examples/advanced_chunking_and_serialization.ipynb)
- [docs/examples/compare_vlm_models.py](docs/examples/compare_vlm_models.py)
- [docs/examples/enrich_doclingdocument.py](docs/examples/enrich_doclingdocument.py)
- [docs/examples/picture_description_api_usage.py](docs/examples/picture_description_api_usage.py)
- [docs/examples/pictures_description_api.py](docs/examples/pictures_description_api.py)
- [docs/examples/serialization.ipynb](docs/examples/serialization.ipynb)
- [docs/examples/vlm_pipeline_api_model.py](docs/examples/vlm_pipeline_api_model.py)
- [tests/fakes/openai_compatible.py](tests/fakes/openai_compatible.py)
- [tests/test_api_image_request.py](tests/test_api_image_request.py)
- [tests/test_api_openai_compatible_fake.py](tests/test_api_openai_compatible_fake.py)
- [tests/test_api_usage_propagation.py](tests/test_api_usage_propagation.py)
- [tests/test_picture_description_vlm_engine_model.py](tests/test_picture_description_vlm_engine_model.py)
- [tests/test_vlm_pipeline_status.py](tests/test_vlm_pipeline_status.py)

</details>



API-based Vision Language Model (VLM) infrastructure in Docling enables remote inference through OpenAI-compatible API endpoints. This approach allows offloading model execution to external inference servers such as **vLLM**, **LM Studio**, or **Ollama**, facilitating distributed processing and high-throughput GPU utilization without loading heavy models into local memory. The architecture supports concurrency control, robust API request handling, and usage propagation. This enables Docling to integrate seamlessly with various remote VLM runtimes while maintaining consistent data flow and response formats [docling/models/vlm_pipeline_models/api_vlm_model.py:24-174]().

---

## Configuration with ApiVlmEngineOptions

The `ApiVlmEngineOptions` class configures connectivity and request behavior for remote VLM services. It extends from a base engine options class and adds specific settings related to OpenAI-compatible API endpoints, such as the API URL, authentication headers, arbitrary custom request parameters (like model name, temperature), concurrency limits, and timeout [docling/datamodel/vlm_engine_options.py:14-14]().

```mermaid
graph TB
    BaseVlmEngineOptions["BaseVlmEngineOptions"]
    ApiVlmEngineOptions["ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]"]

    BaseVlmEngineOptions --> ApiVlmEngineOptions

    subgraph "API Configuration Parameters"
        url["url: AnyUrl [docling/datamodel/vlm_engine_options.py:14]"]
        headers["headers: Dict[str, str] [docling/datamodel/vlm_engine_options.py:14]"]
        params["params: Dict[str, Any] [docling/datamodel/vlm_engine_options.py:64]"]
        timeout["timeout: float = 20.0 [docling/datamodel/vlm_engine_options.py:14]"]
        concurrency["concurrency: int = 1 [docling/datamodel/vlm_engine_options.py:14]"]
    end

    ApiVlmEngineOptions --> url
    ApiVlmEngineOptions --> headers
    ApiVlmEngineOptions --> params
    ApiVlmEngineOptions --> timeout
    ApiVlmEngineOptions --> concurrency
```

Sources: [docling/datamodel/vlm_engine_options.py:14-14](), [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:14-64]()

### Key Configuration Parameters

| Parameter   | Type                | Default | Description                                                                                                   |
|-------------|---------------------|---------|---------------------------------------------------------------------------------------------------------------|
| `url`       | `AnyUrl`            | —       | The OpenAI-compatible API URL endpoint to send chat completion requests                                      |
| `headers`   | `dict[str, str]`    | None    | Optional HTTP headers for authentication or other purposes (e.g., Bearer token authorization)                 |
| `params`    | `dict[str, Any]`    | `{}`    | Extra parameters merged into each API request such as `model`, `temperature`, `max_tokens`, etc. User params override defaults |
| `timeout`   | `float`             | `20.0`  | Request timeout in seconds to handle server latency or hangs                                                  |
| `concurrency`| `int`              | `1`     | Maximum number of concurrent API requests for throughput control                                             |

Sources: [docling/datamodel/vlm_engine_options.py:14-14]()

---

## ApiVlmEngine Implementation Details

`ApiVlmEngine` is a VLM inference engine implementation that communicates with remote OpenAI-compatible API endpoints, including LM Studio, Ollama, vLLM servers, and generic OpenAI-compatible providers. Explicit enabling of remote services via `pipeline_options.enable_remote_services=True` is required for security [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-70]().

### Concurrency and Batch Request Flow

`ApiVlmEngine` supports batched prediction of multiple images, executing concurrent remote API requests to reduce latency. Internally, it uses a thread pool structure to parallelize request dispatches, improving throughput without blocking the main pipeline thread [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-174]().

The core per-image request processing steps are:

```mermaid
graph TD
    subgraph "ApiVlmEngine Execution"
        BatchInput["input_batch: List[VlmEngineInput] [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-114]"]
        ParallelWorker["_process_single_input(input_data: VlmEngineInput) [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:121-122]"]
        BatchInput --> ParallelWorker
    end

    subgraph "Request Preparation and Dispatch"
        Preprocess["preprocess_image_batch([input_data.image]) [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:124-124]"]
        DetectStopStrings{"input_data.stop_strings present?"}
        RequestStandard["api_image_request(...) [docling/utils/api_image_request.py:201-211]"]
        RequestStreaming["api_image_request_streaming(...) [docling/utils/api_image_request.py:201-211]"]
    end

    ParallelWorker --> Preprocess
    Preprocess --> DetectStopStrings
    DetectStopStrings -- No --> RequestStandard
    DetectStopStrings -- Yes --> RequestStreaming

    RequestStandard --> RemoteAPI["Remote VLM Server (vLLM, Ollama, LM Studio)"]
    RequestStreaming --> RemoteAPI
```

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-180](), [docling/utils/api_image_request.py:201-211]()

### Request Parameter Merging

`ApiVlmEngine` merges parameters from three levels to build the request payload for each API call:

1. **Model specification defaults** from the `model_config.extra_config["api_params"]`, serving as baseline options (lowest priority).
2. **Per-request overrides** from the `VlmEngineInput` object settings for `temperature` and `max_new_tokens`.
3. **User configured params** from `ApiVlmEngineOptions.params`, taking highest priority and overriding previously merged keys [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:75-145]().

Special handling is included to remove `max_tokens` when `max_completion_tokens` is specified to ensure compatibility with certain Azure OpenAI settings [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:146-149]().

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:75-155]()

---

## Response Processing and Extraction in `api_image_request`

`api_image_request` is a utility function in `docling.utils.api_image_request` that encapsulates sending an OpenAI-compatible chat completion request with an image payload encoded as a Base64 PNG inline via a data URL. It robustly handles retries, JSON parsing, and extraction of text, token counts, and stop reasons from API responses [docling/utils/api_image_request.py:201-219]().

### Key functionalities:

- **Image Encoding**: Converts the PIL image to a PNG byte stream and base64 encodes it for inline embedding into the chat message payload [docling/utils/api_image_request.py:212-219]().
- **Retry Session**: Uses a `requests.Session` managed by `_make_retry_session()` configured with exponential backoff retry logic on status codes like 429 or server errors [docling/utils/api_image_request.py:34-51]().
- **Text Extraction**: Extracts textual completion from the standard message content, or from nested `tool_calls` arguments or `reasoning_content` if applicable (some APIs embed output there) [docling/utils/api_image_request.py:80-124]().
- **Stop Reason Mapping**: Converts API finish reasons such as `"content_filter"`, `"length"`, or `"stop"` into Docling's internal `VlmStopReason` [docling/utils/api_image_request.py:127-135]().
- **Usage Extraction**: Optionally extracts usage/token counts from the response payload using configurable keys to support various provider schemas [docling/utils/api_image_request.py:149-161]().

| API Finish Reason | Mapped Docling VlmStopReason              |
|-------------------|----------------------------------------|
| `content_filter`   | `CONTENT_FILTERED`                      |
| `length`           | `LENGTH`                               |
| others (e.g. `stop`) | `END_OF_SEQUENCE`                    |

Error responses or timeouts are wrapped into a result carrying `VlmStopReason.INFERENCE_ERROR` and an error message via `_failed_request()`, so they do not cause exceptions but report partial failures gracefully in the document pipeline [docling/utils/api_image_request.py:54-63]().

Sources: [docling/utils/api_image_request.py:34-161]()

---

## Supported API Flavors and Usage

Docling's OpenAI-compatible API engine supports the following VLM runtimes via the same interface:

- **API_OPENAI**: The official OpenAI chat completions endpoints [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API_LMSTUDIO**: LM Studio's OpenAI-compatible backend [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API_OLLAMA**: Ollama OpenAI-compatible server [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API**: A generic endpoint variant, typically used for private or custom vLLM servers or cloud platforms like watsonx.ai [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().

This unified API interface allows users to target any compliant remote VLM runtime with consistent configuration and usage tracking [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().

### Streaming and Early Stopping Support

If the request indicates custom stopping criteria (a list of `GenerationStopper` objects), the engine activates a streaming request mode via `api_image_request_streaming`. This method processes token delta streams incrementally and aborts early when a stop condition is met, reducing latency and token waste [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:153-179]().

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-179]()

---

## Usage Propagation and Testing

Tests verify that usage metadata, token counts, and stop reasons are preserved correctly from remote API responses through `ApiVlmModel` predictions. This supports accurate billing, throttling policies, and diagnostic capabilities [tests/test_api_usage_propagation.py:41-124]().

The tests cover:
- Correct stop reason mapping for API finish reasons including content filtering and truncation [tests/test_api_image_request.py:69-123]().
- Proper extraction and forwarding of token usage counts from API responses [tests/test_api_usage_propagation.py:41-81]().
- Streaming versus non-streaming invocation correctness [tests/test_api_usage_propagation.py:41-81]().
- Respect for usage propagation keys configured in API options [tests/test_api_usage_propagation.py:148-172]().
- Handling of API failures as inference errors without raising exceptions [tests/test_api_openai_compatible_fake.py:161-174]().

Sources: [tests/test_api_usage_propagation.py:41-124](), [tests/test_api_image_request.py:69-123](), [tests/test_api_openai_compatible_fake.py:161-174]()

---

## Example: Integration with `ApiVlmModel` in the VLM Pipeline

`ApiVlmModel` is a `BaseVlmPageModel` implementation that uses `ApiVlmEngine` or direct `api_image_request` helpers to perform API-based VLM inference on page images. It handles batching, validates pipeline options for security, and attaches the results as `VlmPrediction` objects to pages [docling/models/vlm_pipeline_models/api_vlm_model.py:24-95]().

```mermaid
graph TD
    A["ConversionResult [docling/models/vlm_pipeline_models/api_vlm_model.py:51]"]
    B["ApiVlmModel::__call__ [docling/models/vlm_pipeline_models/api_vlm_model.py:51]"]
    C["filter valid pages [docling/models/vlm_pipeline_models/api_vlm_model.py:61]"]
    D["extract images and prompts [docling/models/vlm_pipeline_models/api_vlm_model.py:74]"]
    E["ApiVlmModel::process_images [docling/models/vlm_pipeline_models/api_vlm_model.py:100]"]
    F["api_image_request / api_image_request_streaming [docling/utils/api_image_request.py:201]"]
    G["Remote VLM Server"]
    H["Attach VlmPrediction to page [docling/models/vlm_pipeline_models/api_vlm_model.py:93]"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [docling/models/vlm_pipeline_models/api_vlm_model.py:24-95](), [docling/utils/api_image_request.py:201-219]()

---

## Relationships: Natural Language to Code Entities

```mermaid
graph LR
    "LM_Studio_Ollama_vLLM" --- "ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]"
    "ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]" --- "api_image_request [docling/utils/api_image_request.py:201]" 
    "api_image_request [docling/utils/api_image_request.py:201]" --- "_make_retry_session [docling/utils/api_image_request.py:34]"
    "api_image_request [docling/utils/api_image_request.py:201]" --- "Base64_encoded_PIL_Image [docling/utils/api_image_request.py:212]"
    "ApiVlmEngine [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37]" --- "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]"
    "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]" --- "ThreadPoolExecutor [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:9]"
    "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]" --- "api_image_request_streaming [docling/utils/api_image_request.py:201]"
    "ApiVlmModel [docling/models/vlm_pipeline_models/api_vlm_model.py:24]" --- "process_images [docling/models/vlm_pipeline_models/api_vlm_model.py:100]"
```

Sources: [docling/datamodel/vlm_engine_options.py:14](), [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:9-103](), [docling/models/vlm_pipeline_models/api_vlm_model.py:24-100](), [docling/utils/api_image_request.py:34-212]()

---

# Summary

Docling’s API-based VLM model integration enables remote, OpenAI-compatible vision-language inference with configurable concurrency, advanced request merging, and robust response parsing. Through `ApiVlmEngine` and the `api_image_request` utility, multiple remote providers including LM Studio, Ollama, vLLM, or custom endpoints can be easily targeted while preserving token usage and stop reason information for cost control and postprocessing. Streaming support allows low-latency early stop, and comprehensive testing ensures consistent end-to-end behavior.

---

# References

- `docling/models/vlm_pipeline_models/api_vlm_model.py` [24-174]()
- `docling/datamodel/vlm_engine_options.py` [14]()
- `docling/models/inference_engines/vlm/api_openai_compatible_engine.py` [37-180]()
- `docling/utils/api_image_request.py` [34-219]()
- `tests/test_api_usage_propagation.py` [41-124]()
- `tests/test_api_openai_compatible_fake.py` [161-174]()
- `tests/test_api_vlm_engine.py` [35-180]()

---

# Page: Enrichment Models

# Enrichment Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/image_backend.py](docling/backend/image_backend.py)
- [docling/datamodel/picture_classification_options.py](docling/datamodel/picture_classification_options.py)
- [docling/models/inference_engines/vlm/_utils.py](docling/models/inference_engines/vlm/_utils.py)
- [docling/models/picture_description_base_model.py](docling/models/picture_description_base_model.py)
- [docling/models/stages/code_formula/code_formula_model.py](docling/models/stages/code_formula/code_formula_model.py)
- [docling/models/stages/code_formula/code_formula_vlm_model.py](docling/models/stages/code_formula/code_formula_vlm_model.py)
- [docling/models/stages/picture_classifier/document_picture_classifier.py](docling/models/stages/picture_classifier/document_picture_classifier.py)
- [docling/models/stages/picture_description/picture_description_vlm_model.py](docling/models/stages/picture_description/picture_description_vlm_model.py)
- [docling/models/utils/generation_utils.py](docling/models/utils/generation_utils.py)
- [docling/models/utils/hf_stopping_criteria.py](docling/models/utils/hf_stopping_criteria.py)
- [docling/utils/image_utils.py](docling/utils/image_utils.py)
- [docs/usage/enrichments.md](docs/usage/enrichments.md)
- [tests/test_backend_image_native.py](tests/test_backend_image_native.py)
- [tests/test_build_generation_config.py](tests/test_build_generation_config.py)
- [tests/test_code_formula_vlm_model.py](tests/test_code_formula_vlm_model.py)
- [tests/test_document_picture_classifier.py](tests/test_document_picture_classifier.py)
- [tests/test_picture_description_base_model.py](tests/test_picture_description_base_model.py)
- [tests/test_picture_description_rgb_conversion.py](tests/test_picture_description_rgb_conversion.py)
- [tests/test_picture_description_vlm_model.py](tests/test_picture_description_vlm_model.py)
- [tests/test_tail_repetition_stopper.py](tests/test_tail_repetition_stopper.py)

</details>



This document describes the enrichment models used in Docling to enhance document content after initial parsing and assembly. Enrichment models add semantic information to document elements, including picture classification, picture descriptions, chart data extraction, and code/formula annotations.

## Purpose and Scope

Enrichment models operate on the assembled `DoclingDocument` after the document structure has been built from backend output. They process document elements in batches to add metadata such as picture classifications, textual descriptions, extracted chart data, and code/formula annotations. These models are optional and can be selectively enabled through pipeline options.

Key characteristics:  
- Execute in the `_enrich_document` phase after `_build_document` and `_assemble_document` [docling/pipeline/base_pipeline.py:78-81]()  
- Implement the `GenericEnrichmentModel[EnrichElementT]` interface [docling/models/base_model.py:150-167]()  
- Process elements in configurable batch sizes, defaulting to model or pipeline settings [docling/models/picture_description_base_model.py:52-60]()  
- Add metadata to existing document items without modifying document structure

Sources: [docling/pipeline/base_pipeline.py:78-81](), [docling/models/base_model.py:150-167](), [docling/models/picture_description_base_model.py:52-60]()

---

## Enrichment Model Architecture and Code Entities

### Execution Flow

Diagram bridging natural language processing phases to concrete code entities in the `BasePipeline` and enrichment classes:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BuildPhase["Document Parsing & Structure Build"]
        AssemblePhase["Document Assembly into DoclingDocument"]
        EnrichPhase["Enrichment Phase & Element Chunking"]
    end

    subgraph "CodeEntitySpace"
        BasePipeline["BasePipeline._build_document() & _assemble_document()"]
        EnrichPipe["BasePipeline._enrich_document()"]
        EnrichModel["GenericEnrichmentModel[EnrichElementT]<br/>(e.g. DocumentPictureClassifier, PictureDescriptionBaseModel, CodeFormulaVlmModel)"]
        Batch["model.prepare_element() & element_batch"]
        Call["model.__call__()"]
    end

    BuildPhase --> BasePipeline
    AssemblePhase --> BasePipeline
    EnrichPhase --> EnrichPipe
    EnrichPipe --> EnrichModel
    EnrichModel --> Batch
    Batch --> Call
```

**Explanation:**  
- The pipeline delegates enrichment tasks to concrete enrichment model subclasses inheriting from `BaseItemAndImageEnrichmentModel` and `BaseModelWithOptions` [docling/models/picture_description_base_model.py:37-39]().
- Elements are prepared via `prepare_element()` and batched according to `elements_batch_size`.

Sources: [docling/pipeline/base_pipeline.py:78-128](), [docling/models/base_model.py:150-181](), [docling/models/picture_description_base_model.py:37-39]()

### Model Interface

Enrichment models implement the following interface methods:

| Method / Property            | Description                                              | Returns / Type                   | Code Entity / Reference |
|-----------------------------|----------------------------------------------------------|---------------------------------|-------------------------|
| `prepare_element(conv_res, element)` | Prepare and filter elements for processing                | Enriched element or `None`       | `BaseModelWithOptions` [docling/models/base_model.py:150-167]() |
| `is_processable(doc, element)`       | Predicate to check if model can process the element     | `bool`                          | `DocumentPictureClassifier.is_processable()` [docling/models/stages/picture_classifier/document_picture_classifier.py:111-131]() |
| `__call__(doc, element_batch)`       | Process a batch of elements                               | `Iterable[NodeItem]`             | `PictureDescriptionBaseModel.__call__()` [docling/models/picture_description_base_model.py:75-138]() |
| `elements_batch_size`                 | Configurable batch size                                   | `int`                          | `options.batch_size` [docling/models/picture_description_base_model.py:52-60]() |

Sources: [docling/models/base_model.py:150-181](), [docling/models/picture_description_base_model.py:52-138](), [docling/models/stages/picture_classifier/document_picture_classifier.py:111-131]()

---

## Picture Classification

### Overview

This enrichment analyzes `PictureItem` elements and assigns semantic classification labels (e.g., `bar_chart`, `flow_diagram`, `logo`). It uses a specialized image classification model trained on document figures.

### `DocumentPictureClassifier` Class

- Implements picture classification enrichment in `DocumentPictureClassifier` by wrapping an image classification inference engine [docling/models/stages/picture_classifier/document_picture_classifier.py:42-108]().
- Enriches pictures with predicted classes and confidence scores.
- Converts transparent or palette images (`RGBA`, `P` with `tRNS`) onto white backgrounds before running classification [docling/models/stages/picture_classifier/document_picture_classifier.py:168-177](), [tests/test_picture_description_rgb_conversion.py:168-187]().
- Stores classifications in the modern `item.meta.classification` field and appends to deprecated `item.annotations` for backward compatibility [docling/models/stages/picture_classifier/document_picture_classifier.py:184-189](), [tests/test_document_picture_classifier.py:63-113]().

#### Initialization and Configuration

- Initialized with `enabled`, `artifacts_path`, `DocumentPictureClassifierOptions`, and `AcceleratorOptions` [docling/models/stages/picture_classifier/document_picture_classifier.py:73-80]().
- Instantiates the underlying engine via `create_image_classification_engine()` [docling/models/stages/picture_classifier/document_picture_classifier.py:101-107]().

Sources: [docling/models/stages/picture_classifier/document_picture_classifier.py:37-189](), [docling/datamodel/picture_classification_options.py:20-60](), [tests/test_document_picture_classifier.py:7-154](), [tests/test_picture_description_rgb_conversion.py:168-187]()

---

## Chart Extraction

Chart extraction identifies pictures classified as charts (bar, pie, line, etc.) and attempts to extract structured tabular data from them.

- Enabled via `do_chart_extraction` pipeline option.
- Requires picture classification to filter charts.
- Extracted chart data is stored in `item.meta.tabular_chart.chart_data`.

Sources: [docling/datamodel/chart_extraction_options.py:1-12]()

---

## Picture Description

### Overview

This enrichment annotates `PictureItem` elements with descriptive natural language captions generated by Vision Language Models (VLMs).

### `PictureDescriptionBaseModel`

- Abstract base class `PictureDescriptionBaseModel` handling picture filtering, threshold checks (`picture_area_threshold`), and classification allow/deny filtering via `_passes_classification` [docling/models/picture_description_base_model.py:37-106]().
- Converts images to RGB and flattens transparency onto white [docling/models/picture_description_base_model.py:109](), [tests/test_picture_description_rgb_conversion.py:67-165]().
- Stores descriptions in `item.meta.description` as a `DescriptionMetaField`, supporting custom usage tracking metadata namespaces (`docling`, `usage`) [docling/models/picture_description_base_model.py:123-136]().

### Model Variants & Ecosystem Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PicDesc["Picture Description Task"]
        PicClass["Picture Classification Task"]
        CodeForm["Code & Formula Extraction"]
    end

    subgraph "CodeEntitySpace"
        PDModel["PictureDescriptionBaseModel"]
        VlmModel["PictureDescriptionVlmEngineModel"]
        ClassModel["DocumentPictureClassifier"]
        CfModel["CodeFormulaVlmModel"]
        VlmFactory["create_vlm_engine()"]
    end

    PicDesc --> PDModel
    PDModel --> VlmModel
    PicClass --> ClassModel
    CodeForm --> CfModel
    VlmModel --> VlmFactory
    CfModel --> VlmFactory
```

- **Local VLM Models:** Managed via `create_vlm_engine()` supporting `MlxVlmEngine`, `VllmVlmEngine`, and `TransformersVlmEngine` [docling/models/inference_engines/vlm/_utils.py:28-32]().
- **API-Based VLM Models:** Configured through `PictureDescriptionApiOptions` for remote OpenAI-compatible endpoints with `enable_remote_services=True`.

Sources: [docling/models/picture_description_base_model.py:37-142](), [docling/models/inference_engines/vlm/_utils.py:28-32](), [tests/test_picture_description_rgb_conversion.py:67-165]()

---

## Code and Formula Enrichment

### Overview

This enrichment detects code snippets (`CodeItem`) and formulas (`TextItem` labeled FORMULA) in documents, extracting structured semantic content:

- For code blocks, it extracts code text and detects programming language tags (e.g., `<_python_>`) [docling/models/stages/code_formula/code_formula_vlm_model.py:138-187]().
- For formulas, it extracts LaTeX representations with crop margin expansion (`expansion_factor`, default `0.18`) [docling/models/stages/code_formula/code_formula_vlm_model.py:76-144](), [docs/usage/enrichments.md:79-89]().

### `CodeFormulaVlmModel` and Repetition Stopping

- Implemented in `CodeFormulaVlmModel` [docling/models/stages/code_formula/code_formula_vlm_model.py:43-127]().
- Utilizes `TailRepetitionStopper` to detect and truncate infinite repetition loops (e.g., repeating `\quad \quad`) during generation [docling/models/utils/generation_utils.py:121-170](), [tests/test_code_formula_vlm_model.py:90-146]().
- Non-API inline engines integrate `TailRepetitionStopper` directly into `custom_stopping_criteria`, whereas API/vLLM engines clean repeated tails post-generation [docling/models/stages/code_formula/code_formula_vlm_model.py:99-101](), [tests/test_code_formula_vlm_model.py:135-146]().

Sources: [docling/models/stages/code_formula/code_formula_vlm_model.py:43-189](), [docling/models/utils/generation_utils.py:121-170](), [tests/test_code_formula_vlm_model.py:37-146]()

---

## Pipeline Integration Summary

| Feature                  | Pipeline Option           | Processed Item           | Output Field / Code Entity Reference |
|--------------------------|--------------------------|-------------------------|---------------------------------|
| Code understanding       | `do_code_enrichment`     | `CodeItem`              | `item.code_language` [docling/models/stages/code_formula/code_formula_vlm_model.py:138-189]() |
| Formula understanding    | `do_formula_enrichment`  | `TextItem` labeled FORMULA | `item.text` (LaTeX) [docling/models/stages/code_formula/code_formula_vlm_model.py:138-189]() |
| Picture classification   | `do_picture_classification` | `PictureItem`         | `item.meta.classification` [docling/models/stages/picture_classifier/document_picture_classifier.py:133-189]() |
| Picture description      | `do_picture_description` | `PictureItem`           | `item.meta.description` [docling/models/picture_description_base_model.py:113-137]() |
| Chart data extraction    | `do_chart_extraction`    | `PictureItem`           | `item.meta.tabular_chart` [docling/datamodel/chart_extraction_options.py:1-12]() |

Sources: [docling/models/stages/code_formula/code_formula_vlm_model.py:138-189](), [docling/models/stages/picture_classifier/document_picture_classifier.py:133-189](), [docling/models/picture_description_base_model.py:113-137](), [docling/datamodel/chart_extraction_options.py:1-12]()

---

## References

- [docling/models/base_model.py:150-181]()  
- [docling/pipeline/base_pipeline.py:78-128]()  
- [docling/models/stages/picture_classifier/document_picture_classifier.py:37-189]()  
- [docling/models/picture_description_base_model.py:37-142]()  
- [docling/models/stages/code_formula/code_formula_vlm_model.py:43-189]()  
- [docling/models/utils/generation_utils.py:121-170]()  
- [tests/test_document_picture_classifier.py:7-154]()  
- [tests/test_picture_description_rgb_conversion.py:67-187]()  
- [tests/test_code_formula_vlm_model.py:37-146]()

---

# Page: ASR Models

# ASR Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/asr_model_specs.py](docling/datamodel/asr_model_specs.py)
- [docling/datamodel/pipeline_options_asr_model.py](docling/datamodel/pipeline_options_asr_model.py)
- [docling/pipeline/asr_pipeline.py](docling/pipeline/asr_pipeline.py)
- [docling/pipeline/asr_transcriber.py](docling/pipeline/asr_transcriber.py)
- [docling/pipeline/video_pipeline.py](docling/pipeline/video_pipeline.py)
- [docling/utils/video_frame_sampling.py](docling/utils/video_frame_sampling.py)
- [docs/usage/processing_audio_media.md](docs/usage/processing_audio_media.md)
- [tests/test_asr_api.py](tests/test_asr_api.py)
- [tests/test_asr_mlx_whisper.py](tests/test_asr_mlx_whisper.py)
- [tests/test_asr_pipeline.py](tests/test_asr_pipeline.py)
- [tests/test_asr_whisper_s2t.py](tests/test_asr_whisper_s2t.py)
- [tests/test_video_frame_sampling.py](tests/test_video_frame_sampling.py)
- [tests/test_video_pipeline.py](tests/test_video_pipeline.py)

</details>



This page documents the Automatic Speech Recognition (ASR) models integrated into Docling for transcribing audio and video files. ASR models convert spoken content into text-based `DoclingDocument` representations, enabling media files to be processed by the same downstream AI/ML workflows as text documents.

## Overview

Docling provides ASR capabilities through the `AsrPipeline` class (`docling.pipeline.asr_pipeline.AsrPipeline`), which processes audio and video files using OpenAI Whisper models `[docling/pipeline/asr_pipeline.py:33-33]()`. Supported audio formats include WAV, MP3, M4A, AAC, OGG, and FLAC, while video formats include MP4, AVI, MOV, MKV, and WEBM `[docs/usage/processing_audio_media.md:9-15]()`. For video files, the audio track is extracted automatically prior to transcription, without requiring manual FFmpeg invocation `[docs/usage/processing_audio_media.md:16-16]()`.

The implementation supports multiple model sizes ranging from tiny to large, with inference backends optimized for specific hardware platforms. Notably, Apple Silicon devices leverage the `_MlxWhisperModel` (`docling.pipeline.asr_transcriber._MlxWhisperModel`) backend for acceleration, while other platforms use the native OpenAI Whisper implementation (`_NativeWhisperModel`) `[docling/pipeline/asr_pipeline.py:22-23](), [docling/datamodel/asr_model_specs.py:25-50]()`. An experimental high-throughput backend, WhisperS2T (`_WhisperS2TModel`, based on CTranslate2), is also available as an opt-in alternative `[docling/pipeline/asr_pipeline.py:25-25](), [docling/datamodel/pipeline_options_asr_model.py:11-14]()`.

The audio/video files are handled by a `NoOpBackend` (`docling.backend.noop_backend.NoOpBackend`) as the transcriber pipelines perform direct file and stream processing, bypassing traditional document backend roles `[docling/pipeline/asr_pipeline.py:76-77]()`.

| Component | Module and Class | Purpose |
| :--- | :--- | :--- |
| ASR Processing Pipeline | `docling.pipeline.asr_pipeline.AsrPipeline` | Orchestrates transcription and builds the document `[docling/pipeline/asr_pipeline.py:33-33]()`. |
| Pipeline Configuration | `docling.datamodel.pipeline_options.AsrPipelineOptions` | Configures ASR model options and device settings `[docling/datamodel/pipeline_options.py:162-171]()`. |
| Native Whisper Options | `docling.datamodel.pipeline_options_asr_model.InlineAsrNativeWhisperOptions` | Settings for native PyTorch Whisper implementation `[docling/datamodel/pipeline_options_asr_model.py:9-10]()`. |
| MLX Whisper Options | `docling.datamodel.pipeline_options_asr_model.InlineAsrMlxWhisperOptions` | Settings for Apple Silicon optimized MLX Whisper `[docling/datamodel/pipeline_options_asr_model.py:11-11]()`. |
| WhisperS2T Options | `docling.datamodel.pipeline_options_asr_model.InlineAsrWhisperS2TOptions` | Settings for experimental CTranslate2 WhisperS2T `[docling/datamodel/pipeline_options_asr_model.py:12-14]()`. |
| Audio Format Routing Option | `docling.document_converter.AudioFormatOption` | Routes audio input to the ASR pipeline `[tests/test_asr_pipeline.py:49-53]()`. |
| Backend | `docling.backend.noop_backend.NoOpBackend` | Dummy backend for audio/video `[docling/pipeline/asr_pipeline.py:76-77]()`. |

Sources: `[docling/pipeline/asr_pipeline.py:30-77]()`, `[docling/datamodel/pipeline_options_asr_model.py:6-14]`, `[docs/usage/processing_audio_media.md:9-16]()`

---

## Whisper Model Specifications

### Model Variants and Backend Implementations

Docling automatically selects the most appropriate model backend based on available hardware and installed libraries via `_detect_hardware_and_libraries()` in `docling.datamodel.asr_model_specs` `[docling/datamodel/asr_model_specs.py:25-50]()`. On Apple Silicon with MPS support and the `mlx-whisper` package installed, it uses the `_MlxWhisperModel` backend; otherwise, it falls back to `_NativeWhisperModel` `[docling/datamodel/asr_model_specs.py:53-89]()`. The high-throughput WhisperS2T backend (`_WhisperS2TModel`) is never auto-selected and must be explicitly requested `[docling/datamodel/asr_model_specs.py:60-63]()`.

Diagrammatic Mapping between specifications, option classes, and transcriber implementations:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HW["HardwareDetection"]
        Auto["AutoSelectionLogic"]
    end

    subgraph "CodeEntitySpace"
        Specs["docling.datamodel.asr_model_specs"]
        GetTiny["_get_whisper_tiny_model()"]
        GetBase["_get_whisper_base_model()"]
        
        MlxOptions["InlineAsrMlxWhisperOptions"]
        NativeOptions["InlineAsrNativeWhisperOptions"]
        S2TOptions["InlineAsrWhisperS2TOptions"]
        
        MlxModel["_MlxWhisperModel"]
        NativeModel["_NativeWhisperModel"]
        S2TModel["_WhisperS2TModel"]
        Factory["_AsrModelFactory.create()"]
    end

    HW --> Specs
    Auto --> GetTiny
    Specs --> GetTiny
    Specs --> GetBase

    GetTiny -->|"Has MPS & mlx-whisper"| MlxOptions
    GetTiny -->|"Fallback (no mlx)"| NativeOptions

    MlxOptions --> Factory
    NativeOptions --> Factory
    S2TOptions --> Factory

    Factory --> MlxModel
    Factory --> NativeModel
    Factory --> S2TModel
```

Sources: `[docling/datamodel/asr_model_specs.py:25-90]`, `[docling/pipeline/asr_transcriber.py:190-420]()`, `[docling/datamodel/pipeline_options_asr_model.py:150-330]()`

---

### Available Model Constants

Docling exposes pre-configured model specifications as constants in `docling.datamodel.asr_model_specs`.

| Model Constant | Description | Notes |
| :--- | :--- | :--- |
| `WHISPER_TINY` | Tiny model; auto-select MLX/native | Uses `mlx-community/whisper-tiny-mlx` or native `tiny` `[docling/datamodel/asr_model_specs.py:68-87]()` |
| `WHISPER_SMALL` | Small model; auto-select MLX/native | Uses `mlx-community/whisper-small-mlx` or native `small` `[docling/datamodel/asr_model_specs.py:110-129]()` |
| `WHISPER_BASE` | Base model; auto-select MLX/native | Uses `mlx-community/whisper-base-mlx` or native `base` `[docling/datamodel/asr_model_specs.py:194-213]()` |
| `WHISPER_MEDIUM` | Medium model; auto-select MLX/native | Uses `mlx-community/whisper-medium-mlx-8bit` or native `medium` `[docling/datamodel/asr_model_specs.py:153-172]()` |
| `WHISPER_LARGE` | Large model; auto-select MLX/native | Uses `mlx-community/whisper-large-v3-mlx` or native `large` |
| `WHISPER_TURBO` | Turbo model; faster balanced model | Optimized for speed and accuracy, follows auto-selection rules |

Sources: `[docling/datamodel/asr_model_specs.py:50-301]()`

---

## ASR Pipeline Integration

### Pipeline Architecture and Data Flow

The `AsrPipeline` class (`docling.pipeline.asr_pipeline.AsrPipeline`) implements the primary conversion from audio/video inputs to transcribed `DoclingDocument` instances `[docling/pipeline/asr_pipeline.py:33-74]()`:
- Operates with a `NoOpBackend` since file input and audio reading are managed internally `[docling/pipeline/asr_pipeline.py:76-77]()`.
- Initializes the appropriate ASR model via `_AsrModelFactory.create()` based on user options and hardware `[docling/pipeline/asr_pipeline.py:39-44]()`.
- Transcribes audio, returning a list of `_ConversationItem` segments with timestamps, speaker info, and text `[docling/pipeline/asr_transcriber.py:151-165]()`.
- Processes these segments via `_process_conversation()` to create timestamped text entries in the `DoclingDocument`, annotated with `TrackSource` `[docling/pipeline/asr_transcriber.py:84-139]()`.

```mermaid
graph LR
    InputFile["Audio/Video Input File"] -->|"Passed to"| NoOpBackend["NoOpBackend"]
    NoOpBackend --> AsrPipeline["AsrPipeline._build_document()"]
    AsrPipeline --> Transcriber["_AsrTranscriber.run()"]

    subgraph "Transcription Execution"
        Transcriber --> ConvItems["List of _ConversationItem"]
    end

    subgraph "Document Assembly"
        ConvItems --> Process["_process_conversation()"]
        Process --> AddText["DoclingDocument.add_text()"]
        AddText --> Doc["DoclingDocument"]
        AddText --> Track["TrackSource (start_time, end_time, speaker)"]
    end
```

Sources: `[docling/pipeline/asr_pipeline.py:33-77]`, `[docling/pipeline/asr_transcriber.py:84-139]`, `[docling/backend/noop_backend.py:1-20]()`

### Key Implementation Details

- **Zero-duration Segment Fix:** The pipeline repairs ASR segments whose end time is less than or equal to start time by adding a small epsilon (`ZERO_DURATION_SEGMENT_EPS = 0.001`) to avoid validation errors `[docling/pipeline/asr_transcriber.py:54-112]()`.
- **Conversation Processing:** `_process_conversation` converts each `_ConversationItem` into text items within the output `DoclingDocument` with proper content layering and annotations `[docling/pipeline/asr_transcriber.py:84-139]()`.
- **Provenance Information:** The original filename and detected mimetype are set as document origin metadata `[docling/pipeline/asr_transcriber.py:89-97]()`.
- **Model Factory:** `_AsrModelFactory` constructs the correct transcriber implementation (`_MlxWhisperModel`, `_NativeWhisperModel`, or `_WhisperS2TModel`) dynamically `[docling/pipeline/asr_transcriber.py:438-466]()`.

Sources: `[docling/pipeline/asr_pipeline.py:33-77]`, `[docling/pipeline/asr_transcriber.py:54-139]`

---

## Configuration

### AsrPipelineOptions

The class `AsrPipelineOptions` (`docling.datamodel.pipeline_options.AsrPipelineOptions`) controls the transcription pipeline settings including model selection and hardware acceleration options `[docling/pipeline/asr_pipeline.py:34-44]`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `asr_options` | `InlineAsrOptions` (or subtype) | ASR model backend options (native, MLX, WhisperS2T, or API) `[docling/datamodel/pipeline_options_asr_model.py:40-153]()` |
| `accelerator_options` | `AcceleratorOptions` | Specifies device (CPU, CUDA, MPS) and thread count `[docling/datamodel/accelerator_options.py:12-70]()` |

### Inline ASR Model Options

- **`InlineAsrNativeWhisperOptions`**: Configuration for native PyTorch OpenAI Whisper inference `[docling/datamodel/pipeline_options_asr_model.py:9-10]()`.
- **`InlineAsrMlxWhisperOptions`**: Specialized options for MLX Whisper optimized for Apple Silicon `[docling/datamodel/pipeline_options_asr_model.py:11-11]()`.
- **`InlineAsrWhisperS2TOptions`**: Opt-in configuration for the WhisperS2T CTranslate2 backend `[docling/datamodel/pipeline_options_asr_model.py:12-14]()`.
- **`ApiAsrOptions`**: Configuration for remote OpenAI-compatible transcription servers `[docling/datamodel/pipeline_options_asr_model.py:61-73]()`.

Sources: `[docling/datamodel/pipeline_options_asr_model.py:40-330]()`

---

## Video Frame Sampling (for Video Pipeline)

Docling's video pipeline (`docling.pipeline.video_pipeline.VideoPipeline`) extends audio transcription with automatic frame sampling to extract representative frames from video for visual context `[docling/pipeline/video_pipeline.py:104-108]()`:
- **Frame Sampling Strategies (`docling.utils.video_frame_sampling`):**
  - `FixedIntervalFrameSampler`: Samples one frame every N seconds `[docling/utils/video_frame_sampling.py:10-10]()`.
  - `SimpleSceneChangeFrameSampler`: Detects scene boundaries using mean-absolute difference heuristics `[docling/utils/video_frame_sampling.py:11-13]()`.
- **VideoFrame Data Model:** Carries a timestamp, image (`PIL.Image`), and optional scene ID `[docling/utils/video_frame_sampling.py:32-41]()`.

Sources: `[docling/pipeline/video_pipeline.py:104-148]`, `[docling/utils/video_frame_sampling.py:1-171]()`

---

## Python API Usage

### Basic Audio Transcription Example

```python
from pathlib import Path
from docling.datamodel import asr_model_specs
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import AsrPipelineOptions
from docling.document_converter import AudioFormatOption, DocumentConverter
from docling.pipeline.asr_pipeline import AsrPipeline

pipeline_options = AsrPipelineOptions()
pipeline_options.asr_options = asr_model_specs.WHISPER_TURBO

converter = DocumentConverter(
    format_options={
        InputFormat.AUDIO: AudioFormatOption(
            pipeline_cls=AsrPipeline,
            pipeline_options=pipeline_options,
        )
    }
)

result = converter.convert(Path("recording.mp3"))
print(result.document.export_to_markdown())
```

Sources: `[tests/test_asr_pipeline.py:42-84]`, `[docs/usage/processing_audio_media.md:46-74]()`

---

## Model Selection Strategy

Docling provides pre-configured model presets and runtime auto-selection in `docling.datamodel.asr_model_specs`:
- **Tiny and Small models**: Fast, low-memory options ideal for quick transcriptions `[docling/datamodel/asr_model_specs.py:53-134]()`.
- **Base, Medium, and Large models**: Balanced to high-accuracy models `[docling/datamodel/asr_model_specs.py:137-258]()`.
- **Turbo model**: Optimized preset for speed and accuracy balance.
- **WhisperS2T**: Experimental opt-in backend using CTranslate2 for efficient batch processing on CPU/CUDA `[docling/datamodel/asr_model_specs.py:60-63]()`.

Sources: `[docling/datamodel/asr_model_specs.py:25-350]`, `[docs/usage/processing_audio_media.md:7-8]()`

---

# Citations

- `docling/pipeline/asr_pipeline.py:1-77`
- `docling/pipeline/asr_transcriber.py:1-139,438-466`
- `docling/datamodel/pipeline_options_asr_model.py:1-330`
- `docling/datamodel/asr_model_specs.py:1-350`
- `docling/datamodel/pipeline_options.py:160-171`
- `docling/backend/noop_backend.py:1-20`
- `docs/usage/processing_audio_media.md:9-16`
- `docling/utils/video_frame_sampling.py:1-171`
- `tests/test_asr_pipeline.py:35-85`

---

# Page: Processing Pipelines

# Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/document_extractor.py](docling/document_extractor.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/utils/pipeline_cache.py](docling/utils/pipeline_cache.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/examples/dpk-ingest-chunk-tokenize.ipynb](docs/examples/dpk-ingest-chunk-tokenize.ipynb)
- [docs/examples/extraction.ipynb](docs/examples/extraction.ipynb)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_pipeline_cache.py](tests/test_pipeline_cache.py)

</details>



This page documents the pipeline architecture in Docling, which orchestrates the conversion of various input documents into the unified `DoclingDocument` representation. Pipelines coordinate backend document parsing, model-based structured extraction, and enrichment stages, delivering a flexible and extensible framework for diverse document types and workflows.

For detailed pipeline implementations, refer to the child pages:
- [Standard PDF Pipeline](#5.1) — Details multi-stage processing including preprocessing, OCR, layout detection, table structure, assembly, and enrichment, plus the legacy pipeline variant.
- [Threaded Pipeline Architecture](#5.2) — Explains the threading model with `ThreadedPipelineStage`, `ThreadedQueue`, backpressure, and timeout handling for concurrent page processing.
- [VLM Pipeline](#5.3) — Documents the `VlmPipeline` for vision-language model-based document conversion including prompt construction and response parsing, plus the experimental `ThreadedLayoutVlmPipeline`.
- [Simple and Native PDF Pipelines](#5.4) — Explains `SimplePipeline` for declarative backends that directly produce `DoclingDocument`, and the model-free `NativePdfPipeline` for direct PDF parsing without ML models.
- [ASR and Video Pipelines](#5.5) — Documents `AsrPipeline` and `VideoPipeline` for audio and video transcription using Whisper models, including transcriber abstractions and frame sampling.
- [Post-Processing and Enrichment](#5.6) — Details reading order, heading hierarchy, list marker processing, layout postprocessing with R-tree spatial indexing, and the enrichment phase.
- [Extraction Pipeline](#5.7) — Documents `ExtractionVlmPipeline` and `DocumentExtractor` for structured data extraction from documents using NuExtract and VLM models, including `ExtractionResult` and template types.

---

## Pipeline Architecture Overview

The core of Docling’s processing system is a hierarchy of pipeline classes that manage document conversion through sequential phases from raw input to a fully enriched document. Each pipeline subclass provides specific behavior while sharing a common lifecycle and error handling approach.

### Diagram: Pipeline Class Hierarchy
```mermaid
graph TB
    BasePipeline["BasePipeline<br/>(docling.pipeline.base_pipeline)"]
    ConvertPipeline["ConvertPipeline<br/>(docling.pipeline.base_pipeline)"]
    PaginatedPipeline["PaginatedPipeline<br/>(docling.pipeline.base_pipeline)"]
    StandardPdfPipeline["StandardPdfPipeline<br/>(docling.pipeline.standard_pdf_pipeline)"]
    ThreadedStandardPdfPipeline["ThreadedStandardPdfPipeline<br/>(docling.pipeline.threaded_standard_pdf_pipeline)"]

    BasePipeline --> ConvertPipeline
    ConvertPipeline --> PaginatedPipeline
    PaginatedPipeline --> StandardPdfPipeline
    StandardPdfPipeline --> ThreadedStandardPdfPipeline

    classDef abstract fill:#f9f9f9,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5
    class BasePipeline,ConvertPipeline,PaginatedPipeline abstract
```
Sources: [docling/pipeline/base_pipeline.py:62-113](), [docling/pipeline/standard_pdf_pipeline.py:4-17]()

- **BasePipeline** (abstract) defines core lifecycle methods like `execute()`, `_build_document()`, `_assemble_document()`, and `_enrich_document()` [docling/pipeline/base_pipeline.py:62-105]().
- **ConvertPipeline** extends `BasePipeline` to support common enrichment models such as picture classifiers [docling/pipeline/base_pipeline.py:62-67]().
- **PaginatedPipeline** specializes in handling documents with explicit pages (PDF, images) [docling/pipeline/base_pipeline.py:16-18]().
- **StandardPdfPipeline** implements a production-ready, thread-safe pipeline optimized for multi-stage processing of PDFs [docling/pipeline/standard_pdf_pipeline.py:4-17]().

Sources: [docling/pipeline/base_pipeline.py:62-113](), [docling/pipeline/standard_pdf_pipeline.py:4-17]()

---

## Pipeline Components and Flow

Docling pipelines orchestrate three broad categories of components that transform document data stepwise:

### Diagram: Pipeline Component Flow
```mermaid
graph LR
    Backend["DocumentBackend<br/>(docling.backend.abstract_backend)"]
    BuildStages["Build Stages<br/>(e.g., OCR, Layout, Table Structure Models)"]
    EnrichmentModels["Enrichment Models<br/>(e.g., Picture Classifier, Chart Extraction)"]
    OutputDoc["DoclingDocument Output"]

    Backend --> BuildStages
    BuildStages --> EnrichmentModels
    EnrichmentModels --> OutputDoc

    Backend -.-> |"Raw parsed data"| BuildStages
    BuildStages -.-> |"Structured elements"| EnrichmentModels
    EnrichmentModels -.-> |"Metadata annotations"| OutputDoc
```
Sources: [docling/pipeline/base_pipeline.py:50-101](), [docling/models/base_model.py:149-196]()

| Component | Role | Example Code Entities / Notes |
|---|---|---|
| **Document Backend** | Parses raw input files into an initial structured form | `ThreadedDoclingParseDocumentBackend` and `PyPdfiumDocumentBackend` [tests/test_options.py:11-15]() |
| **Build Stages** | Run ML/heuristic extraction steps: OCR, layout, tables | `PagePreprocessingModel`, `ReadingOrderModel`, `TableFormerMode` [tests/test_options.py:31](), OCR models like `EasyOcrModel` [tests/test_options.py:39-41]() |
| **Enrichment Models** | Add metadata annotations (e.g., picture type, chart data) | `DocumentPictureClassifier` [docling/pipeline/base_pipeline.py:37-39](), Chart extraction models based on Granite Vision [docling/models/stages/chart_extraction/granite_vision.py:65-115]() |

Sources: [docling/pipeline/base_pipeline.py:50-101](), [docling/models/base_model.py:149-196](), [docling/models/stages/chart_extraction/granite_vision.py:65-115]()

---

## Pipeline Lifecycle

All pipeline classes implement processing logic primarily through the `BasePipeline.execute` method, which manages the end-to-end lifecycle:

### Diagram: Pipeline Execution Lifecycle Sequence
```mermaid
sequenceDiagram
    participant DC as DocumentConverter
    participant P as BasePipeline
    participant B as DocumentBackend
    participant M as Build & Enrichment Models

    DC->>P: execute(InputDocument)
    activate P

    P->>B: load and parse document
    B-->>P: parsed raw content

    P->>M: run build stages (OCR, layout, tables)
    M-->>P: structural extraction results

    P->>P: _assemble_document()
    P-->>P: finalized DoclingDocument

    P->>M: run enrichment models
    M-->>P: enriched metadata annotations

    P->>P: determine status, cleanup resources
    P-->>DC: ConversionResult
    deactivate P
```
Sources: [docling/pipeline/base_pipeline.py:81-126]()

- `_build_document` implements main structural extraction logic [docling/pipeline/base_pipeline.py:166-168]().
- `_assemble_document` combines parsed parts into a cohesive document [docling/pipeline/base_pipeline.py:170-171]().
- `_enrich_document` applies enrichment models to add classifications and descriptions [docling/pipeline/base_pipeline.py:173-195]().
- Status is set based on error presence; exceptions during execution set failure status [docling/pipeline/base_pipeline.py:105-121]().

Sources: [docling/pipeline/base_pipeline.py:81-126]()

---

## Enrichment Phase

After structural extraction and assembly, enrichment models further annotate the `DoclingDocument`. These models typically operate on batches of relevant document elements in a streaming fashion for performance.

For detailed information on specific enrichments, see [Post-Processing and Enrichment](#5.6).

Sources: [docling/pipeline/base_pipeline.py:150-195](), [docling/models/base_model.py:149-196]()

---

## Pipeline Caching and Reuse

Because pipelines instantiate and configure heavyweight models, Docling supports caching pipelines keyed by a hash of their concrete options. This avoids redundant model loading and enables safe reuse within a process.

- `create_pipeline_options_hash(pipeline_options)` produces a stable hash string [docling/utils/pipeline_cache.py:43-62]().
- Instance caches are maintained keyed by `(pipeline_class, options_hash)` [docling/document_extractor.py:123-125]().

Sources: [docling/utils/pipeline_cache.py:43-62](), [docling/document_extractor.py:123-125]()

---

## See Also

- [Standard PDF Pipeline](#5.1)
- [Threaded Pipeline Architecture](#5.2)
- [VLM Pipeline](#5.3)
- [Simple and Native PDF Pipelines](#5.4)
- [ASR and Video Pipelines](#5.5)
- [Post-Processing and Enrichment](#5.6)
- [Extraction Pipeline](#5.7)

Sources: [docling/pipeline/base_pipeline.py:1-48]()

---

# Page: Standard PDF Pipeline

# Standard PDF Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/models/stages/page_assemble/page_assemble_model.py](docling/models/stages/page_assemble/page_assemble_model.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_page_assemble_model.py](tests/test_page_assemble_model.py)

</details>



## Purpose and Scope

The **Standard PDF Pipeline** (`StandardPdfPipeline`) is a thread-safe, high-throughput PDF conversion pipeline designed for production environments within Docling [docling/pipeline/standard_pdf_pipeline.py:4-16](). It decomposes PDF parsing into a multi-stage, multi-threaded workflow that sequentially executes:

- Preprocessing and page resource loading via `PreprocessThreadedStage` [docling/pipeline/standard_pdf_pipeline.py:327-331]()
- OCR on image/scanned page areas using OCR models via `get_ocr_factory` [docling/pipeline/standard_pdf_pipeline.py:59-67]()
- Layout detection identifying page regions (titles, paragraphs, tables, etc.) via `get_layout_factory` [docling/pipeline/standard_pdf_pipeline.py:63-67]()
- Table structure recognition (e.g. cells, headers, spanning) via `get_table_structure_factory` [docling/pipeline/standard_pdf_pipeline.py:63-67]()
- Page assembly merging layout clusters and normalized text via `PageAssembleModel` [docling/models/stages/page_assemble/page_assemble_model.py:67-74]()
- Document-level enrichment including reading order, heading hierarchy, and code/formula detection [docling/pipeline/standard_pdf_pipeline.py:68-90]()

Key design features include:

- **Per-run isolation:** each `execute()` call constructs its own bounded queues and worker threads, avoiding cross-run mutable state conflicts [docling/pipeline/standard_pdf_pipeline.py:8-10]().
- **Deterministic run identifiers:** a global increasing counter assigns a unique `run_id` to each pipeline invocation, enabling robust timeout control [docling/pipeline/standard_pdf_pipeline.py:10-12]().
- **Explicit backpressure and graceful shutdown:** bounded `ThreadedQueue`s block producers when full and propagate closed signals downstream cleanly without sentinel values [docling/pipeline/standard_pdf_pipeline.py:12-14]().
- **Minimal shared state:** heavyweight models are initialized once per pipeline instance and accessed read-only by worker threads [docling/pipeline/standard_pdf_pipeline.py:14-16]().
- **Strict typing and clean API:** fully type-annotated code and modular stage interfaces [docling/pipeline/standard_pdf_pipeline.py:16-17]().

The pipeline uses Docling’s native `ThreadedDoclingParseDocumentBackend` by default, leveraging fast, thread-aware PDF parsing.

This page documents the implementation detail, data flow, threading model, and individual pipeline stages of `StandardPdfPipeline`. The legacy variant is also briefly detailed [tests/test_options.py:42-43]().

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:4-97]()
- [tests/test_options.py:42-43]()

---

## Threading Architecture

### Run Context and Isolation

Each call to `StandardPdfPipeline.execute()` generates a run context where:

- Bounded `ThreadedQueue` instances connect pipeline stages [docling/pipeline/standard_pdf_pipeline.py:172-184]().
- Worker thread instances operate per execution run [docling/pipeline/standard_pdf_pipeline.py:8-10]().
- Timed-out run IDs are tracked to enable fast exit of slow-running workers [docling/pipeline/standard_pdf_pipeline.py:133-143]().

This isolated approach prevents shared mutable state and ensures thread-safe concurrent processing of multiple documents [docling/pipeline/standard_pdf_pipeline.py:8-10]().

### Threaded Queues

`ThreadedQueue` is a specialized thread-safe bounded queue with:

- Blocking `put()` with optional timeout, blocking when the queue is full [docling/pipeline/standard_pdf_pipeline.py:172-200]().
- Atomicity and condition variable locks (`threading.Lock`, `threading.Condition`) [docling/pipeline/standard_pdf_pipeline.py:175-183]().
- Explicit `close()` method propagates a closed state downstream, stopping consumers cleanly [docling/pipeline/standard_pdf_pipeline.py:12-14]().

### Stage Topology

The pipeline stages form a directed chain connected by `ThreadedQueue`s. Pages are passed as immutable `ThreadedItem` envelopes containing the current page payload plus context and error metadata [docling/pipeline/standard_pdf_pipeline.py:133-143]().

**Diagram: Standard PDF Pipeline Threading Topology**

```mermaid
graph TD
    subgraph "Main Thread"
        Input["InputDocument"]
        FeedLoop["StandardPdfPipeline._build_document"]
        DrainLoop["StandardPdfPipeline._build_document"]
    end

    subgraph "Pipeline Stages"
        Preprocess["PreprocessThreadedStage"]
        OCR["ThreadedPipelineStage_ocr"]
        Layout["ThreadedPipelineStage_layout"]
        Table["ThreadedPipelineStage_table"]
        Assemble["ThreadedPipelineStage_assemble"]
    end

    Input --> FeedLoop
    FeedLoop -->|"ThreadedItem"| Preprocess
    Preprocess -->|"ThreadedQueue"| OCR
    OCR -->|"ThreadedQueue"| Layout
    Layout -->|"ThreadedQueue"| Table
    Table -->|"ThreadedQueue"| Assemble
    Assemble -->|"ThreadedQueue"| DrainLoop
    DrainLoop --> Output["ConversionResult Document"]
```

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:8-16]()
- [docling/pipeline/standard_pdf_pipeline.py:133-200]()

---

## Pipeline Stages and Models

### 1. Preprocessing Stage

- **Class:** `PreprocessThreadedStage` [docling/pipeline/standard_pdf_pipeline.py:327-331]()
- **Role:** Loads page data from the PDF backend and creates initial `Page` objects.
- It invokes the backend's `load_page` method to access page contents (text cells, pictures, geometry) [docling/backend/pdf_backend.py:148-149]().
- Ensures uniform page representation upon which subsequent stages operate.

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:327-331]()
- [docling/backend/pdf_backend.py:148-149]()

### 2. OCR Stage

- **Role:** Applies OCR to image regions or whole pages if necessary [docling/pipeline/standard_pdf_pipeline.py:100-108]().
- OCR models are loaded through the factory `get_ocr_factory` [docling/pipeline/standard_pdf_pipeline.py:65-65]().
- Replaces or supplements native PDF text extractions especially for scanned PDFs or image-only areas.

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:59-67]()
- [docling/pipeline/standard_pdf_pipeline.py:100-108]()

### 3. Layout Detection Stage

- **Role:** Identify page regions such as titles, paragraphs, figures, tables, lists, and section headers.
- Uses layout detection models loaded via `get_layout_factory` [docling/pipeline/standard_pdf_pipeline.py:64-64]().
- The layout output is postprocessed by `LayoutPostprocessingModel` to clean overlaps and merge clusters [docling/pipeline/standard_pdf_pipeline.py:75-77]().
- R-tree spatial indexing is used to handle spatial relationships and overlapping clusters effectively.

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:63-67]()
- [docling/pipeline/standard_pdf_pipeline.py:75-77]()

### 4. Table Structure Stage

- **Role:** For regions labeled as tables, recover detailed structure including rows, columns, and merged cells.
- Utilizes table structure models loaded via `get_table_structure_factory` [docling/pipeline/standard_pdf_pipeline.py:66-66]().
- Optional depending on pipeline options `do_table_structure` [tests/test_options.py:55-55]().

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:63-67]()
- [tests/test_options.py:50-57]()

### 5. Assembly Stage

- **Class:** `PageAssembleModel` [docling/models/stages/page_assemble/page_assemble_model.py:67-67]()
- **Role:** Merges layout, OCR, and table predictions into unified page content.
- Normalizes text by expanding typographic ligatures (e.g. “ﬁ” → “fi”), joining hyphenated words, etc. [docling/models/stages/page_assemble/page_assemble_model.py:118-175]()
- Enhances cluster linking by matching layout clusters to hyperlinked annotations from the PDF [docling/models/stages/page_assemble/page_assemble_model.py:76-83]().
- Produces fully assembled `Page` objects for downstream reading order and enrichment.

Sources:
- [docling/models/stages/page_assemble/page_assemble_model.py:67-175]()

---

## Data Flow and Message Envelopes

Pages flow between stages wrapped in `ThreadedItem` instances, carrying payloads, run identifiers, page numbers, and errors [docling/pipeline/standard_pdf_pipeline.py:133-143]()

| Entity | Role | Code Reference |
|---|---|---|
| `ThreadedItem` | Envelope carrying `Page` payload, run id, page number, and error | [docling/pipeline/standard_pdf_pipeline.py:133-143]() |
| `Page` | Represents page content, text blocks, pictures, tables etc. | [docling/datamodel/base_models.py:54-54]() |
| `ConversionResult` | Collects final document output and errors | [docling/datamodel/document.py]() |

**Diagram: Code Entity Space Data Flow**

```mermaid
classDiagram
    class ThreadedItem {
        +Page payload
        +int run_id
        +int page_no
        +ConversionResult conv_res
        +Exception error
        +bool is_failed
    }
    class ThreadedQueue {
        +int _max
        +deque _items
        +put(ThreadedItem)
        +get_batch()
        +close()
    }
    class StandardPdfPipeline {
        +execute(InputDocument)
        -_build_document(ConversionResult)
        -_assemble_document(ConversionResult)
    }
    StandardPdfPipeline ..> ThreadedQueue : manages
    ThreadedQueue --> ThreadedItem : holds
```

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:133-200]()

---

## Execution and Timeout Handling

- Each pipeline execution creates bounded queues and worker threads per run [docling/pipeline/standard_pdf_pipeline.py:8-10]().
- The pipeline allows configuring a document-level timeout through `pipeline_options.document_timeout` [tests/test_options.py:171-175]().
- Upon timeout, errors are recorded with `FailureCategory.TIMEOUT` [tests/test_options.py:168-186]().
- Partial successes (some pages converted) are supported with error details logged [docling/pipeline/standard_pdf_pipeline.py:146-170]().

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:146-170]()
- [tests/test_options.py:168-186]()

---

## Document Assembly and Enrichment

After threading stages complete, document-level assembly and enrichments occur:

- **Reading Order:** The `ReadingOrderModel` imposes a rule-based reading sequence order on all page content items [docling/pipeline/standard_pdf_pipeline.py:87-90]().
- **Heading Hierarchy:** An optional model (`HeadingHierarchyModel`) analyzes section headers to assign hierarchical heading levels [docling/pipeline/standard_pdf_pipeline.py:72-74]().
- **Code and Formula Enrichment:** If enabled, the pipeline applies code/formula VLM models (`CodeFormulaVlmModel`) to tag code snippets and formula regions [docling/pipeline/standard_pdf_pipeline.py:68-70]().

Sources:
- [docling/pipeline/standard_pdf_pipeline.py:68-90]()

---

## Legacy Pipeline Variant

There is a deprecated `LegacyStandardPdfPipeline` subclassing `StandardPdfPipeline` [tests/test_options.py:42-43](). It exists for backward compatibility prior to the main pipeline's introduction and emits a deprecation warning.

```python
from docling.pipeline.standard_pdf_pipeline import StandardPdfPipeline
import warnings

class LegacyStandardPdfPipeline(StandardPdfPipeline):
    def __init__(self, pipeline_options):
        warnings.warn(
            "LegacyStandardPdfPipeline is deprecated; use StandardPdfPipeline.",
            DeprecationWarning,
            stacklevel=2,
        )
        super().__init__(pipeline_options)
```

Sources:
- [tests/test_options.py:42-43]()

---

# Page: Threaded Pipeline Architecture

# Threaded Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/datamodel/settings.py](docling/datamodel/settings.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/pipeline/threaded_standard_pdf_pipeline.py](docling/pipeline/threaded_standard_pdf_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_settings_load.py](tests/test_settings_load.py)
- [tests/test_threaded_pipeline.py](tests/test_threaded_pipeline.py)

</details>



## Purpose and Scope

This page details the threaded pipeline architecture implemented in Docling for concurrent, efficient document conversion, focusing on the `StandardPdfPipeline` and its core components. It explains the threading model built using `ThreadedPipelineStage` and `ThreadedQueue` that coordinate to realize a staged, batch-oriented pipeline supporting backpressure and timeout handling for processing pages in parallel.

The architecture supports multiple stages (e.g., OCR, layout, table detection, assembly) running concurrently on different threads, each consuming batched page inputs from bounded queues and producing outputs downstream. It enforces per-run isolation, uses explicit backpressure, and incorporates configurable timeouts to ensure robust, production-grade PDF processing.

Sources: [docling/pipeline/standard_pdf_pipeline.py:1-45](), [docling/pipeline/standard_pdf_pipeline.py:115-171]()

---

## Architecture Overview

The threaded pipeline implements a *staged concurrent processing* model where document pages flow through a sequence of pipeline stages connected by thread-safe queues (`ThreadedQueue`).

- Each stage is encapsulated by a `ThreadedPipelineStage` that runs an independent worker thread responsible for:
  - Receiving batched `ThreadedItem`s from an input queue,
  - Processing them using a batch-capable model,
  - Sending results downstream through an output queue.
- Pages are wrapped in a `ThreadedItem` envelope which carries the page payload, metadata (`run_id`, `page_no`), the shared conversion result reference, and error state.
- The queues are **bounded**, enabling explicit backpressure: write attempts block when the queue is full, preventing upstream stages or feeders from overloading the pipeline.
- The pipeline provides *per-run isolation* by assigning unique monotonic `run_id`s to each document conversion run, so concurrent pipeline executions do not interfere and can be safely interleaved in the same pipeline instance.
- Stages handle errors and timeouts on a per-item basis, marking failed items conditionally, and passing them downstream so the entire pipeline eventually drains cleanly.
- Configurable batch sizes and timeouts per stage enable tuning throughput and latency.

This architecture yields asynchronous, parallel execution of compute-heavy ML models on page batches, appealing for multi-core CPUs or GPU workloads.

Sources: [docling/pipeline/standard_pdf_pipeline.py:6-16](), [docling/pipeline/standard_pdf_pipeline.py:115-171]()

---

### Natural Language to Code Entity Mapping: Core Pipeline Entities

Diagram Title: "Mapping Pipeline Concepts to Threaded Classes"

```mermaid
classDiagram
    class ThreadedItem {
        +Page payload
        +int run_id
        +int page_no
        +ConversionResult conv_res
        +Exception error
        +ErrorItem failure
        +bool is_failed
    }

    class ThreadedQueue {
        +put(item: ThreadedItem, timeout: float | None) bool
        +get_batch(size: int, timeout: float | None) list[ThreadedItem]
        +close()
    }

    class ThreadedPipelineStage {
        +start()
        +stop()
        +worker_loop()
        +input_queue: ThreadedQueue
        +output_queue: ThreadedQueue
    }

    ThreadedPipelineStage --> ThreadedQueue : "has input_queue"
    ThreadedPipelineStage --> ThreadedQueue : "has output_queue"
    ThreadedQueue --> ThreadedItem : "passes items"
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:132-352]()

---

## Core Data Structures and Classes

### ThreadedItem

A `ThreadedItem` is the envelope object that carries a document page through the stages of the pipeline.

- **Attributes**:
  - `payload`: The `Page` object containing the page data being processed.
  - `run_id`: Unique monotonic identifier per pipeline execution (conversion run) for isolation.
  - `page_no`: The 1-based index of the page within the document.
  - `conv_res`: Shared `ConversionResult` object into which stages annotate results.
  - `error`: Optional exception if an error occurred during processing.
  - `failure`: Optional `ErrorItem` describing detailed failure metadata.
  - `is_failed`: Boolean marker indicating if the item failed processing.

This structure allows stages to mark errors on individual pages and short-circuit downstream processing while preserving immutable original pages.

Sources: [docling/pipeline/standard_pdf_pipeline.py:133-143]()

---

### ThreadedQueue

`ThreadedQueue` implements a bounded, thread-safe, blocking queue used to connect pipeline stages.

- Internally uses a `deque` guarded by mutex locks and condition variables.
- **put(item, timeout)**:
  - Blocks if the queue is full until space becomes available or timeout expires.
  - Returns `False` immediately if the queue is closed.
- **get_batch(size, timeout)**:
  - Attempts to retrieve up to `size` items together.
  - Blocks if empty until at least one item arrives or the queue is closed.
  - Returns a list of items.
- **close()**:
  - Marks the queue as closed.
  - Wakes any blocked producers or consumers.
  - After closing, `put` returns `False`.

Backpressure arises naturally because producers block writing when the queue is full, preventing uncontrolled memory growth or overwhelming downstream stages.

Diagram Title: "ThreadedQueue State Transitions"

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> HasItems : "put(item)"
    HasItems --> Full : "size >= max"
    Full --> HasItems : "get_batch() reduces queue"
    HasItems --> Empty : "get_batch empties queue"
    Empty --> Closed : "close() called"
    HasItems --> Closed : "close() called"
    Full --> Closed : "close() called"
    Closed --> [*]
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:172-215]()

---

### ThreadedPipelineStage

`ThreadedPipelineStage` represents a single stage in the pipeline running in its own thread.

- **Constructor arguments:**
  - `name`: identifier string for logging and debugging.
  - `model`: callable batch-processing model signature: `(conv_res, pages) -> List[Page]`.
  - `batch_size`: number of pages per batch transformation.
  - `batch_timeout`: seconds to wait to gather a batch if input queue fills slowly.
  - `queue_max_size`: max capacity for internal queues.
  - `shutdown_timeout`: max time to wait when stopping the stage.
- Internally:
  - Maintains `input_queue` to receive `ThreadedItem`s.
  - Maintains `output_queue` to send processed `ThreadedItem`s downstream.
  - Owns a worker thread (`_thread`) running the `worker_loop`.
- **worker_loop:**
  - Loops obtaining batches from `input_queue` with `get_batch`.
  - Groups pages by `run_id` so all batch pages share the same run context.
  - If a run has timed out (tracked via `timed_out_run_ids`), mark all batch pages as failed with timeout error and pass along.
  - Otherwise, calls the model on batch pages.
  - Captures and records exceptions; marks all batch pages as failed on error.
  - Puts results into `output_queue`.
  - Stops when `input_queue` is closed and drained.
- **start**:
  - Creates and starts the worker thread.
- **stop**:
  - Closes `input_queue` and waits up to `shutdown_timeout` for worker to finish.

This design encapsulates batch gathering, error and timeout handling, run isolation, and queued asynchronous communication between stages.

Sources: [docling/pipeline/standard_pdf_pipeline.py:216-352]()

---

## Pipeline Stages and Processing Flow

The standard PDF pipeline composes a sequence of `ThreadedPipelineStage`s with each stage connected by `ThreadedQueue`s:

| Stage Name  | Model / Purpose                      | Batch Size Option in `ThreadedPdfPipelineOptions`      |
|-------------|------------------------------------|--------------------------------------------------------|
| Preprocess  | Lazy page backend loading           | `queue_max_size` (also input queue size)               |
| OCR         | Optical Character Recognition       | `ocr_batch_size`                                        |
| Layout      | Layout detection and segmentation   | `layout_batch_size`                                     |
| Table       | Table structure recognition         | `table_batch_size`                                      |
| Assemble    | Compose final page output            | Fixed batch size = 1 (process pages individually)       |

Diagram Title: "StandardPdfPipeline Stage Topology"

```mermaid
graph LR
    subgraph PipelineStages["Document Processing Stages"]
        Pre["PagePreprocessingModel"]
        OCR["OcrModel"]
        Layout["LayoutObjectDetectionModel"]
        Table["TableStructureModel"]
        Assemble["PageAssembleModel"]
    end

    subgraph Queues["Queues Between Stages (ThreadedQueue)"]
        Q1["ThreadedQueue 1"]
        Q2["ThreadedQueue 2"]
        Q3["ThreadedQueue 3"]
        Q4["ThreadedQueue 4"]
        Q5["ThreadedQueue 5"]
    end

    Pre --> Q1 --> OCR --> Q2 --> Layout --> Q3 --> Table --> Q4 --> Assemble --> Q5
```

Each stage operates asynchronously, fetching batched input pages from its input queue and sending processed results downstream until all document pages have been traversed.

Sources: [docling/pipeline/standard_pdf_pipeline.py:82-90](), [docling/pipeline/standard_pdf_pipeline.py:586-643]()

---

## Execution and Thread Management

### Entry Point: Document Processing Workflow

- When a PDF conversion starts (`StandardPdfPipeline.execute()`), a fresh execution context is created with:
  - Unique monotonic `run_id`.
  - Fresh bounded `ThreadedQueue`s connecting each pipeline stage.
  - Dedicated `ThreadedPipelineStage` instances for each pipeline step.
- The pipeline stages are started on their own threads with calls to `stage.start()`.
- The main thread acts as a feeder, wrapping pages as `ThreadedItem`s and placing them into the first stage's input queue.
- Concurrently, the main thread drains results from the final output queue by repeatedly calling `get_batch()`.
- The system monitors an optional `document_timeout`; if the total conversion time exceeds this, the current `run_id` is added to a shared `timed_out_run_ids` set.
- When feeding is complete, the first stage's queue is closed, triggering closure flow downstream.
- The main thread then waits for all stage threads to finish.
- The collected processed pages are coalesced into a fully assembled `DoclingDocument`.

Diagram Title: "Pipeline Execution Sequence"

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Pre as ThreadedPipelineStage (Preprocess)
    participant OCR as ThreadedPipelineStage (OCR)
    participant Layout as ThreadedPipelineStage (Layout)
    participant Table as ThreadedPipelineStage (Table)
    participant Asm as ThreadedPipelineStage (Assemble)
    participant Out as ThreadedQueue (Output)

    Main->>Pre: start()
    Main->>OCR: start()
    Main->>Layout: start()
    Main->>Table: start()
    Main->>Asm: start()

    loop FeedPages
        Main->>Pre: input_queue.put(ThreadedItem)
    end

    loop ParallelProcessing
        Pre->>OCR: output_queue.put(batch)
        OCR->>Layout: output_queue.put(batch)
        Layout->>Table: output_queue.put(batch)
        Table->>Asm: output_queue.put(batch)
        Asm->>Out: output_queue.put(batch)
    end

    loop DrainResults
        Main->>Out: get_batch()
        Out->>Main: batch results
    end

    Main->>Pre: input_queue.close()
    Main->>Pre: stop()
    Main->>OCR: stop()
    Main->>Layout: stop()
    Main->>Table: stop()
    Main->>Asm: stop()
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:646-760]()

---

## Thread Safety and Isolation Guarantees

- Each document conversion is isolated using a unique `run_id` and independent bounded queues created per pipeline invocation.
- Shared heavyweight model instances are initialized once per pipeline and accessed read-only by worker threads.
- Queue capacity enforces backpressure, blocking upstream callers to prevent flooding.
- Queue `close()` semantics propagate downstream signaling termination, avoiding use of sentinel values.
- Errors and timeouts are tracked on each `ThreadedItem`; failed pages are flagged and propagated downstream as no-ops to drain the pipeline.
- Concurrency-safe design supports multiple document conversions in parallel in the same pipeline instance.

Diagram Title: "Run Isolation and Model Sharing"

```mermaid
graph TB
    subgraph PipelineInstance ["StandardPdfPipeline Instance (shared ML models)"]
        Models["Shared Heavyweight Models (read-only)"]
    end
    subgraph RunContext1 ["Conversion Run (run_id=1)"]
        Q1["ThreadedQueue for run_id=1"]
        S1["ThreadedPipelineStage instances"]
    end
    subgraph RunContext2 ["Conversion Run (run_id=2)"]
        Q2["ThreadedQueue for run_id=2"]
        S2["ThreadedPipelineStage instances"]
    end

    Models -.-> S1
    Models -.-> S2
    Q1 --> S1
    Q2 --> S2
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:6-16](), [docling/pipeline/standard_pdf_pipeline.py:469-493]()

---

## Backpressure and Timeout Handling

### Explicit Backpressure

- `ThreadedQueue.put()` is a blocking operation if the queue is full, backing up the upstream producer(s) until the downstream consumer dequeues items.
- This prevents uncontrolled memory buildup and ensures a steady processing rate matching the slowest stage.
- This flow-control is critical for parallel pipelines with heterogeneous stage latencies.

### Timeouts and Cancellation

- The pipeline accepts a per-document `document_timeout` (in seconds).
- The main thread monitors the total elapsed time during conversion.
- Upon timeout expiry, the current run’s `run_id` is recorded in a shared `timed_out_run_ids` set.
- Pipeline stages check this set during `worker_loop` and:
  - When encountering any page with a timed out `run_id`, immediately mark it failed with a timeout error.
  - Output the timed out pages without further processing.
- Upon queue closure, any remaining pages belonging to timed-out runs are flagged as failed.
- This mechanism allows all threads to drain and shut down cleanly despite timeouts.
- The final conversion status reports partial success or failure when timeouts occur.

Sources: [docling/pipeline/standard_pdf_pipeline.py:293-301](), [docling/pipeline/standard_pdf_pipeline.py:682-753]()

---

## Configuration Options for Threaded Pipelines

Tuning batching and queue size optimizes throughput and memory usage.

Key `ThreadedPdfPipelineOptions` parameters include:

| Option             | Default  | Description                                                   |
|--------------------|----------|---------------------------------------------------------------|
| `ocr_batch_size`    | 64       | Number of pages per batch for OCR stage                       |
| `layout_batch_size` | 64       | Number of pages per batch for layout detection stage         |
| `table_batch_size`  | 4        | Number of pages per batch for table structure model           |
| `queue_max_size`    | 512      | Max items allowed in the queues connecting pipeline stages    |
| `document_timeout`  | None     | Timeout in seconds for per-document processing; disables if None|

Customizing these values balances batch latency, CPU/GPU utilization, and memory consumption.

Sources: [docling/datamodel/pipeline_options.py:50-100](), [docling/pipeline/standard_pdf_pipeline.py:586-643]()

---

## Relation to Docling Components

### Mapping Docling Natural Language Pipeline Concepts to Code Entities

Diagram Title: "Conceptual to Code Entity Mapping for Threaded Pipelines"

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concepts["Conceptual Pipeline Stages:\nPreprocess -> OCR -> Layout -> Table -> Assemble"]
    end

    subgraph "Code Entity Space"
        StageClass["ThreadedPipelineStage"]
        ItemClass["ThreadedItem envelope"]
        QueueClass["ThreadedQueue bounded queue"]
        PipelineClass["StandardPdfPipeline execution orchestrator"]

        StageClass --> QueueClass
        QueueClass --> StageClass
        StageClass --> ItemClass
        PipelineClass --> StageClass
    end

    Concepts --> PipelineClass
```

- The `StandardPdfPipeline` class orchestrates the pipeline lifecycle, thread management, and document assembly.
- Each stage corresponds to a `ThreadedPipelineStage` that wraps an underlying model callable.
- `ThreadedItem` instances encapsulate page data and associated metadata traversing throughout.
- Stages communicate exclusively via bounded `ThreadedQueue` instances implementing blocking operations and flow control.

Sources: [docling/pipeline/standard_pdf_pipeline.py:1-45](), [docling/pipeline/standard_pdf_pipeline.py:115-352]()

---

## Summary

Docling’s threaded pipeline architecture applies a staged, batch-oriented concurrent processing model to PDF conversion, leveraging `ThreadedPipelineStage` worker threads linked by bounded `ThreadedQueue`s.

- It enables parallel execution of OCR, layout, table, and assembly stages producing high throughput on available resources.
- The design enforces per-conversion run isolation and safe concurrency.
- Explicit queue backpressure and batch-timeout controls provide predictable resource use and latency.
- Structured error handling and per-run timeout handling ensure robust and graceful pipeline shutdown.
- This architecture underpins the default standard PDF pipeline (`StandardPdfPipeline`) in Docling, suitable for both CPU and GPU environments, and supports scaling to large or multiple documents concurrently.

Sources: [docling/pipeline/standard_pdf_pipeline.py:1-17]()

---

# References

- `docling/pipeline/standard_pdf_pipeline.py` (lines 1-198, 270-352, 469-493, 586-760)
- `docling/datamodel/pipeline_options.py` (lines 50-100)
- `docling/pipeline/threaded_standard_pdf_pipeline.py` (line 7)
- `tests/test_threaded_pipeline.py` (lines 1-212)

---

# Page: VLM Pipeline

# VLM Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/datamodel/vlm_prompts.py](docling/datamodel/vlm_prompts.py)
- [docling/experimental/__init__.py](docling/experimental/__init__.py)
- [docling/experimental/datamodel/__init__.py](docling/experimental/datamodel/__init__.py)
- [docling/experimental/datamodel/threaded_layout_vlm_pipeline_options.py](docling/experimental/datamodel/threaded_layout_vlm_pipeline_options.py)
- [docling/experimental/pipeline/__init__.py](docling/experimental/pipeline/__init__.py)
- [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py](docling/experimental/pipeline/threaded_layout_vlm_pipeline.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/examples/experimental/demo_layout_vlm.py](docs/examples/experimental/demo_layout_vlm.py)
- [docs/examples/legacy/vlm_pipeline_api_model_legacy.py](docs/examples/legacy/vlm_pipeline_api_model_legacy.py)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



The VLM Pipeline provides vision-language model (VLM) based document processing capabilities for converting documents—primarily PDFs and images—into structured, machine-readable formats. This pipeline harnesses powerful AI models that integrate visual and textual understanding, interpreting page images through prompt-driven inference to generate semantic, layout-aware outputs.

The pipeline supports multiple backend technologies covering local models (HuggingFace Transformers, MLX optimized for Apple Silicon, vLLM scalable inference) and remote API services (OpenAI-compatible endpoints such as LM Studio, Ollama, WatsonX.ai). While a new runtime system built around `VlmConvertOptions` [docling/datamodel/pipeline_options.py:48-49]() and the `VlmConvertModel` stage [docling/pipeline/vlm_pipeline.py:63-66]() is now the preferred architecture, the legacy path with older inline and API VLM models remains supported for backward compatibility.

Sources: [docling/pipeline/vlm_pipeline.py:76-130](), [docling/pipeline/vlm_pipeline.py:81-177](), [docling/datamodel/pipeline_options.py:48-49]()

---

## Architecture Overview

At its core, the VLM Pipeline is implemented by the `VlmPipeline` class, which extends `PaginatedPipeline`, orchestrating per-page vision-language inference and assembling results into a fully structured `DoclingDocument`.

### Core Components

- **`VlmPipeline`**: Implements page-wise document conversion using VLM models [docling/pipeline/vlm_pipeline.py:89-99](). Supports both a new runtime system (`VlmConvertModel`) and legacy model paths [docling/pipeline/vlm_pipeline.py:136-177]().
- **`VlmConvertModel`**: Central inference stage implementing model execution, prompt preparation, and response handling [docling/pipeline/vlm_pipeline.py:136-167]().
- **Legacy Models**: Support for inline local models (`HuggingFaceTransformersVlmModel`, `HuggingFaceMlxModel`) and remote API models (`ApiVlmModel`) [docling/pipeline/vlm_pipeline.py:64-68]().
- **Configuration Options**: Configuration via `VlmPipelineOptions` and its nested options, which can be `VlmConvertOptions`, `InlineVlmOptions`, or `ApiVlmOptions` [docling/datamodel/pipeline_options_vlm_model.py:30-65]().
- **`ResponseFormat`**: Controls output style — e.g., DocTags XML, Markdown, HTML, Plain Text, and specialized formats like DeepSeekOCR Markdown [docling/datamodel/pipeline_options_vlm_model.py:104-118]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Pipeline Class [docling/pipeline/vlm_pipeline.py]"
        VP["VlmPipeline"]
        VP_INIT["_initialize_new_runtime_system()"]
        VP_LEGACY["_initialize_legacy_vlm_models()"]
    end
    
    subgraph "Model Stages [docling/models/stages/vlm_convert/]"
        VCM["VlmConvertModel"]
        HF_MODEL["HuggingFaceTransformersVlmModel"]
        MLX_MODEL["HuggingFaceMlxModel"]
        API_MODEL["ApiVlmModel"]
    end
    
    subgraph "Configuration [docling/datamodel/pipeline_options_vlm_model.py]"
        VLM_OPTS["VlmPipelineOptions"]
        VCONV_OPTS["VlmConvertOptions"]
        INLINE_OPTS["InlineVlmOptions"]
        API_OPTS["ApiVlmOptions"]
    end
    
    subgraph "Formats [docling/datamodel/pipeline_options_vlm_model.py]"
        DOCTAGS["ResponseFormat.DOCTAGS"]
        MARKDOWN["ResponseFormat.MARKDOWN"]
        HTML["ResponseFormat.HTML"]
        DS_OCR["ResponseFormat.DEEPSEEKOCR_MARKDOWN"]
    end
    
    VP --> VP_INIT
    VP --> VP_LEGACY
    
    VLM_OPTS --> VCONV_OPTS
    VLM_OPTS --> INLINE_OPTS
    VLM_OPTS --> API_OPTS
    
    VP_INIT --> VCM
    VP_LEGACY --> HF_MODEL
    VP_LEGACY --> MLX_MODEL
    VP_LEGACY --> API_MODEL
    
    VCM --> DOCTAGS
    VCM --> MARKDOWN
    VCM --> HTML
    VCM --> DS_OCR
```

Sources: [docling/pipeline/vlm_pipeline.py:76-130](), [docling/datamodel/pipeline_options_vlm_model.py:104-118]()

---

## VLM Model Backend Implementations

The pipeline supports a variety of backend implementations corresponding to different inference frameworks and deployment scenarios:

### New Runtime System — `VlmConvertModel`

- The modern, unified runtime utilizes `VlmConvertOptions` for pipeline configuration [docling/pipeline/vlm_pipeline.py:94-96]().
- The pipeline method `_initialize_new_runtime_system()` sets up `self.build_pipe` with a single `VlmConvertModel` stage which handles all inference via a runtime system abstracting model details and execution [docling/pipeline/vlm_pipeline.py:136-167]().

### Legacy Paths

- `_initialize_legacy_vlm_models()` initializes `build_pipe` with legacy model classes based on `InlineVlmOptions` or `ApiVlmOptions` [docling/pipeline/vlm_pipeline.py:171-177]().
- Deprecated but still functional for backward compatibility; users are encouraged to migrate to the new runtime design [docling/pipeline/vlm_pipeline.py:179-181]().

### Supported Backends

| Model Class                      | Description                                                                | Typical Use Case                                           |
|---------------------------------|----------------------------------------------------------------------------|------------------------------------------------------------|
| `HuggingFaceTransformersVlmModel`  | Local inference via HuggingFace Transformers (CPU/CUDA/XPU) [docling/pipeline/vlm_pipeline.py:65-67]() | Local offline processing/research                          |
| `HuggingFaceMlxModel`              | MLX framework optimized for Apple Silicon GPUs [docling/pipeline/vlm_pipeline.py:68]() | Mac M1/M2/M3 devices                                      |
| `ApiVlmModel`                     | Remote API inference (LM Studio, Ollama, OpenAI-compatible) [docling/pipeline/vlm_pipeline.py:64]() | Cloud or local HTTP API inference                          |
| `VlmConvertModel`                 | New runtime stage wrapping inference engines with runtime and config [docling/pipeline/vlm_pipeline.py:63]() | Recommended primary stage for all new workflows            |

Sources: [docling/pipeline/vlm_pipeline.py:91-177](), [docling/datamodel/stage_model_specs.py:20-209](), [docling/datamodel/pipeline_options_vlm_model.py:130-209]()

---

## Prompt Construction and Response Parsing

### Prompt Construction

- The pipeline uses `vlm_options` of type `BaseVlmOptions` or its subclasses to build the prompt for each input page via `BaseVlmOptions.build_prompt()` [docling/datamodel/pipeline_options_vlm_model.py:30-98]().
- The default prompt can be overridden or augmented depending on the pipeline or backend implementation.
- For the experimental `ThreadedLayoutVlmPipeline`, the prompt is enriched with layout object tags derived from detected clusters to provide spatial cues, improving model output structure and fidelity [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:117-170]().

### Response Parsing per Format

| Response Format               | Description                                         | Parsing Logic & Target Document Type                                    |
|------------------------------|-----------------------------------------------------|------------------------------------------------------------------------|
| `DOCTAGS`                    | Structured XML-like document tags [docling/datamodel/pipeline_options_vlm_model.py:105]() | Parsed into `DocTagsDocument` which links bounding boxes with textual elements |
| `MARKDOWN`                   | Common Markdown-based text [docling/datamodel/pipeline_options_vlm_model.py:107]() | Parsed via `MarkdownDocumentBackend` [docling/pipeline/vlm_pipeline.py:35]() |
| `HTML`                       | HTML document output [docling/datamodel/pipeline_options_vlm_model.py:110]() | Parsed via `HTMLDocumentBackend` [docling/pipeline/vlm_pipeline.py:34]() |
| `DEEPSEEKOCR_MARKDOWN`       | Markdown with custom DeepSeek OCR annotations [docling/datamodel/pipeline_options_vlm_model.py:108]() | Parsed with `parse_deepseekocr_markdown` utility [docling/pipeline/vlm_pipeline.py:70]() |
| `PLAINTEXT`                  | Raw text output [docling/datamodel/pipeline_options_vlm_model.py:112]() | Uses plain text directly as recognized text without markup              |
| `DOCLANG`                    | DSL-style DocLang markup for fine-grained semantics [docling/datamodel/pipeline_options_vlm_model.py:106]() | Uses `DocLangDocDeserializer` for parsing [docling/pipeline/vlm_pipeline.py:12]() |

### Force Backend Text Option

- When response format is `DOCTAGS` and `force_backend_text=True` in pipeline options, the pipeline ignores the VLM-generated text content [docling/pipeline/vlm_pipeline.py:151-154]().
- Instead, it re-extracts text directly from the backend (e.g., PDF text extraction) confined to bounding boxes predicted by the model's output tags.
- This ensures superior fidelity and accuracy to backend-extracted text while leveraging VLM for layout and structural information.

Sources: [docling/pipeline/vlm_pipeline.py:34-73](), [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:117-170](), [docling/datamodel/pipeline_options_vlm_model.py:80-98]()

---

## Experimental Threaded Layout+VLM Pipeline

Docling includes an experimental pipeline, `ThreadedLayoutVlmPipeline`, designed to improve conversion quality by integrating layout detection with VLM inference in a threaded, two-stage process [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:4-9]().

### Pipeline Overview

1. **Layout Detection Stage**: Detects document elements and produces bounding boxes and labels for layout clusters [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:89-98]().
2. **Prompt Injection**: Converts detected layout clusters into structured XML-like tags embedded in the prompt to the VLM [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:117-170]().
3. **VLM Inference Stage**: The vision-language model uses the augmented prompt to produce structured DocTags output with improved layout awareness.

### Key Characteristics

- Runs the layout and VLM models concurrently using threading and batching to enhance throughput.
- Requires `vlm_options.response_format` to be `DOCTAGS` for compatibility.
- Augments the base prompt `DOCLING_BASE_PAGE_PROMPT` with XML tags representing layout clusters with page-relative bounding box tokens [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:117-170]().

### Layout-Aware Prompt Augmentation Flow

```mermaid
graph TD
    Layout_Model["LayoutObjectDetectionModel"]
    Layout_Output["Detected Clusters<br/>(bbox + labels)"]
    Prompt_Augmentation["Prompt Augmentation Logic<br/>(Inject layout tags with normalized bbox)"]
    VLM_Model["BaseVlmPageModel"]
    VLM_Output["Structured DocTags Output"]

    Layout_Model --> Layout_Output --> Prompt_Augmentation --> VLM_Model --> VLM_Output
```

Sources: [docling/experimental/pipeline/threaded_layout_vlm_pipeline.py:71-170](), [docling/datamodel/vlm_prompts.py:28]()

---

## Pipeline Execution Flow

The `VlmPipeline` manages the conversion of documents into `DoclingDocument` objects on a per-page basis, leveraging the underlying VLM models and parsing logic.

### High-Level Execution Steps

1. **Input loading**: The document (e.g., PDF) is loaded via an abstract backend with pagination handled by `PaginatedPipeline` [docling/pipeline/vlm_pipeline.py:69]().
2. **Page processing**: For each page:
   - The prompt is constructed via `BaseVlmOptions.build_prompt()` [docling/datamodel/pipeline_options_vlm_model.py:82-98]().
   - The VLM model is invoked to generate a text response.
   - The raw response is parsed according to the expected `ResponseFormat` into a page-level `DoclingDocument` or related structure.
   - If `force_backend_text` is active for `DOCTAGS`, text content is re-extracted from the backend to ensure accuracy [docling/pipeline/vlm_pipeline.py:151-154]().
3. **Assembly**: Parsed page documents are merged into a final document representation.
4. **Conversion status**: The conversion is marked as success, partial success, failure, or skipped based on inference outcomes and stop reasons.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Backend [docling/pipeline/base_pipeline.py]"
        INPUT["Input Document (PDF/Image)"]
        BACKEND["AbstractDocumentBackend"]
        PAGINATION["PaginatedPipeline.run()"]
        INPUT --> BACKEND --> PAGINATION
    end

    subgraph "VLM Pipeline [docling/pipeline/vlm_pipeline.py]"
        VP["VlmPipeline"]
        PROMPT["BaseVlmOptions.build_prompt()"]
        INFER["VlmConvertModel"]
        PARSER["Response Parsing based on ResponseFormat"]
        DOC_ASSEMBLY["Assemble DoclingDocument"]
        VP --> PROMPT --> INFER --> PARSER --> DOC_ASSEMBLY
    end

    subgraph "Output Space"
        FINAL_OUTPUT["DoclingDocument Output"]
        DOC_ASSEMBLY --> FINAL_OUTPUT
    end
```

Sources: [docling/pipeline/vlm_pipeline.py:69](), [docling/pipeline/vlm_pipeline.py:136-167](), [docling/datamodel/pipeline_options_vlm_model.py:82-98]()

---

## Conversion Status and Partial Success Handling

The `VlmPipeline` computes a `ConversionStatus` to reflect the inference outcome [docling/datamodel/base_models.py:38-45]():

- **SUCCESS**: The model provided full, valid output for all pages.
- **PARTIAL_SUCCESS**: Some pages encountered issues such as generation truncation (`VlmStopReason.LENGTH`) or content filtering [docling/datamodel/base_models.py:44]().
- **FAILURE** / **SKIPPED**: No usable output was produced, or pipeline processing was opted out.

Handling partial success carefully allows downstream components to react meaningfully to incomplete or truncated conversions.

Sources: [docling/pipeline/vlm_pipeline.py:89-99](), [docling/datamodel/base_models.py:38-45]()

---

# Summary

The VLM Pipeline in Docling is a flexible, extensible framework for converting document pages into richly annotated documents using vision-language models. It provides:

- Multiple inference backends supporting local and remote deployments.
- Flexible prompt construction and parsing with structured output formats.
- Experimental integration with layout models for improved accuracy.
- Explicit support for controlling text extraction fidelity via backend text re-extraction.
- Status management for robust, informative conversion results.

---

# References

- `docling/pipeline/vlm_pipeline.py` [76-177](), [203-283]()
- `docling/datamodel/pipeline_options_vlm_model.py` [30-208]()
- `docling/datamodel/stage_model_specs.py` [10-209]()
- `docling/datamodel/vlm_prompts.py` [6-54]()
- `docling/experimental/pipeline/threaded_layout_vlm_pipeline.py` [71-170]()
- `docling/experimental/datamodel/threaded_layout_vlm_pipeline_options.py` [23-54]()

---

# Page: Simple and Native PDF Pipelines

# Simple and Native PDF Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)
- [tests/test_options.py](tests/test_options.py)

</details>



## Purpose and Scope

This page explains two specialized pipelines in Docling designed for efficient document conversion without complex iterative modeling:

- **SimplePipeline**: For declarative backends that directly produce `DoclingDocument` from structured source formats without iterative page processing or ML models [docling/pipeline/simple_pipeline.py:1-31]().
- **NativePdfPipeline**: A model-free PDF pipeline that directly extracts native PDF text cells and embedded images without layout inference or OCR [docling/pipeline/native_pdf_pipeline.py:1-186]().

These pipelines provide fast, lean conversions suitable for born-digital documents or formats with inherent structure.

---

## SimplePipeline for Declarative Backends

### Overview

The `SimplePipeline` is designed for backends which can parse and convert the entire input document into a complete `DoclingDocument` in one step [docling/pipeline/simple_pipeline.py:12-20](). It avoids iterative page processing typically required for PDFs, making it ideal for formats where document structure is explicit.

Common formats and backends using `SimplePipeline`:

- Office documents (DOCX, PPTX, XLSX) with `MsWordDocumentBackend`, `MsPowerpointDocumentBackend`, `MsExcelDocumentBackend`
- Markup (Markdown, HTML, AsciiDoc) with `MarkdownDocumentBackend` and others
- Structured formats such as CSV, JSON (Docling JSON), XML families (JATS, USPTO, XBRL)
- Email messages (EML, MSG)
- Subtitles (WebVTT)

These all implement a **declarative backend interface** with a direct `convert()` method producing the fully parsed and structured `DoclingDocument` [docling/pipeline/simple_pipeline.py:15-25]().

### Implementation and Data Flow

`SimplePipeline` inherits from `ConvertPipeline` and overrides the `_build_document()` method to call the backend's `convert()` method directly [docling/pipeline/simple_pipeline.py:12-20](). The backend returns a complete `DoclingDocument` that requires no additional pagewise stitching or layout inference.

After obtaining the document, any configured enrichment models (e.g., chart extraction, picture classification) run to enhance the output via `_enrich_document()` [docling/pipeline/base_pipeline.py:103-105](). There is no page iteration or asynchronous threading.

Title: SimplePipeline Execution Flow
```mermaid
sequenceDiagram
    autonumber
    participant DC as "DocumentConverter [docling/document_converter.py]"
    participant SP as "SimplePipeline [docling/pipeline/simple_pipeline.py]"
    participant DB as "DeclarativeDocumentBackend [docling/backend/abstract_backend.py]"
    participant EM as "GenericEnrichmentModel [docling/models/base_model.py]"

    DC->>SP: "execute(in_doc, raises_on_error, progress)"
    activate SP
    SP->>DB: "convert()"
    DB-->>SP: "DoclingDocument"
    SP->>EM: "_enrich_document()"
    SP-->>DC: "ConversionResult"
    deactivate SP
```
Sources: `[docling/pipeline/simple_pipeline.py:1-31](), [docling/document_converter.py:133-193]()`

### Backend `convert()` Details

Declarative backends implement the `convert()` method to directly transform the source format into `DoclingDocument`:

- Markdown backend parses AST nodes into `ParagraphItem`, `HeadingItem`, `TableItem`.
- Office backends parse document XML to extract paragraphs, runs, images, and tables.
- Email backends extract headers and bodies into text and attachments.
- CSV backends map rows and cells directly to table items.

No page-level or spatial analysis is involved [docling/pipeline/simple_pipeline.py:12-25]().

### Configuration

Each supported format defines a `FormatOption` class specifying its backend and pipeline [docling/document_converter.py:133-193](). For formats using declarative backends, this pipeline is set to `SimplePipeline`.

Sources: `[docling/pipeline/simple_pipeline.py:1-31](), [docling/document_converter.py:133-193]()`

---

## NativePdfPipeline: Model-Free PDF Parsing

### Overview

`NativePdfPipeline` is a PDF-only pipeline that extracts the text and images exactly as they appear natively in the PDF, with minimal processing [docling/pipeline/native_pdf_pipeline.py:1-186]():

- Extracts all text cells directly from the PDF backend into `TextItem` with provenance location.
- Converts embedded bitmap images in pages into `PictureItem`.
- Optionally renders page images for storage.
- Produces a raw `DoclingDocument` with no inferred reading order, no OCR, no layout or structural analysis.

This pipeline is ideal for born-digital PDFs where text extraction quality is good and no complex modeling is needed.

### Implementation and Data Flow

`NativePdfPipeline` extends `ConvertPipeline`, implementing `_build_document()` that [docling/pipeline/native_pdf_pipeline.py:96-173]():

- Confirms backend is a `PdfDocumentBackend` (usually `ThreadedDoclingParseDocumentBackend`) [docling/backend/docling_parse_backend.py:1-30]().
- Obtains an iterator over requested `PdfPageBackend` pages via `iter_pdf_page_backends()` [docling/backend/pdf_backend.py:177-200]().
- For each page:
  - Extract all **native textline cells** from the backend's `SegmentedPdfPage` [docling/backend/pdf_backend.py:21-45]().
  - Extract **embedded pictures** [docling/backend/pdf_backend.py:48-50]().
  - Construct a `SegmentedPdfPage` object for each page with these native items.
  - Optionally render full page images to attach.
  - Append page to the final `DoclingDocument`.
- Tracks document and page timeouts, recording errors if iteration is aborted.
- Unloads page resources eagerly after processing [docling/pipeline/base_pipeline.py:159-165]().

Title: NativePdfPipeline Page Processing Flow
```mermaid
sequenceDiagram
    autonumber
    participant DC as "DocumentConverter [docling/document_converter.py]"
    participant NP as "NativePdfPipeline [docling/pipeline/native_pdf_pipeline.py]"
    participant PDFB as "ThreadedDoclingParseDocumentBackend [docling/backend/docling_parse_backend.py]"
    participant PG as "PdfPageBackend [docling/backend/pdf_backend.py]"

    DC->>NP: "execute(in_doc, ...)"
    activate NP
    loop For each page in expected pages
        NP->>PDFB: "load_page(page_no)"
        PDFB-->>PG: "PdfPageBackend"
        NP->>PG: "get_text_cells(), get_page_image()"
        PG-->>NP: "text cells and images"
        NP->>PDFB: "unload()"
    end
    NP-->>DC: "ConversionResult"
    deactivate NP
```
Sources: `[docling/pipeline/native_pdf_pipeline.py:1-186](), [docling/backend/docling_parse_backend.py:1-191](), [docling/backend/pdf_backend.py:21-200]()`

### Key Classes and Methods

- Constructor sets options such as page image generation, image scaling, and thread counts [docling/pipeline/native_pdf_pipeline.py:91-95]().
- `_build_document()` is the core worker method [docling/pipeline/native_pdf_pipeline.py:96-173]():
  - Uses `iter_pdf_page_backends` helper to get page backends [docling/backend/pdf_backend.py:177-200]().
  - Iterates pages, extracting textline cells and pictures from `SegmentedPdfPage`.
  - Aggregates pages into a `DoclingDocument`.
  - Manages document timeouts and page unloads [docling/pipeline/native_pdf_pipeline.py:96-173]().
- Completion status accounts for partial conversion due to timeouts or errors [docling/pipeline/native_pdf_pipeline.py:96-173]().

### Limitations

- No reading order or structural inference is applied; output reflects exactly native PDF text layout.
- No OCR or model-based enrichment (only native PDF text).
- No table or complex layout analysis.
- Intended as a low-overhead alternative for native PDF extraction.

Sources: `[docling/pipeline/native_pdf_pipeline.py:1-186](), [docling/backend/docling_parse_backend.py:1-191]()`

---

## Relation to DocumentConverter and FormatOptions

The `DocumentConverter` class is the main orchestrator for converting documents [docling/document_converter.py:1-50](). It resolves the format and instantiates the appropriate backend and pipeline according to `FormatOptions` [docling/document_converter.py:133-193]().

Example pipeline associations:

| Input Format | FormatOption Class | Backend | Pipeline |
|---|---|---|---|
| PDF (native) | `NativePdfFormatOption` | `ThreadedDoclingParseDocumentBackend` | `NativePdfPipeline` [docling/document_converter.py:133-193]() |
| Markdown, Office, Email | `MarkdownFormatOption`, `WordFormatOption`, etc. | Declarative backends (`MarkdownDocumentBackend`, `MsWordDocumentBackend`, etc.) | `SimplePipeline` [docling/document_converter.py:133-193]() |

Title: Pipeline Dispatch Architecture
```mermaid
graph TD
    DC["DocumentConverter [docling/document_converter.py]"]
    PDF_FMT["InputFormat.PDF"]
    MD_FMT["InputFormat.MD"]
    WORD_FMT["InputFormat.DOCX"]

    PDF_FMT -->|format_options| NPDF_FO["NativePdfFormatOption"]
    MD_FMT -->|format_options| MD_FO["MarkdownFormatOption"]
    WORD_FMT -->|format_options| WORD_FO["WordFormatOption"]

    NPDF_FO -->|pipeline_cls| NATIVEPIPE["NativePdfPipeline [docling/pipeline/native_pdf_pipeline.py]"]
    MD_FO -->|pipeline_cls| SIMPLEPIPE["SimplePipeline [docling/pipeline/simple_pipeline.py]"]
    WORD_FO -->|pipeline_cls| SIMPLEPIPE

    NATIVEPIPE -->|backend| PDFBE["ThreadedDoclingParseDocumentBackend [docling/backend/docling_parse_backend.py]"]
    SIMPLEPIPE -->|backend| MD_BACK["MarkdownDocumentBackend"]
    SIMPLEPIPE -->|backend| WORD_BACK["MsWordDocumentBackend"]
```
Sources: `[docling/document_converter.py:133-193](), [docling/pipeline/native_pdf_pipeline.py:1-30](), [docling/pipeline/simple_pipeline.py:1-30]()`

---

## Summary Table: Pipeline Characteristics

| Pipeline | Backend Type | Processing Style | Model Use | Output | Use Cases |
|---|---|---|---|---|---|
| `SimplePipeline` [docling/pipeline/simple_pipeline.py:1-31]() | DeclarativeDocumentBackend [docling/backend/abstract_backend.py:69-89]() | Single-step conversion | No model inference | Full `DoclingDocument` from backend | Office docs, Markdown, Email, CSV |
| `NativePdfPipeline` [docling/pipeline/native_pdf_pipeline.py:1-186]() | PdfDocumentBackend [docling/backend/pdf_backend.py:128-176]() | Page-wise native extraction | Model-free (no OCR/layout) | Native PDF text cells and images | Raw born-digital PDFs |

Sources: `[docling/pipeline/simple_pipeline.py:1-31](), [docling/pipeline/native_pdf_pipeline.py:1-186](), [docling/backend/pdf_backend.py:128-176]()`

---

## Sources

- `[docling/pipeline/simple_pipeline.py:1-31]()`
- `[docling/pipeline/native_pdf_pipeline.py:1-186]()`
- `[docling/backend/abstract_backend.py:69-89]()`
- `[docling/document_converter.py:133-193]()`
- `[docling/backend/docling_parse_backend.py:1-191]()`
- `[docling/backend/pdf_backend.py:21-200]()`
- `[docling/pipeline/base_pipeline.py:57-156]()`

---

# Page: ASR and Video Pipelines

# ASR and Video Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/asr_model_specs.py](docling/datamodel/asr_model_specs.py)
- [docling/datamodel/pipeline_options_asr_model.py](docling/datamodel/pipeline_options_asr_model.py)
- [docling/pipeline/asr_pipeline.py](docling/pipeline/asr_pipeline.py)
- [docling/pipeline/asr_transcriber.py](docling/pipeline/asr_transcriber.py)
- [docling/pipeline/video_pipeline.py](docling/pipeline/video_pipeline.py)
- [docling/utils/video_frame_sampling.py](docling/utils/video_frame_sampling.py)
- [docs/usage/processing_audio_media.md](docs/usage/processing_audio_media.md)
- [tests/test_asr_api.py](tests/test_asr_api.py)
- [tests/test_asr_pipeline.py](tests/test_asr_pipeline.py)
- [tests/test_video_frame_sampling.py](tests/test_video_frame_sampling.py)
- [tests/test_video_pipeline.py](tests/test_video_pipeline.py)

</details>



## Purpose and Scope

This section documents the **ASR (Automatic Speech Recognition) Pipeline** and **Video Pipeline** in Docling, which transcribe audio and video media into structured `DoclingDocument` text representations. The ASR pipeline focuses on audio-only transcription, while the Video pipeline transcribes the audio track embedded in video files and additionally samples representative video frames to produce enriched multimedia documents. Both pipelines utilize Whisper-based models with optimized backends, such as native Whisper (PyTorch), MLX Whisper (optimized for Apple Silicon), the experimental WhisperS2T backend (CTranslate2), and OpenAI-compatible remote API services [docling/pipeline/asr_pipeline.py:33-77](), [docling/pipeline/asr_transcriber.py:40-73](), [docling/pipeline/video_pipeline.py:104-154]().

These pipelines integrate multi-modal media transcription into Docling's unified document processing ecosystem, enabling downstream workflows such as vector search, summarization, and document enrichment [docs/usage/processing_audio_media.md:1-15]().

Sources: [docling/pipeline/asr_pipeline.py:33-77](), [docling/pipeline/asr_transcriber.py:40-73](), [docling/pipeline/video_pipeline.py:104-154](), [docs/usage/processing_audio_media.md:1-15]()

---

## Architecture Overview

Docling’s ASR and Video pipelines follow a modular design separated into transcription engines, pipeline orchestration, and media-specific preprocessing or postprocessing.

### ASR Pipeline Components

| Component | Role | Code Location |
| :--- | :--- | :--- |
| `AsrPipeline` | Main transcription pipeline class for audio files | `AsrPipeline` class [docling/pipeline/asr_pipeline.py:33-77]() |
| `_AsrTranscriber` | Abstract transcription interface implemented by backends | `_AsrTranscriber` [docling/pipeline/asr_transcriber.py:17-30]() |
| `_AsrModelFactory` | Factory that instantiates the appropriate ASR backend | `_AsrModelFactory` [docling/pipeline/asr_transcriber.py:17-30]() |
| `_NativeWhisperModel` | Native PyTorch Whisper implementation (OpenAI Whisper) | `_NativeWhisperModel` [docling/pipeline/asr_transcriber.py:190-205]() |
| `_MlxWhisperModel` | MLX Whisper backend optimized for Apple Silicon (MPS) | `_MlxWhisperModel` [docling/pipeline/asr_transcriber.py:386-485]() |
| `_WhisperS2TModel` | WhisperS2T backend powered by CTranslate2 (experimental) | `_WhisperS2TModel` [docling/pipeline/asr_transcriber.py:486-545]() |
| `_ApiAsrModel` | Remote transcription via OpenAI-compatible endpoints | `_ApiAsrModel` [docling/pipeline/asr_transcriber.py:546-620]() |
| `NoOpBackend` | Dummy backend placeholder used for audio input | `NoOpBackend` [docling/backend/noop_backend.py:1-50]() (referenced) |
| `AsrPipelineOptions` | Pipeline configuration data model | `AsrPipelineOptions` [docling/datamodel/pipeline_options.py:100-105]() |

### Video Pipeline Components

| Component | Role | Code Location |
| :--- | :--- | :--- |
| `VideoPipeline` | Transcribes video audio, samples frames, merges results | `VideoPipeline` class [docling/pipeline/video_pipeline.py:104-154]() |
| `VideoFrame` | Data model representing a sampled video frame | `VideoFrame` [docling/utils/video_frame_sampling.py:30-60]() |
| `FixedIntervalFrameSampler` | Samples frames at regular time intervals | `FixedIntervalFrameSampler` [docling/utils/video_frame_sampling.py:35-65]() |
| `SimpleSceneChangeFrameSampler` | Samples frames by detecting scene changes using pixel differences | `SimpleSceneChangeFrameSampler` [docling/utils/video_frame_sampling.py:35-65]() |

Sources: [docling/pipeline/asr_pipeline.py:33-77](), [docling/pipeline/asr_transcriber.py:17-30](), [docling/pipeline/video_pipeline.py:104-154](), [docling/utils/video_frame_sampling.py:30-65]()

---

### Natural Language to Code Entity Mapping Diagram

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    AUDIO["Audio/Video Input"]
    TRANSCRIPT["Transcription Task"]
    MODELSELECT["Model Selection"]
    AUDIOEXTRACT["Audio & Video Media Extraction"]
    FRAMESAMPLE["Frame Sampling (Video)"]
  end

  subgraph "CodeEntitySpace"
    DC["DocumentConverter"]
    AP["AsrPipeline"]
    VP["VideoPipeline"]
    NB["NoOpBackend"]
    AMF["_AsrModelFactory"]
    AM["_NativeWhisperModel"]
    MM["_MlxWhisperModel"]
    WS2T["_WhisperS2TModel"]
    APIM["_ApiAsrModel"]
    DF["DoclingDocument"]
    AFO["AudioFormatOption"]
    VFS["FixedIntervalFrameSampler"]
    SCS["SimpleSceneChangeFrameSampler"]
    VF["VideoFrame"]
  end

  AUDIO -->|routes| NB
  AUDIO -->|routes| AP
  AUDIO -->|routes| VP

  DC -->|uses input format options| AFO
  AFO -->|routes to| AP
  DC -->|routes to| VP

  AP -->|uses backend| NB
  AP -->|creates model| AMF
  AMF -->|creates| AM
  AMF -->|creates| MM
  AMF -->|creates| WS2T
  AMF -->|creates| APIM
  AP -->|outputs| DF

  VP -->|uses ASR pipeline| AP
  VP -->|samples frames| VFS
  VP -->|samples frames| SCS
  VFS -->|produces| VF
  SCS -->|produces| VF
  VF --> DF
```

Sources: [docling/pipeline/asr_pipeline.py:33-77](), [docling/pipeline/asr_transcriber.py:17-30](), [docling/utils/video_frame_sampling.py:30-65](), [tests/test_asr_pipeline.py:42-55]()

---

## Audio Backend: NoOpBackend

Audio inputs, including those extracted from video files, are processed with the `NoOpBackend`. This backend acts as a simple container for the audio source without performing page- or layout-level processing.

| Aspect | Description |
| :--- | :--- |
| Backend class | `NoOpBackend` |
| Supported formats | Audio: WAV, MP3, M4A, AAC, OGG, FLAC. Video (audio track extracted): MP4, AVI, MOV, MKV, WEBM [docs/usage/processing_audio_media.md:9-15]() |
| Pagination | No paging support; audio is treated as a single media stream |
| In-memory stream | Supports in-memory audio streams via `path_or_stream` parameter |

This backend contract is enforced by `AsrPipeline.is_backend_supported()` returning `True` exclusively for `NoOpBackend` instances [docling/pipeline/asr_pipeline.py:76-77]().

Sources: [docling/pipeline/asr_pipeline.py:76-77](), [docs/usage/processing_audio_media.md:9-15](), [tests/test_asr_pipeline.py:151-166]()

---

## ASR Pipeline Processing Flow

The `AsrPipeline` orchestrates transcription by dispatching to an appropriate Whisper model wrapped in a transcriber abstraction.

### Execution Flow Diagram

```mermaid
graph TD
  Start["AsrPipeline._build_document(conv_res)"] --> FactoryCreate["_AsrModelFactory.create(options)"]
  FactoryCreate --> ModelRun["_AsrTranscriber.run(conv_res)"]
  ModelRun --> CheckStream{"Input is stream?"}
  CheckStream -->|Yes| WriteTmp["Write audio stream to temporary file"]
  CheckStream -->|No| Transcribe["Model.transcribe(audio_path)"]
  WriteTmp --> Transcribe
  Transcribe --> ProcessConv["_process_conversation(conversation, conv_res)"]
  ProcessConv --> AdjustZeroDur["Adjust zero-duration segments with epsilon 0.001s"]
  AdjustZeroDur --> AddTexts["Add text segments to DoclingDocument"]
  AddTexts --> DetermineStatus["_determine_status(conv_res)"]
  DetermineStatus --> End["Return ConversionResult with DoclingDocument"]
```

### Details

- **Model Initialization**: `_AsrModelFactory` analyzes `AsrPipelineOptions.asr_options` and the hardware environment to instantiate the appropriate transcriber backend (`_NativeWhisperModel`, `_MlxWhisperModel`, `_WhisperS2TModel`, or `_ApiAsrModel`) [docling/pipeline/asr_pipeline.py:33-44](), [docling/pipeline/asr_transcriber.py:17-30]().
- **Input Handling**: If input audio is given as a stream instead of a file path, it is saved to a temporary file for compatibility with Whisper inference interfaces [docling/pipeline/asr_transcriber.py:100-140]().
- **Transcription**: The backend transcribes the audio, yielding conversation segments containing text, timestamps, and optional speaker labels.
- **Zero-duration Segment Correction**: Segments where `end_time <= start_time` with non-empty text are adjusted by adding `ZERO_DURATION_SEGMENT_EPS` (0.001 seconds) to `end_time` [docling/pipeline/asr_transcriber.py:54-60](), [docling/pipeline/asr_transcriber.py:101-111]().
- **Document Construction**: Valid segments are added via `conv_res.document.add_text()` with metadata attached via `TrackSource` [docling/pipeline/asr_transcriber.py:113-131]().
- **Status Determination**: Returns `SUCCESS` if text exists, `PARTIAL_SUCCESS` if empty without errors, and `FAILURE` on errors [docling/pipeline/asr_pipeline.py:54-64]().

Sources: [docling/pipeline/asr_pipeline.py:33-74](), [docling/pipeline/asr_transcriber.py:54-140]()

---

## ASR Model Backends

Docling supports multiple Whisper backend implementations selectable by pipeline configuration and hardware detection.

| Backend | Class Name | Description | Supported Hardware |
| :--- | :--- | :--- | :--- |
| Native Whisper | `_NativeWhisperModel` | Official OpenAI PyTorch Whisper model | CPU, CUDA [docling/pipeline/asr_transcriber.py:190-205]() |
| MLX Whisper | `_MlxWhisperModel` | MLX Whisper optimized for Apple Silicon MPS devices | Apple Silicon (MPS) [docling/pipeline/asr_transcriber.py:386-400]() |
| WhisperS2T | `_WhisperS2TModel` | Experimental Whisper backend via CTranslate2 | CPU, CUDA (no MPS) [docling/pipeline/asr_transcriber.py:486-500]() |
| API ASR | `_ApiAsrModel` | Remote OpenAI-compatible `/audio/transcriptions` endpoint | Remote Service [docling/pipeline/asr_transcriber.py:546-570]() |

### Backend Selection Logic

- MLX Whisper activates automatically if Apple Silicon MPS is available and `mlx-whisper` is installed [docling/datamodel/asr_model_specs.py:25-77]().
- Native Whisper acts as the default fallback backend [docling/datamodel/asr_model_specs.py:78-89]().
- WhisperS2T and API ASR backends are opt-in and not auto-selected [docling/datamodel/asr_model_specs.py:61-63]().
- All local backends require the `ffmpeg` binary present on system `PATH` [docling/pipeline/asr_transcriber.py:62-67]().

Sources: [docling/datamodel/asr_model_specs.py:25-90](), [docling/pipeline/asr_transcriber.py:62-67](), [docling/pipeline/asr_transcriber.py:190-570]()

---

## Pipeline Configuration

`AsrPipelineOptions` integrates pipeline control parameters and ASR model configurations (`InlineAsrOptions`, `ApiAsrOptions`) [docling/datamodel/pipeline_options_asr_model.py:40-75]().

| Option | Description |
| :--- | :--- |
| `repo_id` | HuggingFace model repository ID or preset (e.g. `openai/whisper-tiny`) [docling/datamodel/pipeline_options_asr_model.py:158-166]() |
| `inference_framework` | Enum value selecting backend: `WHISPER`, `MLX`, `WHISPER_S2T` [docling/datamodel/pipeline_options_asr_model.py:54-59]() |
| `language` | Optional ISO 639-1 code to specify transcription language [docling/datamodel/pipeline_options_asr_model.py:105-114]() |
| `word_timestamps` | Whether to generate word-level timestamps [docling/datamodel/pipeline_options_asr_model.py:124-132]() |
| `temperature` | Sampling temperature controlling generation randomness [docling/datamodel/pipeline_options_asr_model.py:187-191]() |

Sources: [docling/datamodel/pipeline_options_asr_model.py:40-191](), [docling/datamodel/pipeline_options.py:100-105]()

---

## Video Pipeline and Frame Sampling

The `VideoPipeline` extends transcription by supporting video files natively through three main steps:

1. **Audio Extraction**: Extracts audio to 16kHz mono WAV using `ffmpeg` [docling/pipeline/video_pipeline.py:86-102]().
2. **Frame Sampling**: Extracts representative frames using `FixedIntervalFrameSampler` or `SimpleSceneChangeFrameSampler` [docling/utils/video_frame_sampling.py:35-65]().
3. **Document Assembly**: Merges transcribed text segments and sampled frames into a unified `DoclingDocument` [docling/pipeline/video_pipeline.py:150-154]().

### Frame Sampling Strategies

| Sampler | Description | Reference |
| :--- | :--- | :--- |
| `FixedIntervalFrameSampler` | Extracts one frame every N seconds | [docling/utils/video_frame_sampling.py:35-65]() |
| `SimpleSceneChangeFrameSampler` | Detects scene boundaries via pixel-difference heuristics | [docling/utils/video_frame_sampling.py:35-65]() |

Frames are represented by `VideoFrame`, holding a `PIL.Image` instance, timestamp, and optional scene ID [docling/utils/video_frame_sampling.py:30-60]().

Sources: [docling/pipeline/video_pipeline.py:86-154](), [docling/utils/video_frame_sampling.py:30-65]()

---

## References and Further Reading

- ASR Pipeline usage and examples: [docs/usage/processing_audio_media.md]()  
- ASR Model Specifications and auto-selection: [docling/datamodel/asr_model_specs.py]()  
- ASR Pipeline core logic: [docling/pipeline/asr_pipeline.py]()  
- ASR Transcriber implementations: [docling/pipeline/asr_transcriber.py]()  
- Video Frame Sampling algorithms: [docling/utils/video_frame_sampling.py]()  
- Video Pipeline implementation: [docling/pipeline/video_pipeline.py]()  

Sources: [docs/usage/processing_audio_media.md:1-159](), [docling/datamodel/asr_model_specs.py:1-92](), [docling/pipeline/asr_pipeline.py:1-77](), [docling/pipeline/asr_transcriber.py:1-140](), [docling/utils/video_frame_sampling.py:1-65](), [docling/pipeline/video_pipeline.py:104-154]()

---

# Page: Post-Processing and Enrichment

# Post-Processing and Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/models/postprocessing/__init__.py](docling/models/postprocessing/__init__.py)
- [docling/models/postprocessing/list_marker_processor.py](docling/models/postprocessing/list_marker_processor.py)
- [docling/models/postprocessing/reading_order_rb.py](docling/models/postprocessing/reading_order_rb.py)
- [docling/models/stages/heading_hierarchy/__init__.py](docling/models/stages/heading_hierarchy/__init__.py)
- [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py](docling/models/stages/heading_hierarchy/heading_hierarchy_model.py)
- [docling/models/stages/page_preprocessing/page_preprocessing_model.py](docling/models/stages/page_preprocessing/page_preprocessing_model.py)
- [docling/models/stages/reading_order/readingorder_model.py](docling/models/stages/reading_order/readingorder_model.py)
- [docling/pipeline/legacy_standard_pdf_pipeline.py](docling/pipeline/legacy_standard_pdf_pipeline.py)
- [docling/utils/font_style.py](docling/utils/font_style.py)
- [docling/utils/layout_postprocessor.py](docling/utils/layout_postprocessor.py)
- [docs/examples/heading_levels.py](docs/examples/heading_levels.py)
- [docs/usage/heading_levels.md](docs/usage/heading_levels.md)
- [tests/data/pdf/groundtruth/right_to_left_03.json](tests/data/pdf/groundtruth/right_to_left_03.json)
- [tests/data/pdf/groundtruth/right_to_left_03.md](tests/data/pdf/groundtruth/right_to_left_03.md)
- [tests/data/pdf/groundtruth/table_misidentified_as_form.pages.meta.json](tests/data/pdf/groundtruth/table_misidentified_as_form.pages.meta.json)
- [tests/test_font_style.py](tests/test_font_style.py)
- [tests/test_heading_hierarchy.py](tests/test_heading_hierarchy.py)
- [tests/test_heading_hierarchy_pdf.py](tests/test_heading_hierarchy_pdf.py)
- [tests/test_layout_postprocessor.py](tests/test_layout_postprocessor.py)
- [tests/test_listitem_marker_model.py](tests/test_listitem_marker_model.py)
- [tests/test_reading_order.py](tests/test_reading_order.py)
- [tests/test_readingorder_table_orientation.py](tests/test_readingorder_table_orientation.py)
- [tests/test_skip_cell_extraction.py](tests/test_skip_cell_extraction.py)

</details>



## Purpose and Scope

This page details the post-processing and enrichment stages in the Docling pipeline that refine and enrich document content after core extraction stages (preprocessing, OCR, layout detection, and table structure) have completed. These stages produce a cleaner structural representation and add semantic annotations to the final `DoclingDocument` output.

Key responsibilities covered here include:
- Layout post-processing leveraging spatial indexing and heuristics to resolve overlapping predicted regions and merge or discard conflicting clusters [docling/utils/layout_postprocessor.py:108-182]().
- Inferring and assigning hierarchical levels to section headers via `HeadingHierarchyModel` [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]().
- Processing list markers via `ListItemMarkerProcessor` to enhance structured recognition of list items [docling/models/stages/reading_order/readingorder_model.py:50-52]().
- Determining reading order of detected content elements via `ReadingOrderModel` and rule-based predictors [docling/models/stages/reading_order/readingorder_model.py:72-108](), [docling/models/postprocessing/reading_order_rb.py:17-79]().
- Running the enrichment pipeline applying additional AI/ML models such as picture classification, description, chart extraction, and code/formula detection [docling/pipeline/base_pipeline.py:68-128]().

Sources: `docling/utils/layout_postprocessor.py:108-182]`, `[docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]`, `[docling/models/stages/reading_order/readingorder_model.py:50-108]`, `[docling/models/postprocessing/reading_order_rb.py:17-79]`, `[docling/pipeline/base_pipeline.py:68-128]()`.

---

## Post-Processing and Enrichment Flow

Post-processing is executed after assembly of per-page clusters and prior to final `DoclingDocument` export.

The overall stage ordering after assembly is:
1. Layout Postprocessing (`LayoutPostprocessor`) [docling/utils/layout_postprocessor.py:108-182]()
2. Reading Order prediction and sorting (`ReadingOrderModel`) [docling/models/stages/reading_order/readingorder_model.py:72-108]()
3. Heading Hierarchy inference (`HeadingHierarchyModel`) [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]()
4. Document build to `DoclingDocument`
5. Enrichment pipeline (`BasePipeline._enrich_document`) [docling/pipeline/base_pipeline.py:68-128]()

Diagram: Post-Processing and Enrichment Flow (Bridging Natural Language Space to Code Entity Space)

```mermaid
graph TB
    subgraph "Code Entity Space: Core Pipeline & Assembly"
        Assemble["PageAssembleModel<br/>(StandardPdfPipeline)"]
    end

    subgraph "Code Entity Space: Post-Processing Phase"
        LayoutPost["LayoutPostprocessor<br/>(docling/utils/layout_postprocessor.py)"]
        ReadingOrder["ReadingOrderModel<br/>(docling/models/stages/reading_order/readingorder_model.py)"]
        HeadingHierarchy["HeadingHierarchyModel<br/>(docling/models/stages/heading_hierarchy/heading_hierarchy_model.py)"]
        BuildDoc["DoclingDocument Build<br/>(Structured Nodes & Layers)"]
    end

    subgraph "Code Entity Space: Enrichment Pipeline"
        PicClass["DocumentPictureClassifier<br/>(~26 classes)"]
        PicDesc["PictureDescriptionBaseModel<br/>(VLM captions)"]
        ChartExtract["ChartExtractionModelGraniteVision<br/>(Chart CSV conversion)"]
    end

    subgraph "Natural Language Output"
        DoclingDoc["Fully Enriched DoclingDocument<br/>(Markdown, JSON, DocTags)"]
    end

    Assemble --> LayoutPost
    LayoutPost --> ReadingOrder
    ReadingOrder --> HeadingHierarchy
    HeadingHierarchy --> BuildDoc
    BuildDoc --> PicClass
    PicClass --> PicDesc
    PicDesc --> ChartExtract
    ChartExtract --> DoclingDoc
```

*Analysis:* The pipeline transitions raw model bounding boxes through spatial cleanup, sequential reading order sorting, structural heading assignment, document object model construction, and finally semantic enrichment [docling/pipeline/base_pipeline.py:68-128]().

Sources: `[docling/utils/layout_postprocessor.py:108-182]`, `[docling/models/stages/reading_order/readingorder_model.py:72-108]`, `[docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]`, `[docling/pipeline/base_pipeline.py:68-128]()`.

---

## Layout Postprocessing with R-Tree Spatial Indexing

The layout postprocessing step refines predicted clusters by resolving overlaps, merging or removing conflicting clusters, and assigning text cells to clusters correctly [docling/utils/layout_postprocessor.py:108-182]().

### Implementation Details

- The core processing logic resides in the `LayoutPostprocessor` class, which accepts the detected `Page` and a list of `Cluster` objects [docling/utils/layout_postprocessor.py:154-182]().
- Clusters are divided into **regular** and **special** types (such as tables, forms, key-value regions, and pictures) [docling/utils/layout_postprocessor.py:167-170]().
- An **R-tree spatial index** (`BoundingBoxSpatialIndex`) wrapped by `SpatialClusterIndex` allows efficient spatial intersection queries and candidate filtering for overlap tests [docling/utils/layout_postprocessor.py:55-107]().
- A Union-Find data structure (`UnionFind`) groups overlapping clusters into connected components for merging or pruning [docling/utils/layout_postprocessor.py:22-53]().
- Cross-type overlaps (e.g., a picture coinciding with a table or document index) are resolved by dropping the lower-confidence picture cluster, preserving the richer structured label [tests/test_layout_postprocessor.py:152-195]().

Diagram: Spatial Indexing and Clustering Architecture

```mermaid
graph TB
    subgraph "Code Entity Space: Spatial Indexing"
        RTree["BoundingBoxSpatialIndex<br/>(R-tree spatial indexing)"]
        SpatialIndex["SpatialClusterIndex<br/>(docling/utils/layout_postprocessor.py)"]
        UnionFind["UnionFind<br/>(docling/utils/layout_postprocessor.py)"]
    end

    subgraph "Code Entity Space: Postprocessing Execution"
        Clusters["list[Cluster]"]
        LayoutPost["LayoutPostprocessor.postprocess()"]
    end

    Clusters --> SpatialIndex
    SpatialIndex --> RTree
    RTree --> FindCandidates["find_candidates(bbox)"]
    FindCandidates --> CheckOverlap["check_overlap(bbox1, bbox2)"]
    CheckOverlap --> UnionFind
    UnionFind --> LayoutPost
```

**Key Classes and Functions:**

| Class / Function      | Purpose                                                       | Code Location                                 |
|-----------------------|---------------------------------------------------------------|----------------------------------------------|
| `LayoutPostprocessor` | Controls layout refinement, overlap resolution, and cell mapping | [docling/utils/layout_postprocessor.py:108-182]() |
| `SpatialClusterIndex` | Wraps R-tree index, provides efficient spatial intersection queries | [docling/utils/layout_postprocessor.py:55-107]()  |
| `UnionFind`           | Efficient disjoint set for clustering overlapping elements    | [docling/utils/layout_postprocessor.py:22-53]()   |

Sources: `[docling/utils/layout_postprocessor.py:22-182]`, `[tests/test_layout_postprocessor.py:152-195]()`.

---

## Reading Order Model and List Marker Processing

The `ReadingOrderModel` orders page elements into a logical reading sequence, converting assembled clusters into structured reading-order elements (`PageElement`) [docling/models/stages/reading_order/readingorder_model.py:72-108]().

- It integrates `ListItemMarkerProcessor` to recognize and refine list item markers for numbered or bulleted lists [docling/models/stages/reading_order/readingorder_model.py:50-52](), [docling/models/postprocessing/list_marker_processor.py]().
- Rule-based reading order calculations rely on spatial geometry and optional page separators (`SeparatorElement`) managed via R-tree indices (`docling/models/postprocessing/reading_order_rb.py:17-79]`).

Sources: `[docling/models/stages/reading_order/readingorder_model.py:50-108]`, `[docling/models/postprocessing/reading_order_rb.py:17-79]()`.

---

## Heading Hierarchy Inference

The layout stage classifies regions as `SECTION_HEADER` without hierarchical levels (`level` defaults to 1). `HeadingHierarchyModel` infers and assigns these levels [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]().

### Approach Summary

- The model runs immediately after reading order prediction [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-33]().
- Three main signals are consulted in precedence order:
  1. **Bookmarks / PDF Outline:** Authoritative declared document hierarchy [docs/usage/heading_levels.md:51-78]().
  2. **Numbering:** Extracted via `_parse_marker` recognizing families (`part`, `chapter`, `division`, `subdivision`, `article`, `roman_u`, `arabic`, `alpha_u`, `alpha_l`, `roman_l`) and dotted decimal depth [docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:50-139](). Ambiguous single-letter markers are resolved using `_resolve_ambiguous`.
  3. **Visual Style:** Font size, weight, slant, and casing read from PDF cells when bookmarks and numbering are absent [docs/usage/heading_levels.md:115-127]().

Sources: `[docling/models/stages/heading_hierarchy/heading_hierarchy_model.py:10-139]`, `[docs/usage/heading_levels.md:51-127]`, `[tests/test_heading_hierarchy.py:34-67]()`.

---

## Enrichment Pipeline Architecture

The enrichment phase applies semantic models that annotate or transform the `DoclingDocument` [docling/pipeline/base_pipeline.py:68-128]().

- Enrichment models derive from `GenericEnrichmentModel` which defines batch inference and element processability checks [docling/models/base_model.py:150-183]().
- `BaseEnrichmentModel` and `BaseItemAndImageEnrichmentModel` provide foundational capabilities for text-only and visual-context enrichments.

Sources: `[docling/pipeline/base_pipeline.py:68-128]`, `[docling/models/base_model.py:150-183]()`.

---

## Picture Classification, Description, and Chart Extraction

- **Document Picture Classifier:** Annotates `PictureItem`s with ~26 predefined classes (e.g., charts, logos, signatures) using `DocumentPictureClassifier` [docling/models/stages/picture_classifier/document_picture_classifier.py:37-200]().
- **Picture Description Model:** Uses Vision-Language Models (VLMs) to generate captions for filtered images [docling/models/picture_description_base_model.py:87-120]().
- **Chart Extraction:** Converts chart images into structured tabular CSV data using `ChartExtractionModelGraniteVision` when triggered by pipeline options [docling/pipeline/base_pipeline.py:153-192]().

Sources: `[docling/models/stages/picture_classifier/document_picture_classifier.py:37-200]`, `[docling/models/picture_description_base_model.py:87-120]`, `[docling/pipeline/base_pipeline.py:153-192]()`.

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/extraction.py](docling/datamodel/extraction.py)
- [docling/document_extractor.py](docling/document_extractor.py)
- [docling/pipeline/base_extraction_pipeline.py](docling/pipeline/base_extraction_pipeline.py)
- [docling/pipeline/extraction_vlm_pipeline.py](docling/pipeline/extraction_vlm_pipeline.py)
- [docling/utils/pipeline_cache.py](docling/utils/pipeline_cache.py)
- [docs/examples/dpk-ingest-chunk-tokenize.ipynb](docs/examples/dpk-ingest-chunk-tokenize.ipynb)
- [docs/examples/extraction.ipynb](docs/examples/extraction.ipynb)
- [tests/test_extraction.py](tests/test_extraction.py)
- [tests/test_pipeline_cache.py](tests/test_pipeline_cache.py)

</details>



The Extraction Pipeline provides specialized capabilities for extracting structured data from unstructured documents using Vision Language Models (VLMs). Unlike the standard conversion pipeline which produces a `DoclingDocument`, the extraction pipeline maps document content directly into a user-defined schema (template) [docs/examples/extraction.ipynb:16-21]().

## Overview

The extraction system is centered around the `DocumentExtractor` class, which serves as a high-level API for structured data recovery [docling/document_extractor.py:91-100](). It utilizes the `ExtractionVlmPipeline` to process documents page-by-page, converting page images into structured JSON data that conforms to a provided Pydantic model, dictionary, or string template [docling/pipeline/extraction_vlm_pipeline.py:42-160]().

### Key Components

| Component                    | Description                                                                                   |
|-----------------------------|-----------------------------------------------------------------------------------------------|
| `DocumentExtractor`          | The main orchestrator for extraction tasks, managing input routing and pipeline lifecycle. [docling/document_extractor.py:94-185]() |
| `ExtractionVlmPipeline`      | Pipeline implementation that runs a VLM (e.g., NuExtract) to perform extraction by processing page images and parsing JSON output. [docling/pipeline/extraction_vlm_pipeline.py:42-160]() |
| `TransformersExtractionModel`| Model wrapper handling prompt construction and inference using HuggingFace Transformers. [docling/pipeline/extraction_vlm_pipeline.py:49-55]() |
| `ExtractionResult`           | Container for the extraction output, including per-page extracted data, raw text, errors, and overall status. [docling/datamodel/extraction.py:28-42]() |
| `ExtractionTemplateType`     | Type alias supporting templates as `str`, `dict`, `BaseModel`, or `Type[BaseModel]`. [docling/datamodel/extraction.py:41-42]() |
| `ExtractionFormatOption`     | Per-format configuration holding the pipeline class and backend to use. [docling/document_extractor.py:52-70]() |

Sources:  
[docling/document_extractor.py:52-185](),  
[docling/pipeline/extraction_vlm_pipeline.py:39-160](),  
[docling/datamodel/extraction.py:14-42]()

---

## Data Extraction Flow

The extraction process involves taking the input document, determining the appropriate backend to load it, running the extraction pipeline that converts pages into images, invoking VLM inference, and assembling structured data per page.

### Conceptual Data Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant DE as "DocumentExtractor"
    participant EVP as "ExtractionVlmPipeline"
    participant TEM as "TransformersExtractionModel"
    participant B as "DocumentBackend"

    U->>DE: extract(source, template)
    DE->>DE: Select ExtractionFormatOption (backend + pipeline)
    DE->>B: Open document (e.g., PDF, Image)
    DE->>EVP: execute(InputDocument, template)
    EVP->>B: Iterate pages, get images
    EVP->>TEM: process_images([page_image], prompt from template)
    TEM-->>EVP: JSON & raw text outputs
    EVP->>EVP: Parse JSON, store page result
    EVP-->>DE: ExtractionResult with pages data
    DE-->>U: ExtractionResult
```
Sources:  
[docling/document_extractor.py:100-185](),  
[docling/pipeline/extraction_vlm_pipeline.py:42-160]()

### Mapping Natural Language Space to Code Entity Space

```mermaid
graph TD
    User["User (invokes extraction)"]
    Template["ExtractionTemplateType (str, dict, BaseModel)"]
    DocumentExtractor["DocumentExtractor (class)"]
    EVP["ExtractionVlmPipeline (pipeline)"]
    TEM["TransformersExtractionModel (model)"]
    Backend["AbstractDocumentBackend\n(ThreadedDoclingParseDocumentBackend / ImageDocumentBackend)"]

    User-->DocumentExtractor
    Template-- "Input as argument" -->DocumentExtractor
    DocumentExtractor-- "Open document" -->Backend
    DocumentExtractor-- "Create InputDocument" -->EVP
    EVP-- "Iterate pages, extract images" -->Backend
    EVP-- "Run prompt-based model inference" -->TEM
    TEM-- "Return JSON/text extraction" -->EVP
    EVP-- "Assemble ExtractionResult" -->DocumentExtractor
    DocumentExtractor-- "Return ExtractionResult" -->User
```
Sources:  
[docling/document_extractor.py:17-19](),  
[docling/document_extractor.py:94-185](),  
[docling/pipeline/extraction_vlm_pipeline.py:42-160]()

---

## Implementation Details

### DocumentExtractor

The `DocumentExtractor` is a standalone entry point for performing structured extraction on documents [docling/document_extractor.py:94-185]().

- **Allowed Formats:** Supports filtering the input document formats. By default, all formats in `InputFormat` are allowed. Internally, it maintains a map of `InputFormat` to `ExtractionFormatOption`, specifying which backend and pipeline to use for each format [docling/document_extractor.py:112-120]().

- **Pipeline Caching:** Maintains a cache of pipelines keyed by `(pipeline_class, pipeline_options_hash)` to reuse pipelines and avoid expensive re-instantiations. The option hash is computed with a stable serialization hashing function [docling/document_extractor.py:123-125](), [docling/utils/pipeline_cache.py:43-62]().

- **Public Methods:**
  - `extract(source, template, ...)` — Extracts structured data from a single document source and returns an `ExtractionResult`.
  - `extract_all(source_iterable, template, ...)` — Accepts an iterable of sources, yields extraction results for each.

- **Input Handling:** Utilizes the `_DocumentConversionInput` helper class to wrap and validate input sources, apply resource limits (max pages, file size), and specify headers when loading [docling/document_extractor.py:167-170]().

- **Error Handling:** Can raise exceptions or return detailed error info in `ExtractionResult` based on the `raises_on_error` flag. Errors include policy violations such as unsupported formats [docling/document_extractor.py:175-185]().

Sources:  
[docling/document_extractor.py:94-185](),  
[docling/utils/pipeline_cache.py:43-62]()

### ExtractionFormatOption

This Pydantic model configures extraction per format [docling/document_extractor.py:52-70]():

- `pipeline_cls`: The extraction pipeline class (subclass of `BaseExtractionPipeline`), e.g., `ExtractionVlmPipeline`.
- `pipeline_options`: Options for pipeline configuration, defaults to class method `get_default_options()`.
- `backend`: Implementation of the document backend class (e.g., `ThreadedDoclingParseDocumentBackend` for PDF, `ImageDocumentBackend` for images).

The default backend map and pipeline used during extraction are:

| Input Format | Backend                              | Pipeline                 |
|--------------|------------------------------------|--------------------------|
| IMAGE        | `ImageDocumentBackend`              | `ExtractionVlmPipeline`  |
| PDF          | `ThreadedDoclingParseDocumentBackend` | `ExtractionVlmPipeline`  |

An error is raised if no default backend is configured for the input format [docling/document_extractor.py:72-91]().

Sources:  
[docling/document_extractor.py:52-91]()

### ExtractionVlmPipeline

Inherits from `BaseExtractionPipeline` which manages common pipeline lifecycle and error reporting [docling/pipeline/base_extraction_pipeline.py:23-81]().

- **Initialization:** Accepts `VlmExtractionPipelineOptions` holding configuration about the accelerator and VLM model parameters.
- **Model:** Instantiates a `TransformersExtractionModel` that manages interaction with a VLM (like NuExtract), configured with a prompt style and GPU/runtime options [docling/pipeline/extraction_vlm_pipeline.py:43-55]().
- **Extraction Logic:**
  - Extracts page images from the opened document by iterating over document pages. Supports PDF and image backends that provide a page image for each page [docling/pipeline/extraction_vlm_pipeline.py:64-64]() [docling/pipeline/extraction_vlm_pipeline.py:162-185]().
  - Serializes the extraction template (if provided) into a prompt, otherwise uses a default prompt asking to extract all text and structured information as JSON [docling/pipeline/extraction_vlm_pipeline.py:65-69]().
  - Runs inference per page by passing each image and prompt to the VLM model’s `process_images` generator, which yields textual responses [docling/pipeline/extraction_vlm_pipeline.py:73-115]().
  - Attempts to parse the returned text as JSON to obtain structured data. If parsing fails, raw text is included and an error recorded [docling/pipeline/extraction_vlm_pipeline.py:90-92]().
  - Tracks processing time and respects a `document_timeout` limit. If exceeded, logs warnings, sets extraction status to `PARTIAL_SUCCESS`, and breaks the loop [docling/pipeline/extraction_vlm_pipeline.py:114-130]().
  - Aggregates per-page extracted results, errors, and final determination of overall extraction status (`SUCCESS`, `PARTIAL_SUCCESS`, or `FAILURE`) [docling/pipeline/extraction_vlm_pipeline.py:161-170]().

Sources:  
[docling/pipeline/extraction_vlm_pipeline.py:42-172](),  
[docling/pipeline/base_extraction_pipeline.py:23-81]()

---

## Data Models

### ExtractionResult and ExtractedPageData

`ExtractionResult` encapsulates extraction results for the entire input document [docling/datamodel/extraction.py:28-42]():

- `input`: The input document metadata (`InputDocument`).
- `status`: Conversion status (`PENDING`, `SUCCESS`, `PARTIAL_SUCCESS`, `FAILURE`).
- `errors`: List of pipeline or processing failures (`ErrorItem`).
- `pages`: List of `ExtractedPageData`, each detailing extraction data per page.

`ExtractedPageData` model per page:
- `page_no`: 1-based page number.
- `extracted_data`: Optional dictionary of structured data parsed from the page.
- `raw_text`: Optional raw textual extraction from the model.
- `errors`: List of error messages related to page extraction.

### Template Type

The type alias `ExtractionTemplateType` defines the accepted formats for extraction schema templates [docling/datamodel/extraction.py:41-42]():
- `str`: JSON string describing desired fields and types.
- `dict`: Python dictionary version of the template.
- `BaseModel` instance or class: Pydantic models defining the schema.

### Class Diagram for Extraction Data Models

```mermaid
classDiagram
    class ExtractionResult {
        +InputDocument input
        +ConversionStatus status
        +List~ErrorItem~ errors
        +List~ExtractedPageData~ pages
    }
    class ExtractedPageData {
        +int page_no
        +Dict~str, Any~ extracted_data
        +str raw_text
        +List~str~ errors
    }
    class ExtractionTemplateType {
        <<Union>>
        str
        Dict
        BaseModel
        Type[BaseModel]
    }
    ExtractionResult *-- ExtractedPageData : "pages"
```

Sources:  
[docling/datamodel/extraction.py:14-42]()

---

## Example Usage

Below is a minimal example demonstrating the use of `DocumentExtractor` with a Pydantic template model:

```python
from pydantic import BaseModel, Field
from docling.document_extractor import DocumentExtractor
from docling.datamodel.base_models import InputFormat

class BillInfo(BaseModel):
    bill_no: str = Field(description="Invoice number")
    total: float = Field(description="Total amount")

extractor = DocumentExtractor(allowed_formats=[InputFormat.IMAGE, InputFormat.PDF])

result = extractor.extract(
    source="https://example.com/bill.jpg",
    template=BillInfo
)

for page in result.pages:
    print(f"Page {page.page_no}: {page.extracted_data}")
```

Sources:  
[docs/examples/extraction.ipynb:104-108](),  
[docs/examples/extraction.ipynb:171-175](),  
[tests/test_extraction.py:21-27](),  
[tests/test_extraction.py:100-111]()

---

# Summary

The extraction pipeline in Docling offers a robust interface for transforming raw document images into structured JSON data aligned to user-defined schemas by leveraging advanced VLM technology. Via the modular design of `DocumentExtractor`, `ExtractionVlmPipeline`, and pluggable backends, this pipeline supports flexible, efficient, and reusable workflows for structured data extraction ready for downstream AI/ML integration tasks.

Sources:  
- [docling/document_extractor.py:1-185]()  
- [docling/pipeline/extraction_vlm_pipeline.py:1-172]()  
- [docling/datamodel/extraction.py:1-42]()  
- [docling/pipeline/base_extraction_pipeline.py:1-81]()  
- [docling/utils/pipeline_cache.py:1-62]()  
- [docs/examples/extraction.ipynb:1-175]()  
- [tests/test_extraction.py:1-204]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/max-lines-ignore](.github/max-lines-ignore)
- [docling/.agents/skills/docling/references/cli.md](docling/.agents/skills/docling/references/cli.md)
- [docling/cli/export_utils.py](docling/cli/export_utils.py)
- [docling/cli/main.py](docling/cli/main.py)
- [docling/cli/remote.py](docling/cli/remote.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope

This page documents the `docling` command-line interface (CLI), which provides a convenient, scriptable way to convert documents from a wide variety of supported input formats (e.g., PDF, DOCX, HTML, images, audio, and video) into structured, unified output representations. The CLI acts as a high-level front end to Docling’s document conversion pipelines and model management systems.

This is a parent page providing a high-level overview of the CLI entry points, architectures, and output formats. For detailed command documentation and parameters, refer to the child pages:
- [Document Conversion CLI](#6.1)
- [Model Management CLI](#6.2)

For programmatic document conversion through the Python API, refer to the [Python SDK](#7). For detailed pipeline configuration, see [Configuration and Pipeline Options](#2.3). For foundational conversion engine architecture, consult [Core Architecture](#2).

**Sources:** [docling/cli/main.py:1-166](), [docling/cli/main.py:432-628]()

## Overview

Docling’s command line tooling is organized into multiple primary entry points:

- `docling` — The main document conversion interface, implemented in `docling.cli.main` [docling/cli/main.py:71]().
- `docling convert-remote` — Enables converting documents using a remote Docling service (`docling-serve`) [docling/cli/remote.py:4-130]().
- `docling-tools` — A utility command group focused on managing model artifacts and diagnostics [docling/cli/tools.py:1-38]().

The core command for local conversions is `docling convert`, which wraps the `DocumentConverter` API and supports extensive customization of input formats, output formats, pipelines, and model backends.

**Sources:** [docling/cli/main.py:71](), [docling/document_converter.py:132-145](), [packages/docling/pyproject.toml:67-69]()

## CLI Architecture

### Component Structure

Docling’s CLI is built with the Python `typer` library, which facilitates declarative CLI construction via decorators and type annotations. The CLI acts as a binding layer between shell commands and the document conversion engine in Python.

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["docling CLI"]
    end

    subgraph "CLI Layer (docling/cli/main.py)"
        TyperApp["Typer Application<br/>`app = typer.Typer()`"]
        ConvertCmd["`convert` command<br/>`@app.command()`"]
        RemoteCmd["`convert-remote` command<br/>`@app.command()`"]
        ModelCmd["`docling-tools models` group"]
    end

    subgraph "Conversion Orchestration"
        DocConverter["`DocumentConverter`<br/>(document_converter.py)"]
        FormatOptions["`PdfFormatOption`, other format options"]
        PipelineOptions["`PdfPipelineOptions`, `VlmPipelineOptions`"]
    end

    subgraph "Export Layer"
        ExportDocs["`export_documents()`<br/>handling all output formats"]
        SupportedFormats["Markdown, JSON, HTML, Doctags, DocLang, Text, LaTeX, VTT, Chunks"]
    end

    CLI --> TyperApp
    TyperApp --> ConvertCmd
    TyperApp --> RemoteCmd
    TyperApp --> ModelCmd
    ConvertCmd --> DocConverter
    ConvertCmd --> FormatOptions
    FormatOptions --> PipelineOptions
    DocConverter --> ExportDocs
    ExportDocs --> SupportedFormats
```

**Sources:** [docling/cli/main.py:183-188](), [docling/cli/main.py:432-628](), [docling/document_converter.py:132-145]()

### Conversion Flow

The CLI follows a structured conversion workflow:

1. **Parse CLI arguments:** Input sources, input and output formats, pipeline choices, OCR options, etc.
2. **Build format and pipeline options:** Compose a per-format configuration dictionary for the `DocumentConverter`.
3. **Initialize DocumentConverter:** Instantiate with format and pipeline options and any relevant model presets.
4. **Execute conversion:** Call `convert_all()` for batch processing of inputs, yielding `ConversionResult` objects.
5. **Export results:** Emit one or more output formats to disk using dedicated export methods.

```mermaid
graph LR
    Args["CLI Arguments: source, --from, --to, --pipeline, --ocr, etc."] -->|
        Parse| Parse["Argument Parsing via Typer decorators"]

    Parse --> BuildOpts["Build `format_options` dict"]

    BuildOpts --> InitConv["Initialize `DocumentConverter`"]

    InitConv --> Convert["Call `convert_all()`"]

    Convert --> Results["Iterable of `ConversionResult`s"]

    Results --> Export["Call `export_documents()`"]

    Export --> Write["Write output files to disk"]
```

**Sources:** [docling/cli/main.py:432-842](), [docling/document_converter.py:132-145]()

## Document Conversion CLI (`docling convert`)

The `docling convert` command is the primary tool for document parsing and conversion. It supports extensive options to tailor the processing:

- **Input format filtering:** Use `--from` to restrict input formats (`pdf`, `docx`, `xlsx`, `odf`, etc.), avoiding ambiguous format detection [docling/cli/main.py:441]().
- **Output format selection:** Specify one or more output types via `--to` (e.g., `md`, `json`, `html`, `doctags`, `doclang`, `latex`) [docling/cli/main.py:442]().
- **Pipeline choice:** Select from various pipelines like `standard` (default), `vlm` (GPU-accelerated Vision Language Models), or `native` (raw PDF content dumping) with the `--pipeline` option [docling/cli/main.py:470]().
- **OCR configuration:** Control OCR engines (`rapidocr`, `tesseract`, `easyocr`, `ocrmac`) and modes using `--ocr-engine`, `--ocr`, `--force-ocr`, `--ocr-mode` flags [docling/cli/main.py:494-513]().
- **Table extraction:** Enable or disable table structure detection with `--tables` flag [docling/cli/main.py:565]().
- **Model presets:** Pick preset VLM models with `--vlm-model` (e.g., `granite_docling`, `smoldocling`) [docling/cli/main.py:125-126]().

Additional features cater to audio, video, and image inputs — mapping to ASR and video pipelines with flags like `--asr-model`, `--video-sampling-mode`, and `--video-diarization`.

For detailed command usage, full parameter listings, and pipeline specifications, see [Document Conversion CLI](#6.1).

**Sources:** [docling/cli/main.py:432-628](), [docling/datamodel/pipeline_options.py](), [docling/datamodel/base_models.py]()

## Remote Conversion CLI (`docling convert-remote`)

The `convert-remote` command allows users to offload document conversion to a remote `docling-serve` service. It reuses the same output export logic as the local `convert` command, ensuring identical output formatting.

Features:
- Accepts local files/directories or HTTP URLs as sources.
- Filters input formats with `--from`.
- Supports output format selection via `--to`.
- Provides authentication options (`--service-url`, `--api-key`) configurable via environment variables or `.env` files.
- Omits local execution flags (device selection, thread limits, backend internals) which do not apply remotely.

For comprehensive instructions on remote service invocation, see [Document Conversion CLI](#6.1) and [docling/cli/remote.py:4-186]().

**Sources:** [docling/cli/remote.py:4-186](), [docling/cli/main.py:432-628]()

## Model Management CLI (`docling-tools models`)

Docling relies on external AI model artifacts for layout analysis, OCR, table detection, VLM, and enrichment. Model management is handled by the `docling-tools` utility, specifically under the `models` subcommand group, which includes:

- `docling-tools models download`: Downloads an official set of models for offline or air-gapped use. Supports layout, table structure, OCR, and language packs [docs/usage/advanced_options.md:7-27]().
- `docling-tools models download-hf-repo`: Enables downloading arbitrary model repositories from HuggingFace by repo ID.

```mermaid
graph TD
    Tools["docling-tools"] --> ModelsCmd["models command"]
    ModelsCmd --> Download["download"]
    ModelsCmd --> DownloadHF["download-hf-repo"]

    Download --> Cache["Stores models in local cache directory"]
    DownloadHF --> Cache
    Cache --> Util["Utilized by `DocumentConverter` pipelines"]
```

Users can configure model artifact paths (`--artifacts-path` CLI flag or `DOCLING_ARTIFACTS_PATH` env var) to point Docling to the locally downloaded model cache.

For comprehensive details on model management, see [Model Management CLI](#6.2).

**Sources:** [docling/cli/main.py:125, 150](), [docs/usage/advanced_options.md:7-28](), [docling/datamodel/settings.py]()

## Output Formats and Export

Docling’s CLI supports exporting DoclingDocuments to multiple output formats, controlled via the `--to` option. Exporting is handled centrally by the `export_documents()` function.

| Output Format | CLI Flag              | Export Method                       | Notes                                      |
|---------------|-----------------------|-----------------------------------|--------------------------------------------|
| Markdown      | `--to md`             | `doc.save_as_markdown()`          | Human-readable formatted text               |
| JSON          | `--to json`           | `doc.save_as_json()`              | Lossless serialization of DoclingDocument  |
| HTML          | `--to html`           | `doc.save_as_html()`              | Includes optional embedded styles/images   |
| Text          | `--to text`           | `doc.save_as_markdown(strict_text=True)` | Plain text extraction, minimal formatting   |
| DocTags       | `--to doctags`        | `doc.save_as_doctags()`           | Lightweight markup tags                      |
| DocLang       | `--to doclang`        | `doc.save_as_doclang()`            | XML representation of semantic structure    |
| DCLX Archive  | `--to dclx`           | ZIP archive of DocLang documents   | Compact, multipage container                 |
| LaTeX         | `--to latex`          | `doc.save_as_latex()`             | LaTeX source with document structure        |
| WebVTT        | `--to vtt`            | (WebVTT subtitle format)          | Useful for audio/video transcript alignment |
| Chunks        | `--to chunks`         | (Document chunking output)         | For downstream LLM applications              |

Images in export formats can be embedded, referenced, or replaced with placeholders, configured via `--image-export-mode`.

**Sources:** [docling/cli/main.py:233-337](), [docling/cli/export_utils.py:1-101]()

## System Diagnostics and Utility Flags

Docling CLI provides several commands and flags to inspect environment and assist diagnostics:

- `--version`: Prints version information for Docling and key components [docling/cli/main.py:197-213]().
- `--show-external-plugins`: Lists OCR, layout, and table structure plugins loaded by the system, sourced from model factories [docling/cli/main.py:215-230]().
- `--print-timings`: Enables verbose profiling and timing output for pipeline stages.

**Sources:** [docling/cli/main.py:197-230]()

---

## Linking to Child Pages

For detailed execution parameters, subcommand flags, and advanced usage guides, consult the child pages:

- [Document Conversion CLI](#6.1) — Detailed documentation for `docling convert` and `docling-remote`.
- [Model Management CLI](#6.2) — Detailed documentation for `docling-tools models download`.

---

## Code Entity Mapping

The following diagram bridges natural language interface features to code entities within the repository.

```mermaid
graph LR
    NL_Convert["Convert Documents (CLI)"]
    NL_Models["Manage Models (CLI)"]
    NL_Export["Export Outputs (Formats)"]

    CE_Main["`docling.cli.main:app` (Typer app)"]
    CE_ConvertCmd["`convert` command handler (main.py:432-628)"]
    CE_ConvertFunc["`DocumentConverter` (document_converter.py)"]
    CE_FormatOpts["`PdfFormatOption` / others (document_converter.py)"]
    CE_PipelineOpts["`PdfPipelineOptions`, `VlmPipelineOptions` (pipeline_options.py)"]
    CE_ExportFunc["`export_documents()` (main.py:233)"]

    CE_ToolsCmd["`docling-tools` CLI (tools.py)"]
    CE_ModelsCmd["`models` subcommand group"]
    CE_ModelDownload["`models download` command"]

    NL_Convert --> CE_Main
    NL_Convert --> CE_ConvertCmd
    CE_ConvertCmd --> CE_ConvertFunc
    CE_ConvertCmd --> CE_FormatOpts
    CE_FormatOpts --> CE_PipelineOpts
    CE_ConvertFunc --> CE_ExportFunc
    CE_ExportFunc --> NL_Export

    NL_Models --> CE_ToolsCmd
    CE_ToolsCmd --> CE_ModelsCmd
    CE_ModelsCmd --> CE_ModelDownload
```

**Sources:** [docling/cli/main.py:432-628](), [docling/document_converter.py:132-145](), [docling/cli/tools.py:1-38](), [docling/cli/main.py:233]()

---

# Page: Document Conversion CLI

# Document Conversion CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-ubuntu-ci/action.yml](.github/actions/setup-ubuntu-ci/action.yml)
- [.github/max-lines-ignore](.github/max-lines-ignore)
- [.github/scripts/check_needs_results.py](.github/scripts/check_needs_results.py)
- [.github/scripts/pytest_marker_selection.py](.github/scripts/pytest_marker_selection.py)
- [.github/scripts/run_selected_examples.py](.github/scripts/run_selected_examples.py)
- [docling/.agents/skills/docling/references/cli.md](docling/.agents/skills/docling/references/cli.md)
- [docling/cli/export_utils.py](docling/cli/export_utils.py)
- [docling/cli/main.py](docling/cli/main.py)
- [docling/cli/remote.py](docling/cli/remote.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_remote.py](tests/test_cli_remote.py)
- [tests/test_pytest_marker_selection.py](tests/test_pytest_marker_selection.py)
- [tests/test_vlm_convert_model.py](tests/test_vlm_convert_model.py)

</details>



This page documents the `docling convert` command-line interface (CLI) for document conversion. It covers all parameters including input and output formats, pipeline selection, OCR options, and the related `convert-remote` command for offloading conversions to a remote `docling-serve` service.

---

## Overview

The Docling CLI exposes the `convert` command via a Typer application defined in [docling/cli/main.py](). This command allows users to convert a wide range of input formats into Docling’s unified internal document representation (`DoclingDocument`) suitable for downstream AI/ML workflows.

Key points about the `convert` CLI command:

- Delegates to the core `DocumentConverter` class which orchestrates format detection, pipeline selection, and invocation of backend parsers and ML models [docling/document_converter.py:130-150]().
- Accepts multiple input sources including local files, directories (recursively scanned and filtered by input formats), and HTTP(S) URLs [docling/cli/main.py:180-215]().
- Supports a full range of input formats (PDF, Office documents, HTML/Markdown, images, audio/video, XML flavors) and output formats (Markdown, JSON, HTML, DocTags, DocLang XML, LaTeX, VTT, and chunked text) [docling/datamodel/base_models.py:110-125]().
- Supports detailed pipeline configuration exposed via CLI flags that correspond to well-typed `PipelineOptions` and `FormatOption` objects [docling/datamodel/pipeline_options.py:80-190]().
- Allows choosing pipelines optimized for born-digital PDFs (`standard`), image-based or handwriting documents (`vlm`), or fast extraction without ML (`native`) [docling/pipeline/standard_pdf_pipeline.py:1-200]().
- Exposes OCR engine configuration and other scan options, enabling model selection, language codes, and forced OCR even on born-digital pages.
- Provides hardware acceleration choices (CPU, CUDA, MPS, etc.) and threading control.
- Includes a related `convert-remote` command that submits documents to a remote `docling-serve` server and downloads converted outputs, allowing centralized processing with identical local export behavior [docling/cli/remote.py:1-186]().

Sources: [docling/cli/main.py:1-208](), [docling/cli/remote.py:1-186](), [docling/datamodel/base_models.py:110-125]()

---

## CLI Command Structure and Data Flow

### High-Level Execution Flow

```mermaid
flowchart TB
    A["UserRunDoclingConvert"] --> B["TyperAppMainParser"]
    B --> C["SourceResolverFunction"]
    C --> D["PipelineOptionsBuilder"]
    D --> E["DocumentConverterInit"]
    E --> F["DocumentConverterConvertAll"]
    F --> G["PipelineExecutionStage"]
    G --> H["ConversionResultOutput"]
    H --> I["ExportDocumentsUtility"]
    I --> J["WriteOutputFilesToDisk"]
```
Sources: [docling/cli/main.py:1-208](), [docling/document_converter.py:120-350]()

---

### Core Classes and Functions

- **Typer app `app`**: Main CLI entrypoint registering the `convert` command and handling CLI options with automatic type conversion, validation, and help [docling/cli/main.py:180-220]().
- **`_iter_input_paths_from_directory()`**: Recursively enumerate and filter files from input directories by accepted input formats [docling/cli/main.py:200-215]().
- **`DocumentConverter`**: Orchestrates document conversion by selecting input format backends, pipelines, and executing the appropriate pipeline stages [docling/document_converter.py:130-150]().
- **`PipelineOptions` and subclasses**: Typed configuration classes that drive pipeline behavior for OCR, layout detection, table recognition, and other stages [docling/datamodel/pipeline_options.py:80-190]().
- **Export functions**: Internal helpers to serialize and write converted documents to requested output formats, optionally embedding images [docling/cli/main.py:460-580](), [docling/cli/export_utils.py:13-57]().

Sources: [docling/cli/main.py:180-220](), [docling/cli/export_utils.py:13-57]()

---

## Input Formats and Source Handling

Docling supports these input formats enumerated in `InputFormat` [docling/datamodel/base_models.py:113-122]():

| Input Format       | File Extensions(s)                       | Enum Value         |
|--------------------|----------------------------------------|--------------------|
| PDF                | `.pdf`                                 | `InputFormat.PDF`  |
| MS Word            | `.docx`, `.dotx`, `.docm`               | `InputFormat.DOCX` |
| PowerPoint         | `.pptx`, `.potx`, `.ppsx`               | `InputFormat.PPTX` |
| Excel              | `.xlsx`, `.xls`, `.xlsm`                | `InputFormat.XLSX` |
| HTML / MHTML       | `.html`, `.htm`, `.xhtml`               | `InputFormat.HTML` |
| Markdown           | `.md`, `.txt`                          | `InputFormat.MD`   |
| Image              | `.jpg`, `.jpeg`, `.png`, `.tiff`, etc.| `InputFormat.IMAGE`|
| Audio              | `.wav`, `.mp3`, `.m4a`, `.flac`         | `InputFormat.AUDIO`|
| Video              | `.mp4`, `.mkv`, `.avi`                  | `InputFormat.VIDEO`|
| Various XML flavors | `.xml`, specific subschemas             | Various enums      |

### Source Collection Logic

- CLI input sources may be local files, directories, or URLs.
- Directories are recursively scanned, skipping temporary Office lock files.
- Files are filtered according to the user-supplied `--from` (input formats) option. If not specified, all supported input types are accepted.
- URLs are passed directly without downloading.
- The final unique, sorted list of sources is passed to the converter.

```mermaid
flowchart TD
    SourceStrings["UserInputSources"] --> URLCheck{"IsHttpOrHttpsUrl"}
    URLCheck -- Yes --> UseURLDirectly["AddUrlSourceAsString"]
    URLCheck -- No --> LocalPathCheck{"IsLocalPathOrDirectory"}
    LocalPathCheck -- File --> AddFileSource["AddFileToSourcesList"]
    LocalPathCheck -- Directory --> WalkDir["RecursiveDirectoryWalk"]
    WalkDir --> FilterByFormat["FilterFilesByFromFormats"]
    FilterByFormat --> AddFilteredFiles["AddFilteredFilesToSources"]
    AddFileSource --> FinalSources["FinalSourcesList"]
    AddFilteredFiles --> FinalSources
    UseURLDirectly --> FinalSources
    FinalSources --> DocumentConverterInvoke["PassSourcesToDocumentConverter"]
```

Sources: [docling/cli/main.py:180-215](), [docling/datamodel/base_models.py:110-125]()

---

## Output Formats and Export

Output formats are enumerated in `OutputFormat` [docling/datamodel/base_models.py:115-125]():

| Output Format      | File Extension           | Description                                  |
|--------------------|--------------------------|----------------------------------------------|
| Markdown           | `.md`                    | Common markdown format                        |
| JSON               | `.json`                  | JSON serialization of the DoclingDocument   |
| YAML               | `.yaml`                  | YAML serialization                           |
| HTML               | `.html`                  | Single HTML document                          |
| HTML Split Page    | per-page HTML files       | Disaggregated HTML per document page         |
| Plain Text         | `.txt`                   | Raw plain text output                         |
| DocTags            | `.dtags`                 | DocTags format                               |
| DocLang XML        | `.dclg.xml`              | XML DocLang format                            |
| DCLX Archive       | `.dclx`                  | Zip archive of DocLang XML documents          |
| Chunks             | token chunk files         | Tokenized document chunks for LLM/RAG usage |
| LaTeX              | `.tex`                   | LaTeX document representation                 |
| WebVTT             | `.vtt`                   | Video caption track                           |

Exports are implemented in the CLI module with functions that serialize the `DoclingDocument` and save files, with image embedding controlled by `ImageRefMode` and output format capability [docling/cli/main.py:460-580](), [docling/cli/export_utils.py:13-57]().

Sources: [docling/cli/export_utils.py:13-57](), [docling/datamodel/base_models.py:110-125]()

---

## Pipeline Selection and Configuration

The user selects the processing pipeline through the `--pipeline` flag and configures options for each supported input format.

### Pipelines

- **Standard PDF Pipeline** (`standard`): Multi-stage pipeline involving backend PDF parsing, OCR, layout detection, table structure recognition, and enrichment models [docling/pipeline/standard_pdf_pipeline.py:1-200]().
- **Native PDF Pipeline** (`native`): Fast, model-free extraction using the `docling-parse` backend only. Extracts text and images from born-digital PDFs without OCR or layout modeling [docling/datamodel/pipeline_options.py:140-160]().
- **VLM Pipeline** (`vlm`): Uses Vision-Language Models to convert pages into structured documents, suited for complex layouts, handwriting, or images with embedded text [docling/datamodel/pipeline_options.py:130-150]().
- **ASR Pipeline**: Audio/video transcription pipeline using Whisper models (mostly for audio/video input formats).

### PipelineOptions and FormatOptions

- Pipeline options configure the behavior of the pipeline stages such as OCR activation (`do_ocr`), table extraction (`do_table_structure`), and enrichment flags like code/formula recognition [docling/datamodel/pipeline_options.py:180-200]().
- PDF pipeline options support backend selection (`PdfBackend`) with choices like `pypdfium2` or `docling_parse`, along with OCR engine options [docling/datamodel/pipeline_options.py:100-140]().
- OCR options are specialized for various engines, specifying language sets, modes, and flags [docling/datamodel/pipeline_options.py:190-324]().
- All options support prefetching model artifacts, enabling remote service calls (`enable_remote_services`), and accelerator device selections.

Sources: [docling/datamodel/pipeline_options.py:80-200](), [docling/pipeline/standard_pdf_pipeline.py:1-200]()

---

## OCR Options and Engines

Supported OCR engines and their corresponding option models include:

| OCR Engine        | Configuration Class        | Description                          |
|-------------------|----------------------------|------------------------------------|
| EasyOCR (default) | `EasyOcrOptions`           | Default OCR engine with easy usage |
| RapidOCR          | `RapidOcrOptions`          | Lightweight fast OCR engine         |
| Tesseract         | `TesseractOcrOptions`      | System-installed Tesseract          |
| macOS Vision OCR  | `OcrMacOptions`            | Apple macOS native OCR              |
| Nemotron          | `NemotronOcrOptions`       | Nemotron OCR engine                  |
| KServe v2 OCR     | `KserveV2OcrOptions`       | OCR served on a KServe v2 (Triton) server |

Key CLI flags for OCR control:
- `--ocr-engine`: Select the OCR engine by name.
- `--ocr-lang`: Comma/semicolon-separated list of language codes, supporting BCP-47 tags (with `iso:` prefix) and engine-specific codes.
- `--force-ocr`: Force running OCR on full page even if text is detected.
- `--psm`: Page segmentation mode for Tesseract.
- `--no-ocr`: Disable OCR entirely.

Sources: [docling/datamodel/pipeline_options.py:190-324]()

---

## Hardware Acceleration and Performance Flags

The CLI supports accelerator and threading control:
- `--device`: Select compute device for processing (`auto`, `cpu`, `cuda`, `mps`, `xpu`). Controlled by `AcceleratorDevice` enum and options [docling/datamodel/accelerator_options.py](), [docling/datamodel/pipeline_options.py]()
- `--num-threads`: Limit the number of CPU threads used.
- `--page-batch-size`: Number of pages processed concurrently in pipeline batches.
- `--timeout`: Global timeout for conversion.

Sources: [docling/datamodel/accelerator_options.py](), [docling/datamodel/pipeline_options.py]()

---

## The `docling convert-remote` Command

The `convert-remote` command offloads document conversion to a remote `docling-serve` API instead of local processing. It is implemented as a Typer command in [docling/cli/remote.py](). 

### Key Features

- Accepts local file paths, local directories (recursively scanned and filtered by input formats), and HTTP(S) URLs.
- Uploads local files and sends URLs for remote processing.
- Employs a simplified subset of CLI options focusing on input/output formats, OCR language, page ranges, and pipeline choice, but omitting low-level local execution flags like devices or backend internals.
- Utilizes `DoclingServiceClient` for synchronous job submission and result retrieval, managing authentication via API key and service URL passed by flags or environment variables (`DOCLING_SERVICE_URL`, `DOCLING_SERVICE_API_KEY`).
- Outputs converted files locally in the formats requested, using the same export logic as the local `convert` command for consistent output.

### Example Usage

```shell
docling convert-remote --service-url https://docling.example.com --api-key $KEY \
  --from pdf --to md --no-ocr report.pdf
```

### Internal Workflow

```mermaid
flowchart LR
    UserInput["UserInputSourcesAndFlags"] --> CollectSources["_collect_sourcesFunction"]
    CollectSources --> BuildOptions["BuildConvertDocumentsOptionsRequest"]
    BuildOptions --> Client["DoclingServiceClientInstance"]
    Client --> ConvertAll["convert_allRemoteMethod"]
    ConvertAll --> Results["ReceiveConversionResultObjects"]
    Results --> Exporter["export_documentsFunction"]
```
Sources: [docling/cli/remote.py:1-186]()

---

## Summary Table of Common CLI Conversion Parameters

| Parameter               | Description                                               | Related Code Model                 |
|-------------------------|-----------------------------------------------------------|----------------------------------|
| `--from`                | Input formats accepted (repeatable)                       | `InputFormat` enum               |
| `--to`                  | Output formats to produce (repeatable)                    | `OutputFormat` enum              |
| `--pipeline`            | Processing pipeline (`standard`, `vlm`, `native`)         | `ProcessingPipeline` enum        |
| `--ocr-engine`          | Specify OCR engine                                        | `OcrOptions` and subclasses      |
| `--ocr-lang`            | OCR language codes list                                  | `OcrOptions.lang`                |
| `--force-ocr`           | Force full-page OCR (disable text detection)              | `OcrOptions.force_full_page_ocr`|
| `--no-ocr`              | Disable OCR step                                          | `do_ocr=False`                   |
| `--table-mode`          | Table extraction mode (`fast` or `accurate`)              | `TableStructureOptions.mode`    |
| `--no-tables`           | Disable table structure extraction                        | `do_table_structure=False`       |
| `--pdf-backend`         | PDF backend (`pypdfium2`, `docling_parse`)                 | `PdfBackend` enum               |
| `--device`              | Accelerator device selection                               | `AcceleratorDevice` enum        |
| `--num-threads`         | Number of CPU threads to use                               | `AcceleratorOptions.num_threads`|
| `--page-batch-size`     | Pages processed concurrently per batch                     | Pipeline batch size option       |
| `--page-range`          | Specify pages to convert (e.g., `1-5`)                     | `PageRange` tuple               |
| `--output`              | Output directory path                                     | File system path                |
| `--enable-remote-services` | Allow calls to external remote model services          | Permission gate flag             |

Sources: [docling/cli/main.py:1-208](), [docling/datamodel/pipeline_options.py:80-324]()

---

# Technical Details in Implementation

## `docling convert` CLI Command Implementation

- Defined as a Typer command handler in [docling/cli/main.py:890-1100](), it declares all supported CLI flags and input arguments with rich typing.
- Helper functions `_is_http_url()`, `_iter_input_paths_from_directory()`, and `_collect_sources()` handle source detection, URL recognition, local path lookup, recursive directory traversal, and filtering [docling/cli/main.py:180-220]().
- The CLI transforms validated parameters into `PipelineOptions` subclasses (e.g., `PdfPipelineOptions`, `VlmPipelineOptions`) and wraps them in `FormatOption` objects keyed by `InputFormat` enums for conversion mapping [docling/datamodel/pipeline_options.py:80-190]().
- Instantiates `DocumentConverter` with these format options [docling/document_converter.py:130-150]().
- Calls `convert_all()` which yields `ConversionResult` instances representing converted documents and metadata [docling/document_converter.py:300-330]().
- Post-processing export functions write the output files in requested formats, optionally embedding images based on export flags and `ImageRefMode` [docling/cli/export_utils.py:13-57](), [docling/cli/main.py:460-580]().
- Error handling at all steps provides early parameter validation and detailed runtime errors.

Sources: [docling/cli/main.py:180-220](), [docling/document_converter.py:130-330](), [docling/cli/export_utils.py:13-57]()

---

## Data Flow Bridging CLI and Core Conversion

```mermaid
graph LR
    subgraph CLI["CliLayer"]
        CLI_Main["docling.cli.main:convert"]
        ParseArgs["TyperArgumentParsing"]
        ResolvePaths["_iter_input_paths_from_directory"]
        BuildOpts["BuildPipelineOptions"]
    end

    subgraph Core["CoreConversionLayer"]
        DocumentConverter["docling.document_converter.DocumentConverter"]
        convert_all["convert_all"]
        Pipeline["StandardPdfPipeline"]
        Models["OcrLayoutTableModels"]
        Result["ConversionResult"]
    end

    subgraph Export["ExportLayer"]
        ExportFuncs["_export_flags_from_formats"]
        OutputFiles["SaveOutputFiles"]
    end

    CLI_Main --> ParseArgs --> ResolvePaths --> BuildOpts --> DocumentConverter
    DocumentConverter --> convert_all --> Pipeline --> Models --> Result
    Result --> ExportFuncs --> OutputFiles
```

Sources: [docling/cli/main.py:1-208](), [docling/document_converter.py:120-350]()

---

## `docling convert-remote` Command Implementation

- Implemented in [docling/cli/remote.py:1-186]() as a separate Typer command.
- Collects sources like the local `convert`, but URLs are passed as strings; local files are uploaded to the server.
- Limited CLI flag set focuses on options relevant for server-side processing: input/output formats, OCR language codes (canonicalized), page ranges, and pipeline choice.
- Local-only flags affecting threading, device, or PDF backend internals are omitted.
- The client uses `DoclingServiceClient` to submit conversion requests synchronously and receives streamed results [docling/cli/remote.py:34-38](), converting service results into local files via CLI export code.
- Authentication is handled by environment variables or CLI parameters.

Sources: [docling/cli/remote.py:1-186]()

---

## Mapping CLI Command to Code Entities

```mermaid
flowchart TD
    CLI["DoclingConvertCommand\ndocling/cli/main.py"]
    ArgParse["TyperArgumentParsing\ndocling/cli/main.py"]
    InputResolve["_iter_input_paths_from_directory\ndocling/cli/main.py"]
    ConfigBuild["PipelineOptionsBuilder\ndocling/datamodel/pipeline_options.py"]
    ConverterInit["DocumentConverterInit\ndocling/document_converter.py"]
    ConvertAll["DocumentConverterConvertAll\ndocling/document_converter.py"]
    PipelineExec["StandardPdfPipeline\ndocling/pipeline/standard_pdf_pipeline.py"]
    ModelRuns["ModelInferenceFactories\ndocling/models/factories.py"]
    ResultOut["ConversionResultModel\ndocling/document_converter.py"]
    Export["ExportDocumentsFunction\ndocling/cli/main.py"]

    CLI --> ArgParse --> InputResolve --> ConfigBuild --> ConverterInit --> ConvertAll --> PipelineExec --> ModelRuns --> ResultOut --> Export
```

Sources: [docling/cli/main.py:1-208](), [docling/document_converter.py:120-350](), [docling/pipeline/standard_pdf_pipeline.py:1-200]()

---

# References and Sources

- Docling CLI main entrypoint, arguments, and source resolving: `docling/cli/main.py` [1-208]()  
- Pipeline options and OCR configuration: `docling/datamodel/pipeline_options.py` [80-324]()  
- Document conversion orchestrator: `docling/document_converter.py` [120-350]()  
- Standard PDF pipeline implementation: `docling/pipeline/standard_pdf_pipeline.py` [1-200]()  
- Export utils and output writing: `docling/cli/export_utils.py` [13-57](), `docling/cli/main.py` [460-580]()  
- Remote `convert-remote` command and client usage: `docling/cli/remote.py` [1-186]()  
- Input/output format enums: `docling/datamodel/base_models.py` [110-125]()  
- Tests verifying CLI behavior: `tests/test_cli.py`, `tests/test_cli_remote.py`

---

# Page: Model Management CLI

# Model Management CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



This section details the purpose and scope of the model management command-line interface (`docling-tools models`), explaining how model artifacts for layout detection, OCR engines, vision-language models (VLMs), table structure recognition, code/formulas, picture classification, and ASR are downloaded and managed locally [docling/cli/models.py:1-403](), [docling/utils/model_downloader.py:1-185]().

---

## Overview

Docling exposes a set of commands under the `docling models` CLI group, primarily focused on:

1. **`docling models download`**  
   Downloads a curated selection or explicit models into a default or user-specified directory [docling/cli/models.py:126-190]().

2. **`docling models download-hf-repo`**  
   Downloads an arbitrary HuggingFace model repository by its repo ID, useful for experimental or less common models [docling/cli/models.py:191-275]().

These commands are implemented in the Python module `docling.cli.models` [docling/cli/models.py:1-403](), while the internal logic to pull models from their repositories and cache them locally is implemented in the utility `docling.utils.model_downloader.download_models()` [docling/utils/model_downloader.py:149-185]() and the HuggingFace downloader helper `download_hf_model()` [docling/models/utils/hf_model_download.py:30-50]().

Diagram title: "Command Architecture and Code Entities"
```mermaid
graph TB
    subgraph "CLI Layer"
        tools["docling.cli.tools:app"] --> models_cli["docling.cli.models:app"]
        models_cli --> download_cmd["download()"]
        models_cli --> download_hf_cmd["download_hf_repo()"]
    end

    subgraph "Downloader Logic"
        download_cmd --> model_downloader["docling.utils.model_downloader:download_models()"]
        download_hf_cmd --> hf_downloader["docling.models.utils.hf_model_download:download_hf_model()"]
    end

    subgraph "Model Artifact Management"
        model_downloader --> whisper_dl["_download_whisper_models()"]
        model_downloader --> distil_whisper_dl["_download_distil_whisper_models()"]
        model_downloader --> hf_util["download_hf_model()"]
    end

    subgraph "Storage"
        whisper_dl --> cache_dir["settings.cache_dir / 'models'"]
        distil_whisper_dl --> cache_dir
        hf_util --> cache_dir
    end
```
Sources: [docling/cli/models.py:1-403](), [docling/utils/model_downloader.py:1-185]()

---

## The `download` Command

The core model management command is `docling models download`. Its responsibility is to download one or more models from a curated list into a local cache directory [docling/cli/models.py:126-190]().

### Available Models Enumeration

The CLI exposes a fixed set of model names via the `_AvailableModels` enum, covering the diverse AI models used in Docling [docling/cli/models.py:64-96]():

| Enum Name                  | Description                                | Default Download? |
| -------------------------- | ------------------------------------------| ----------------- |
| `LAYOUT`                   | Document layout detection                   | ✓                 |
| `TABLEFORMER`              | Table Structure Model v1                    | ✓                 |
| `TABLEFORMERV2`            | Table Structure Model v2                    |                   |
| `CODE_FORMULA`             | Code and Formula transcription             | ✓                 |
| `PICTURE_CLASSIFIER`       | Picture classification                      | ✓                 |
| `SMOLVLM`                  | SmolVLM vision-language model               |                   |
| `GRANITEDOCLING`           | GraniteDocling Transformers VLM             |                   |
| `GRANITEDOCLING_MLX`       | GraniteDocling MLX VLM                       |                   |
| `GRANITEDOCLING_2STAGE`    | GraniteDocling 2-stage Transformers VLM     |                   |
| `SMOLDOCLING`              | SmolDocling Transformers VLM                 |                   |
| `SMOLDOCLING_MLX`          | SmolDocling MLX VLM                           |                   |
| `GRANITE_VISION`           | Granite Vision picture description           |                   |
| `GRANITE_CHART_EXTRACTION` | Granite Vision Chart Extraction              |                   |
| `RAPIDOCR`                 | RapidOCR models (torch & ONNX backends)     | ✓                 |
| `EASYOCR`                  | EasyOCR models                              |                   |
| `NEMOTRON_OCR_V2`          | Nemotron OCR Version 2                      |                   |
| `WHISPER_TINY`..`LARGE`    | Native Whisper ASR models                   |                   |
| `WHISPER_DISTIL_*`         | Distil-Whisper ASR presets                  |                   |

The default download set (if no models are explicitly specified) includes layout, TableFormer v1, code formula, picture classifier, and RapidOCR [docling/cli/models.py:117-123]().

Sources: [docling/cli/models.py:64-123](), [docling/utils/model_downloader.py:149-185]()

---

### Command Syntax and Options

```bash
docling models download [OPTIONS] [MODELS]...
```

**Options:**

| Option Name               | Type            | Description                                                                                   | Default                                  |
|---------------------------|-----------------|-----------------------------------------------------------------------------------------------|------------------------------------------|
| `-o, --output-dir`        | Path            | Directory to download/store models                                                           | `settings.cache_dir / "models"`           |
| `--force`                 | Flag            | Force download, bypass cache                                                                 | `False`                                  |
| `--all`                   | Flag            | Download all available models (mutually exclusive with positional model arguments)             | `False`                                  |
| `--asr`                   | Flag            | With `--all`, also download native Whisper ASR models and Distil-Whisper presets               | `False`                                  |
| `-q, --quiet`             | Flag            | Suppress extra output; only prints the final cache directory                                  | `False`                                  |
| `--easyocr-lang`          | List[str]       | List of language codes (BCP-47 or EasyOCR codes) for prefetching EasyOCR models               | `None`                                   |
| `--rapidocr-backend-lang` | List[str]       | List of `<backend>:<lang>` strings for RapidOCR checkpoint prefetch (e.g., `onnxruntime:el`) | `None`                                   |
| `--rapidocr-model-size`   | Literal         | Detection/recognition model size for RapidOCR v6 backbones                                  | `"small"`                                |

Sources: [docling/cli/models.py:127-190]()

---

### Implementation Data Flow

Diagram title: "Download Sequence and Function Calls"
```mermaid
sequenceDiagram
    participant CLI as "docling.cli.models:download()"
    participant Utils as "docling.utils.model_downloader:download_models()"
    participant WhisperDL as "_download_whisper_models()"
    participant DistilDL as "_download_distil_whisper_models()"
    participant HFUtil as "docling.models.utils.hf_model_download:download_hf_model()"

    CLI->>CLI: "Validate input arguments and flags"
    CLI->>Utils: "Call download_models() with model flags"
    
    alt "with_layout == True"
        Utils->>HFUtil: "download_hf_model() for layout repo"
    end
    alt "whisper_models is specified"
        Utils->>WhisperDL: "_download_whisper_models()"
    end
    alt "whisper_distil_models is specified"
        Utils->>DistilDL: "_download_distil_whisper_models()"
    end

    Utils-->>CLI: "Return output_dir Path"
    CLI->>CLI: "Display success message or quiet output"
```
Sources: [docling/cli/models.py:126-190](), [docling/utils/model_downloader.py:61-185]()

---

## The `download-hf-repo` Command

Docling supports downloading arbitrary HuggingFace repositories not part of the curated set via the `download-hf-repo` command [docling/cli/models.py:191-275]():

```bash
docling models download-hf-repo <repo-id>
```

This uses the helper function `download_hf_model()` to fetch and cache the model repository into the appropriate local directory.

Sources: [docling/cli/models.py:191-275](), [docling/models/utils/hf_model_download.py:30-50]()

---

## Model Artifacts and Storage Details

### Storage Path

Models are stored by default under the Docling cache directory:

```text
~/.cache/docling/models/
```

This base path is accessible via `settings.cache_dir` [docling/datamodel/settings.py](). Each model is stored in its own subfolder named after its HuggingFace repository ID with slashes replaced by double dashes [docling/utils/model_downloader.py:149-185]().

### Offline Usage

Once downloaded, users can specify the artifacts path explicitly for offline usage by Docling’s `DocumentConverter` [docs/usage/advanced_options.md:68-96]():

CLI usage:
```bash
docling --artifacts-path="/local/path/to/models" document.pdf
```

Python SDK usage:
```python
from docling.document_converter import DocumentConverter
from docling.datamodel.pipeline_options import PdfPipelineOptions

pipeline_options = PdfPipelineOptions(artifacts_path="/local/path/to/models")
```

Sources: [docs/usage/advanced_options.md:1-97](), [docling/utils/model_downloader.py:61-185]()

---

## Testing and Verification

The command-line options and parameter parsing rules are verified via integration tests in `tests/test_cli_tools.py`, which mock out the downloader functions to ensure correct flag propagation [tests/test_cli_tools.py:1-197]().

Sources: [tests/test_cli_tools.py:1-197]()

---

# Page: Python SDK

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

# Page: DocumentConverter API

# DocumentConverter API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/afp_backend.py](docling/backend/afp_backend.py)
- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/reference/document_converter.md](docs/reference/document_converter.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/data/afp/groundtruth/synthetic.afp.json](tests/data/afp/groundtruth/synthetic.afp.json)
- [tests/data/afp/groundtruth/synthetic.afp.md](tests/data/afp/groundtruth/synthetic.afp.md)
- [tests/data/afp/sources/synthetic.afp](tests/data/afp/sources/synthetic.afp)
- [tests/test_backend_afp.py](tests/test_backend_afp.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)

</details>



## Purpose and Scope

This page documents the `DocumentConverter` class [docling/document_converter.py:228](), the primary Python API interface in Docling for converting various document sources into the unified `DoclingDocument` representation. The coverage includes the initialization process, the supported document format options, the main conversion methods (`convert`, `convert_all`, and `convert_string`), and the structure and handling of conversion results encapsulated in `ConversionResult` [docling/datamodel/document.py:98]().

For more advanced pipeline customization, see [Pipeline Configuration API (7.2)]. For concrete code usage examples, see [Usage Examples (7.3)].

Sources: [docling/document_converter.py:228](), [docling/datamodel/document.py:98]()

---

## DocumentConverter Class

`DocumentConverter` [docling/document_converter.py:228]() is the central orchestrator that manages document input parsing, format detection, backend and pipeline selection, pipeline caching, and execution. It abstracts away the underlying backend implementations and model pipelines, providing a consistent API surface over a wide variety of document formats.

It is primarily defined in the file [docling/document_converter.py:228-661]().

### Initialization

```python
DocumentConverter(
    allowed_formats: Optional[list[InputFormat]] = None,
    format_options: Optional[dict[InputFormat, FormatOption]] = None,
)
```

- **`allowed_formats`**: An optional list to restrict which document formats are permitted for conversion. If `None`, all supported formats are accepted [docling/document_converter.py:252-254]().
- **`format_options`**: An optional dictionary mapping supported `InputFormat` [docling/datamodel/base_models.py:97]() enums to corresponding `FormatOption` [docling/document_converter.py:135]() instances defining their pipeline, backend, and options [docling/document_converter.py:279-286]().

Sources: [docling/document_converter.py:228-290]()

---

### Format Options Hierarchy

Each document format in Docling is associated with a `FormatOption` [docling/document_converter.py:135]() (subclass of `BaseFormatOption` [docling/datamodel/base_models.py:74]()) that declares:

- The `pipeline_cls` [docling/document_converter.py:136]() — the pipeline class to use for processing this format (e.g., `StandardPdfPipeline`, `SimplePipeline`).
- The backend class responsible for parsing this input format (e.g., `ThreadedDoclingParseDocumentBackend` [docling/document_converter.py:37]() for PDFs).
- Optional backend and pipeline options for fine control.

Diagram: Format Option Mapping Space
```mermaid
graph TB
    BaseFormatOption["BaseFormatOption"]
    FormatOption["FormatOption"]
    CsvFormatOption["CsvFormatOption"]
    ExcelFormatOption["ExcelFormatOption"]
    WordFormatOption["WordFormatOption"]
    PowerpointFormatOption["PowerpointFormatOption"]
    MarkdownFormatOption["MarkdownFormatOption"]
    HTMLFormatOption["HTMLFormatOption"]
    ImageFormatOption["ImageFormatOption"]
    PdfFormatOption["PdfFormatOption"]
    
    BaseFormatOption --> FormatOption
    FormatOption --> CsvFormatOption
    FormatOption --> ExcelFormatOption
    FormatOption --> WordFormatOption
    FormatOption --> PowerpointFormatOption
    FormatOption --> MarkdownFormatOption
    FormatOption --> HTMLFormatOption
    FormatOption --> ImageFormatOption
    FormatOption --> PdfFormatOption
```
Sources: [docling/datamodel/base_models.py:74-87](), [docling/document_converter.py:135-200]()

---

### Default Format Options

`DocumentConverter` [docling/document_converter.py:228]() provides built-in defaults for common formats.

| InputFormat | Pipeline Class | Backend Class |
|---|---|---|
| `PDF` | `StandardPdfPipeline` | `ThreadedDoclingParseDocumentBackend` [docling/document_converter.py:37]() |
| `DOCX` | `SimplePipeline` [docling/document_converter.py:124]() | `MsWordDocumentBackend` [docling/document_converter.py:55]() |
| `XLSX` | `SimplePipeline` [docling/document_converter.py:124]() | `MsExcelDocumentBackend` [docling/document_converter.py:53]() |
| `PPTX` | `SimplePipeline` [docling/document_converter.py:124]() | `MsPowerpointDocumentBackend` [docling/document_converter.py:54]() |
| `HTML` | `SimplePipeline` [docling/document_converter.py:124]() | `HTMLDocumentBackend` [docling/document_converter.py:42]() |
| `MD` | `SimplePipeline` [docling/document_converter.py:124]() | `MarkdownDocumentBackend` [docling/document_converter.py:51]() |

Sources: [docling/document_converter.py:95-226](), [docs/usage/supported_formats.md:7-40]()

---

### Pipeline Caching Mechanism

Since pipeline initialization can be expensive, `DocumentConverter` caches pipeline instances keyed by their class and configuration hash [docling/document_converter.py:291-321]().

Diagram: Pipeline Cache Resolution
```mermaid
graph TD
    GetPipeline["_get_pipeline"]
    CheckCache{"Cached in _initialized_pipelines?"}
    ReturnCached["Return cached pipeline instance"]
    ComputeHash["Compute options hash"]
    InitPipeline["Initialize new pipeline instance"]
    StoreCache["Store in _initialized_pipelines"]
    ReturnNew["Return new pipeline instance"]

    GetPipeline --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| ComputeHash
    ComputeHash --> InitPipeline
    InitPipeline --> StoreCache
    StoreCache --> ReturnNew
```
Sources: [docling/document_converter.py:291-321]()

---

## Conversion Methods

### `convert()`
The primary method to convert a single document source [docling/document_converter.py:323-365]().

```python
def convert(
    source: Union[Path, str, DocumentStream],
    headers: Optional[dict[str, str]] = None,
    raises_on_error: bool = True,
    max_num_pages: int = sys.maxsize,
    max_file_size: int = sys.maxsize,
    page_range: PageRange = DEFAULT_PAGE_RANGE,
) -> ConversionResult
```

Sources: [docling/document_converter.py:323-365]()

### `convert_all()`
Batch conversion method that accepts multiple document sources and returns an iterator of conversion results [docling/document_converter.py:367-429]().

```python
def convert_all(
    source: Iterable[Union[Path, str, DocumentStream]],
    raises_on_error: bool = True,
    ...
) -> Iterator[ConversionResult]
```

Sources: [docling/document_converter.py:367-429]()

### `convert_string()`
Convenience method to convert a document given directly as text content [docling/document_converter.py:431-487]().

Sources: [docling/document_converter.py:431-487]()

---

## Conversion Flow Architecture

Diagram: DocumentConverter Execution Flow
```mermaid
graph TD
    SourceInput["Source (Path, URL, Stream)"] --> FormatGuess["_DocumentConversionInput._guess_format()"]
    FormatGuess --> InputDoc["InputDocument initialization"]
    InputDoc --> PipelineLookup["FormatOption lookup"]
    PipelineLookup --> CacheCheck["Pipeline cache verification"]
    CacheCheck --> PipelineExec["BasePipeline.execute()"]
    PipelineExec --> DocAssembly["DoclingDocument assembly"]
    DocAssembly --> ConversionResult["ConversionResult output"]
```
Sources: [docling/document_converter.py:490-661](), [docling/datamodel/document.py:125-238]()

---

## ConversionResult Structure

The `ConversionResult` [docling/datamodel/document.py:98]() data class encapsulates the output of a document conversion operation, including status [docling/datamodel/base_models.py:88](), errors [docling/datamodel/base_models.py:68](), timings, and the resulting `DoclingDocument` [docling/datamodel/document.py:33]().

Diagram: ConversionResult Class Mapping
```mermaid
classDiagram
    class ConversionResult {
        +InputDocument input
        +ConversionStatus status
        +list~ErrorItem~ errors
        +DoclingDocument document
    }
    class InputDocument {
        +PurePath file
        +InputFormat format
        +int page_count
    }
    ConversionResult --> InputDocument
```
Sources: [docling/datamodel/document.py:98](), [docling/datamodel/base_models.py:88-95]()

---

## Thread Safety and Concurrency

`DocumentConverter` [docling/document_converter.py:228]() ensures thread-safe pipeline cache access through a global re-entrant lock `_PIPELINE_CACHE_LOCK` [docling/document_converter.py:132]() protecting `_initialized_pipelines` [docling/document_converter.py:289]().

Sources: [docling/document_converter.py:92, 289, 549-572]()

---

# Page: Pipeline Configuration API

# Pipeline Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/latex/engines/tectonic.py](docling/backend/latex/engines/tectonic.py)
- [docling/backend/latex/utils/encoding.py](docling/backend/latex/utils/encoding.py)
- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/pipeline_options.md](docs/reference/pipeline_options.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_latex/test_encoding.py](tests/test_latex/test_encoding.py)
- [tests/test_latex/test_figures.py](tests/test_latex/test_figures.py)
- [tests/test_latex/test_tectonic_engine.py](tests/test_latex/test_tectonic_engine.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



This page explains how to configure document processing pipelines programmatically when using Docling as a Python library. It covers the configuration classes, their relationships, and how to customize pipeline behavior for different input formats.

For detailed usage of the `DocumentConverter` class, see [7.1 DocumentConverter API](). For conceptual information about pipeline design and architecture, see [2. Core Architecture]().

---

## Configuration Hierarchy

Docling's pipeline configuration system is implemented with a Pydantic model hierarchy to provide validated and typed configuration objects. At the root is `BaseOptions`, the abstract base class for all pipeline option models, which requires subclasses to declare a `kind` discriminator string. This enables polymorphic (de)serialization and flexible configuration management.

### Core Configuration Classes

```mermaid
graph TB
    BaseOptions["BaseOptions<br/>docling.datamodel.pipeline_options.BaseOptions"]
    PipelineOptions["PipelineOptions<br/>docling.datamodel.pipeline_options.PipelineOptions"]
    BaseFormatOption["BaseFormatOption<br/>docling.datamodel.base_models.BaseFormatOption"]
    FormatOption["FormatOption<br/>docling.document_converter.FormatOption"]
    
    BaseOptions --> PipelineOptions
    
    PipelineOptions --> ConvertPipelineOptions["ConvertPipelineOptions<br/>docling.datamodel.pipeline_options.ConvertPipelineOptions"]
    PipelineOptions --> PdfPipelineOptions["PdfPipelineOptions<br/>docling.datamodel.pipeline_options.PdfPipelineOptions"]
    PipelineOptions --> VlmPipelineOptions["VlmPipelineOptions<br/>docling.datamodel.pipeline_options.VlmPipelineOptions"]
    PipelineOptions --> AsrPipelineOptions["AsrPipelineOptions<br/>docling.datamodel.pipeline_options.AsrPipelineOptions"]
    
    BaseFormatOption --> FormatOption
    FormatOption --> PdfFormatOption["PdfFormatOption<br/>docling.document_converter.PdfFormatOption"]
    FormatOption --> WordFormatOption["WordFormatOption<br/>docling.document_converter.WordFormatOption"]
    FormatOption --> ExcelFormatOption["ExcelFormatOption<br/>docling.document_converter.ExcelFormatOption"]
    FormatOption --> AudioFormatOption["AudioFormatOption<br/>docling.document_converter.AudioFormatOption"]
    
    FormatOption -.pipeline_options.-> PipelineOptions
    FormatOption -.pipeline_cls.-> BasePipeline["BasePipeline<br/>docling.pipeline.base_pipeline.BasePipeline"]
    FormatOption -.backend.-> AbstractDocumentBackend["AbstractDocumentBackend<br/>docling.backend.abstract_backend.AbstractDocumentBackend"]
    FormatOption -.backend_options.-> BackendOptions["BackendOptions<br/>docling.datamodel.backend_options.BackendOptions"]
```

- `BaseOptions`: Abstract base for all pipeline option models, uses `kind` as a discriminator [docling/datamodel/pipeline_options.py:91-105]().
- `PipelineOptions`: Base pipeline option class, extended by `PdfPipelineOptions`, `VlmPipelineOptions`, etc.
- `FormatOption`: Associates input formats with pipeline classes, pipeline options, backends, and backend options [docling/document_converter.py:82-97]().
- Specialized `FormatOption` subclasses provide defaults for specific document types (e.g., PDF, Word).

Sources: [docling/datamodel/pipeline_options.py:91-105](), [docling/document_converter.py:82-97]()

---

## Configuration Flow

The pipeline configuration connects the input format to the processing pipeline through format options. The `DocumentConverter` receives a mapping of `InputFormat` enums to `FormatOption` objects. When a document is processed, the converter:

1. Detects the input format.
2. Selects the corresponding `FormatOption`.
3. Instantiates the pipeline class (`pipeline_cls`).
4. Applies the pipeline options (`pipeline_options`) for detailed configuration.
5. Instantiates the document backend for parsing, using `backend` and `backend_options`.
6. Executes the pipeline on the document.

```mermaid
graph LR
    InputFormat["InputFormat.PDF<br/>InputFormat.DOCX"]
    FormatOption["FormatOption<br/>- pipeline_cls<br/>- pipeline_options<br/>- backend<br/>- backend_options"]
    DocumentConverter["DocumentConverter<br/>docling.document_converter.DocumentConverter"]
    Pipeline["Pipeline Instance<br/>(e.g., StandardPdfPipeline)"]
    Backend["Backend Instance<br/>(e.g., DoclingParseDocumentBackend)"]

    InputFormat -->|"format_options dict"| FormatOption
    FormatOption -->|"registry lookup"| DocumentConverter
    DocumentConverter -->|"instantiates"| Pipeline
    DocumentConverter -->|"instantiates"| Backend
    Pipeline -->|"uses"| Backend
```

Sources: [docling/document_converter.py:82-97](), [docling/document_converter.py:242-284]()

---

## Format Options

Format options customize pipeline class, options, backend, and backend options per input format.

### `FormatOption` Attributes

| Attribute         | Type                                     | Description                                |
|-------------------|------------------------------------------|--------------------------------------------|
| `pipeline_cls`    | `Type[BasePipeline]`                     | Pipeline class to execute                   |
| `pipeline_options`| `Optional[PipelineOptions]`              | Configuration for the pipeline              |
| `backend`         | `Type[AbstractDocumentBackend]`         | Document parsing backend class              |
| `backend_options` | `Optional[BackendOptions]`               | Configuration for the backend               |

### Built-in Format Option Classes

Docling pre-defines format options subclassed from `FormatOption`:

| Format Option Class     | Default Pipeline           | Default Backend                   |
|------------------------|----------------------------|--------------------------------|
| `PdfFormatOption`       | `StandardPdfPipeline`       | `DoclingParseDocumentBackend`  |
| `WordFormatOption`      | `SimplePipeline`            | `MsWordDocumentBackend`         |
| `ExcelFormatOption`     | `SimplePipeline`            | `MsExcelDocumentBackend`        |
| `MarkdownFormatOption`  | `SimplePipeline`            | `MarkdownDocumentBackend`       |
| `AudioFormatOption`     | `AsrPipeline`               | `NoOpBackend`                   |
| `EpubFormatOption`      | `SimplePipeline`            | `EpubDocumentBackend`           |
| `VideoFormatOption`     | `VideoPipeline`             | `NoOpBackend`                   |

Sources: [docling/document_converter.py:99-231]()

---

## PDF Pipeline Configuration

The PDF pipeline is configured with `PdfPipelineOptions`, which controls downstream stages like OCR, layout detection, and table structure extraction. It integrates with backends and supports GPU acceleration, timeout limits, and model presets.

### PdfPipelineOptions Structure

```mermaid
graph TB
    PdfPipelineOptions["PdfPipelineOptions<br/>docling.datamodel.pipeline_options.PdfPipelineOptions"]
    PdfPipelineOptions --> ocr_options["ocr_options<br/>(OcrOptions)"]
    PdfPipelineOptions --> layout_options["layout_options<br/>(LayoutObjectDetectionOptions)"]
    PdfPipelineOptions --> table_structure_options["table_structure_options<br/>(BaseTableStructureOptions)"]
    PdfPipelineOptions --> accelerator_options["accelerator_options<br/>(AcceleratorOptions)"]
    
    ocr_options --> OcrAutoOptions["OcrAutoOptions<br/>docling.datamodel.pipeline_options.OcrAutoOptions"]
    ocr_options --> TesseractOcrOptions["TesseractOcrOptions<br/>docling.datamodel.pipeline_options.TesseractOcrOptions"]
    ocr_options --> EasyOcrOptions["EasyOcrOptions<br/>docling.datamodel.pipeline_options.EasyOcrOptions"]
    
    layout_options --> LayoutObjectDetectionOptions["LayoutObjectDetectionOptions<br/>docling.datamodel.pipeline_options.LayoutObjectDetectionOptions"]
    
    table_structure_options --> TableStructureOptions["TableStructureOptions (V1)<br/>docling.datamodel.pipeline_options.TableStructureOptions"]
    table_structure_options --> TableStructureV2Options["TableStructureV2Options (V2)<br/>docling.datamodel.pipeline_options.TableStructureV2Options"]
    table_structure_options --> GraniteVisionTableStructureOptions["GraniteVisionTableStructureOptions (VLM)<br/>docling.datamodel.pipeline_options.GraniteVisionTableStructureOptions"]
    
    accelerator_options --> device["device (AcceleratorDevice)<br/>docling.datamodel.accelerator_options.AcceleratorDevice"]
    accelerator_options --> num_threads["num_threads (int)"]
```

### Key Configuration Elements

- **OCR Options** (`ocr_options`): Controls OCR engine selection and behavior [docling/datamodel/pipeline_options.py:196-199](). Common classes include `OcrAutoOptions` (automatic detection), `TesseractOcrOptions`, and `EasyOcrOptions`.
- **Layout Detection Options** (`layout_options`): Configures the layout detection model and inference engine settings via `LayoutObjectDetectionOptions`.
- **Table Structure Options** (`table_structure_options`): Supports several backends; `TableStructureOptions` (TableFormer v1) [docling/datamodel/pipeline_options.py:154-176](), `TableStructureV2Options` (TableFormer v2) [docling/datamodel/pipeline_options.py:178-188](), and `GraniteVisionTableStructureOptions` [docling/datamodel/pipeline_options.py:190-194]() for VLM-based extraction.
- **Accelerator Options** (`accelerator_options`): Configures hardware usage with `AcceleratorDevice` enum (`CPU`, `CUDA`, `MPS`, `XPU`) [docling/datamodel/accelerator_options.py]() and thread counts.

Sources: [docling/datamodel/pipeline_options.py:142-199](), [docling/datamodel/accelerator_options.py]()

---

## Layout Object Detection Options

Layout detection models based on object detection are configured via `LayoutObjectDetectionOptions`. This class holds references to the model spec, engine options, and flags controlling post-processing behavior.

- `model_spec`: Specifies the object detection model used (`ObjectDetectionModelSpec`) [docling/datamodel/stage_model_specs.py:67-70]().
- `engine_options`: Engine-specific inference settings (`BaseObjectDetectionEngineOptions`) [docling/datamodel/object_detection_engine_options.py]().
- `skip_cell_assignment`: Whether to skip associating cells with layout clusters.
- `keep_empty_clusters`: Whether to keep clusters without content.
- `create_orphan_clusters`: Whether to create orphan clusters for unassigned cells.

Sources: [docling/datamodel/pipeline_options.py](), [docling/datamodel/stage_model_specs.py:67-70]()

---

## VLM Pipeline Configuration

Vision-Language Model (VLM) pipelines leverage multimodal transformers to parse document pages. They are configured using `VlmPipelineOptions`, which references `VlmConvertOptions` for the model setup [docling/pipeline/vlm_pipeline.py:47-50]().

### VlmPipelineOptions and VlmConvertOptions Structure

```mermaid
graph LR
    VlmPipelineOptions["VlmPipelineOptions<br/>docling.datamodel.pipeline_options.VlmPipelineOptions"]
    VlmConvertOptions["VlmConvertOptions<br/>docling.datamodel.pipeline_options.VlmConvertOptions"]
    StageModelPreset["StageModelPreset<br/>docling.datamodel.stage_model_specs.StageModelPreset"]

    VlmPipelineOptions --> vlm_options[VlmConvertOptions]
    VlmConvertOptions --> model_spec[VlmModelSpec<br/>docling.datamodel.stage_model_specs.VlmModelSpec]
    VlmConvertOptions --> engine_options[BaseVlmEngineOptions]

    StageModelPreset --> model_spec
    StageModelPreset --> engine_options
```

- `VlmPipelineOptions` holds an instance of `VlmConvertOptions` that configures the VLM pipeline.
- `VlmConvertOptions` includes the `VlmModelSpec` describing the model repository, prompt, and response format [docling/datamodel/stage_model_specs.py:139-161]().
- `engine_options` specify inference engine-specific runtime options like quantization and device [docling/datamodel/vlm_engine_options.py]().
- `StageModelPreset` bundles model specs and engine options into reusable presets [docling/datamodel/stage_model_specs.py:8-10]().

### Inference Engine Options

- **Transformers Engine**: Uses HuggingFace `transformers` with options for 8-bit loading, trust remote code, caching, and compilation (`TransformersVlmEngineOptions`) [docling/datamodel/vlm_engine_options.py:61-98]().
- **ApiVlm Engine**: Remote API-based models compatible with OpenAI-style endpoints, configured via `ApiVlmOptions` [docling/datamodel/pipeline_options_vlm_model.py:61]().
- **MLX Engine**: Apple Silicon optimized engine with MLX framework support (`MlxVlmEngineOptions`) [docling/datamodel/vlm_engine_options.py:105-123]().
- **vLLM Engine**: High-throughput serving engine (`VllmVlmEngineOptions`) [docling/datamodel/vlm_engine_options.py:172-195]().
- **Auto-Inline Engine**: Automatically selects between MLX, vLLM, and Transformers based on hardware and availability (`AutoInlineVlmEngineOptions`) [docling/datamodel/vlm_engine_options.py:31-54]().

Sources: [docling/datamodel/pipeline_options.py](), [docling/datamodel/pipeline_options_vlm_model.py](), [docling/datamodel/vlm_engine_options.py](), [docling/pipeline/vlm_pipeline.py:89-168]()

---

## Usage Examples

### Customizing PDF Processing

You can override pipeline options programmatically and inject them into the `DocumentConverter` by specifying `PdfFormatOption`.

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractOcrOptions
from docling.datamodel.base_models import InputFormat

pipeline_options = PdfPipelineOptions()
pipeline_options.ocr_options = TesseractOcrOptions(lang=["eng", "deu"])
pipeline_options.do_table_structure = True

format_options = {
    InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
}

converter = DocumentConverter(format_options=format_options)
```

Sources: [docling/document_converter.py:242-284](), [docling/datamodel/pipeline_options.py]()

### Configuring VLM Pipeline With Presets

Use the VLM preset system to quickly configure pipelines with recommended models and inference engines:

```python
from docling.datamodel.pipeline_options import VlmPipelineOptions, VlmConvertOptions
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption

vlm_options = VlmConvertOptions.from_preset("smoldocling")
vlm_pipeline_options = VlmPipelineOptions(vlm_options=vlm_options)

format_options = {
    InputFormat.PDF: PdfFormatOption(
        pipeline_cls=VlmPipeline,
        pipeline_options=vlm_pipeline_options
    )
}
converter = DocumentConverter(format_options=format_options)
```

Sources: [docling/datamodel/pipeline_options.py](), [docling/pipeline/vlm_pipeline.py:89-168]()

---

## Settings and Limits

Docling manages global settings and document-specific limits via `AppSettings` and related classes:
- **DocumentLimits**: Controls maximum pages, file size, and page range.
- **BatchConcurrencySettings**: Configures document batch size and page batch size.
- **Environment Variables**: Overridable via `DOCLING_` prefixed variables.

Sources: [docling/datamodel/settings.py]()

---

## Summary Diagram

```mermaid
graph LR
    subgraph "Pipeline Configuration API"
        PO[PdfPipelineOptions]
        VO[VlmPipelineOptions]
        SO[Stage Model Presets]
        FO[Format Options]
    end

    subgraph "Natural Language Space"
        UserDefs["User defines pipeline parameters"]
        InputTypes["Input format-specific options"]
        ModelPresets["Use model presets for layout, VLM, table"]
    end

    subgraph "Code Entity Space"
        PO -- "Defines OCR, Layout, Table options" --> PdfConfig["docling.datamodel.pipeline_options.PdfPipelineOptions"]
        VO -- "Defines VLM models & runtime options" --> VlmConfig["docling.datamodel.pipeline_options.VlmPipelineOptions"]
        SO -- "Model + engine config presets" --> Presets["docling.datamodel.stage_model_specs.StageModelPreset"]
        FO -- "Format to Pipeline, Backend mapping" --> FormatOpt["docling.document_converter.FormatOption"]
    end

    UserDefs --> InputTypes --> FO
    ModelPresets --> SO
    SO --> PO
    SO --> VO
```

Sources: [docling/datamodel/pipeline_options.py](), [docling/document_converter.py](), [docling/datamodel/stage_model_specs.py]()

---

## Detailed Class and Function References

- `PdfPipelineOptions`: Declared at [docling/datamodel/pipeline_options.py:193-205](), configures the multi-stage PDF pipeline including OCR and layout.
- `VlmPipelineOptions`: Declared at [docling/datamodel/pipeline_options.py:1260-1280](), configures the vision-language model pipeline.
- `FormatOption` and subclasses: See [docling/document_converter.py:82-121]() for format-to-pipeline mappings.
- `StageModelPreset`: Defined at [docling/datamodel/stage_model_specs.py:8-10](), bundles model and engine options for stages.
- `DocumentConverter` constructor uses `format_options: dict[InputFormat, FormatOption]` to assemble pipelines [docling/document_converter.py:230-284]().

Sources: [docling/datamodel/pipeline_options.py](), [docling/document_converter.py](), [docling/datamodel/stage_model_specs.py]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-heavy-examples.yml](.github/workflows/ci-heavy-examples.yml)
- [Dockerfile](Dockerfile)
- [docs/examples/batch_convert.py](docs/examples/batch_convert.py)
- [docs/examples/custom_convert.py](docs/examples/custom_convert.py)
- [docs/examples/develop_formula_understanding.py](docs/examples/develop_formula_understanding.py)
- [docs/examples/develop_picture_enrichment.py](docs/examples/develop_picture_enrichment.py)
- [docs/examples/enrich_simple_pipeline.py](docs/examples/enrich_simple_pipeline.py)
- [docs/examples/export_figures.py](docs/examples/export_figures.py)
- [docs/examples/export_tables.py](docs/examples/export_tables.py)
- [docs/examples/full_page_ocr.py](docs/examples/full_page_ocr.py)
- [docs/examples/legacy/minimal_vlm_pipeline_legacy.py](docs/examples/legacy/minimal_vlm_pipeline_legacy.py)
- [docs/examples/minimal_vlm_pipeline.py](docs/examples/minimal_vlm_pipeline.py)
- [docs/examples/model_family_engines_example.py](docs/examples/model_family_engines_example.py)
- [docs/examples/picture_description_inline.py](docs/examples/picture_description_inline.py)
- [docs/examples/pii_obfuscate.py](docs/examples/pii_obfuscate.py)
- [docs/examples/run_with_accelerator.py](docs/examples/run_with_accelerator.py)
- [docs/examples/run_with_formats.py](docs/examples/run_with_formats.py)
- [docs/examples/tesseract_lang_detection.py](docs/examples/tesseract_lang_detection.py)
- [docs/examples/translate.py](docs/examples/translate.py)
- [docs/usage/index.md](docs/usage/index.md)

</details>



This page provides comprehensive code examples demonstrating how to use Docling's Python SDK for document conversion. Examples cover common tasks from basic conversion, hardware acceleration setup, batch processing, Vision Language Model (VLM) usage, figure and table exports, and custom enrichment model development.

---

## Basic Conversion Workflow

Docling provides a flexible `DocumentConverter` class responsible for orchestrating document format detection, backend selection, and pipeline execution to produce the universal `DoclingDocument` data model.

The conversion flow can be summarized as follows:

```mermaid
graph LR
    Source["Source Document<br/>(Path/URL/Stream)"] --> DC["DocumentConverter()"]
    DC --> |"convert()"| CR["ConversionResult"]
    CR --> DD["DoclingDocument"]
    CR --> Metadata["Conversion Metadata<br/>status, errors, timings, pages"]
    DD --> Export1["export_to_markdown()"]
    DD --> Export2["export_to_html()"]
    DD --> Export3["save_as_json()"]
    DD --> Export4["save_as_yaml()"]

    DC -.pipeline_cls.-> SP["StandardPdfPipeline"]
    DC -.pipeline_cls.-> VP["VlmPipeline"]
```

**Diagram: DocumentConverter Usage Flow**

The source document can be given as a local path, URL, or in-memory stream; `DocumentConverter.convert()` chooses the appropriate format and pipeline internally, returning a `ConversionResult` which encapsulates a `DoclingDocument` instance along with metadata such as status, errors, and profiling timings.

Sources: [docs/usage/index.md:12-20](), [docs/examples/minimal_vlm_pipeline.py:38-56](), [docs/examples/custom_convert.py:54-96]()

### Simple Document Conversion

To convert a single document with default options:

```python
from docling.document_converter import DocumentConverter

source = "https://arxiv.org/pdf/2408.09869"  # file path or URL
converter = DocumentConverter()
doc = converter.convert(source).document
print(doc.export_to_markdown())
```

This minimal usage directly invokes the `convert()` method on a URL or file path. The default configuration automatically routes supported formats to their standard backends and pipelines.

Sources: [docs/usage/index.md:12-20](), [docs/examples/minimal_vlm_pipeline.py:46-56]()

---

## Batch Conversion

Processing multiple documents is efficient using `DocumentConverter.convert_all()`, which accepts lists of paths or streams. Errors during individual file conversions can be handled gracefully by setting `raises_on_error=False`:

```python
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import ConversionStatus

input_doc_paths = [
    Path("tests/data/pdf/sources/2206.01062.pdf"),
    Path("tests/data/pdf/sources/2203.01017v2.pdf"),
]

doc_converter = DocumentConverter()

# convert_all returns an iterator of ConversionResult
conv_results = doc_converter.convert_all(input_doc_paths, raises_on_error=False)

for res in conv_results:
    if res.status == ConversionStatus.SUCCESS:
        print(f"Converted {res.input.file.stem}")
        res.document.save_as_markdown(Path(f"scratch/{res.input.file.stem}.md"))
        res.document.save_as_json(Path(f"scratch/{res.input.file.stem}.json"))
    elif res.status == ConversionStatus.PARTIAL_SUCCESS:
        print(f"Partial success for {res.input.file.stem}")
        for err in res.errors:
            print(f"  Error: {err.error_message}")
```

Sources: [docs/examples/batch_convert.py:112-171]()

---

## Format-Specific Configuration

Docling allows configuring pipeline options and backend selection per document format via `FormatOption` classes passed to `DocumentConverter`. This permits detailed control over conversion behavior for formats like PDF, DOCX, HTML, etc.

### PDF Configuration and OCR Selection

Docling supports multiple OCR backends, including EasyOCR (default), Tesseract (Python and CLI variants), RapidOCR, and macOS-native OCR. You configure the OCR engine, mode, and pipeline options by creating or modifying a `PdfPipelineOptions` instance.

Below is an example toggling EasyOCR with Spanish language and device selection via `AcceleratorOptions`, using `PdfPipelineOptions` and `DocumentConverter`:

```python
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureOptions
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.table_structure_options = TableStructureOptions(
    do_cell_matching=True
)
pipeline_options.ocr_options.lang = ["es"]  # Set OCR language to Spanish
pipeline_options.accelerator_options = AcceleratorOptions(
    num_threads=4, device=AcceleratorDevice.AUTO
)

doc_converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)

result = doc_converter.convert("tests/data/pdf/sources/2206.01062.pdf")
print(result.document.export_to_markdown())
```

Sources: [docs/examples/custom_convert.py:108-128]()

You can alternatively toggle OCR backend to Tesseract CLI with full-page OCR, which disables layout analysis and performs OCR on entire pages:

```python
from docling.datamodel.pipeline_options import (
    OcrMode,
    PdfPipelineOptions,
    TableStructureOptions,
    TesseractCliOcrOptions,
)
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.ocr_options = TesseractCliOcrOptions(mode=OcrMode.FULL_PAGE)

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_options=pipeline_options,
        )
    }
)

doc = converter.convert("tests/data/pdf/sources/2206.01062.pdf").document
print(doc.export_to_markdown())
```

Sources: [docs/examples/full_page_ocr.py:53-81]()

---

## Hardware Acceleration

Docling supports CPU, CUDA, MPS (macOS), and XPU (Intel Heterogeneous Compute) accelerator devices. You configure accelerators via `AcceleratorOptions` to optimize performance of CPU/GPU usage and threading.

### Explicit Accelerator Selection Example

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureOptions
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.settings import settings

accelerator_options = AcceleratorOptions(
    num_threads=8,
    device=AcceleratorDevice.CPU  # alternatives: AUTO, MPS, CUDA, XPU
)

pipeline_options = PdfPipelineOptions()
pipeline_options.accelerator_options = accelerator_options
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.table_structure_options = TableStructureOptions(do_cell_matching=True)

# Enable detailed profiling output for pipeline timing
settings.debug.profile_pipeline_timings = True

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)

conversion_result = converter.convert("tests/data/pdf/sources/2206.01062.pdf")
doc_conversion_secs = conversion_result.timings["pipeline_total"].times
print(f"Conversion secs: {doc_conversion_secs}")
print(conversion_result.document.export_to_markdown())
```

Sources: [docs/examples/run_with_accelerator.py:38-91](), [Dockerfile:21-22]()

---

## Vision Language Model (VLM) Usage

Docling supports advanced Vision Language Models for document understanding and conversion, offering local runtimes such as HuggingFace Transformers and Apple MLX.

### VLM Conversion Pipeline (Local Example)

Use `VlmPipeline` powered by presets like `"granite_docling"`:

```python
import platform
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import VlmConvertOptions, VlmPipelineOptions
from docling.datamodel.vlm_engine_options import MlxVlmEngineOptions, TransformersVlmEngineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.pipeline.vlm_pipeline import VlmPipeline

source = "https://arxiv.org/pdf/2501.17887"

engine_options = (
    MlxVlmEngineOptions()
    if platform.system() == "Darwin" and platform.machine() == "arm64"
    else TransformersVlmEngineOptions()
)

vlm_options = VlmConvertOptions.from_preset(
    "granite_docling",
    engine_options=engine_options,
)

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
    }
)

doc = converter.convert(source=source).document
print(doc.export_to_markdown())
```

Sources: [docs/examples/minimal_vlm_pipeline.py:38-113]()

---

## Exporting Figures and Tables

Docling supports exporting page, figure, and table images extracted from documents.

### Export Figures

Enable image generation in pipeline options, then iterate and save page images, table items, and picture items:

```python
from pathlib import Path
from docling_core.types.doc import ImageRefMode, PictureItem, TableItem
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat

pipeline_options = PdfPipelineOptions()
pipeline_options.images_scale = 2.0
pipeline_options.generate_page_images = True
pipeline_options.generate_picture_images = True

doc_converter = DocumentConverter(
    format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
)

conv_res = doc_converter.convert("tests/data/pdf/sources/2206.01062.pdf")
output_dir = Path("scratch")
output_dir.mkdir(parents=True, exist_ok=True)

for element, _level in conv_res.document.iterate_items():
    if isinstance(element, PictureItem):
        img = element.get_image(conv_res.document)
        if img:
            img.save(output_dir / "picture.png")

conv_res.document.save_as_markdown(output_dir / "doc.md", image_mode=ImageRefMode.EMBEDDED)
```

Sources: [docs/examples/export_figures.py:49-120](), [docs/examples/translate.py:71-74]()

### Export Tables as CSV and HTML

Convert and export tables to pandas DataFrames, CSV, and HTML:

```python
import pandas as pd
from pathlib import Path
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
conv_res = converter.convert("tests/data/pdf/sources/2206.01062.pdf")
output_dir = Path("scratch")
output_dir.mkdir(parents=True, exist_ok=True)

for table_ix, table in enumerate(conv_res.document.tables):
    table_df: pd.DataFrame = table.export_to_dataframe(doc=conv_res.document)
    print(table_df.to_markdown())
    
    table_df.to_csv(output_dir / f"table-{table_ix + 1}.csv")
    with (output_dir / f"table-{table_ix + 1}.html").open("w") as fp:
        fp.write(table.export_to_html(doc=conv_res.document))
```

Sources: [docs/examples/export_tables.py:43-80]()

---

## Custom Enrichment Model Scaffolds

Docling allows developers to extend pipelines with custom enrichment models subclassing `BaseEnrichmentModel` or `BaseItemAndImageEnrichmentModel`.

### Picture Enrichment Development Example

```python
from pathlib import Path
from docling_core.types.doc import DoclingDocument, NodeItem, PictureClassificationMetaField, PictureItem, PictureMeta
from docling_core.types.doc.document import PictureClassificationPrediction
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.models.base_model import BaseEnrichmentModel
from docling.pipeline.standard_pdf_pipeline import StandardPdfPipeline

class ExampleClassifierPipelineOptions(PdfPipelineOptions):
    do_classifier: bool = True

class ExampleClassifierModel(BaseEnrichmentModel):
    def __init__(self, enabled: bool):
        self.enabled = enabled

    def is_processable(self, doc: DoclingDocument, element: NodeItem) -> bool:
        return self.enabled and isinstance(element, PictureItem)

    def __call__(self, doc: DoclingDocument, element_batch):
        for element in element_batch:
            meta_field = PictureClassificationMetaField(
                predictions=[PictureClassificationPrediction(created_by="custom", class_name="demo", confidence=0.9)]
            )
            element.meta = PictureMeta(classification=meta_field)
            yield element

class ExamplePipeline(StandardPdfPipeline):
    def __init__(self, opts: ExampleClassifierPipelineOptions):
        super().__init__(opts)
        self.enrichment_pipe = [ExampleClassifierModel(enabled=opts.do_classifier)]

# Converter instantiation and usage can proceed with ExamplePipeline and ExampleClassifierPipelineOptions.
```

Sources: [docs/examples/develop_picture_enrichment.py:41-98](), [docs/examples/develop_formula_understanding.py:37-90]()

---

## Diagrams Bridging Natural Language Goals and Code Entities

```mermaid
graph LR
    User["UserGoal<br/>'Convert PDF with OCR'"] --> DC["DocumentConverter"]
    DC --> PO["PdfPipelineOptions"]
    PO --> OCR["ocr_options"]
    OCR --> Tesseract["TesseractCliOcrOptions"]
    OCR --> EasyOCR["EasyOcrOptions"]
    OCR --> RapidOCR["RapidOcrOptions"]
    DC --> Backend["ThreadedDoclingParseDocumentBackend"]
    Backend --> Pipeline["StandardPdfPipeline"]
    Pipeline --> Result["ConversionResult"]
    Result --> Doc["DoclingDocument"]
```

**Diagram: Mapping Conversion Goals to Code Entities**

This diagram shows the pipeline selection from user intent (converting PDF with OCR) through configuration classes like `PdfPipelineOptions` and OCR backend options, to the selected backend and pipeline that produce the final converted document.

Sources: [docs/examples/custom_convert.py:108-128](), [docs/examples/full_page_ocr.py:53-81](), [docs/usage/index.md:12-20]()

```mermaid
graph TB
    subgraph "VLM Inference Runtimes"
        Local["LocalInference"] --> Trans["TransformersVlmEngineOptions"]
        Local --> MLX["MlxVlmEngineOptions"]
    end

    subgraph "Pipeline Orchestration"
        VlmPipe["VlmPipeline"]
        VlmOpt["VlmPipelineOptions"]
        VlmConv["VlmConvertOptions"]
    end

    VlmConv --> Local
    VlmOpt --> VlmConv
    VlmPipe --> VlmOpt
```

**Diagram: VLM Configuration Hierarchy**

This diagram illustrates the hierarchy from the VLM conversion option presets to the choice of local inference runtimes, detailing engine options classes and associated pipeline components.

Sources: [docs/examples/minimal_vlm_pipeline.py:26-113]()

---

# Summary

This page provided examples on:
- Basic document conversion with `DocumentConverter`.
- Batch processing multiple documents reliably.
- Fine-tuning pipeline options and OCR backend selection.
- Leveraging hardware acceleration (`AcceleratorOptions`).
- Running VLM pipelines locally using Transformers and MLX engines.
- Exporting document images, figures, and tables to CSV/HTML.
- Developing custom enrichment pipeline models.

Sources: [docs/examples/custom_convert.py:1-216](), [docs/examples/batch_convert.py:1-174](), [docs/examples/minimal_vlm_pipeline.py:1-113]()

---

# Page: Output and Integration

# Output and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/picture_annotations.png](docs/assets/picture_annotations.png)
- [docs/assets/visual_grounding.png](docs/assets/visual_grounding.png)
- [docs/concepts/docling_document.md](docs/concepts/docling_document.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [docs/integrations/metaxy.md](docs/integrations/metaxy.md)
- [docs/integrations/opencontracts.md](docs/integrations/opencontracts.md)
- [docs/integrations/semantica.md](docs/integrations/semantica.md)

</details>



This page provides an overview of Docling's export capabilities and integration pathways with downstream AI and ML systems. After processing input files into the unified `DoclingDocument` data model, Docling provides multiple serialization routines, segmentation strategies, and framework connectors.

**Scope:** This page presents a high-level overview of `DoclingDocument` export features, chunking strategies, and downstream integrations. For detailed specifications, consult the child pages: [Export Formats](#8.1), [Document Chunking](#8.2), [Framework Integrations](#8.3), and [MCP Server Integration](#8.4).

---

## Export Formats Overview

Docling supports multiple serialization and export formats derived from the core `DoclingDocument` schema, maintained via polymorphic serializer classes in `docling_core.transforms.serializer` [docling_core/types/doc.py:13-26]().

### Diagram: Export Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DLDoc["DoclingDocument Representation"]
        ExportOut["Downstream Export Outputs"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Root["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        Body["body<br/>[NodeItem]"]
        Texts["texts<br/>[List[TextItem]]"]
        Tables["tables<br/>[List[TableItem]]"]
        Serializer["BaseDocSerializer<br/>[docling_core.transforms.serializer]"]
        MarkdownSer["MarkdownDocSerializer"]
        HtmlSer["HTMLDocSerializer"]
    end

    DLDoc --> Root
    Root --> Body
    Body --> Texts
    Body --> Tables
    Root --> Serializer
    Serializer --> MarkdownSer
    Serializer --> HtmlSer
    MarkdownSer --> ExportOut
    HtmlSer --> ExportOut
```

*Figure: Bridging document objects to export targets using serializers.*

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docling_core/transforms/serializer/html.py:39-43]()  

### Supported Export Target Use Cases

Docling supports serialization into formats such as Markdown, JSON, HTML, DocTags, LaTeX, YAML, and tabular CSV/DataFrame structures [docling_core/types/doc.py:13-26](). For comprehensive usage patterns, configuration parameters, and code snippets, see [Export Formats](#8.1).

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docs/concepts/serialization.md:41-59]()

---

## Document Chunking

To support Retrieval-Augmented Generation (RAG) and LLM contexts, Docling implements document chunking strategies that segment the unified document representation into semantic units.

### Diagram: Chunking Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputDoc["Source Document"]
        SemanticChunks["Contextualized Chunks"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DocObj["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        ChunkerBase["BaseChunker"]
        Hybrid["HybridChunker<br/>[docling.chunking.HybridChunker]"]
        Hierarchical["HierarchicalChunker"]
    end

    InputDoc --> DocObj
    DocObj --> ChunkerBase
    ChunkerBase --> Hybrid
    ChunkerBase --> Hierarchical
    Hybrid --> SemanticChunks
    Hierarchical --> SemanticChunks
```

*Figure: Mapping document chunkers to semantic text outputs.*

Sources:  
- [docs/concepts/chunking.md:1-120]()  
- [docs/examples/hybrid_chunking.ipynb:21-23]()

For details on hybrid, hierarchical, and line-based token chunkers, see [Document Chunking](#8.2).

---

## Framework Integrations

Docling integrates with prominent AI development frameworks to streamline pipeline assembly [docs/integrations/index.md:1-15]().

### Diagram: Integration Architecture

```mermaid
graph LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        Converter["DocumentConverter<br/>[docling.document_converter.DocumentConverter]"]
        Doc["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        LangChain["DoclingLoader<br/>[langchain]"]
        LlamaIndex["DoclingDataConnector<br/>[llamaindex]"]
        Haystack["DoclingConverter<br/>[haystack]"]
    end

    Converter --> Doc
    Doc --> LangChain
    Doc --> LlamaIndex
    Doc --> Haystack
```

*Figure: Framework connectors consuming DoclingDocument instances.*

Sources:  
- [docling/document_converter.py:30-60]()  
- [docs/integrations/index.md:1-15]()

For integration guides covering LangChain, LlamaIndex, Haystack, CrewAI, and Semantica, see [Framework Integrations](#8.3).

---

## MCP Server Integration

Docling features a Model Control Protocol (MCP) server integration, allowing AI agents and assistants to dynamically query document contents, structures, and metadata.

For details on agent skills directories and the skill router configuration, see [MCP Server Integration](#8.4).

Sources:  
- Wiki Table of Contents (section 8.4)

---

## Specialized Document Enrichments

Docling supports post-conversion enrichment models that add semantic metadata, image descriptions, and structured extractions to `DoclingDocument` instances [docs/examples/enrich_doclingdocument.py:38-41]().

Sources:  
- [docs/examples/enrich_doclingdocument.py:38-41]()  
- [docs/examples/enrich_doclingdocument.py:91-115]()

---

# Summary

Docling provides robust output and export mechanisms via the `DoclingDocument` schema, supporting granular export formats, hierarchical chunking strategies for RAG, framework connectors, and MCP server capabilities.

For technical details, consult the linked child pages:
- [Export Formats](#8.1)
- [Document Chunking](#8.2)
- [Framework Integrations](#8.3)
- [MCP Server Integration](#8.4)

---

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docling_core/transforms/serializer/html.py:39-43]()  
- [docling/document_converter.py:30-60]()  
- [docs/concepts/chunking.md:1-120]()  
- [docs/integrations/index.md:1-15]()  
- [docs/examples/enrich_doclingdocument.py:38-41]()

---

# Page: Export Formats

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/max-lines-ignore](.github/max-lines-ignore)
- [docling/.agents/skills/docling/references/cli.md](docling/.agents/skills/docling/references/cli.md)
- [docling/backend/json/docling_json_backend.py](docling/backend/json/docling_json_backend.py)
- [docling/backend/webvtt_backend.py](docling/backend/webvtt_backend.py)
- [docling/cli/export_utils.py](docling/cli/export_utils.py)
- [docling/cli/main.py](docling/cli/main.py)
- [docling/cli/remote.py](docling/cli/remote.py)
- [tests/data/docx/groundtruth/docx_rich_cells.docx.html](tests/data/docx/groundtruth/docx_rich_cells.docx.html)
- [tests/test_backend_docling_json.py](tests/test_backend_docling_json.py)
- [tests/test_backend_vtt.py](tests/test_backend_vtt.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope

This page documents the export mechanisms in Docling, detailing how `DoclingDocument` instances are serialized to various output formats. The formats include Markdown, JSON, HTML, DocTags, DocLang, LaTeX, WebVTT, and table export to CSV/DataFrame. These exports serve both human-readable outputs and machine-consumable structured data for downstream AI/ML workflows, archival, and interoperability scenarios.

Sources: [docling/datamodel/base_models.py:123-146](), [docling/cli/export_utils.py:13-56]()

## Overview of Export Formats

Docling defines the supported export formats enumerated in `OutputFormat`:

| Format     | Enum Value              | Extension  | Use Case                                              |
|------------|-------------------------|------------|-------------------------------------------------------|
| Markdown   | `OutputFormat.MARKDOWN` | `.md`      | Readable markup ideal for RAG and LLM context inputs |
| JSON       | `OutputFormat.JSON`     | `.json`    | Full, lossless schema dump for machine consumption    |
| YAML       | `OutputFormat.YAML`     | `.yaml`    | Alternative human-readable structured format          |
| HTML       | `OutputFormat.HTML`     | `.html`    | Rich web presentation with layout and embedded images |
| DocTags    | `OutputFormat.DOCTAGS`  | `.doctags` | Markup for training ground truth and layout analysis  |
| Text       | `OutputFormat.TEXT`     | `.txt`     | Plain text extraction                                 |
| DocLang    | `OutputFormat.DOCLANG`  | `.xml`     | XML serialization adhering to DocLang specification   |
| DCLX       | `OutputFormat.DCLX`     | `.dclx`    | Zipped archive encapsulating multiple formats and assets |
| LaTeX      | `OutputFormat.LATEX`    | `.tex`     | Academic/scientific document authoring format          |
| WebVTT     | `OutputFormat.VTT`      | `.vtt`     | Subtitle files for audio/video transcripts             |

Sources: [docling/datamodel/base_models.py:123-146](), [docling/cli/export_utils.py:35-56]()

## Export Architecture

Docling’s export pipeline receives a `DoclingDocument` instance and routes it to format-specific serializers or export methods. Image handling is coordinated via `ImageRefMode`, which controls how embedded pictures are represented during serialization.

### Data Flow Diagram of Export Components

```mermaid
graph TB
    subgraph "DoclingDocument Internal Space"
        DDM["DoclingDocument<br/>docling_core.types.doc"]
        Body["body layer<br/>ContentLayer.BODY"]
        ContentArrays["Content Items<br/>TextItem, TableItem, PictureItem"]
    end
    
    subgraph "Export Logic Space"
        MD_SER["MarkdownDocSerializer<br/>docling_core.transforms.serializer.base"]
        JSON_SER["Pydantic Serializer<br/>model_dump_json"]
        HTML_SER["HTMLDocSerializer<br/>docling_core.transforms.serializer.html"]
        DT_SER["DocTags Serializer<br/>docling.transforms.doctags"]
        DL_SER["DocLang Serializer<br/>docling.transforms.doclang"]
        LT_SER["LaTeXDocSerializer<br/>docling_core.transforms.serializer.latex"]
        VTT_SER["WebVTT Backend / Serializer<br/>docling.backend.webvtt_backend"]
    end
    
    subgraph "Output Space"
        MD[".md<br/>Markdown"]
        JSON[".json/.yaml<br/>JSON/YAML"]
        HTML[".html<br/>HTML"]
        DocTags[".doctags<br/>DocTags"]
        DocLang[".xml<br/>DocLang (specialized XML)"]
        LaTeX[".tex<br/>LaTeX"]
        DCLX[".dclx<br/>Zipped Archive"]
        VTT[".vtt<br/>WebVTT"]
    end
    
    subgraph "Image Management"
        ImageMode["ImageRefMode enum<br/>docling_core.types.doc"]
        Placeholder["PLACEHOLDER"]
        Embedded["EMBEDDED"]
        Referenced["REFERENCED"]
    end
    
    DDM --> Body
    Body --> ContentArrays
    
    DDM --> MD_SER
    DDM --> JSON_SER
    DDM --> HTML_SER
    DDM --> DT_SER
    DDM --> DL_SER
    DDM --> LT_SER
    DDM --> VTT_SER
    DDM --> DCLX
    
    MD_SER --> MD
    JSON_SER --> JSON
    HTML_SER --> HTML
    DT_SER --> DocTags
    DL_SER --> DocLang
    LT_SER --> LaTeX
    VTT_SER --> VTT
    
    DCLX --- MD
    DCLX --- JSON
    DCLX --- HTML
    
    ImageMode --> Placeholder
    ImageMode --> Embedded
    ImageMode --> Referenced
```

Sources: [docling/datamodel/base_models.py:123-146](), [docling/cli/export_utils.py:13-56](), [docling/backend/webvtt_backend.py:56-194]()

## Export Methods on DoclingDocument

The `DoclingDocument` class exposes multiple export methods that output serialized formats. These methods are invoked via conversion results or directly on the document instance.

### Export Methods and Their Invocation

```mermaid
graph LR
    subgraph "ConversionResult Entity"
        CR["ConversionResult<br/>docling.datamodel.document"]
        Doc["document: DoclingDocument"]
    end
    
    subgraph "Export Methods"
        JSON_API["export_to_dict() / load_from_json()"]
        HTML_API["export_to_html()"]
        MD_API["export_to_markdown()"]
        DOCTAGS_API["export_to_doctags()"]
        DOCLANG_API["export_to_doclang()"]
        LATEX_API["export_to_latex()"]
        VTT_API["export_to_vtt()"]
    end
    
    subgraph "Configuration Parameters"
        ImgMode["image_mode: ImageRefMode<br/>docling_core.types.doc"]
    end
    
    CR --> Doc
    Doc --> JSON_API
    Doc --> HTML_API
    Doc --> MD_API
    Doc --> DOCTAGS_API
    Doc --> DOCLANG_API
    Doc --> LATEX_API
    Doc --> VTT_API
    
    JSON_API --> ImgMode
    HTML_API --> ImgMode
    MD_API --> ImgMode
    DOCTAGS_API --> ImgMode
    DOCLANG_API --> ImgMode
    LATEX_API --> ImgMode
    VTT_API --> ImgMode
```

Sources: [docling/datamodel/document.py:77-135](), [docling/cli/export_utils.py:13-32]()

## Image Reference Modes

Image serialization modes are defined in `ImageRefMode` and control how pictures within documents are exported:

| Mode         | Behavior                                                           | Use Cases                                      |
|--------------|--------------------------------------------------------------------|------------------------------------------------|
| PLACEHOLDER  | Insert textual placeholders for images instead of embedding them. | Minimal outputs, text-only formats              |
| EMBEDDED     | Embed the image data as base64 directly within the output document.| Self-contained single file outputs, e.g., `.md` with images embedded |
| REFERENCED   | Export images as separate files and reference them via paths/URLs.| HTML output or archives referencing external image files |

Sources: [docling/cli/export_utils.py:13-32](), [tests/test_backend_docling_json.py:117-190]()

## Format-Specific Details

### Markdown

- Uses `DoclingDocument.export_to_markdown()`.
- Primary output for RAG pipelines and LLM ingestion.
- Retains document structure: headers, lists, paragraphs, and tables.
- Table cells with row/col spans are flattened; spans are represented by leaving covered cells empty because Markdown syntax lacks span support.
- Supports embedded images as base64 [tests/test_cli.py:83-96]().

Sources: [docling/cli/export_utils.py:35-56](), [tests/test_cli.py:83-96]()

### JSON

- Exports the entire `DoclingDocument` as a JSON dictionary using Pydantic's `model_dump_json()` [tests/test_backend_docling_json.py:121-121]().
- Maintains all schema details including detailed table span metadata (`row_span`, `col_span`, `start_row_offset_idx`, `start_col_offset_idx`).
- Enables lossless round-tripping or further programmatic consumption via `DoclingJSONBackend` [docling/backend/json/docling_json_backend.py:54-137]().

Sources: [docling/backend/json/docling_json_backend.py:54-137](), [tests/test_backend_docling_json.py:26-48]()

### HTML

- Uses `HTMLDocSerializer` within `docling_core.transforms.serializer.html` [docling/cli/main.py:41-45]().
- Produces rich HTML with accurate `rowspan` and `colspan` in tables.
- Supports both embedded and referenced images depending on `ImageRefMode`.
- Can output a single HTML page or split pages.

Sources: [docling/cli/main.py:41-45](), [tests/data/docx/groundtruth/docx_rich_cells.docx.html:1-237]()

### DocTags & DocLang

- **DocTags**: A layout and content markup format used internally and as ML ground truth. Tables use OTSL (Object Table Structure Language), which preserves row and column spans natively.
- **DocLang**: An XML serialization format compliant with DocLang specifications, featuring OTSL tables with explicit continuation tokens (`LCEL`, `UCEL`, `XCEL`) for column and row spans [tests/test_cli.py:175-199]().

Sources: [tests/test_cli.py:175-199]()

### LaTeX

- Exported through `LaTeXDocSerializer` (`docling_core.transforms.serializer.latex`) [docling/cli/main.py:46-46]().
- Outputs a standalone `.tex` document including preamble and document environment.
- Tables are flattened with the `tabular` environment.

Sources: [docling/cli/main.py:46-46]()

### WebVTT

- Outputs synchronized subtitle files `.vtt` for audio/video transcripts via `WebVTTDocumentBackend` [docling/backend/webvtt_backend.py:56-194]().
- Parses cues, timestamps, voice tags, and formatting spans [docling/backend/webvtt_backend.py:121-194]().

Sources: [docling/backend/webvtt_backend.py:56-194](), [tests/test_backend_vtt.py:22-48]()

### Table Export to CSV or DataFrame

- `TableItem` objects include structured table cell data (`TableData.grid`).
- Retains all span metadata and textual content for programmatic export to pandas DataFrames or CSV files outside of built-in serializers.

Sources: [docling/backend/json/docling_json_backend.py:54-137]()

## CLI Export Usage

The CLI command `docling convert` accepts multiple `--to` flags to designate desired output formats via `_export_flags_from_formats` [docling/cli/export_utils.py:35-56]():

```bash
docling my_document.pdf --to md --to json --output ./out_dir
```

Sources: [docling/cli/export_utils.py:35-56](), [docling/.agents/skills/docling/references/cli.md:15-32]()

---

# Page: Document Chunking

# Document Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/chunking.md](docs/concepts/chunking.md)
- [docs/examples/data/2408.09869v3_enriched.json](docs/examples/data/2408.09869v3_enriched.json)
- [docs/examples/hybrid_chunking.ipynb](docs/examples/hybrid_chunking.ipynb)
- [docs/examples/line_based_chunking.ipynb](docs/examples/line_based_chunking.ipynb)
- [docs/examples/minimal.py](docs/examples/minimal.py)
- [docs/examples/pictures_description.ipynb](docs/examples/pictures_description.ipynb)
- [docs/examples/rag_weaviate.ipynb](docs/examples/rag_weaviate.ipynb)
- [docs/examples/retrieval_qdrant.ipynb](docs/examples/retrieval_qdrant.ipynb)
- [docs/integrations/crewai.md](docs/integrations/crewai.md)
- [docs/integrations/nvidia.md](docs/integrations/nvidia.md)

</details>



## Purpose and Scope

This page describes Docling's document chunking system, which partitions `DoclingDocument` objects into smaller, semantically coherent pieces. These chunks are typically used in downstream AI workflows such as vector embeddings, retrieval-augmented generation (RAG), and LLM-based applications. The chunking strategy preserves document hierarchy and context metadata while respecting limits imposed by token-based models.

Sources: [docs/concepts/chunking.md:1-26]()

## Overview

Document chunking is necessary to handle documents that exceed LLM or embedding model context windows. Docling chunkers operate directly on the structured `DoclingDocument` representation rather than plain text or Markdown exports. This enables:

- Integrity and preservation of document structure like sections, lists, and tables.
- Semantic coherence by grouping related content.
- Tokenizer-aware chunking that splits and merges chunks to optimize token usage.
- Inclusion of rich metadata such as hierarchical headings, captions, and references.

Diagrammatic overview of how Docling maps natural language document elements to internal code abstractions during the chunking process:

```mermaid
graph TD
    subgraph "Code Entity Space: docling_core.types.doc"
        DD["DoclingDocument"]
    end
    
    subgraph "Logic Space: docling_core.transforms.chunker"
        HC["HybridChunker"]
        HRC["HierarchicalChunker"]
        LBTC["LineBasedTokenChunker"]
        TOK["BaseTokenizer Implementation"]
    end
    
    subgraph "Natural Language Space"
        CH["BaseChunk / DocChunk"]
        CTX["Contextualized Text (str)"]
    end
    
    DD --> HC
    DD --> HRC
    DD --> LBTC
    HC --> HRC
    HC --> TOK
    LBTC --> TOK
    HRC --> CH
    CH --> CTX
```

Sources: [docs/concepts/chunking.md:5-14](), [docs/concepts/chunking.md:61-72](), [docs/concepts/chunking.md:109-114]()

## Chunker Hierarchy and Implementations

Docling’s chunking system follows an extensible class hierarchy rooted at `BaseChunker`, which demands two key methods:

- `chunk(dl_doc: DoclingDocument, **kwargs) -> Iterator[BaseChunk]`: Returning the chunks for the provided document.
- `contextualize(chunk: BaseChunk) -> str`: Returning the potentially metadata-enriched serialization of the chunk.

Sources: [docs/concepts/chunking.md:21-37]()

### HierarchicalChunker

- Operates on document structure information from the `DoclingDocument` to create one chunk for each individual detected document element.
- By default merges together list items, which can be opted out via the parameter `merge_list_items`.
- Attaches relevant document metadata, including headings and captions.

Sources: [docs/concepts/chunking.md:107-114]()

### HybridChunker

- Applies tokenization-aware refinements on top of document-based hierarchical chunking.
- Starts from the result of the `HierarchicalChunker` and splits oversized chunks or merges undersized successive chunks sharing the same headings and captions.
- Supports parameters such as `merge_peers` (default `True`), `repeat_table_header` (default `True`), and `omit_header_on_overflow` (default `False`).

Sources: [docs/concepts/chunking.md:38-84](), [docs/examples/hybrid_chunking.ipynb:21-110]()

### LineBasedTokenChunker

- A tokenizer-aware chunker that preserves line boundaries, particularly useful for structured content like tables, code, logs, and lists.
- Prioritizes keeping entire lines within a single chunk, only splitting a line if it exceeds the maximum token limit on its own.
- Offers overflow handling via the `omit_prefix_on_overflow` parameter.

Sources: [docs/concepts/chunking.md:85-106]()

Sources: [docs/concepts/chunking.md:28-114](), [docs/examples/hybrid_chunking.ipynb:21-110]()

## Tokenizer Integration

Tokenization alignment to embedding or LLM models is fundamental for effective chunking. Docling supports multiple tokenizer backends:

- **HuggingFace Tokenizers**: Use `HuggingFaceTokenizer` from `docling_core.transforms.chunker.tokenizer.huggingface` aligning with transformer models.
- **OpenAI's tiktoken**: Via the `chunking-openai` extra, supporting OpenAI tokenization for GPT models.

Example setup for `HybridChunker` with a HuggingFace tokenizer:

```python
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer
from docling.chunking import HybridChunker

EMBED_MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
tokenizer = HuggingFaceTokenizer(tokenizer=AutoTokenizer.from_pretrained(EMBED_MODEL_ID))
chunker = HybridChunker(tokenizer=tokenizer)
```

Sources: [docs/concepts/chunking.md:40-60](), [docs/examples/hybrid_chunking.ipynb:106-110]()

## Contextualization and Metadata Enrichment

The `contextualize()` method on chunkers produces metadata-enriched textual content by prepending hierarchical headings, captions, and contextual references to chunks.

Class hierarchy mapping code entities and natural language structures in chunking:

```mermaid
classDiagram
    subgraph "Code Entity Space: docling_core.transforms.chunker"
        class BaseChunk {
            +str text
            +BaseMeta meta
        }
        class BaseMeta {
            +List[str] headings
            +List[DocItem] doc_items
        }
        class DocChunk {
            +DocMeta meta
        }
        class HybridChunker {
            +chunk(DoclingDocument) Iterator
            +contextualize(BaseChunk) str
        }
        class LineBasedTokenChunker {
            +chunk_text(List[str]) List[str]
        }
    end
    subgraph "Code Entity Space: docling_core.types.doc"
        class DoclingDocument {
            +Body body
            +Furniture furniture
        }
    end
    HybridChunker ..> BaseChunk : produces
    BaseChunk <|-- DocChunk : inheritance
    BaseChunk *-- BaseMeta : contains
    DoclingDocument ..> HybridChunker : input
```

| Feature                   | Description                                                                                     |
|---------------------------|-------------------------------------------------------------------------------------------------|
| Heading Inclusion         | Prepends hierarchical document headings to chunk text                                           |
| Caption Inclusion         | Preserves captions for tables or figures in chunk metadata                                      |
| Table Header Repetition   | Optionally repeats table headers in each chunk where the table spans multiple chunks            |
| Overflow and Token Limit  | Controls chunk size via tokenizer token limits, ensuring chunks fit into model context windows  |

Sources: [docs/examples/hybrid_chunking.ipynb:123-152](), [docs/concepts/chunking.md:34-36](), [docs/concepts/chunking.md:74-85]()

## Advanced Serialization and Enrichment

Docling supports flexible serialization during chunking, providing customization for complex elements like tables and pictures.

- **Table Serialization and Chunking**: `HybridChunker` manages table header repetition and overflow via `repeat_table_header` and `omit_header_on_overflow` parameters.
- **Picture Enrichment**: Post-processing models generate descriptions for pictures, which are included in `DoclingDocument` and surfaced by chunkers for retrieval context.

Sources: [docs/concepts/chunking.md:76-84](), [docs/examples/pictures_description.ipynb:92-112]()

## Integration with AI Frameworks

Docling chunkers provide a standardized interface for integration with downstream AI frameworks:

- **LlamaIndex**: Use `DoclingNodeParser` and `DoclingReader` with chunkers like `HybridChunker` to produce document nodes respecting hierarchy.
- **Haystack**: Via `DoclingConverter` supporting `ExportType.DOC_CHUNKS` with `HybridChunker`.
- **LangChain / Qdrant / Weaviate**: Integrate by extracting chunk text and metadata dictionary via `chunk.meta.export_json_dict()`.

Sources: [docs/concepts/chunking.md:24-26](), [docs/examples/rag_weaviate.ipynb:142-150](), [docs/examples/retrieval_qdrant.ipynb:142-150]()

Sources:  
- docs/concepts/chunking.md  
- docs/examples/hybrid_chunking.ipynb  
- docs/examples/line_based_chunking.ipynb  
- docs/examples/rag_weaviate.ipynb  
- docs/examples/retrieval_qdrant.ipynb  
- docs/examples/pictures_description.ipynb

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/backend_xml_rag.ipynb](docs/examples/backend_xml_rag.ipynb)
- [docs/examples/rag_azuresearch.ipynb](docs/examples/rag_azuresearch.ipynb)
- [docs/examples/rag_haystack.ipynb](docs/examples/rag_haystack.ipynb)
- [docs/examples/rag_langchain.ipynb](docs/examples/rag_langchain.ipynb)
- [docs/examples/rag_llamaindex.ipynb](docs/examples/rag_llamaindex.ipynb)
- [docs/examples/rag_milvus.ipynb](docs/examples/rag_milvus.ipynb)
- [docs/examples/rag_opensearch.ipynb](docs/examples/rag_opensearch.ipynb)
- [docs/examples/visual_grounding.ipynb](docs/examples/visual_grounding.ipynb)
- [docs/integrations/bee.md](docs/integrations/bee.md)
- [docs/integrations/cloudera.md](docs/integrations/cloudera.md)
- [docs/integrations/data_prep_kit.md](docs/integrations/data_prep_kit.md)
- [docs/integrations/docetl.md](docs/integrations/docetl.md)
- [docs/integrations/haystack.md](docs/integrations/haystack.md)
- [docs/integrations/instructlab.md](docs/integrations/instructlab.md)
- [docs/integrations/kotaemon.md](docs/integrations/kotaemon.md)
- [docs/integrations/langchain.md](docs/integrations/langchain.md)
- [docs/integrations/llamaindex.md](docs/integrations/llamaindex.md)
- [docs/integrations/prodigy.md](docs/integrations/prodigy.md)
- [docs/integrations/rhel_ai.md](docs/integrations/rhel_ai.md)
- [docs/integrations/spacy.md](docs/integrations/spacy.md)
- [docs/integrations/txtai.md](docs/integrations/txtai.md)
- [docs/integrations/vectara.md](docs/integrations/vectara.md)

</details>



This page documents how Docling integrates with popular AI frameworks and libraries for downstream tasks such as Retrieval-Augmented Generation (RAG), document processing, and agentic applications. The focus is on integration patterns, export mechanisms, and framework-specific adaptations that enable Docling to work seamlessly with LangChain, LlamaIndex, Haystack, CrewAI, spaCy, vector databases, and related AI development frameworks.

---

## Overview and Integration Architecture

Docling serves as a high-fidelity document parsing layer that produces a unified `DoclingDocument` representation. These documents can be exported to various formats (Markdown, JSON, HTML) or chunked using native tools like `HybridChunker` to be consumed by downstream AI frameworks for tasks such as embedding, indexing, and querying [docs/examples/retrieval_qdrant.ipynb:89-91](), [docs/examples/rag_langchain.ipynb:95-168]().

The following diagram bridges the natural language/framework abstraction space to the concrete code entity space, illustrating how Docling core classes map to framework loaders and chunkers:

```mermaid
%% Title: Docling to AI Framework Code Entity Mapping
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Ingest["Document Ingestion & Retrieval"]
        NL_Parse["Hierarchical Chunking"]
    end

    subgraph "DoclingCodeSpace"
        DC["DocumentConverter"]
        CR["ConversionResult"]
        DD["DoclingDocument"]
        HC["HybridChunker"]
    end

    subgraph "FrameworkIntegrationSpace"
        subgraph "LangChain"
            LCL["DoclingLoader"]
            LCD["langchain_core.documents.Document"]
        end
        
        subgraph "LlamaIndex"
            LIR["DoclingReader"]
            LINP["DoclingNodeParser"]
            LID["llama_index.core.schema.Document"]
        end

        subgraph "Haystack"
            HSDC["DoclingConverter"]
            HSD["haystack.dataclasses.Document"]
        end
    end

    NL_Ingest --> DC
    DC -->|"convert()"| CR
    CR -->|"document"| DD
    DD --> HC
    NL_Parse --> HC
    HC -->|"chunk()"| LCL
    DD -->|"export_to_markdown()"| LIR
    LCL -->|"load()"| LCD
    LIR -->|"load_data()"| LID
    LID --> LINP
    HSDC --> HSD
```

Sources:  
[docs/integrations/llamaindex.md:7-21](), [docs/examples/rag_langchain.ipynb:152-168](), [docs/examples/retrieval_qdrant.ipynb:89-91,142-148](), [docs/examples/rag_haystack.ipynb:174-204]()

---

## Supported Frameworks

### LangChain Integration

Docling integrates with LangChain through the `DoclingLoader` class, which provides seamless loading of documents parsed by Docling. It supports multiple export modes for downstream usage, enabling embedding and RAG pipelines with LangChain document abstractions [docs/examples/rag_langchain.ipynb:152-168]().

#### Key Features

- **Export Modes** (`ExportType` enum):
  - `MARKDOWN`: Exports input documents as readable Markdown LangChain `Document` objects, preserving structure and formatting.
  - `DOC_CHUNKS` (default): Uses Docling's native `HybridChunker` to produce fine-grained chunks as LangChain `Documents` for better retrieval granularity.

#### Typical Usage Snippet

```python
from langchain_docling import DoclingLoader
from docling.chunking import HybridChunker
from langchain_docling.loader import ExportType

loader = DoclingLoader(
    file_path=["https://arxiv.org/pdf/2408.09869"],
    export_type=ExportType.DOC_CHUNKS,
    chunker=HybridChunker(tokenizer=tokenizer),
)
docs = loader.load()
```

Sources: [docs/examples/rag_langchain.ipynb:153-168](), [docs/integrations/langchain.md:1-14]()

---

### LlamaIndex Integration

Docling provides official extensions for LlamaIndex, facilitating direct ingestion and node parsing of Docling documents into LlamaIndex's data model [docs/integrations/llamaindex.md:1-21]().

#### Components

- **Docling Reader**: Reads raw document files, uses Docling internally to convert documents, produces LlamaIndex `Document` objects either as lossless serialization of Docling’s JSON data model or lossy Markdown export format [docs/integrations/llamaindex.md:7-13]().
- **Docling Node Parser**: Converts LlamaIndex `Document` instances created by the Docling Reader into LlamaIndex `Node` objects, maintaining structural and semantic info for downstream embedding and retrieval [docs/integrations/llamaindex.md:15-21]().

Sources: [docs/integrations/llamaindex.md:1-21]()

---

### Haystack Integration

Docling integration with Haystack is implemented via the `DoclingConverter`, which acts as a document converter compatible with the Haystack pipeline [docs/integrations/haystack.md:1-11](), [docs/examples/rag_haystack.ipynb:174-204]().

#### Features

- Supports export modes similar to LangChain (`MARKDOWN`, `DOC_CHUNKS`) [docs/examples/rag_haystack.ipynb:48-52]().
- Fits naturally into Haystack’s indexing and retriever pipelines [docs/examples/rag_haystack.ipynb:192-204]().
- Enables downstream use with Haystack document stores like Milvus and embedding models like `SentenceTransformersDocumentEmbedder` [docs/examples/rag_haystack.ipynb:182-203]().

Sources: [docs/integrations/haystack.md:1-11](), [docs/examples/rag_haystack.ipynb:174-204]()

---

### CrewAI Integration

Docling integrates with CrewAI's agentic AI ecosystem to provide knowledge grounding [docs/integrations/crewai.md:1-]().

- Docling documents serve as knowledge documents or grounding context within CrewAI agents.
- Integration supports loading and embedding Docling content for agent reasoning and questioning.

Sources: [docs/integrations/crewai.md:1-](), [docs/examples/rag_langchain.ipynb:95-168]()

---

### spaCy Integration

Docling is accessible as a plugin to the spaCy NLP framework via the *spaCy Layout* package, enabling document segmentation and structured data extraction with spaCy pipelines [docs/integrations/spacy.md:1-12]().

Features include:

- Enhancing spaCy `Doc` objects with spatial layout and document structure.
- Enabling entity recognition, annotations, and custom NLP processing on Docling-processed documents.

Sources: [docs/integrations/spacy.md:1-12]()

---

### Vector Databases and Vector Stores

Docling works well with many leading vector databases frequently used in embedding, retrieval, and RAG AI workflows:

| Vector DB         | Description | Usage Example |
|-------------------|-------------|---------------|
| **Milvus**        | Popular vector store often used in LangChain and Haystack | [docs/examples/rag_langchain.ipynb:153-168](), [docs/examples/rag_haystack.ipynb:174-204]() |
| **Weaviate**      | Vector DB supporting hierarchical and semantic search | [docs/examples/rag_weaviate.ipynb:32-39]() |
| **Qdrant**        | Vector store with hybrid dense+sparse search support | [docs/examples/retrieval_qdrant.ipynb:38-42,142-148]() |
| **OpenSearch**    | Open-source search with vector capabilities | [docs/examples/rag_opensearch.ipynb:16-24]() |
| **Azure AI Search** | Cloud vector search with embedded model support | [docs/examples/rag_azuresearch.ipynb:23-48]() |

Docling facilitates creating high-quality vector embeddings by providing appropriate hierarchical chunking (`HybridChunker`) and exporting documents in formats expected by these vector stores.

Sources: [docs/examples/rag_langchain.ipynb:153-168](), [docs/examples/rag_haystack.ipynb:174-204](), [docs/examples/retrieval_qdrant.ipynb:38-148]()

---

## Specialized Integration Patterns

### Visual Grounding for Multimodal Retrieval

Docling supports visual grounding by allowing the generation of rasterized page images alongside layout and text extraction, enabling multimodal indexing and retrieval.

By setting pipeline options such as `PdfPipelineOptions.generate_page_images=True`, Docling includes page images in `DoclingDocument` output [docs/examples/visual_grounding.ipynb:141-154](). This setup allows vector stores to index not only textual chunks but also link text chunks to visual context.

```mermaid
%% Title: Visual Grounding Code Entity Flow
graph LR
    subgraph "ConfigurationSpace"
        PO["PdfPipelineOptions<br/>generate_page_images=True"]
        FO["PdfFormatOption"]
    end

    subgraph "ConversionSpace"
        DC["DocumentConverter"]
        DD["DoclingDocument"]
    end

    subgraph "VectorStoreSpace"
        VS["VectorStore<br/>Milvus/Weaviate/Qdrant"]
    end

    subgraph "RetrievalSpace"
        RET["Retrieved Chunk"]
        PROV["Provenance<br/>page_no, bbox"]
        IMG["Page Image"]
    end

    PO --> FO
    FO --> DC
    DC -->|"convert()"| DD
    DD -->|"HybridChunker.chunk()"| VS
    VS --> RET
    RET -->|"metadata"| PROV
    PROV -->|"lookup"| IMG
```

Sources: [docs/examples/visual_grounding.ipynb:141-177](), [docs/examples/rag_weaviate.ipynb:35-39]()

---

### Document Transformation and Enrichment Integration

Docling supports integration with AI enrichment models for enhancing document contents post-conversion:

- Picture classification and description using Granite Vision and similar VLMs, controlled with pipeline options such as `PdfPipelineOptions.do_picture_description` [docs/examples/pictures_description.ipynb:92-112]().
- Chart extraction, code/formula detection for richer semantic annotations.

Sources: [docs/examples/pictures_description.ipynb:92-112]()

---

## Integration Ecosystem Overview

| Framework / Tool   | Integration Type           | Key Classes / Components                 | Notes                                                        |
|-------------------|----------------------------|-----------------------------------------|--------------------------------------------------------------|
| **LangChain**     | Document Loader            | `DoclingLoader`, `ExportType`            | Supports Markdown or chunk exports [docs/examples/rag_langchain.ipynb:95-168]() |
| **LlamaIndex**    | Reader & Node Parser       | `DoclingReader`, `DoclingNodeParser`     | Lossless JSON or Markdown export [docs/integrations/llamaindex.md:7-21]() |
| **Haystack**      | Document Converter & Pipeline | `DoclingConverter`                        | Compatible with Haystack pipelines [docs/examples/rag_haystack.ipynb:174-204]() |
| **CrewAI**        | Agentic AI Framework       | Custom wrappers for Docling docs          | Supports conversational AI agents [docs/integrations/crewai.md:1-]() |
| **spaCy**         | NLP Pipeline Extension     | `spacy-layout` plugin                      | Enables structured document processing [docs/integrations/spacy.md:1-12]() |
| **Data Prep Kit** | Large-scale data prep      | Docling2Parquet transform                 | Supports distributed Parquet export [docs/integrations/data_prep_kit.md:1-10]() |

Sources:  
[docs/integrations/llamaindex.md:1-21](), [docs/examples/rag_langchain.ipynb:95-168](), [docs/examples/rag_haystack.ipynb:39-204](), [docs/integrations/crewai.md:1-](), [docs/integrations/spacy.md:1-12](), [docs/integrations/data_prep_kit.md:1-10]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/review/SKILL.md](.agents/skills/review/SKILL.md)
- [.agents/skills/skill-router.json](.agents/skills/skill-router.json)
- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check_skill_routes.py](.github/scripts/check_skill_routes.py)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [docs/usage/api_server/deployment.md](docs/usage/api_server/deployment.md)
- [docs/usage/api_server/index.md](docs/usage/api_server/index.md)
- [docs/usage/api_server/managed.md](docs/usage/api_server/managed.md)
- [docs/usage/mcp.md](docs/usage/mcp.md)
- [tests/test_api_vlm_engine.py](tests/test_api_vlm_engine.py)
- [tests/test_check_skill_routes.py](tests/test_check_skill_routes.py)

</details>



This page documents the Model Control Protocol (MCP) server integration and AI agent skills in Docling, which enable AI agents, assistants, and autonomous coding tools to access Docling's document conversion capabilities and repository guidelines through standardized protocols and package-shipped skills.

## Purpose and Scope

The MCP server and agent skills integration allows AI agents to:

- Convert documents on-demand through a standardized protocol, facilitating autonomous agents capable of understanding, planning, and executing document processing tasks [docs/usage/mcp.md:1-8]().

- Experiment with document processing in various MCP Clients, such as Claude Desktop and LM Studio, by configuring them to use the Docling MCP server (`docling-mcp-server`) [docs/usage/mcp.md:24-29]().

- Delegate computationally intensive document conversion to remote services powered by the `docling-serve` REST API [docs/usage/mcp.md:31-39]().

- Utilize embedded usage and development skills shipped via `.agents/` directories and governed by the task skill router [` .agents/skills/skill-router.json `]() [AGENTS.md:30-44]().

Sources: [docs/usage/mcp.md:1-33](), [AGENTS.md:30-44]()

## MCP Architecture Overview

The Docling MCP server acts as the intermediary layer that exposes Docling's document conversion functionalities over the MCP protocol. It sits between AI Agent clients and the actual document processing backend, which can run locally or delegate to a remote document conversion service.

### Key Components

- **AI Agent and MCP Clients**: External AI systems or frameworks that use the MCP protocol to request document conversions and receive results [docs/usage/mcp.md:1-5]().

- **Docling MCP Server (`docling-mcp-server`)**: The Python process that implements MCP server endpoints and routes conversion requests [docs/usage/mcp.md:10-18]().

- **Execution Backend**:
    - **Local mode**: Uses Docling’s native `DocumentConverter` SDK class to process documents locally [docs/usage/mcp.md:31-41]().
    - **Remote mode**: Uses the `DoclingServiceClient` Python client to send requests over HTTP to a `docling-serve` API server [docs/usage/mcp.md:31-39]().

- **Docling Serve REST API**: The HTTP API endpoints provided by `docling-serve`, which perform asynchronous and synchronous document conversion tasks [docs/usage/api_server/deployment.md:75-78]().

### Diagram: System Architecture of MCP Integration

```mermaid
graph TB
    subgraph "AI_Agent_Space"
        Agent["Agent"]
        MCPClient["MCP_Client"]
    end
    
    subgraph "MCP_Server_Layer"
        DoclingMCPServer["docling-mcp-server"]
        EnvConvMode["EnvVar DOCLING_CONVERSION_MODE"]
    end
    
    subgraph "Execution_Backend"
        DocumentConverter["DocumentConverter (local)"]
        DoclingServiceClient["DoclingServiceClient (remote client)"]
        DoclingServeAPI["docling-serve REST API"]
    end
    
    Agent --> MCPClient
    MCPClient -- "JSON-RPC calls" --> DoclingMCPServer
    DoclingMCPServer -- "Reads" --> EnvConvMode
    EnvConvMode -- "local" --> DocumentConverter
    EnvConvMode -- "remote" --> DoclingServiceClient
    DoclingServiceClient -- "HTTP POST /v1/convert" --> DoclingServeAPI
    
    DocumentConverter -- "returns ConversionResult" --> DoclingMCPServer
    DoclingServeAPI -- "returns ConversionResult JSON" --> DoclingServiceClient
    DoclingMCPServer -- "returns results to" --> MCPClient
```

Sources: [docs/usage/mcp.md:6-39](), [docs/usage/api_server/index.md:33-35]()

## Conversion Modes and docling-serve Integration

The MCP server supports two distinct operational modes controlled via environment variables:

| Variable                   | Description                                      | Example Value               |
|----------------------------|------------------------------------------------|-----------------------------|
| `DOCLING_CONVERSION_MODE`  | Determines whether conversion is local or remote| `"local"` or `"remote"`     |
| `DOCLING_SERVICE_URL`       | Remote API server base URL                      | `"https://docling.example.com"` |
| `DOCLING_SERVICE_API_KEY`   | API key for authenticating remote requests     | `"your-api-key"`             |
| `DOCLING_FALLBACK_TO_LOCAL` | Enables fallback to local processing if remote fails | `"true"`                 |

### Remote Conversion Data Flow

When running in remote mode, conversion follows a client-server dispatch flow:

```mermaid
sequenceDiagram
    participant MCP as "docling-mcp-server"
    participant DSC as "DoclingServiceClient"
    participant API as "docling-serve REST API"
    participant ENG as "Conversion Compute Engine"
    
    MCP->>DSC: convert(source, options)
    DSC->>API: POST /v1/convert/source/async
    API->>ENG: Dispatch conversion job
    ENG-->>API: Return ConversionResult JSON
    API-->>DSC: Return JSON response
    DSC-->>MCP: Return ConversionResult object
    MCP-->>Agent: Return conversion output
```

Sources: [docs/usage/api_server/index.md:25-35](), [docs/usage/api_server/deployment.md:54-60](), [docs/usage/mcp.md:31-39]()

## AI Agent Skills and `.agents/` Directories

Docling incorporates structured agent skills to guide AI coding assistants and usage agents. These skills reside in specific directory structures within the repository and package distribution [AGENTS.md:30-45]().

### Skill Categories

- **Development Skills**: Live at `[`.agents/skills/`]() at the repository root. They guide contributors working *on* Docling (e.g., `dignified-python`, `building-pydantic-ai-agents`, `review`) [AGENTS.md:32-34]().
- **Usage Skills**: Packed inside the package at `docling/.agents/skills/docling/SKILL.md`. They are bundled into wheels and sdists to be discoverable via `uvx`-style library skills when `docling` is installed [AGENTS.md:38-42]().

### Diagram: Agent Skill Discovery and Execution Flow

```mermaid
graph LR
    AgentUser["AI Coding Agent"]
    SkillRouter[".agents/skills/skill-router.json"]
    RootSkills[".agents/skills/ (Development)"]
    PackageSkills["docling/.agents/skills/docling/ (Usage)"]
    SymlinkCheck[".github/scripts/check_skill_routes.py"]
    
    AgentUser --> SkillRouter
    SkillRouter -->|Selects Task| RootSkills
    SkillRouter -->|Selects Package Task| PackageSkills
    RootSkills --> SymlinkCheck
    PackageSkills --> SymlinkCheck
```

Sources: [AGENTS.md:30-44](), [.github/scripts/check_skill_routes.py:12-51]()

## Skill Router and Validation Mechanics

Task routing is managed centrally through `[.agents/skills/skill-router.json]()` which maps skill directory names to their corresponding task descriptions [.agents/skills/skill-router.json:1-5]().

### Validation Script

To ensure integrity between the skill router, contributor skill directories, and agent symlinks (`.codex/skills/` and `.claude/skills/`), the validation script `[.github/scripts/check_skill_routes.py]()` runs during pre-commit checks and CI [ .pre-commit-config.yaml:40-45]() :

- Verifies that every discovered skill has an entry in `skill-router.json` [.github/scripts/check_skill_routes.py:31-33]().
- Confirms that every routed skill contains a valid `SKILL.md` file [.github/scripts/check_skill_routes.py:34-37]().
- Validates that agent symlinks (`.{agent}/skills/{name}`) correctly resolve to `.agents/skills/{name}` [.github/scripts/check_skill_routes.py:38-41]().

Sources: [.agents/skills/skill-router.json:1-5](), [.github/scripts/check_skill_routes.py:12-51](), [.pre-commit-config.yaml:40-45]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



This section covers advanced usage patterns for production deployments and performance optimization. Topics include the multi-threaded pipeline architecture, error handling strategies, GPU acceleration configuration, remote service client SDK usage, cloud and serverless deployment options, and the modular docling-slim package split.

For basic conversion workflows, see [Quick Start](#1.2). For pipeline configuration basics, see [Configuration and Pipeline Options](#2.3). For deployment considerations, see [Production Considerations](#11.2).

---

## Threading and Concurrency

Docling’s `StandardPdfPipeline` implements a multi-threaded pipeline architecture to maximize throughput by processing document pages concurrently across pipeline stages such as OCR, layout detection, and table structure analysis. This concurrency is achieved using isolated worker threads encapsulated in `ThreadedPipelineStage` instances, each owning its own thread and internal queue to communicate data flow with backpressure support. The isolation helps avoid mutable shared state issues via the `RunContext` object that carries per-run metadata and lifecycle information.

Bounded `ThreadedQueue` instances buffer data between stages to balance workload and prevent overload. The pipeline dynamically manages batch sizes and timeouts to maximize resource usage without blocking. This approach improves responsiveness, especially for large PDFs with complex multi-page layouts.

The `ThreadedDoclingParseDocumentBackend` is a concrete backend leveraging this threaded pipeline for efficient PDF processing.

### Diagram: StandardPdfPipeline Stage Pipeline and Threaded Components

```mermaid
graph TB
    subgraph "StandardPdfPipeline Initialization"
        Init["StandardPdfPipeline.__init__()"]
        InitModels["_initialize_models()"]
        CreateStages["_create_pipeline_stages()"]
    end

    subgraph "Per-Document Execution"
        Execute["execute()"]
        RunCtx["RunContext<br>run_id, timeout_tracker"]
        FeedLoop["_feed_pages_into_pipeline()"]
        DrainLoop["_drain_results_from_pipeline()"]
    end

    subgraph "Pipeline Stages (ThreadedPipelineStage)"
        S1["PreprocessStage"]
        Q1["ThreadedQueue"]
        S2["OcrStage"]
        Q2["ThreadedQueue"]
        S3["LayoutStage"]
        Q3["ThreadedQueue"]
        S4["TableStage"]
        Q4["ThreadedQueue"]
        S5["AssembleStage"]
        Q5["OutputQueue"]
    end

    Init --> InitModels
    InitModels --> CreateStages
    Execute --> RunCtx
    RunCtx --> FeedLoop
    RunCtx --> DrainLoop

    FeedLoop --> S1
    S1 --> Q1
    Q1 --> S2
    S2 --> Q2
    Q2 --> S3
    S3 --> Q3
    Q3 --> S4
    S4 --> Q4
    Q4 --> S5
    S5 --> Q5
    Q5 --> DrainLoop
```

Sources: [tests/test_threaded_pipeline.py:10-207](), [docling/pipeline/standard_pdf_pipeline.py:149-210](), [docling/pipeline/standard_pdf_pipeline.py:488-600]()

For an in-depth explanation and usage examples, see [Threading and Concurrency](#9.1).

---

## Error Handling and Partial Success

Docling implements robust error handling which supports granularity in success, partial success, failure, and skipped statuses aggregated in the `ConversionStatus` enumeration. This enables workflows that gracefully tolerate faults or degraded results during document processing.

When failures or issues arise during pipeline stages, errors are captured as `ErrorItem` entities, which are linked to specific pipeline components and failure categories (`FailureCategory`). These error objects are stored within the `ConversionResult`, allowing downstream code or users to inspect problems without aborting entire batch jobs. This approach supports partial success scenarios where parts of the document conversion succeed while others fail, preserving as much useful output as possible.

The conversion pipeline includes mechanisms to catch exceptions internally when `raises_on_error` is disabled, reporting failures while forwarding partial results. Confidence metrics and error provenance also assist in diagnosing complex pipeline behaviors.

### Diagram: Conversion Status and ErrorItem Associations

```mermaid
graph LR
    subgraph "Code Entities"
        DC["DocumentConverter"]
        CR["ConversionResult"]
        CS["ConversionStatus"]
        EI["ErrorItem"]
        DCT["DoclingComponentType"]
    end

    DC -- "returns" --> CR
    CR -- "has" --> CS
    CR -- "contains" --> EI
    EI -- "categorized by" --> DCT

    subgraph "Status Values [ConversionStatus]"
        SUCCESS["SUCCESS"]
        PARTIAL["PARTIAL_SUCCESS"]
        FAILURE["FAILURE"]
        SKIPPED["SKIPPED"]
    end

    CS -.-> SUCCESS
    CS -.-> PARTIAL
    CS -.-> FAILURE
    CS -.-> SKIPPED
```

Sources: [docling/datamodel/base_models.py:42-48](), [docling/pipeline/base_pipeline.py:83-93]()

For detailed concepts and API semantics, see [Error Handling and Partial Success](#9.2).

---

## GPU and Hardware Acceleration

To accelerate machine learning based tasks such as OCR and layout analysis, Docling supports configuration of hardware acceleration devices. The settings model exposes `AcceleratorDevice` (e.g., CUDA, MPS, XPU, CPU) and `AcceleratorOptions` to specify user preferences or automatic device selection.

The utility function `decide_device()` probes the system’s hardware availability and selects the optimal device at runtime, allowing fallback to CPU if needed. This automatic device resolution simplifies deployment across diverse environments.

Users can tune batch sizes for document, page, and element processing via settings (`BatchConcurrencySettings`) to strike the best balance between throughput and latency on accelerated hardware. With proper setup, GPU-based OCR engines such as RapidOCR utilize ONNX Runtime with CUDA or Torchscript models for faster inference.

### Diagram: GPU Device Selection and Acceleration Flow

```mermaid
graph TB
    subgraph "Hardware Acceleration Configuration"
        AO["AcceleratorOptions"]
        AD["AcceleratorDevice"]
        DU["decide_device()"]
    end

    subgraph "Hardware Backends"
        CUDA["CUDA (NVIDIA GPU)"]
        MPS["MPS (Apple GPU)"]
        XPU["XPU (Intel GPU)"]
        CPU["CPU (Fallback)"]
    end

    AO -- "selects" --> AD
    AD -- "input to" --> DU
    DU -- "probes" --> CUDA
    DU -- "probes" --> MPS
    DU -- "probes" --> XPU
    DU -- "fallback" --> CPU
```

Sources: [docling/datamodel/settings.py:32-40]()

For full details on configuration and GPU usage, see [GPU and Hardware Acceleration](#9.3).

---

## Cloud and Serverless Deployment

Docling is designed to be deployable in multiple environments including local machines, containerized cloud platforms, and serverless infrastructures.

Key deployment approaches include:

- **Docker Containerization**: Ready-to-use Docker images containerizing Docling with dependencies installed for fast cloud deployment.
- **Apify Actor Wrapper**: Enables Docling to run as an Apify serverless actor, supporting scalable document batch conversion in cloud runtime.
- **docling-serve API Server**: A standalone HTTP server exposing document conversion APIs for integration into microservice architectures.
- **Remote GPU Backends**: Support for remote vision and OCR model inference using externally hosted GPU-powered inference services (e.g., vLLM, Ollama).
- **KServe v2 Integration**: Supports Kubernetes standard inference serving APIs for scalable model hosting.

These deployment patterns enable flexible and scalable production use in cloud environments.

Sources: [docling/service_client/client.py:1-229](), [docs/examples/gpu_vlm_pipeline.py:71-79]()

For deployment stepwise details, see [Cloud and Serverless Deployment](#9.4) and [KServe v2 Inference Integration](#9.6).

---

## Service Client SDK

The `docling-client` SDK facilitates integration with remote `docling-serve` instances, enabling conversion requests and job management over HTTP or WebSocket protocols.

Key features include:

- **Async and Sync APIs**: `AsyncDoclingServiceClient` and `DoclingServiceClient` support asynchronous and synchronous workflows for managing conversion jobs.
- **Conversion Job Objects**: Abstractions like `ConversionJob` and `AsyncConversionJob` provide interfaces to submit documents, watch job progression, and retrieve results.
- **Request and Response Models**: Rich request/response datamodels enable specifying input sources (local files, cloud storage, HTTP URLs) and output targets.
- **Callback and Progress Support**: Custom callbacks to track long-running jobs allow detailed progress reporting.
- **Error and Timeout Handling**: Built-in exceptions handle conversion errors, request timeouts, and usage limits gracefully.

### Diagram: Service Client SDK Interaction Model

```mermaid
graph LR
    subgraph "User Interaction"
        User["UserCode"]
        CLI["doclingCLI"]
        PythonAPI["PythonSDK"]
    end

    subgraph "Client SDK"
        SyncClient["DoclingServiceClient"]
        AsyncClient["AsyncDoclingServiceClient"]
        Jobs["ConversionJob / AsyncConversionJob"]
        Watchers["PollingWatcher / WebSocketWatcher"]
    end

    subgraph "API Communication"
        Requests["ConvertDocumentsRequest / BatchConvertSourcesRequest"]
        Responses["ConvertDocumentResponse / TaskStatusResponse"]
        Errors["ErrorItem / FailureCategory"]
    end

    User --> CLI
    User --> PythonAPI
    PythonAPI --> SyncClient
    PythonAPI --> AsyncClient
    SyncClient --> Jobs
    AsyncClient --> Jobs
    Jobs --> Watchers
    Watchers --> Requests
    Requests --> Responses
    Responses --> Errors
```

Sources: [docling/service_client/client.py:1-229](), [docling/service_client/_async_client.py:1-202]()

For full API details and examples, see [Service Client SDK](#9.5).

---

## KServe v2 Inference Integration

Docling integrates with KServe v2 inference services to offload compute-intensive tasks like object detection, image classification, and OCR model inference to remote Kubernetes pods. This supports scaling and high-availability in cloud environments.

The integration uses `KserveV2Options` to configure endpoints and transport protocols (gRPC or HTTP), abstracting away communication details. This enables Docling’s pipelines to seamlessly utilize powerful cloud-hosted model serving without modifying local code.

Common use cases include remote layout detection or picture classification calls to KServe v2-compatible engines.

Sources: [docling/datamodel/pipeline_options.py:1-100]()

For configuration specifics, see [KServe v2 Inference Integration](#9.6).

---

## docling-slim Package

To enable minimal deployments and fine-grained dependency management, Docling provides the `docling-slim` package split. The `docling` meta-package depends on `docling-slim[standard]`, which installs a core minimal base package plus optional extras for formats, OCR engines, and CLI support.

This modular packaging strategy allows users to install only required features, reducing footprint and dependency bloat. Optional extras enable painless installation of specific OCR backends (e.g., EasyOCR or RapidOCR), document format backends (e.g., email support), or CLI utilities.

### Diagram: docling Packages and Optional Extras

```mermaid
graph TD
    A["docling (Meta-package)"] --> B["docling-slim[standard]"]
    B --> C["docling-slim (Minimal Base)"]
    B --> D["docling-slim[convert-core]"]
    B --> E["docling-slim[format-pdf]"]
    B --> F["docling-slim[feat-ocr-rapidocr]"]
    B --> G["docling-slim[cli]"]

    C -- "Core dependencies" --> C1["pydantic"]
    C -- "Core dependencies" --> C2["docling-core"]
    C -- "Core dependencies" --> C3["pluggy"]

    subgraph "Optional Extras"
        I["docling-slim[format-email]"]
        J["docling-slim[format-docx]"]
        K["docling-slim[feat-ocr-easyocr]"]
    end
```

Sources: [tests/test_backend_optional_dependencies.py:47-140](), [docling/backend/email_backend.py:24-38]()

For installation and migration guidance, see [docling-slim Package](#9.7).

---

This page presented high-level concepts and architectures across advanced features of Docling. Detailed explanations, APIs, and usage instructions for each topic are covered under their dedicated child pages:

- [Threading and Concurrency](#9.1)
- [Error Handling and Partial Success](#9.2)
- [GPU and Hardware Acceleration](#9.3)
- [Cloud and Serverless Deployment](#9.4)
- [Service Client SDK](#9.5)
- [KServe v2 Inference Integration](#9.6)
- [docling-slim Package](#9.7)

---

# Page: Threading and Concurrency

# Threading and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/datamodel/settings.py](docling/datamodel/settings.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/pipeline/threaded_standard_pdf_pipeline.py](docling/pipeline/threaded_standard_pdf_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_settings_load.py](tests/test_settings_load.py)
- [tests/test_threaded_pipeline.py](tests/test_threaded_pipeline.py)

</details>



## Purpose and Scope

This document provides a deep technical overview of Docling's concurrency architecture in the `StandardPdfPipeline`, focusing on `ThreadedPipelineStage`, `RunContext` isolation for per-execution state, custom queue implementation (`ThreadedQueue`), and timeout handling [docling/pipeline/standard_pdf_pipeline.py:4-17](). These components underpin Docling's production-ready, thread-safe, and high-throughput PDF document processing pipeline [docling/pipeline/standard_pdf_pipeline.py:4-17](). The threading model enables parallel and pipelined execution of distinct stages (OCR, layout detection, etc.) with bounded queues enforcing backpressure [docling/pipeline/standard_pdf_pipeline.py:8-13]().

For related broad pipeline architecture details, see [Processing Pipelines](). For a conceptual overview of `StandardPdfPipeline` itself, see [Standard PDF Pipeline]().

---

## Threading Architecture Overview

Docling's standard PDF pipeline implements a multi-threaded, staged pipeline where each stage runs in its own dedicated daemon thread and communicates via bounded queues (`ThreadedQueue`) [docling/pipeline/standard_pdf_pipeline.py:6-13](). This design facilitates concurrency, allows parallelism between pipeline stages, and manages backpressure to avoid memory overconsumption [docling/pipeline/standard_pdf_pipeline.py:6-13]().

Key architectural points:
- Each pipeline stage corresponds to a `ThreadedPipelineStage` running in a dedicated thread.
- Input and output queues (`ThreadedQueue`) connect these stages, enabling streaming page processing [docling/pipeline/standard_pdf_pipeline.py:8-13]().
- The main thread feeds page data into the first stage's queue and drains completed pages from the final stage's output queue [docling/pipeline/standard_pdf_pipeline.py:674-750]().
- Queue capacities impose backpressure: producers block when queues are full [docling/pipeline/standard_pdf_pipeline.py:8-13]().
- Worker threads are daemon threads, allowing clean termination.
- A `RunContext` encapsulates per-execution queues and stages for thread safety, supporting multiple concurrent conversions without shared mutable state [docling/pipeline/standard_pdf_pipeline.py:8-15]().

### Threaded Pipeline Data Flow Diagram

```mermaid
graph TB
    subgraph MainThread["Main Thread (_build_document)"]
        Feed["Feed Loop<br/>Non-blocking put<br/>timeout=0"]
        Drain["Drain Loop<br/>Blocking get<br/>timeout=0.05s"]
        Timeout["Timeout Monitor<br/>Check elapsed time against document_timeout"]
    end
    
    subgraph Stages["Worker Threads"]
        Preprocess["PreprocessThreadedStage<br/>Load PDF backend lazily<br/>batch_size=1"]
        OCR["ThreadedPipelineStage: ocr<br/>Uses OCR model<br/>batch_size=64"]
        Layout["ThreadedPipelineStage: layout<br/>Layout model<br/>batch_size=64"]
        Table["ThreadedPipelineStage: table<br/>Table structure model<br/>batch_size=4"]
        Assemble["ThreadedPipelineStage: assemble<br/>Page assemble model<br/>batch_size=1"]
    end
    
    subgraph Queues["ThreadedQueue Instances"]
        Q1["preprocess.input_queue<br/>max_size from settings"]
        Q2["ocr.input_queue"]
        Q3["layout.input_queue"]
        Q4["table.input_queue"]
        Q5["assemble.input_queue"]
        QOut["output_queue"]
    end
    
    Feed -->|"put(ThreadedItem, timeout=0)"| Q1
    Q1 --> Preprocess
    Preprocess -->|"ThreadedQueue.put"| Q2
    Q2 --> OCR
    OCR -->|"ThreadedQueue.put"| Q3
    Q3 --> Layout
    Layout -->|"ThreadedQueue.put"| Q4
    Q4 --> Table
    Table -->|"ThreadedQueue.put"| Q5
    Q5 --> Assemble
    Assemble -->|"ThreadedQueue.put"| QOut
    QOut -->|"get_batch(32, 0.05)"| Drain
    
    Timeout -.->|"Add run_id to timed_out_run_ids set"| Preprocess
    Timeout -.->|"timed_out_run_ids shared set to all stages"| OCR
    Timeout -.->|"Layout stage checks set"| Layout
    Timeout -.->|"Table stage checks set"| Table
    Timeout -.->|"Assemble stage checks set"| Assemble
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:120-325]()

---

## Per-Run Isolation with RunContext

### Motivation

To support safe concurrency, each invocation of `StandardPdfPipeline.execute()` creates a new isolated execution context. This context encapsulates all state and threading objects for a single run, including:
- Dedicated `ThreadedQueue` instances for input and output of each stage [docling/pipeline/standard_pdf_pipeline.py:8-13]().
- Unique `ThreadedPipelineStage` instances performing work for that run [docling/pipeline/standard_pdf_pipeline.py:8-13]().
- A unique, monotonic `run_id` (generated via `itertools.count()`) used as a stable identity marker for all pages and items within that run, replacing use of Python object `id()` [docling/pipeline/standard_pdf_pipeline.py:10-11]().
- Shared heavyweight models (OCR, layout, table) remaining singleton, read-only instances across runs, ensuring no mutable state sharing [docling/pipeline/standard_pdf_pipeline.py:14-15]().

This approach avoids interference or race conditions between concurrent executions, allowing pipelining and parallelism both within a single document and across multiple documents in parallel [docling/pipeline/standard_pdf_pipeline.py:8-15]().

### Run Isolation and Shared Models Diagram

```mermaid
graph LR
    subgraph Pipeline["StandardPdfPipeline Instance"]
        RunSeq["self._run_seq<br/>Monotonic run id generator"]
        Models["Shared heavyweight models (read-only)<br/>ocr_model, layout_model, table_model"]
    end
    
    subgraph Run1["Execute() - RunContext 1"]
        RunID1["run_id = 42"]
        Context1["RunContext instance"]
        Stages1["ThreadedPipelineStage instances"]
        Items1["ThreadedItems with run_id=42"]
    end
    
    subgraph Run2["Execute() - RunContext 2"]
        RunID2["run_id = 43"]
        Context2["RunContext instance"]
        Stages2["ThreadedPipelineStage instances"]
        Items2["ThreadedItems with run_id=43"]
    end
    
    RunSeq --> RunID1
    RunSeq --> RunID2
    
    RunID1 --> Context1
    Context1 --> Stages1
    Stages1 --> Items1
    
    RunID2 --> Context2
    Context2 --> Stages2
    Stages2 --> Items2
    
    Models -.-> Context1
    Models -.-> Context2
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:8-15](), [docling/pipeline/standard_pdf_pipeline.py:120-130](), [docling/pipeline/standard_pdf_pipeline.py:418-426]()

---

## ThreadedQueue: Bounded Queues with Backpressure and Close Semantics

Docling implements a custom `ThreadedQueue` class (`[docling/pipeline/standard_pdf_pipeline.py:172-223]()`) providing a bounded blocking queue with explicit close semantics and batch retrieval.

### Key Features
- **Bounded Capacity:** Fixed maximum queue size (`max_size`), preventing unbounded memory growth [docling/pipeline/standard_pdf_pipeline.py:177-183]().
- **Blocking `put()`:** Attempts to enqueue block if the queue is full, with optional timeout [docling/pipeline/standard_pdf_pipeline.py:186-201]().
- **Batch `get_batch()`:** Allows retrieving multiple items atomically, blocking if empty until at least one item arrives or the queue closes.
- **Close Semantics:** Calling `close()` permanently closes the queue; further puts fail and all waiting threads are notified, enabling orderly shutdown [docling/pipeline/standard_pdf_pipeline.py:202-223]().
- **Thread Safety:** Uses an internal `threading.Lock` and `threading.Condition` variables (`_not_full`, `_not_empty`) [docling/pipeline/standard_pdf_pipeline.py:175-184]().

### ThreadedQueue Logic Diagram

```mermaid
graph TB
    subgraph QueueState["ThreadedQueue State"]
        Items["self._items: deque[ThreadedItem]"]
        MaxSize["self._max: int (capacity)"]
        Closed["self._closed: bool"]
        Lock["self._lock: threading.Lock"]
        NotFull["self._not_full: threading.Condition"]
        NotEmpty["self._not_empty: threading.Condition"]
    end
    
    subgraph PutOperation["put(item, timeout)"]
        PutWait["Wait on _not_full while len(_items) >= _max"]
        PutCheckClosed["Check if _closed"]
        PutAppend["Append item to _items"]
        PutNotify["Notify _not_empty"]
    end
    
    subgraph GetBatchOperation["get_batch(size, timeout)"]
        GetWait["Wait on _not_empty while _items is empty"]
        GetCheckClosed["Check if _closed"]
        GetPop["Pop up to size items from _items"]
        GetNotify["Notify _not_full"]
    end
    
    subgraph CloseOperation["close()"]
        SetClosed["Set _closed = True"]
        NotifyAllWaiters["Notify all waiting threads"]
    end
    
    PutOperation -->|"Enforce backpressure"| QueueState
    GetBatchOperation -->|"Batch retrieval"| QueueState
    CloseOperation -->|"Shutdown signal"| QueueState
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:172-223]()

---

## ThreadedPipelineStage: Worker Threads with Batching and Error Handling

Each pipeline stage is represented by a `ThreadedPipelineStage` (`[docling/pipeline/standard_pdf_pipeline.py:239-415]()`) which encapsulates:
- A dedicated daemon worker thread.
- Input and output `ThreadedQueue`s.
- Batching of incoming data for model invocation.
- Error handling and failure reporting.
- Awareness of timeout events to avoid stuck processing.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: "__init__()"
    Created --> Running: "start()"
    Running --> Processing: "_run() loop"
    Processing --> Batching: "call get_batch()"
    Batching --> ModelInvoke: "call _process_batch()"
    ModelInvoke --> Emitting: "call _emit()"
    Emitting --> Processing: "continue processing loop"
    Processing --> Closing: "input_queue closed and empty"
    Closing --> Stopped: "stop()"
    Stopped --> [*]
```

Sources: [docling/pipeline/standard_pdf_pipeline.py:239-415]()

### Initialization Parameters

| Parameter         | Description                                                   | Example / Source                                |
|-------------------|---------------------------------------------------------------|------------------------------------------------|
| `name`            | Stage identifier used for logging                             | `"ocr"`, `"layout"`, `"table"`                  |
| `model`           | Callable stage model that processes batches                  | Layout, OCR, Page assemble models                |
| `batch_size`      | Maximum batch size for processing                             | e.g., 64 for OCR/layout, 4 for table, 1 for assemble |
| `batch_timeout`   | Max seconds waiting to fill batch                            | Pipeline options derived                           |
| `queue_max_size`  | Input queue capacity for backpressure                         | Tuned from settings                               |
| `shutdown_timeout`| Time to wait for thread to join during stop                   | e.g., 15 seconds                                 |

Sources: [docling/pipeline/standard_pdf_pipeline.py:239-280]()

---

## Feed-Drain Loop Pattern in Main Thread (`_build_document()`)

The main thread orchestrates feeding initial pages and draining results as they complete using a feed-drain loop with timeout monitoring (`[docling/pipeline/standard_pdf_pipeline.py:674-750]`).

### Operational Detail
- **Initialization:** `run_id` assigned, counters and timers started [docling/pipeline/standard_pdf_pipeline.py:674-685]().
- **Feed Phase:** Attempt to enqueue all pages with non-blocking put (`timeout=0`) into the first stage input queue to avoid deadlock [docling/pipeline/standard_pdf_pipeline.py:686-710]().
- **Drain Phase:** Block to retrieve processed pages in batches, with timeout `0.05s` [docling/pipeline/standard_pdf_pipeline.py:711-735]().
- **Timeout Evaluation:** If elapsed wall time exceeds `document_timeout`, mark the run as timed out by adding `run_id` to `timed_out_run_ids` and close the first stage input queue [docling/pipeline/standard_pdf_pipeline.py:676-693]().
- **Queue Closure:** Once all pages are fed, the first stage input queue is closed to signal no more input [docling/pipeline/standard_pdf_pipeline.py:736-745]().
- **Shutdown:** After the feed-drain loop exits, calls `stop()` on all stages and closes the output queue to clean up threads [docling/pipeline/standard_pdf_pipeline.py:746-760]().

Sources: [docling/pipeline/standard_pdf_pipeline.py:674-750]()

---

## Timeout Handling Strategy

The pipeline enforces document conversion deadlines using a shared timeout coordination mechanism (`[docling/pipeline/standard_pdf_pipeline.py:676-693]`, `[tests/test_threaded_pipeline.py:171-207]`):
- The main thread monitors elapsed wall time.
- If `document_timeout` is exceeded, the currently running `run_id` is inserted into a globally visible `timed_out_run_ids` set.
- Each `ThreadedPipelineStage` checks batch `run_id`s before invoking the underlying model.
- Batches marked as timed out skip model processing and are marked failed immediately.
- The main thread closes the first stage input queue promptly to halt feeding.
- This avoids waiting indefinitely on stuck or slow models without forcibly killing threads.

Sources: [docling/pipeline/standard_pdf_pipeline.py:676-693](), [tests/test_threaded_pipeline.py:171-207]()

---

## Resource and Lifecycle Management

### Page Resource Lifecycle
Pages initially carry no PDF backend; `PreprocessThreadedStage` loads the backend lazily per page (`[docling/pipeline/standard_pdf_pipeline.py:412-415]()`). This separation defers heavyweight resource allocation until needed. Downstream stages use the loaded backends and cache images if configured. The final stage (`PageAssembleModel`) optionally releases cached images and backend references depending on pipeline options to save memory.

### Thread Management
- Pipeline stages run in daemon threads (`thread.daemon = True`), allowing the process to exit cleanly.
- `.stop()` attempts a graceful shutdown, waiting up to `shutdown_timeout` seconds for thread joins (`[docling/pipeline/standard_pdf_pipeline.py:266-279]()`).
- Threads stuck in blocking calls (e.g., models taking too long) can exceed `shutdown_timeout` and persist briefly, but are daemonized.

Sources: [docling/pipeline/standard_pdf_pipeline.py:266-279](), [docling/pipeline/standard_pdf_pipeline.py:412-415](), [tests/test_threaded_pipeline.py:171-207]()

---

## Performance and Tuning

### Batch Sizes and Queue Capacities
Different pipeline stages tune batch sizes for optimal throughput considering model costs and memory:

| Stage     | Default Batch Size | Remarks                               |
|-----------|--------------------|-------------------------------------|
| OCR       | 64                 | Lightweight model, CPU/GPU-bound    |
| Layout    | 64                 | Object detection model              |
| Table     | 4                  | Table structure model (memory-intensive) |
| Assemble  | 1                  | Serial CPU-bound stage              |

Sources: [docling/pipeline/standard_pdf_pipeline.py:588-620]()

### Batch Concurrency Settings
Docling exposes global concurrency and batching settings in the `settings.perf` object (`[docling/datamodel/settings.py:32-40]()`):

| Parameter                | Default | Description                                      |
|--------------------------|---------|------------------------------------------------|
| `doc_batch_size`         | 1       | Number of documents processed per batch        |
| `doc_batch_concurrency`  | 1       | Concurrent document-processing threads (experimental) |
| `page_batch_size`        | 4       | Number of pages batched per model call          |
| `elements_batch_size`    | 16      | Batch size for document elements in enrichment |

Sources: [docling/datamodel/settings.py:32-40]()

---

## Summary

Docling's threading and concurrency model in `StandardPdfPipeline` achieves high-throughput, robust, and thread-safe document processing by:
- Isolating each pipeline execution using independent `RunContext` instances with unique `run_id`s [docling/pipeline/standard_pdf_pipeline.py:8-15]().
- Connecting distinct pipeline stages using bounded `ThreadedQueue` instances enforcing backpressure [docling/pipeline/standard_pdf_pipeline.py:8-13]().
- Running each stage in a dedicated daemon thread (`ThreadedPipelineStage`) with batch processing and error isolation [docling/pipeline/standard_pdf_pipeline.py:6-15]().
- Coordinating document-level timeouts via a shared `timed_out_run_ids` set [docling/pipeline/standard_pdf_pipeline.py:676-693]().
- Employing a feed-drain loop in the main thread (`_build_document()`) to balance feeding and reading pipeline results asynchronously [docling/pipeline/standard_pdf_pipeline.py:674-750]().

Sources: [docling/pipeline/standard_pdf_pipeline.py:1-17](), [docling/pipeline/standard_pdf_pipeline.py:120-325]()

---

# Page: Error Handling and Partial Success

# Error Handling and Partial Success

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/assets/confidence_scores.png](docs/assets/confidence_scores.png)
- [docs/concepts/confidence_scores.md](docs/concepts/confidence_scores.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/test_input_doc.py](tests/test_input_doc.py)

</details>



This page details how Docling handles errors during document conversion, tracks failure categories, manages error reporting via `ErrorItem` objects, and supports partial success scenarios. It covers the `ConversionStatus` states used to indicate conversion outcomes, the role of `FailureCategory` for classifying error types, and how confidence reports provide quality feedback. Additionally, it explains the internal design for error propagation and how partially successful conversions are communicated.

For related concurrency and threading details, see [9.1 Threading and Concurrency](). For overall document conversion flow, see [2.1 Document Conversion Flow]().

---

## ConversionStatus States

Docling represents the lifecycle of a document conversion using the `ConversionStatus` enum. Each `ConversionResult` includes a `status` field reflecting the current conversion outcome:

```mermaid
stateDiagram-v2
    [*] --> "ConversionStatus.PENDING": "Initial state"
    "ConversionStatus.PENDING" --> "ConversionStatus.STARTED": "Conversion begins"
    "ConversionStatus.STARTED" --> "ConversionStatus.SUCCESS": "All content converted successfully"
    "ConversionStatus.STARTED" --> "ConversionStatus.PARTIAL_SUCCESS": "Some parts failed, but conversion yielded output"
    "ConversionStatus.STARTED" --> "ConversionStatus.FAILURE": "Conversion failed entirely"
    "ConversionStatus.STARTED" --> "ConversionStatus.SKIPPED": "Conversion skipped, e.g. due to input validation failure"
    "ConversionStatus.SUCCESS" --> [*]
    "ConversionStatus.PARTIAL_SUCCESS" --> [*]
    "ConversionStatus.FAILURE" --> [*]
    "ConversionStatus.SKIPPED" --> [*]
```

- **PENDING**: Conversion has not yet started.
- **STARTED**: Conversion is actively running.
- **SUCCESS**: Conversion completed fully without errors.
- **PARTIAL_SUCCESS**: Conversion completed with some failures; partial output available.
- **FAILURE**: Conversion failed completely, no output.
- **SKIPPED**: Conversion skipped due to input rejection or validation failure.

These statuses provide a granular state machine enabling clients and workflows to react appropriately to different conversion outcomes, such as retrying partial failures or skipping unsupported inputs.

```python
# snippet from docling/datamodel/base_models.py
class ConversionStatus(str, Enum):
    PENDING = "pending"
    STARTED = "started"
    FAILURE = "failure"
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    SKIPPED = "skipped"
```

**Sources:**
- [docling/datamodel/base_models.py:88-94]()

---

## FailureCategory and ErrorItem Tracking

Docling systematically tracks and classifies errors that occur during conversion using two main constructs:

### FailureCategory

`FailureCategory` is an enumeration used to classify the type of failure that occurred during conversion. It helps in categorizing errors for better error-handling strategies downstream. These categories cover errors across modules such as parsing failures, model inference errors, validation errors, and runtime issues.

### ErrorItem

Errors encountered during conversion are wrapped in `ErrorItem` objects to track location, context, and nature of failure. Each `ErrorItem` contains:

- **component_type** (`DoclingComponentType`): The subsystem or stage reporting the error; this enum includes categories such as:
  - `DOCUMENT_BACKEND`: Errors during document parsing or file backend processing.
  - `MODEL`: Errors in ML model inference (e.g., OCR, layout parsing).
  - `DOC_ASSEMBLER`: Errors during document structure assembly.
  - `USER_INPUT`: Errors related to invalid or rejected inputs.
  - `PIPELINE`: Errors at the pipeline orchestration level.

- **module_name** (`str`): The specific class, backend, or pipeline name reporting the error. For example, this could be the name of a backend class like `ThreadedDoclingParseDocumentBackend` or a pipeline stage.

- **error_message** (`str`): The message string or stringified exception that describes the error.

This structured error reporting enables precise diagnostics and supports advanced workflows that may react differently to backend vs model errors.

### Relation to ConversionResult

The `ConversionResult` class aggregates the overall result of a conversion, including:

- `status` — A `ConversionStatus` indicating success, failure, partial success, or skipped.
- `errors` — A list of tracked `ErrorItem` objects describing detailed failure events.
- `document` — The resulting `DoclingDocument` output, which may be empty or partial.
- `input` — Metadata about the input document.

```mermaid
classDiagram
    class ConversionResult {
      +ConversionStatus status
      +list~ErrorItem~ errors
      +DoclingDocument document
      +InputDocument input
    }
    class ErrorItem {
      +DoclingComponentType component_type
      +str module_name
      +str error_message
    }
    class DoclingComponentType {
      <<enumeration>>
      DOCUMENT_BACKEND
      MODEL
      DOC_ASSEMBLER
      USER_INPUT
      PIPELINE
    }

    ConversionResult "1" *-- "*" ErrorItem : "contains"
    ErrorItem --> DoclingComponentType : "categorized by"
```

**Sources:**
- [docling/datamodel/base_models.py:61-94]()
- [docling/datamodel/document.py:270-300]()

---

## Partial Success Scenarios

Docling supports partial success where parts of a document convert successfully while others fail. This is common in complex or multipage documents where some pages or components may be problematic.

### InputDocument Validation and Limits

Partial success is often managed early via validation in the `InputDocument` class (`docling/datamodel/document.py`), which ensures input constraints before conversion proceeds:

- File size checks against limits like `max_file_size` reject overly large files.
- Paginated backends verify page count against configured `page_range` and `max_num_pages`.
- Invalid inputs are flagged by setting `valid=False` and capturing the reason in an internal `_rejection` object of type `InputRejection`, which includes the `FailureCategory` and optionally the original exception.

This validation prevents attempts to convert invalid or unsuitable inputs, and sets up situations where conversions are skipped.

```mermaid
flowchart TD
    FileInput["InputDocument::__init__"] --> SizeCheck{"File size ≤ max_file_size?"}
    SizeCheck -- No --> Reject["Mark InputDocument.valid = False\nSet _rejection with FailureCategory"]
    SizeCheck -- Yes --> BackendInit["Initialize Backend and count pages"]
    BackendInit --> PageCountCheck{"Page count in allowed range?"}
    PageCountCheck -- No --> Reject
    PageCountCheck -- Yes --> ValidInput["Mark InputDocument.valid = True"]
```

If input validation fails, conversion processing can halt early with a `SKIPPED` or `FAILURE` status.

### Impact on ConversionStatus

- Invalid or rejected inputs result in conversion status `SKIPPED`, indicating no processing occurred.
- If some pages succeed but others fail during pipeline processing, the overall result is `PARTIAL_SUCCESS`.
- If conversion cannot recover from errors or complete any content, the status is `FAILURE`.

### Error Propagation and Exception Chaining

The rejection mechanism supports capturing underlying exceptions, such as an encrypted PDF error from the Pdfium backend. This original exception is stored inside `InputRejection.original_error`, enabling the main conversion exception (`ConversionError`) to be raised with `from` chaining. This preserves full traceback and error cause hierarchy for debugging and advanced failure handling.

**Sources:**
- [docling/datamodel/document.py:110-215]()
- [tests/test_input_doc.py:67-98]()

---

## Confidence Reports and Quality Grading

Docling provides detailed confidence reports to quantify conversion quality and alert users to potential issues.

### ConfidenceReport Structure

The `ConfidenceReport` attached to a `ConversionResult` includes:

- **Numerical scores (0.0 to 1.0)** for aspects of the conversion:
  - `layout_score`: Quality of layout element recognition.
  - `ocr_score`: Quality of OCR text extraction.
  - `parse_score`: Emphasizes difficult-to-parse text cells via the 10th percentile.
  - `table_score`: Planned for table extraction quality.

- **Quality grades** computed from scores:
  - `POOR`
  - `FAIR`
  - `GOOD`
  - `EXCELLENT`

- **Aggregates**:
  - `mean_grade`: Average across scores.
  - `low_grade`: 5th percentile emphasizing worst performing areas.

These scores are computed both per page and at the document-level, allowing fine-grained inspection.

### Purpose and Usage

Confidence reports help users:

- Identify documents needing manual review.
- Tune or select alternative pipelines for specific document complexities.
- Threshold automated batch processing to catch low-quality conversions early.
- Understand which pipeline stages may have lowered output quality.

Users are encouraged to focus on categorical grades more than raw numerical scores for robustness.

```mermaid
graph LR
    ConfReport["ConfidenceReport"]
    ConfReport --> Scores["layout_score, ocr_score, parse_score, table_score"]
    ConfReport --> Grades["POOR, FAIR, GOOD, EXCELLENT"]
    ConfReport --> Aggregates["mean_grade, low_grade"]
    ConfReport --> PageLevel["Per-page scores and grades"]
    ConfReport --> DocLevel["Overall document scores and grades"]
```

**Sources:**
- [docs/concepts/confidence_scores.md]()

---

## Error Handling in the DocumentConverter

The `DocumentConverter` (`docling/document_converter.py`) is the main orchestrator class for document conversion, controlling input preparation, pipeline execution, and error propagation.

### Behavior Control via `raises_on_error`

The `convert()` and `convert_all()` methods accept a boolean flag `raises_on_error` to dictate how errors are surfaced:

- **Strict mode (`raises_on_error=True`)**: Any failure or skip causes an immediate `ConversionError` to be raised, stopping processing with details about the failure and original cause.
- **Permissive mode (`raises_on_error=False`)**: Returns a `ConversionResult` with detailed error context and status, without raising exceptions. Preferred for batch or robust workflows.

This design allows client apps to choose between fail-fast or fault-tolerant modes.

### Error Propagation Flowchart

```mermaid
flowchart TD
    Start["DocumentConverter::convert() called"] --> InputDocInit["Create InputDocument from source"]
    InputDocInit --> ValidCheck{"InputDocument.valid?"}
    ValidCheck -- No --> RaisesCheck{"raises_on_error?"}
    RaisesCheck -- Yes --> RaiseError["Raise ConversionError (chained)"]
    RaisesCheck -- No --> ReturnResult["Return ConversionResult (status SKIPPED or FAILURE)"]
    ValidCheck -- Yes --> RunPipeline["_execute_pipeline() called"]
    RunPipeline --> PipelineSuccess{"Pipeline status SUCCESS or PARTIAL_SUCCESS?"}
    PipelineSuccess -- Yes --> ReturnSuccess["Return ConversionResult with document"]
    PipelineSuccess -- No --> RaisesCheck
```

### Preserving Original Exceptions

When input validation or pipeline execution fails, the initial exceptions are preserved inside the rejection context and re-raised within `ConversionError`, maintaining the root cause chain. This permits downstream error inspection and classification by exception type.

**Sources:**
- [docling/document_converter.py:670-795]()
- [docling/datamodel/document.py:110-126]()

---

## Illustrating Code Entities for Error Handling

### Mapping Concepts from Natural Language Space to Code Entities

```mermaid
graph LR
    NL["Natural Language Space"]

    NL -->|maps to| ConversionStatusEnum["ConversionStatus"]
    NL -->|maps to| FailureCategoryEnum["FailureCategory"]
    NL -->|maps to| ErrorItemClass["ErrorItem"]
    NL -->|maps to| InputDocumentClass["InputDocument"]
    NL -->|maps to| ConversionResultClass["ConversionResult"]
    NL -->|maps to| DocumentConverterClass["DocumentConverter"]
    NL -->|maps to| PipelineClasses["BasePipeline"]

    ConversionResultClass -- contains --> ErrorItemClass
    ConversionResultClass -- has status --> ConversionStatusEnum
    InputDocumentClass -- validated by --> FailureCategoryEnum
    DocumentConverterClass -- uses --> InputDocumentClass
    DocumentConverterClass -- returns --> ConversionResultClass
    DocumentConverterClass -- executes --> PipelineClasses
```

This diagram clarifies how core enums and classes represent natural-language concepts such as status, error categories, and the input/output of the document conversion system.

### Pipeline Integration and Error Reporting Data Flow

```mermaid
graph TD
    DocConv["DocumentConverter::convert()"]
    InputDoc["InputDocument"]
    PipelineExec["DocumentConverter::_execute_pipeline()"]
    Pipeline["BasePipeline"]
    ConvResult["ConversionResult"]
    ErrorItems["ErrorItem[]"]

    DocConv --> InputDoc
    InputDoc -->|if valid| PipelineExec
    PipelineExec --> Pipeline
    Pipeline -->|produces| ConvResult
    Pipeline -->|collects errors as| ErrorItems
    ConvResult -->|includes| ErrorItems
    DocConv --> ConvResult
```

This depicts key data flow where the `DocumentConverter` prepares an `InputDocument`, runs the selected pipeline, collects any encountered errors (`ErrorItem`), and produces the final `ConversionResult`.

**Sources:**
- [docling/document_converter.py:670-795]()
- [docling/datamodel/document.py:110-215]()
- [docling/datamodel/base_models.py:61-94]()

---

# Summary

Docling's error handling and partial success mechanisms enable robust document conversion pipelines that can gracefully manage a wide range of failure scenarios:

- The `ConversionStatus` enum models detailed lifecycle states of conversions.
- The `FailureCategory` enum and `ErrorItem` class provide structured, granular error classification and reporting.
- `InputDocument` validation enforces early constraints, capturing rejection reasons for invalid or unsupported inputs.
- `DocumentConverter` orchestrates conversion with flexible error propagation modes allowing strict or permissive workflows.
- Confidence scores and grades in `ConfidenceReport` help users understand the quality of conversion output for further processing decisions.
- Support for partial success allows extraction of useful content even when some pages or sections fail.
- Exception chaining preserves the original failure cause for detailed diagnostics.

Together, these components integrate to deliver a resilient and transparent SDK suited for complex document parsing and AI/ML use cases.

---

**Sources:**

- [docling/datamodel/base_models.py:61-94]()
- [docling/datamodel/document.py:110-215]()
- [docling/document_converter.py:670-795]()
- [docs/concepts/confidence_scores.md]()
- [tests/test_input_doc.py:67-98]()

---

# Page: GPU and Hardware Acceleration

# GPU and Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/cli/engine_options.py](docling/cli/engine_options.py)
- [docling/datamodel/accelerator_options.py](docling/datamodel/accelerator_options.py)
- [docling/datamodel/layout_model_specs.py](docling/datamodel/layout_model_specs.py)
- [docling/exceptions.py](docling/exceptions.py)
- [docling/models/stages/ocr/rapid_ocr_model.py](docling/models/stages/ocr/rapid_ocr_model.py)
- [docling/utils/accelerator_utils.py](docling/utils/accelerator_utils.py)
- [docs/assets/nvidia_logo_green.svg](docs/assets/nvidia_logo_green.svg)
- [docs/concepts/OCR.md](docs/concepts/OCR.md)
- [docs/examples/data/vidore_v3_hr-slice.parquet](docs/examples/data/vidore_v3_hr-slice.parquet)
- [docs/examples/gpu_standard_pipeline.py](docs/examples/gpu_standard_pipeline.py)
- [docs/examples/gpu_vlm_pipeline.py](docs/examples/gpu_vlm_pipeline.py)
- [docs/examples/parquet_images.py](docs/examples/parquet_images.py)
- [docs/getting_started/rtx.md](docs/getting_started/rtx.md)
- [docs/usage/gpu.md](docs/usage/gpu.md)
- [tests/test_rapid_ocr_lang.py](tests/test_rapid_ocr_lang.py)
- [tests/test_rapid_ocr_model.py](tests/test_rapid_ocr_model.py)

</details>



## Purpose and Scope

This page documents Docling's comprehensive support for GPU and hardware acceleration, focusing on GPU device configuration, batch size tuning, RTX GPU guidance, and remote inference server setup for Vision Language Models (VLM). It details how Docling integrates GPU resources efficiently through the `AcceleratorOptions` configuration, device resolution logic, and model-specific GPU utilization strategies applied across OCR, layout, ASR, and VLM pipelines.

---

## AcceleratorOptions Configuration

The primary configuration class for hardware acceleration in Docling is `AcceleratorOptions`. It controls the device selection, CPU thread usage, and hardware-specific flags such as enabling Flash Attention 2 optimizations on NVIDIA GPUs.

### Usage Example

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions

accelerator_options = AcceleratorOptions(
    num_threads=8,
    device=AcceleratorDevice.CUDA,  # Options include auto, cpu, cuda, mps, xpu, cuda:N
    cuda_use_flash_attention2=True  # Enable FlashAttention2 optimizations for supported GPUs
)
```

### Configuration Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `num_threads` | `int` | 4 | Number of CPU threads for inference operations. |
| `device` | `str` or `AcceleratorDevice` | `"auto"` | Target hardware accelerator device for inference. |
| `cuda_use_flash_attention2` | `bool` | False | Enables FlashAttention2 optimizations on NVIDIA GPUs. |

### Supported Accelerator Devices

| Enum Value | Description |
|---|---|
| `AUTO` | Automatically detects best device (CUDA > MPS > XPU > CPU) |
| `CPU` | Pure CPU execution |
| `CUDA` | NVIDIA GPUs with CUDA support |
| `MPS` | Apple Silicon GPUs using Metal Performance Shaders |
| `XPU` | Intel discrete GPUs |

### Environment Variable Integration

Docling reads environment variables to allow configuration without code changes:

| Env Variable | Alternative | Affects | Example Value |
|---|---|---|---|
| `DOCLING_NUM_THREADS` | `OMP_NUM_THREADS` | Sets `num_threads` | `8` |
| `DOCLING_DEVICE` | — | Sets `device` | `cuda` |

The alternative `OMP_NUM_THREADS` is used only if `DOCLING_NUM_THREADS` is not set.

Sources:  
[docling/datamodel/accelerator_options.py:13-67]()  
[docling/datamodel/accelerator_options.py:81-110]()

---

## Device Selection and Resolution

Docling resolves the user-configured `device` to the actual hardware execution device string via `decide_device()` (in `docling/utils/accelerator_utils.py`). This function verifies device availability on the current system and enforces model-specific device support constraints, raising `AcceleratorDeviceNotAvailableError` [docling/exceptions.py:32-33]() when requested devices are missing.

### Device Selection Flow

```mermaid
flowchart TD
    Start["decide_device(accelerator_device, supported_devices)"]
    FilterSupport["Filter requested device by model supported_devices"]

    IsAuto{"accelerator_device == 'auto'?"}
    CheckCudaAvailable["Check CUDA availability via torch.cuda.is_available()"]
    CheckMPSAvailable["Check MPS (Apple Silicon) availability"]
    CheckXPUAvailable["Check XPU (Intel GPUs) availability"]
    FallBackCPU["Fallback to CPU device"]

    IsCuda{"accelerator_device starts with 'cuda'?"}
    ParseCudaIndex["Parse device id from 'cuda:N'"]
    CudaIndexValid{"Is CUDA device id < device_count()?"}

    IsMPS{"accelerator_device == 'mps'?"}
    IsXPU{"accelerator_device == 'xpu'?"}
    IsCPU{"accelerator_device == 'cpu'?"}

    ReturnCuda["Return CUDA device string"]
    ReturnMPS["Return 'mps' device string"]
    ReturnXPU["Return 'xpu' device string"]
    ReturnCPU["Return 'cpu' device string"]

    RaiseError["Raise AcceleratorDeviceNotAvailableError"]

    Start --> FilterSupport
    FilterSupport --> IsAuto

    IsAuto -->|Yes| CheckCudaAvailable
    CheckCudaAvailable -->|Yes| ReturnCuda
    CheckCudaAvailable -->|No| CheckMPSAvailable
    CheckMPSAvailable -->|Yes| ReturnMPS
    CheckMPSAvailable -->|No| CheckXPUAvailable
    CheckXPUAvailable -->|Yes| ReturnXPU
    CheckXPUAvailable -->|No| ReturnCPU

    IsAuto -->|No| IsCuda
    IsCuda -->|Yes| ParseCudaIndex
    ParseCudaIndex --> CudaIndexValid
    CudaIndexValid -->|Yes| ReturnCuda
    CudaIndexValid -->|No| RaiseError

    IsCuda -->|No| IsMPS
    IsMPS -->|Yes| CheckMPSAvailable
    CheckMPSAvailable -->|Yes| ReturnMPS
    CheckMPSAvailable -->|No| RaiseError

    IsMPS -->|No| IsXPU
    IsXPU -->|Yes| CheckXPUAvailable
    CheckXPUAvailable -->|Yes| ReturnXPU
    CheckXPUAvailable -->|No| RaiseError

    IsXPU -->|No| IsCPU
    IsCPU -->|Yes| ReturnCPU
    IsCPU -->|No| RaiseError
```

Sources:  
[docling/utils/accelerator_utils.py:13-137]()  
[docling/exceptions.py:32-33]()

---

## GPU-Enabled Models and Hardware Mapping

Docling integrates GPU acceleration across key model families: OCR, layout detection, Vision Language Models (VLM), and Automatic Speech Recognition (ASR).

```mermaid
graph TB
    subgraph LayoutModels
        Heron["DOCLING_LAYOUT_HERON (LayoutModelConfig)"]
        Egret["DOCLING_LAYOUT_EGRET_* (LayoutModelConfig)"]
    end

    subgraph OCRModels
        RapidOCR["RapidOcrOptions (Torch and ONNX backends)"]
        EasyOCR["EasyOCR GPU support"]
        Tesseract["Tesseract (CPU only)"]
    end

    subgraph VLMModels
        GraniteDocling["GRANITEDOCLING_VLLM_API (API-based)"]
        SmolDocling["SMOLDOCLING_MLX (inline MPS)"]
    end

    subgraph ASRModels
        WhisperNative["InlineAsrNativeWhisperOptions (CUDA, CPU)"]
        WhisperMLX["InlineAsrMlxWhisperOptions (Apple Silicon MPS)"]
        WhisperS2T["InlineAsrWhisperS2TOptions (CUDA, experimental)"]
    end

    subgraph HardwareAccelerators
        CUDA["CUDA (NVIDIA GPUs)"]
        MPS["MPS (Apple Silicon)"]
        XPU["XPU (Intel GPUs)"]
        CPU["CPU only"]
    end

    Heron -. supports .-> CUDA
    Heron -. supports .-> MPS
    Heron -. supports .-> XPU
    Heron -. supports .-> CPU

    Egret -. supports .-> CUDA
    Egret -. supports .-> MPS
    Egret -. supports .-> XPU
    Egret -. supports .-> CPU

    RapidOCR --> TorchBackend["Torch backend (GPU optimized)"]
    TorchBackend -. supports .-> CUDA
    EasyOCR -. supports .-> CUDA
    EasyOCR -. supports .-> MPS
    Tesseract -. supports .-> CPU

    GraniteDocling -. supports .-> CUDA
    SmolDocling -. supports .-> MPS

    WhisperNative -. supports .-> CUDA
    WhisperNative -. supports .-> CPU
    WhisperMLX -. supports .-> MPS
    WhisperS2T -. supports .-> CUDA
```

### OCR Model GPU Support

- **RapidOCR** supports GPU acceleration via both Torch and ONNX Runtime backends [docs/usage/gpu.md:50-54]().
- Device IDs propagate into inference engine configurations (e.g., `EngineConfig.Backend.cuda_ep_cfg.device_id`) [tests/test_rapid_ocr_model.py:79-96]().
- **EasyOCR** automatically detects GPU availability if the resolved device is CUDA or MPS.
- **Tesseract** is currently CPU-only.

Sources:  
[docling/datamodel/layout_model_specs.py:82-110]()  
[docs/usage/gpu.md:50-97]()  
[docling/models/stages/ocr/rapid_ocr_model.py:15-22]()  
[tests/test_rapid_ocr_model.py:79-96]()

---

## Batch Size Configuration for GPU Pipelines

Optimal GPU usage in Docling requires tuning batch sizes at various processing stages.

### Standard Pipeline Batch Sizes

Configure batch sizes in pipeline options classes such as `ThreadedPdfPipelineOptions` or `PdfPipelineOptions`:

| Parameter | Default | Description |
|---|---|---|
| `ocr_batch_size` | 4 | Number of pages batched in OCR stage |
| `layout_batch_size` | 4 | Number of pages batched in layout detection stage (GPU-accelerated) |
| `table_batch_size` | 4 | Batch size for table structure recognition |

Example setting for GPU:

```python
from docling.datamodel.pipeline_options import ThreadedPdfPipelineOptions

pipeline_options = ThreadedPdfPipelineOptions(
    ocr_batch_size=64,      # Larger batch size exploits GPU parallelism
    layout_batch_size=64,   # Larger batch for layout detection
    table_batch_size=4      # No GPU batching currently
)
```

Increasing the global `settings.perf.page_batch_size` enhances batch inference, especially benefiting layout models and VLM concurrency.

Sources:  
[docs/usage/gpu.md:29-41]()  
[docs/examples/parquet_images.py:116-135]()  

---

## Performance Optimization Strategies

### VLM Inference Server Setup for GPU (vLLM)

For maximum GPU throughput with VLMs, Docling supports integration with local inference servers exposing OpenAI-style chat completion endpoints.

#### Recommended Setup: vLLM Server (Linux)

Start a vLLM server optimized for the Granite Docling model:

```bash
vllm serve ibm-granite/granite-docling-258M \
  --host 127.0.0.1 --port 8000 \
  --max-num-seqs 512 \
  --max-num-batched-tokens 8192 \
  --enable-chunked-prefill \
  --gpu-memory-utilization 0.9
```

#### Configure Docling for VLM Server

```python
from docling.datamodel.pipeline_options import VlmPipelineOptions
from docling.datamodel.settings import settings

BATCH_SIZE = 64
settings.perf.page_batch_size = BATCH_SIZE

vlm_options = VlmPipelineOptions(
    enable_remote_services=True,
    vlm_options={
        "url": "http://localhost:8000/v1/chat/completions",
        "concurrency": BATCH_SIZE,
        "model": "ibm-granite/granite-docling-258M",
        "max_tokens": 4096,
    }
)
```

Sources:  
[docs/usage/gpu.md:104-144]()  

---

## Natural Language to Code Entity Space Mapping

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        UserReq["User: Enable GPU acceleration, batch size tuning, RTX support"]
        EnvVars["Environment Variables: DOCLING_DEVICE, DOCLING_NUM_THREADS"]
        ConfigAPI["Python API: AcceleratorOptions, PipelineOptions batch sizes"]
        VLMServer["Inference server: vllm, LM Studio, Ollama endpoints"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        AcceleratorOptions["AcceleratorOptions (docling/datamodel/accelerator_options.py)"]
        decide_device["decide_device() (docling/utils/accelerator_utils.py)"]
        PipelineOptions["ThreadedPdfPipelineOptions, VlmPipelineOptions"]
        RapidOcrModel["RapidOcrModel (docling/models/stages/ocr/rapid_ocr_model.py)"]
        VlmPipeline["VlmPipeline (docling/pipeline/vlm_pipeline.py)"]
        StandardPdfPipeline["StandardPdfPipeline (docling/pipeline/standard_pdf_pipeline.py)"]
        SettingsPerf["settings.perf.page_batch_size (docling/datamodel/settings.py)"]
    end
    
    UserReq --> EnvVars
    UserReq --> ConfigAPI
    EnvVars --> AcceleratorOptions
    ConfigAPI --> AcceleratorOptions
    AcceleratorOptions --> decide_device
    PipelineOptions --> StandardPdfPipeline
    PipelineOptions --> VlmPipeline
    StandardPdfPipeline --> RapidOcrModel
    VlmPipeline --> VLMServer
    SettingsPerf --> StandardPdfPipeline
    SettingsPerf --> VlmPipeline
```

Sources:  
[docling/datamodel/accelerator_options.py:13-67]()  
[docling/utils/accelerator_utils.py:13-137]()  
[docling/models/stages/ocr/rapid_ocr_model.py:15-22]()  

---

## Accelerator Device Support Path

```mermaid
graph TB
    DeviceEnum["AcceleratorDevice Enum"]
    decideDevice["decide_device()"]
    OCRModels["OCR Models"]
    LayoutModels["Layout Detection Models"]
    VLMModels["Vision Language Models"]
    ASRModels["ASR Models"]
    BatchTuning["Batch Size and Concurrency Configuration"]

    DeviceEnum --> decideDevice
    decideDevice --> OCRModels
    decideDevice --> LayoutModels
    decideDevice --> VLMModels
    decideDevice --> ASRModels
    BatchTuning --> OCRModels
    BatchTuning --> LayoutModels
    BatchTuning --> VLMModels
    BatchTuning --> ASRModels
```

Sources:  
[docling/datamodel/accelerator_options.py:7-11]()  
[docling/utils/accelerator_utils.py:13-22]()

---

# Page: Cloud and Serverless Deployment

# Cloud and Serverless Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/.dockerignore](.actor/.dockerignore)
- [.actor/CHANGELOG.md](.actor/CHANGELOG.md)
- [.actor/Dockerfile](.actor/Dockerfile)
- [.actor/README.md](.actor/README.md)
- [.actor/actor.json](.actor/actor.json)
- [.actor/actor.sh](.actor/actor.sh)
- [.actor/dataset_schema.json](.actor/dataset_schema.json)
- [.actor/input_schema.json](.actor/input_schema.json)
- [.github/codecov.yml](.github/codecov.yml)
- [Dockerfile](Dockerfile)
- [docling/.agents/skills/docling/references/extraction.md](docling/.agents/skills/docling/references/extraction.md)
- [docling/.agents/skills/docling/references/rag.md](docling/.agents/skills/docling/references/rag.md)
- [docling/.agents/skills/docling/references/service-client.md](docling/.agents/skills/docling/references/service-client.md)
- [docling/.agents/skills/docling/references/slim-packaging.md](docling/.agents/skills/docling/references/slim-packaging.md)
- [docs/examples/batch_convert.py](docs/examples/batch_convert.py)
- [docs/examples/custom_convert.py](docs/examples/custom_convert.py)
- [docs/examples/develop_formula_understanding.py](docs/examples/develop_formula_understanding.py)
- [docs/examples/develop_picture_enrichment.py](docs/examples/develop_picture_enrichment.py)
- [docs/examples/export_figures.py](docs/examples/export_figures.py)
- [docs/examples/export_tables.py](docs/examples/export_tables.py)
- [docs/examples/full_page_ocr.py](docs/examples/full_page_ocr.py)
- [docs/examples/run_with_accelerator.py](docs/examples/run_with_accelerator.py)
- [docs/examples/run_with_formats.py](docs/examples/run_with_formats.py)
- [docs/examples/service_client/chunk.py](docs/examples/service_client/chunk.py)
- [docs/examples/service_client/convert.py](docs/examples/service_client/convert.py)
- [docs/examples/service_client/tasks.py](docs/examples/service_client/tasks.py)
- [docs/examples/tesseract_lang_detection.py](docs/examples/tesseract_lang_detection.py)
- [docs/examples/translate.py](docs/examples/translate.py)
- [docs/usage/api_server/rest_api.md](docs/usage/api_server/rest_api.md)
- [tests/fakes/kserve_v2.py](tests/fakes/kserve_v2.py)
- [tests/test_generation_stopper.py](tests/test_generation_stopper.py)
- [tests/test_kserve_v2_http_client.py](tests/test_kserve_v2_http_client.py)
- [tests/test_service_client_fake_service.py](tests/test_service_client_fake_service.py)

</details>



Docling is designed to be highly portable, supporting deployment across various cloud infrastructures, container platforms, and serverless environments. This page details containerization strategies, serverless integration via Apify Actors, the `docling-serve` API server, the programmatic `docling.service_client` SDK, and cloud-oriented hardware acceleration.

---

## 1. Docker Containerization

Docling provides standard containerization configurations using OCI-compliant images optimized for different hardware targets, providing separate build paths for CPU-only and GPU-accelerated environments.

### Implementation Details

The container foundation uses a slim Python base image to maintain minimal footprint and maximal compatibility:

- **System Dependencies**: The container installs essential OS-level runtime libraries required for image processing and OCR engines, specifically `libgl1`, `libglib2.0-0`, and auxiliary utilities [Dockerfile:1-7]().
- **Torch Installation**: PyTorch is installed with CPU-only support via extra index distribution channels to prevent bloating image size with large CUDA binaries unless explicitly required [Dockerfile:9-12]().
- **Model Pre-caching**: The build procedure invokes model download tools to embed model weights directly into the container layers, reducing runtime initialization latency [Dockerfile:17-19]().
- **Thread Control**: Environment variables such as `OMP_NUM_THREADS` are explicitly provisioned to limit thread over-subscription in shared cloud infrastructure [Dockerfile:21-22]().

### Diagram: Docker Runtime Architecture

```mermaid
graph TD
    subgraph "Container_Space"
        ENV_HF["ENV: HF_HOME=/tmp/"] --> MODEL_DL["docling-tools models download"]
        OMP_ENV["ENV: OMP_NUM_THREADS=4"] --> CONVERTER["DocumentConverter"]
        SCRIPT["minimal.py"] -- "invokes" --> CONVERTER
        CONVERTER -- "reads weights from" --> CACHE["/root/.cache/docling/models"]
    end
    
    subgraph "Host_System"
        DOCKR["docker run"] -- "mounts cache" --> CACHE
    end
```
Sources: [Dockerfile:1-29]()

---

## 2. Serverless Deployment via Apify Actor

Docling can be deployed as a serverless microservice using the **Apify Actor** wrapper, enabling event-driven and scalable document conversion without managing long-running worker nodes.

### Actor Lifecycle and Execution

The Apify integration wraps `docling-serve` inside an actor lifecycle managed by configuration files in `.actor/`:

- **Environment Bootstrap**: At startup, environment variables such as model paths (`EASYOCR_MODULE_PATH`) are mapped to writable scratch spaces like `/tmp`.
- **Service Initialization**: The local `docling-serve` HTTP daemon is launched on port `5001`.
- **Input Payload Handling**: JSON input matching schema specifications (`.actor/input_schema.json`) is accepted and translated into conversion calls.
- **Output Export**: Processed artifacts (Markdown, JSON, HTML, plain text, DocTags) are persisted into the Apify Key-Value Store under the `OUTPUT` key, alongside execution logs (`DOCLING_LOG`) and structured dataset records (`.actor/dataset_schema.json`).

### Diagram: Apify Actor Data Flow

```mermaid
sequenceDiagram
    participant User as "User/API"
    participant Actor as "actor.sh"
    participant Serve as "docling-serve"
    participant Store as "Apify Key-Value Store"

    User->>Actor: POST input JSON (input_schema.json)
    Actor->>Actor: Configure environment (EASYOCR_MODULE_PATH)
    Actor->>Serve: Launch daemon on port 5001
    Actor->>Serve: Forward sources & ConvertDocumentsOptions
    Serve-->>Actor: Return ConversionResult
    Actor->>Store: Persist artifacts under OUTPUT
    Actor->>Store: Persist logs under DOCLING_LOG
```
Sources: [.actor/actor.sh:1-20](), [.actor/input_schema.json:1-27](), [.actor/dataset_schema.json:1-31](), [Dockerfile:1-29]()

---

## 3. docling-serve API Server & REST Endpoints

The `docling-serve` service exposes Docling's processing pipelines via an HTTP REST interface, suitable for containerized microservice architectures and managed cloud services (such as **Docling for IBM watsonx**).

### Core Endpoints and Request Contract

The server provides both synchronous and asynchronous processing routes:

| Endpoint | Method | Purpose |
|---|---|---|
| `/v1/convert/source` | POST | Convert documents from URLs or base64 sources (sync) |
| `/v1/convert/file` | POST | Convert uploaded files via multipart form data (sync) |
| `/v1/convert/source/async`, `/v1/convert/file/async` | POST | Submit asynchronous conversion tasks |
| `/v1/status/poll/{task_id}` | GET | Poll task execution status |
| `/v1/status/ws/{task_id}` | WebSocket | Real-time status subscription |
| `/v1/result/{task_id}` | GET | Retrieve finalized conversion payloads |

Authentication is supported via API keys supplied through request headers (`-H "X-Api-Key: <YOUR_KEY>"`), controlled via server environment settings.
Sources: [docs/usage/api_server/rest_api.md:1-48]()

---

## 4. Service Client SDK and Security

Docling includes a dedicated Python client SDK (`docling.service_client`) for interacting programmatically with remote `docling-serve` instances.

### Key Classes and Security (SSRF Guards)

- **`DoclingServiceClient`**: Synchronous client managing HTTP sessions, payload dispatch, and polling loops [docling/service_client/client.py:4-60]().
- **`AsyncDoclingServiceClient`**: Asynchronous counterpart leveraging `asyncio` for concurrent multi-job management [docling/service_client/_async_client.py:109-176]().
- **`ConversionJob`**: Active task handle offering `result()`, `poll()`, and status inspection.
- **SSRF Protection**: To prevent Server-Side Request Forgery vulnerabilities during presigned URL artifact downloads, the client resolves and validates destination IP addresses. Non-routable loopback or private hosts are rejected by default unless explicitly whitelisted via `artifact_url_allowlist` [tests/test_service_client_fake_service.py:80-89]().

### Diagram: Client Service Interaction & SSRF Validation

```mermaid
graph TD
    subgraph "Client_Space"
        CLI["DoclingServiceClient"] --> JOB["ConversionJob"]
        JOB --> W["StatusWatcherKind"]
        CLI --> ALLOW["artifact_url_allowlist"]
    end

    subgraph "Security_Layer"
        ALLOW --> SSRF["resolve_public_addresses"]
        SSRF -- "rejects private/loopback unless whitelisted" --> NET["Network Transport"]
    end

    subgraph "Server_Space"
        NET --> SERV["FakeDoclingServe"]
        SERV --> RES["PresignedUrlTarget"]
    end
```
Sources: [tests/test_service_client_fake_service.py:80-189](), [docs/usage/api_server/rest_api.md:30-60]()

---

## 5. Performance and Hardware Acceleration in Cloud

Cloud container deployments require careful thread and device tuning to maximize throughput and avoid hardware contention.

### Configuration Controls

Users configure execution accelerators via programmatic options or environment variables:
- **`AcceleratorOptions`**: Controls target devices (`AcceleratorDevice.AUTO`, `CPU`, `CUDA`, `MPS`, `XPU`) and thread allocations (`num_threads`) [docs/examples/run_with_accelerator.py:43-57]().
- **Environment Limits**: Container instances should explicitly set thread limits like `OMP_NUM_THREADS` to align native library threading with container CPU allocations [Dockerfile:21-22]().

### Diagram: Accelerator Resource Mapping

```mermaid
graph TD
    subgraph "Pipeline_Configuration"
        PO["PdfPipelineOptions"] --> AO["AcceleratorOptions"]
        AO --> AD["AcceleratorDevice.AUTO / CPU / CUDA"]
    end

    subgraph "Runtime_Execution"
        DC["DocumentConverter"] --> PO
        DC --> TH["OMP_NUM_THREADS=4"]
    end
```
Sources: [docs/examples/run_with_accelerator.py:23-63](), [Dockerfile:21-22]()

---

# Page: Service Client SDK

# Service Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/service/__init__.py](docling/datamodel/service/__init__.py)
- [docling/datamodel/service/callbacks.py](docling/datamodel/service/callbacks.py)
- [docling/datamodel/service/options.py](docling/datamodel/service/options.py)
- [docling/datamodel/service/requests.py](docling/datamodel/service/requests.py)
- [docling/datamodel/service/responses.py](docling/datamodel/service/responses.py)
- [docling/datamodel/service/sources.py](docling/datamodel/service/sources.py)
- [docling/datamodel/service/targets.py](docling/datamodel/service/targets.py)
- [docling/datamodel/service/tasks.py](docling/datamodel/service/tasks.py)
- [docling/service_client/__init__.py](docling/service_client/__init__.py)
- [docling/service_client/_async_client.py](docling/service_client/_async_client.py)
- [docling/service_client/client.py](docling/service_client/client.py)
- [docling/service_client/exceptions.py](docling/service_client/exceptions.py)
- [docling/service_client/job.py](docling/service_client/job.py)
- [docling/service_client/watchers.py](docling/service_client/watchers.py)
- [docs/examples/service_client/README.md](docs/examples/service_client/README.md)
- [docs/examples/service_client/batch.py](docs/examples/service_client/batch.py)
- [docs/examples/service_client/docling_service_client_file_quickstart.ipynb](docs/examples/service_client/docling_service_client_file_quickstart.ipynb)
- [docs/usage/jobkit.md](docs/usage/jobkit.md)
- [tests/test_invalid_input.py](tests/test_invalid_input.py)
- [tests/test_service_callbacks.py](tests/test_service_callbacks.py)
- [tests/test_service_client_integration.py](tests/test_service_client_integration.py)
- [tests/test_service_client_sdk_unit.py](tests/test_service_client_sdk_unit.py)
- [tests/test_service_datamodels.py](tests/test_service_datamodels.py)

</details>



The **Service Client SDK** provides the necessary tools and abstractions to interact programmatically with remote `docling-serve` instances. It is designed for asynchronous operation primarily, but also exposes a synchronous client wrapper. The SDK abstracts the details of job submission, task monitoring (watchers), request/response data models, various source/target types, and callback specifications. This allows users to seamlessly convert documents via remote services, monitor progress, download results, and integrate the Docling document conversion backends into distributed workflows.

---

## 9.5.1 Purpose and Scope

This page documents the `docling-client` SDK which facilitates client-side interaction with the Docling remote API server (`docling-serve`). It covers:

- The asynchronous and synchronous client classes for submitting document conversion jobs.
- The job abstraction managing conversion lifecycle and retrieving results.
- The watcher system for monitoring conversion progress/status via WebSocket or polling.
- The data models used for request payloads and responses, including source/target definitions.
- Supported sources (local files, HTTP URLs, cloud storage) and targets (in-body, zipped blobs, S3, Azure Blob, Google Cloud Storage, Google Drive, presigned URLs).
- Callback specifications allowing reactive update notifications.
- Key functions, utilities, and error handling strategies in the SDK.

This SDK is core to enabling scalable, asynchronous, and fault-tolerant document conversion workflows using remote Docling services.

Sources:
- `docling/service_client/__init__.py:1-80` [docling/service_client/__init__.py]()
- `docling/service_client/client.py:4-116` [docling/service_client/client.py]()
- `docling/service_client/_async_client.py:4-104` [docling/service_client/_async_client.py]()

---

## 9.5.2 Client Classes: Async and Sync

### AsyncDoclingServiceClient

The primary asynchronous client class, `AsyncDoclingServiceClient`, is implemented using `httpx.AsyncClient` for efficient HTTP communication [docling/service_client/_async_client.py:109-159](). It manages:

- Connection pooling and request retries.
- Status watchers for task progress updates via WebSocket or HTTP polling [docling/service_client/_async_client.py:161-176]().
- Concurrency limits with defaults (max concurrency typically 8, capped at 512) [docling/service_client/client.py:134-135]().
- Configurable timeouts and retry policies for submission and polling.
- Submission of document sources with optional conversion options, output format preferences, custom HTTP headers, and target specification [docling/service_client/_async_client.py:187-202]().
- Returns an `AsyncConversionJob` object that encapsulates the remote conversion task.

The client automatically derives WebSocket URLs for status updates from base HTTP URLs and supports fallback from WebSocket to polling watchers if necessary [docling/service_client/_async_client.py:169-172]().

### DoclingServiceClient (Synchronous Wrapper)

`DoclingServiceClient` is a synchronous wrapper around `AsyncDoclingServiceClient` that runs the asynchronous calls in an event loop. It provides:

- Blocking APIs for ease of use in synchronous codebases.
- Similar submission interfaces to the async client.
- Synchronous `ConversionJob` objects to track jobs and retrieve results.
- Internal concurrency management.

Using this client simplifies integration where async programming paradigms are not desired.

Sources:
- `docling/service_client/client.py:130-150` [docling/service_client/client.py]()
- `docling/service_client/_async_client.py:109-186` [docling/service_client/_async_client.py]()

---

## 9.5.3 Job Abstractions

### ConversionJob and AsyncConversionJob

These classes encapsulate individual document conversion tasks submitted to the remote service. They handle:

- Tracking the task ID assigned by the server.
- Maintaining internal task status state (`ConversionStatus`, errors).
- Methods to await job completion asynchronously or synchronously.
- Retrieving conversion results including `ConversionResult` or presigned artifact URLs.
- Internal interaction with watcher objects to receive status updates.
- Transparent error propagation on failure, timeout, or service errors.

The asynchronous and synchronous variants align with the respective client designs for idiomatic usage.

Sources:
- `docling/service_client/job.py:1-120` [docling/service_client/job.py]()
- `docling/service_client/__init__.py:44-59` [docling/service_client/__init__.py]()

---

## 9.5.4 Watcher System

To monitor task progress, the SDK offers flexible watcher mechanisms:

- **PollingWatcher / AsyncPollingWatcher**: Poll the service's status endpoint periodically (e.g., every 5 seconds) to check for completion and progress events [docling/service_client/watchers.py:1-90]().
- **WebSocketWatcher / AsyncWebSocketWatcher**: Use WebSocket connections to receive pushed updates in real-time, reducing polling overhead [docling/service_client/watchers.py:91-250]().
- Watchers decode progress and completion messages and forward updates to the associated job objects.
- The system supports automatic fallback from WebSocket to polling when WebSocket connections fail or are unavailable [docling/service_client/_async_client.py:171-172]().
- Watchers track terminal task conditions with utilities like `is_terminal_task_status` [docling/service_client/watchers.py:114]().

This watcher abstraction ensures responsive job monitoring across different network environments.

Sources:
- `docling/service_client/watchers.py:1-300` [docling/service_client/watchers.py]()
- `docling/service_client/_async_client.py:161-176` [docling/service_client/_async_client.py]()

---

## 9.5.5 Request and Response Datamodels

The client SDK uses Pydantic models extensively for precise data representation and validation of requests and responses.

### Sources

The `SourceType` union encompasses:

- Local files via `Path` or filename strings.
- In-memory streams using `DocumentStream` [docling/service_client/client.py:120]().
- HTTP(s) URLs wrapped as `HttpSourceRequest` (rejects ZIP URLs in convert endpoint) [docling/datamodel/service/requests.py:48-61]().
- Cloud storage and API-based sources modelled by coordinate classes:
  - S3: `S3Coordinates` and `S3SourceRequest` [docling/datamodel/service/sources.py:45-135](), [docling/datamodel/service/requests.py:64-65]()
  - Azure Blob: `AzureBlobCoordinates` and `AzureBlobSourceRequest` [docling/datamodel/service/sources.py:137-163](), [docling/datamodel/service/requests.py:68-69]()
  - Google Cloud Storage: `GoogleCloudStorageCoordinates` and `GoogleCloudStorageSourceRequest` [docling/datamodel/service/sources.py:164-230](), [docling/datamodel/service/requests.py:72-73]()
  - Google Drive: `GoogleDriveCoordinates` and `GoogleDriveSourceRequest` [docling/datamodel/service/sources.py](), [docling/datamodel/service/requests.py:76-77]()
- Generic extensible source models for custom backends `GenericSourceRequest` [docling/datamodel/service/requests.py:98-102]().

### Targets

The `SubmitTarget` union defines where the converted documents are stored or returned [docling/service_client/client.py:124]():

- `InBodyTarget`: Return the converted documents directly in the HTTP response body [docling/datamodel/service/targets.py]().
- `ZipTarget`: Package all converted documents into a ZIP archive in the response [docling/datamodel/service/targets.py]().
- `PresignedUrlTarget`: Generate presigned URLs for client-side upload of converted documents [docling/datamodel/service/targets.py]().
- Cloud storage targets for automatic upload:
  - `S3Target`, `AzureBlobTarget`, `GoogleCloudStorageTarget`, `GoogleDriveTarget` [docling/datamodel/service/targets.py]().
- These models define the required connection parameters, credentials, and path prefixes.

### Requests

Core request types include:

- `ConvertDocumentsRequest` (deprecated alias of `ConvertSourcesRequest`): Contains list of input sources, conversion options, target(s), and callbacks [docling/datamodel/service/requests.py:209-217]().
- `BatchConvertSourcesRequest`: Supports batch submission of multiple documents and targets concurrently [docling/datamodel/service/requests.py:199-207]().
- Conversion options allow configuration of chunking, format selections, timeout, and ML model parameters [docling/datamodel/service/options.py]().

### Responses

Response models encapsulate:

- `ConvertDocumentResponse` and `PresignedUrlConvertResponse`: Carry conversion status, errors, timing, converted documents, or presigned artifact metadata [docling/datamodel/service/responses.py:70-158]().
- `TaskStatusResponse`: Provides real-time task state and progress info [docling/datamodel/service/responses.py]().
- `ArtifactRef`: Represents download URLs for converted artifacts with safety checks preventing SSRF attacks [docling/datamodel/service/responses.py:130-144]().
- `DocumentResultItem`, `ChunkedDocumentResult`, `ZipArchiveResult`: Different ways of packaging results [docling/datamodel/service/responses.py:80-128, 201-206]().

Pydantic validation ensures schema conformance and safety in all stages.

Sources:
- `docling/datamodel/service/requests.py:1-274` [docling/datamodel/service/requests.py]()
- `docling/datamodel/service/responses.py:1-347` [docling/datamodel/service/responses.py]()
- `docling/datamodel/service/sources.py:1-420` [docling/datamodel/service/sources.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()

---

## 9.5.6 Sources, Targets, and Callbacks

### Supported Sources

The SDK supports various input sources:

| Source Kind            | Model(s)                                 | Notes                          |
|-----------------------|-----------------------------------------|--------------------------------|
| Local files/streams    | `Path`, `str`, `DocumentStream`         | Can read local files or streams [docling/service_client/client.py:120]() |
| HTTP URLs             | `HttpSourceRequest`                      | Rejects ZIP URLs on convert [docling/datamodel/service/requests.py:52-61]() |
| Amazon S3             | `S3Coordinates`, `S3SourceRequest`      | S3 bucket object retrieval [docling/datamodel/service/sources.py:45](), [docling/datamodel/service/requests.py:64]() |
| Azure Blob Storage    | `AzureBlobCoordinates`, `AzureBlobSourceRequest` | Azure container access [docling/datamodel/service/sources.py:137](), [docling/datamodel/service/requests.py:68]() |
| Google Cloud Storage  | `GoogleCloudStorageCoordinates`, `GoogleCloudStorageSourceRequest` | GCS bucket access [docling/datamodel/service/sources.py:164](), [docling/datamodel/service/requests.py:72]() |
| Google Drive          | `GoogleDriveCoordinates`, `GoogleDriveSourceRequest` | Drive file or folder access [docling/datamodel/service/requests.py:76]() |
| Generic sources       | `GenericSourceRequest`                   | Extensible for other APIs [docling/datamodel/service/requests.py:98]() |

### Supported Targets

Output documents can be stored or returned via:

| Target Kind           | Model(s)                                 | Notes                          |
|-----------------------|-----------------------------------------|--------------------------------|
| InBody (HTTP body)    | `InBodyTarget`                          | Return converted content inline [docling/datamodel/service/targets.py]() |
| ZIP archives          | `ZipTarget`                            | Return ZIP archive of results [docling/datamodel/service/targets.py]() |
| Presigned URL upload  | `PresignedUrlTarget`                    | Client uploads results to URLs [docling/datamodel/service/targets.py]() |
| Amazon S3             | `S3Target`                             | Upload to S3 bucket [docling/datamodel/service/targets.py]() |
| Azure Blob Storage    | `AzureBlobTarget`                      | Upload to Azure Blob [docling/datamodel/service/targets.py]() |
| Google Cloud Storage  | `GoogleCloudStorageTarget`             | Upload to GCS bucket [docling/datamodel/service/targets.py]() |
| Google Drive          | `GoogleDriveTarget`                    | Upload to Google Drive location [docling/datamodel/service/targets.py]() |

These models specify connection and authentication details as needed.

### Callback Support

- `CallbackSpec` defines HTTP endpoints to receive conversion progress updates [docling/datamodel/service/callbacks.py]().
- Supported callback events:
  - Number of documents to process [docling/datamodel/service/callbacks.py:13]().
  - Progress updates (number processed, succeeded, failed, etc.) [docling/datamodel/service/callbacks.py]().
  - Document completed events with detailed info [docling/datamodel/service/callbacks.py:7]().
  - Task completed events with final success or failure [docling/datamodel/service/callbacks.py:14]().
- Callbacks support HTTP headers and custom CA certificates for secure communication.
- Allow building reactive, decoupled workflow integrations.

Sources:
- `docling/datamodel/service/sources.py:1-420` [docling/datamodel/service/sources.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()
- `docling/datamodel/service/callbacks.py:1-100` [docling/datamodel/service/callbacks.py]()

---

## 9.5.7 Error Handling and Concurrency

The client SDK implements detailed exception handling [docling/service_client/exceptions.py]():

- `ConversionError`: Conversion failures including documented errors [docling/service_client/exceptions.py:80]().
- `UsageLimitExceededError`: Service quota exceeded notifications [docling/service_client/exceptions.py:86]().
- `ServiceUnavailableError`: HTTP 503 or other transient server failures [docling/service_client/exceptions.py:84]().
- `TaskTimeoutError`: Task failure due to exceeded timeout.
- `TaskNotFoundError`: Unknown task or expired task ID.
- `ArtifactDownloadError`: Failures in downloading result artifacts [docling/service_client/exceptions.py:79]().
- Rich exception hierarchy enables fine-grained error handling and retries.

Concurrency is carefully controlled [docling/service_client/client.py:134-136]():

- Default max concurrency is 8 [docling/service_client/client.py:134]().
- Hard limit is 512 concurrent HTTP requests/tasks [docling/service_client/client.py:135]().
- Batch submissions limit simultaneous WebSocket watchers to 64 [docling/service_client/client.py:136]().
- Internal scheduling and rate limiting ensures client and server stability [docling/service_client/_scheduler.py]().

Sources:
- `docling/service_client/exceptions.py:1-100` [docling/service_client/exceptions.py]()
- `docling/service_client/client.py:130-142` [docling/service_client/client.py]()

---

## 9.5.8 Data Flow and Key Functions

1. **Client instantiation:**  
   Create an instance of `AsyncDoclingServiceClient` (async) [docling/service_client/_async_client.py:109]() or `DoclingServiceClient` (sync) [docling/service_client/client.py]() with URL, optional API key, concurrency, timeouts, and watcher preferences.

2. **Job submission:**  
   Use `.submit(source, options, output_formats, headers, target)` to initiate document conversion remotely [docling/service_client/_async_client.py:187-202]().

3. **Job handle creation:**  
   A `ConversionJob` (sync) or `AsyncConversionJob` (async) is returned, containing task ID and status [docling/service_client/job.py]().

4. **Task monitoring:**  
   Job uses watcher instances (WebSocket or polling) to receive status updates and progress callback streams [docling/service_client/watchers.py]().

5. **Result retrieval:**  
   On success, conversion results are fetched directly or via presigned URLs and returned to user.

6. **Error handling:**  
   Various exceptions are raised on failures or timeouts, allowing user code to manage retries or fallbacks [docling/service_client/exceptions.py]().

Sources:
- `docling/service_client/client.py` [docling/service_client/client.py]()
- `docling/service_client/_async_client.py:109-202` [docling/service_client/_async_client.py]()
- `docling/service_client/job.py` [docling/service_client/job.py]()

---

## 9.5.9 Mermaid Diagram: Component Overview from Natural Language to Code Entity Space

Diagram: "Component Overview from Natural Language to Code Entity Space"
```mermaid
flowchart TD
    subgraph Natural_Language_Space
        A1["Submit document to remote Docling service"]
        A2["Monitor conversion progress"]
        A3["Fetch converted document output"]
        A4["Integrate with cloud storage and callback endpoints"]
    end

    subgraph Code_Entity_Space
        B1["AsyncDoclingServiceClient.submit()"]
        B2["ConversionJob / AsyncConversionJob"]
        B3["PollingWatcher / WebSocketWatcher"]
        B4["ConversionResult, PresignedUrlConvertResponse"]
        B5["SourceType / SubmitTarget Models"]
        B6["CallbackSpec"]
    end

    A1 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> B4
    A4 --> B5
    A4 --> B6
```

*This diagram depicts the flow from user intention to concrete client SDK classes and models.*

Sources:  
- `docling/service_client/client.py:1-229` [docling/service_client/client.py]()
- `docling/service_client/_async_client.py:1-202` [docling/service_client/_async_client.py]()
- `docling/service_client/job.py` [docling/service_client/job.py]()
- `docling/service_client/watchers.py` [docling/service_client/watchers.py]()
- `docling/datamodel/service/requests.py` [docling/datamodel/service/requests.py]()
- `docling/datamodel/service/responses.py` [docling/datamodel/service/responses.py]()
- `docling/datamodel/service/sources.py` [docling/datamodel/service/sources.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()
- `docling/datamodel/service/callbacks.py` [docling/datamodel/service/callbacks.py]()

---

## 9.5.10 Mermaid Diagram: Job Lifecycle and Interaction with Watchers in Code

Diagram: "Job Lifecycle and Interaction with Watchers in Code"
```mermaid
sequenceDiagram
    participant Client as AsyncDoclingServiceClient
    participant Job as AsyncConversionJob
    participant Watcher as AsyncWebSocketWatcher / AsyncPollingWatcher
    participant Server as docling-serve

    Client->>Server: "POST /v1/convert" (submit conversion job)
    Server-->>Client: "202 Accepted, task_id returned"
    Client->>Job: "create Job(task_id)"
    Job->>Watcher: "start watching task status for task_id"
    Watcher->>Server: "GET /v1/status/task_id (poll) or WebSocket subscribe"
    Server-->>Watcher: "send status updates"
    Watcher->>Job: "deliver status updates"
    Job->>Client: "update job.status"
    alt "Conversion Success"
        Job->>Server: "GET /v1/result/task_id"
        Server-->>Job: "ConversionResult (or presigned URL)"
        Job->>Client: "deliver final conversion result"
    else "Conversion Failure or Timeout"
        Job->>Client: "raise ConversionError or Timeout"
    end
```

*This illustrates how a submitted job is monitored asynchronously via watchers and retrieves results upon completion.*

Sources:  
- `docling/service_client/_async_client.py:109-202` [docling/service_client/_async_client.py]()
- `docling/service_client/job.py` [docling/service_client/job.py]()
- `docling/service_client/watchers.py` [docling/service_client/watchers.py]()

---

## 9.5.11 Supported Source and Target Types

| Source Type            | Description                                                 | Code Entity                                           |
|------------------------|-------------------------------------------------------------|------------------------------------------------------|
| Local file or stream   | File paths (`Path`), in-memory streams (`DocumentStream`)   | `SourceType := Path | str | DocumentStream | HttpSourceRequest` [docling/service_client/client.py:120]() |
| HTTP/HTTPS URL        | Web document URLs, including ZIP URLs                       | `HttpSourceRequest` [docling/datamodel/service/requests.py:52]() |
| Amazon S3             | S3 bucket document sources                                   | `S3Coordinates`, `S3SourceRequest` [docling/datamodel/service/sources.py:45](), [docling/datamodel/service/requests.py:64]() |
| Azure Blob Storage    | Azure Storage containers                                    | `AzureBlobCoordinates`, `AzureBlobSourceRequest` [docling/datamodel/service/sources.py:137](), [docling/datamodel/service/requests.py:68]() |
| Google Cloud Storage  | GCS buckets documents                                       | `GoogleCloudStorageCoordinates`, `GoogleCloudStorageSourceRequest` [docling/datamodel/service/sources.py:164](), [docling/datamodel/service/requests.py:72]() |
| Google Drive          | Drives and folders                                          | `GoogleDriveCoordinates`, `GoogleDriveSourceRequest` [docling/datamodel/service/requests.py:76]() |
| Generic Source        | For unknown or extensible source types                      | `GenericSourceRequest` [docling/datamodel/service/requests.py:98]() |

| Target Type           | Description                                                | Code Entity                                               |
|-----------------------|------------------------------------------------------------|-----------------------------------------------------------|
| InBody                | Converted doc in HTTP response body                         | `InBodyTarget` [docling/datamodel/service/targets.py]() |
| ZIP Archive           | ZIP containing all converted documents                      | `ZipTarget` [docling/datamodel/service/targets.py]() |
| Presigned URL Upload  | Upload converted docs to storage via presigned URLs        | `PresignedUrlTarget` [docling/datamodel/service/targets.py]() |
| Amazon S3             | Upload to S3 buckets                                        | `S3Target` [docling/datamodel/service/targets.py]() |
| Azure Blob Storage    | Upload to Azure Blob containers                             | `AzureBlobTarget` [docling/datamodel/service/targets.py]() |
| Google Cloud Storage  | Upload to GCS buckets                                       | `GoogleCloudStorageTarget` [docling/datamodel/service/targets.py]() |
| Google Drive          | Upload to Google Drive locations                            | `GoogleDriveTarget` [docling/datamodel/service/targets.py]() |

Sources:  
- `docling/service_client/client.py:113-118` [docling/service_client/client.py]()
- `docling/datamodel/service/sources.py` [docling/datamodel/service/sources.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()

---

## 9.5.12 Callback and Progress Update Model

- The client system can send HTTP callbacks with progress updates to user-defined endpoints.
- `CallbackSpec` defines an endpoint URL and optional headers/CA certs for secure communication [docling/datamodel/service/callbacks.py]().
- Progress types:
  - `ProgressSetNumDocs` – total number of documents announced [docling/datamodel/service/callbacks.py:13]().
  - `ProgressUpdateProcessed` – number of documents processed, succeeded, partially succeeded, or failed along with individual document reports [docling/datamodel/service/callbacks.py:8]().
  - `ProgressDocumentCompleted` – detailed info on a completed document including status, counts, errors, timing [docling/datamodel/service/callbacks.py:7]().
  - `ProgressTaskCompleted` – final task completion status and failure info if any [docling/datamodel/service/callbacks.py:14]().

These are expressed as Pydantic models with clear discriminators for type-safe deserialization.

Sources:  
- `docling/datamodel/service/callbacks.py` [docling/datamodel/service/callbacks.py]()

---

## 9.5.13 Exception Hierarchy

- The SDK defines rich exceptions for error handling [docling/service_client/exceptions.py]():
  - `ConversionError` for conversion failures [docling/service_client/exceptions.py:80]().
  - `ServiceUnavailableError` for 503 HTTP or temporary unavailability [docling/service_client/exceptions.py:84]().
  - `TaskTimeoutError` if the server does not complete in time.
  - `TaskNotFoundError` if the task ID is unknown.
  - `UsageLimitExceededError` on quota exhaustion [docling/service_client/exceptions.py:86]().
  - `ArtifactDownloadError` for failures downloading result artifacts [docling/service_client/exceptions.py:79]().
- Exceptions allow client code to distinguish and implement recovery or retry logic.

Sources:  
- `docling/service_client/exceptions.py` [docling/service_client/exceptions.py]()
- `docling/service_client/client.py:88-99` [docling/service_client/client.py]()

---

## 9.5.14 Example Workflow (Summary)

1. Create a client instance (sync or async).
2. Build or prepare input sources (e.g., from file, URL).
3. Optionally specify conversion options and preferred output formats.
4. Choose a target type (in-body, cloud storage, zip).
5. Submit conversion job(s).
6. Monitor job status via watcher events.
7. Retrieve and process results (download or directly access).
8. Handle errors and exceptions appropriately.

---

## 9.5.15 Summary Table: Key Classes and Roles

| Class/Type                  | Role/Responsibility                                     | Location                      |
|-----------------------------|-------------------------------------------------------|-------------------------------|
| `AsyncDoclingServiceClient` | Async client interface for submitting and monitoring jobs | `docling/service_client/_async_client.py` [docling/service_client/_async_client.py]() |
| `DoclingServiceClient`      | Synchronous client wrapper for the async client       | `docling/service_client/client.py` [docling/service_client/client.py]() |
| `ConversionJob`             | Sync job handle for conversion task                    | `docling/service_client/job.py` [docling/service_client/job.py]() |
| `AsyncConversionJob`        | Async job handle for conversion task                   | `docling/service_client/job.py` [docling/service_client/job.py]() |
| `PollingWatcher`            | Poll-based status watcher for tasks                    | `docling/service_client/watchers.py` [docling/service_client/watchers.py]() |
| `WebSocketWatcher`          | WebSocket status watcher for tasks                      | `docling/service_client/watchers.py` [docling/service_client/watchers.py]() |
| `SourceType`                | Union of supported source inputs                        | `docling/service_client/client.py:120` [docling/service_client/client.py]() |
| `SubmitTarget`              | Union of supported target outputs                       | `docling/service_client/client.py:124` [docling/service_client/client.py]() |
| `CallbackSpec`              | HTTP progress callback specification                    | `docling/datamodel/service/callbacks.py` [docling/datamodel/service/callbacks.py]() |
| Request models (e.g. `ConvertDocumentsRequest`) | Payload models for submission              | `docling/datamodel/service/requests.py` [docling/datamodel/service/requests.py]() |
| Response models (e.g. `ConvertDocumentResponse`) | Result and status payloads                 | `docling/datamodel/service/responses.py` [docling/datamodel/service/responses.py]() |
| Exceptions                  | Rich error types for client-side error handling         | `docling/service_client/exceptions.py` [docling/service_client/exceptions.py]() |

---

# Additional Diagram: Bridging Natural Terms to Code for Request/Response

Diagram: "Bridging Natural Terms to Code for Request/Response"
```mermaid
flowchart TD
    subgraph Natural_Language_Space
        S1["Document Input Source"]
        S2["Conversion Options"]
        S3["Conversion Target"]
        R1["Conversion Result"]
        E1["Error Handling / Status Updates"]
    end

    subgraph Code_Entity_Space
        C1["ConvertDocumentsRequest"]
        C2["ConvertDocumentsOptions"]
        C3["SubmitTarget (InBodyTarget, ZipTarget, etc.)"]
        C4["ConvertDocumentResponse / PresignedUrlConvertResponse"]
        C5["TaskStatusResponse"]
        C6["ConversionError, TaskTimeoutError, etc."]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
    R1 --> C4
    E1 --> C5
    E1 --> C6
```

Sources:  
- `docling/datamodel/service/requests.py` [docling/datamodel/service/requests.py]()
- `docling/datamodel/service/options.py` [docling/datamodel/service/options.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()
- `docling/datamodel/service/responses.py` [docling/datamodel/service/responses.py]()
- `docling/service_client/exceptions.py` [docling/service_client/exceptions.py]()

---

### References for Further Reading

- See also Section 9.4 **Cloud and Serverless Deployment** for `docling-serve` API server setup.
- Section 9.1 **Threading and Concurrency** for underlying concurrency models used in clients.
- Section 9.2 **Error Handling and Partial Success** for detailed failure status categories.
- `docs/examples/service_client/README.md` for example usage scripts.
- `tests/test_service_client_sdk_unit.py` for unit tests illustrating client use cases.

---

# Sources

- `docling/service_client/client.py:1-229` [docling/service_client/client.py]()
- `docling/service_client/_async_client.py:1-202` [docling/service_client/_async_client.py]()
- `docling/service_client/job.py` [docling/service_client/job.py]()
- `docling/service_client/watchers.py` [docling/service_client/watchers.py]()
- `docling/datamodel/service/requests.py` [docling/datamodel/service/requests.py]()
- `docling/datamodel/service/responses.py` [docling/datamodel/service/responses.py]()
- `docling/datamodel/service/sources.py` [docling/datamodel/service/sources.py]()
- `docling/datamodel/service/targets.py` [docling/datamodel/service/targets.py]()
- `docling/datamodel/service/callbacks.py` [docling/datamodel/service/callbacks.py]()
- `docling/datamodel/service/options.py` [docling/datamodel/service/options.py]()
- `docling/service_client/exceptions.py` [docling/service_client/exceptions.py]()
- `docling/service_client/__init__.py` [docling/service_client/__init__.py]()
- `tests/test_service_client_sdk_unit.py` [tests/test_service_client_sdk_unit.py]()

---

# Page: KServe v2 Inference Integration

# KServe v2 Inference Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/kserve_transport_utils.py](docling/datamodel/kserve_transport_utils.py)
- [docling/datamodel/kserve_v2_options.py](docling/datamodel/kserve_v2_options.py)
- [docling/models/inference_engines/common/__init__.py](docling/models/inference_engines/common/__init__.py)
- [docling/models/inference_engines/common/kserve_v2_client_base.py](docling/models/inference_engines/common/kserve_v2_client_base.py)
- [docling/models/inference_engines/common/kserve_v2_grpc.py](docling/models/inference_engines/common/kserve_v2_grpc.py)
- [docling/models/inference_engines/common/kserve_v2_http.py](docling/models/inference_engines/common/kserve_v2_http.py)
- [docling/models/inference_engines/common/kserve_v2_utils.py](docling/models/inference_engines/common/kserve_v2_utils.py)
- [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py](docling/models/inference_engines/image_classification/api_kserve_v2_engine.py)
- [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py](docling/models/inference_engines/object_detection/api_kserve_v2_engine.py)
- [docling/models/stages/ocr/kserve_v2_ocr_model.py](docling/models/stages/ocr/kserve_v2_ocr_model.py)
- [tests/groundtruth_paths.py](tests/groundtruth_paths.py)
- [tests/test_api_kserve_v2_engine_scaffolding.py](tests/test_api_kserve_v2_engine_scaffolding.py)
- [tests/test_backend_webp.py](tests/test_backend_webp.py)
- [tests/test_e2e_nemotron_ocr_conversion.py](tests/test_e2e_nemotron_ocr_conversion.py)
- [tests/test_kserve_v2_ocr_integration.py](tests/test_kserve_v2_ocr_integration.py)

</details>



Docling integrates with **KServe v2-compatible** inference engines (such as Triton Inference Server and KServe) to enable remote model inference for key document AI tasks: object detection, image classification, and OCR. This integration allows Docling to delegate inference to external services over **gRPC** or **HTTP**, facilitating scalable and efficient ML workloads without requiring local model loading or GPU resources.

---

## Overview

The KServe v2 integration supports:

- **Object Detection:** Detecting layout regions and objects in document images.
- **Image Classification:** Classifying pictures as part of document enrichment.
- **Optical Character Recognition (OCR):** Extracting text from image regions.

These models are invoked by transmitting preprocessed tensor inputs to KServe v2 endpoints using either gRPC or HTTP protocols. This allows leveraging remote, centralized inference infrastructure transparently from Docling pipelines [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:36-38]().

### Key Features

- Support for both gRPC and HTTP transports for KServe v2 protocol.
- Automatic discovery of input/output tensor names by inspecting model metadata.
- A unified configuration mixin for specifying connection, authentication, TLS, and tuning parameters.
- Strict gating of remote connections behind an explicit `enable_remote_services` flag for security.
- Conversion utilities for encoding/decoding tensors and protobuf messages.
- Custom preprocessing suited for typical OCR inputs (e.g., batch dimension added to images).

Sources: [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:36-150](), [docling/datamodel/kserve_v2_options.py:12-103]()

---

## Architecture and Data Flow

The integration connects Docling pipeline stages to external remote inference services as follows:

```mermaid
flowchart TD
    subgraph "Local Docling Pipeline"
        PageBatch["Page Batch / Image(s)"]
        Preprocessor["_preprocess_image / _processor\n(Local Preprocessor)"]
        RemoteEngine["KserveV2OcrModel\n/ ApiKserveV2ObjectDetectionEngine\n/ ApiKserveV2ImageClassificationEngine"]
        KserveClient["KserveV2HttpClient / KserveV2GrpcClient\n(Transport Client)"]
        ParsedOutput["TextCell / BoundingBox / Classification Output"]
    end

    subgraph "Remote KServe Inference Server"
        InferenceEndpoint["KServe v2 Inference Endpoint"]
        ModelInstance["Model Instance"]
        PostProcess["Model Side Post-processing"]
    end

    PageBatch --> RemoteEngine
    RemoteEngine --> Preprocessor
    Preprocessor --> KserveClient
    KserveClient -- "gRPC / HTTP" --> InferenceEndpoint
    ModelInstance --> PostProcess --> KserveClient
    KserveClient --> ParsedOutput
```

- Docling sends a batch of pages or images to the remote engine.
- Each engine applies local preprocessing to align with model input specs, e.g., tensors shaped `(batch_size, H, W, C)` in uint8.
- The preprocessed tensors are sent via a KServe v2 transport client using either gRPC or HTTP protocols.
- The remote server processes requests and returns outputs as tensors.
- Docling decodes outputs and converts them into domain-specific objects like bounding boxes, text spans, or classification labels.

Sources: [docling/models/stages/ocr/kserve_v2_ocr_model.py:81-113](), [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:169-177](), [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py:146-169](), [docling/models/inference_engines/common/kserve_v2_grpc.py:181-192]()

---

## Configuration and Options

### Common KServe v2 Options (`KserveV2OptionsMixin`)

`KserveV2OptionsMixin` centralizes all the common configuration fields necessary for connecting to any KServe v2-compatible inference server supporting both HTTP and gRPC transports.

| Field                   | Type                      | Default         | Description                                                                                                     | Source                                             |
|-------------------------|---------------------------|-----------------|---------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| `url`                   | `str`                     | *Required*      | Endpoint URL for KServe v2 transport. HTTP URLs require `http(s)://host[:port]` or `host:port`. gRPC URLs accept `host:port`, `[ipv6]:port`, or `dns:///host:port` for advanced DNS load balancing. | [docling/datamodel/kserve_v2_options.py:21-28]() |
| `transport`             | `Literal["grpc","http"]`  | `"grpc"`        | Transport protocol to use for calls: either `grpc` or `http`.                                                 | [docling/datamodel/kserve_v2_options.py:43-49]() |
| `model_name`             | `Optional[str]`            | `None`          | Remote model name registered on the KServe endpoint. Defaults to repo ID derived name if omitted.               | [docling/datamodel/kserve_v2_options.py:30-36]() |
| `model_version`          | `Optional[str]`            | `None`          | Optional model version string; server default is used if omitted.                                              | [docling/datamodel/kserve_v2_options.py:38-41]() |
| `headers`                | `Dict[str,str]`            | `{}`            | Optional HTTP headers for authentication/routing when using HTTP transport.                                     | [docling/datamodel/kserve_v2_options.py:51-54]() |
| `grpc_metadata`          | `Dict[str,str]`            | `{}`            | Optional gRPC metadata headers for authentication/routing when using gRPC transport.                            | [docling/datamodel/kserve_v2_options.py:56-62]() |
| `grpc_use_tls`           | `bool`                    | `False`         | Use TLS for gRPC channels, otherwise plaintext (h2c).                                                          | [docling/datamodel/kserve_v2_options.py:64-70]() |
| `grpc_max_message_bytes` | `int`                     | 64MB            | Limits the maximum gRPC send/receive message size in bytes.                                                    | [docling/datamodel/kserve_v2_options.py:72-76]() |
| `grpc_channel_args`      | `List[Tuple[str,Any]]`     | `[]`            | Extra gRPC channel arguments, e.g. `('grpc.lb_policy_name','round_robin')` for load balancing with dns:/// URLs. | [docling/datamodel/kserve_v2_options.py:78-85]() |
| `use_binary_data`        | `bool`                    | `True`          | For gRPC enables binary_data tensor transfer, for HTTP enables binary framing transport.                       | [docling/datamodel/kserve_v2_options.py:87-93]() |
| `timeout`                | `float`                   | `60.0` seconds  | Request timeout for both HTTP and gRPC calls.                                                                  | [docling/datamodel/kserve_v2_options.py:95-98]() |
| `request_parameters`     | `Dict[str,Any]`            | `{}`            | Optional top-level request parameters passed to KServe inference requests.                                     | [docling/datamodel/kserve_v2_options.py:100-103]() |

Sources: [docling/datamodel/kserve_v2_options.py:12-103]()

---

### Supported Remote Engines and Their Options

| Model Type            | Engine Class                          | Options Class                                    | Description                                                        | Source                                           |
|-----------------------|-------------------------------------|-------------------------------------------------|--------------------------------------------------------------------|--------------------------------------------------|
| **Object Detection**   | `ApiKserveV2ObjectDetectionEngine`  | `ApiKserveV2ObjectDetectionEngineOptions`       | Remote object detection model over KServe v2 gRPC or HTTP endpoint | [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:36-150]() |
| **Image Classification**| `ApiKserveV2ImageClassificationEngine`| `ApiKserveV2ImageClassificationEngineOptions` | Remote image classification similarly using KServe v2 transport    | [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py:35-136]() |
| **OCR**               | `KserveV2OcrModel`                  | `KserveV2OcrOptions`                             | Remote OCR model using KServe v2; preprocesses PIL images suitably | [docling/models/stages/ocr/kserve_v2_ocr_model.py:34-150]() |

These engine classes proxy inference calls remotely, relying on the unified KServe transport configuration.

---

## Implementation Details

### Class Structure Overview

```mermaid
classDiagram
    class BaseOcrModel
    class KserveV2OcrModel {
        - _kserve_client: KserveV2Client
        + __init__()
        + _initialize_client()
        + _preprocess_image()
        + __call__()
    }
    class HfObjectDetectionEngineBase
    class ApiKserveV2ObjectDetectionEngine {
        - _kserve_client: KserveV2Client
        + initialize()
        + predict_batch()
    }
    class HfImageClassificationEngineBase
    class ApiKserveV2ImageClassificationEngine {
        - _kserve_client: KserveV2Client
        + initialize()
        + predict_batch()
    }
    class KserveV2Client <<interface>>{
       + get_model_metadata()
       + infer()
       + close()
    }
    class KserveV2HttpClient
    class KserveV2GrpcClient
    
    BaseOcrModel <|-- KserveV2OcrModel
    HfObjectDetectionEngineBase <|-- ApiKserveV2ObjectDetectionEngine
    HfImageClassificationEngineBase <|-- ApiKserveV2ImageClassificationEngine
    
    KserveV2Client <|.. KserveV2HttpClient
    KserveV2Client <|.. KserveV2GrpcClient
    
    KserveV2OcrModel ..> KserveV2Client : uses
    ApiKserveV2ObjectDetectionEngine ..> KserveV2Client : uses
    ApiKserveV2ImageClassificationEngine ..> KserveV2Client : uses
```

- `KserveV2OcrModel` inherits from `BaseOcrModel` and implements remote OCR inference by preprocessing images and sending them over KServe.
- `ApiKserveV2ObjectDetectionEngine` and `ApiKserveV2ImageClassificationEngine` inherit from HuggingFace base classes but override batch prediction to forward to remote endpoint.
- `KserveV2Client` interface abstracts transport; concrete implementations `KserveV2HttpClient` and `KserveV2GrpcClient` handle HTTP and gRPC respectively.
- Engine instances create their KServe client during initialization after validating options and remote service enablement.

Sources: [docling/models/stages/ocr/kserve_v2_ocr_model.py:35-140](), [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:36-150](), [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py:35-136](), [docling/models/inference_engines/common/kserve_v2_grpc.py:180-192]()

---

### gRPC Client (`KserveV2GrpcClient`)

- Uses Triton Inference Server’s gRPC API to perform inference.
- Validates and normalizes gRPC URLs supporting `dns:///` for advanced k8s service load balancing.
- Supports sending binary tensor data when enabled via `use_binary_data`.
- Converts numpy arrays to Triton protobuf structures and encodes/decodes bytes and numeric tensor types.
- Configures the gRPC channel with TLS and optional channel arguments for reliability and performance.
- Converts request parameters into Triton-specific parameter maps [docling/models/inference_engines/common/kserve_v2_grpc.py:42-138]().

---

### HTTP Client (`KserveV2HttpClient`)

- Implements the KServe v2 REST HTTP protocol using synchronous calls.
- Encodes tensors as JSON arrays or binary framed bytes with a special header `Inference-Header-Content-Length`.
- Decodes tensor outputs from JSON or binary frames into numpy arrays.
- Allows adding HTTP headers for authentication or routing when hitting secured inference endpoints [docling/models/inference_engines/common/kserve_v2_http.py:34-202]().

---

### OCR Model (`KserveV2OcrModel`)

- Extends `BaseOcrModel` for OCR inference via KServe v2.
- Preprocesses PIL images into numpy arrays shaped `(1, H, W, 3)` of type `uint8` to fit typical OCR model input expectations (e.g., RapidOCR on Triton).
- Sends only the first configured OCR language as a string tensor input; warns if multiple languages are specified.
- Converts returned bounding boxes, confidence scores, and text strings from model outputs into `TextCell` objects with proper coordinate translation.
- Checks that remote services are enabled before allowing communication [docling/models/stages/ocr/kserve_v2_ocr_model.py:35-171]().

---

## Remote Connection Security and Gating

- By default, all KServe v2 remote engine connections require an explicit `enable_remote_services=True` flag in pipeline options to prevent accidental or unsafe remote requests.
- If this flag is `False`, initialization raises `OperationNotAllowed` and prevents client creation.
- URLs are resolved differently depending on protocol:
  - HTTP URLs missing scheme get `http://` prepended.
  - gRPC URLs must be valid host-port combinations or use the `dns:///` schema for DNS-based load balancing.
- This design ensures safe, intentional usage of remote inference and allows advanced Kubernetes networking scenarios [docling/datamodel/kserve_transport_utils.py:9-17](), [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:62-66](), [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py:58-62](), [docling/models/inference_engines/common/kserve_v2_grpc.py:42-71]().

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Docling Natural Language Model Types"
        OCR["OCR"] --> OCRModel["KserveV2OcrModel"]
        ObjectDetection["Object Detection"] --> ObjDetEngine["ApiKserveV2ObjectDetectionEngine"]
        ImageClassif["Image Classification"] --> ImgClassEngine["ApiKserveV2ImageClassificationEngine"]
    end

    subgraph "Remote Transport Clients"
        OCRModel --> Client1["KserveV2GrpcClient / KserveV2HttpClient"]
        ObjDetEngine --> Client2["KserveV2GrpcClient / KserveV2HttpClient"]
        ImgClassEngine --> Client3["KserveV2GrpcClient / KserveV2HttpClient"]
    end

    OCR --> OCROpts["KserveV2OcrOptions"]
    ObjectDetection --> ObjDetOpts["ApiKserveV2ObjectDetectionEngineOptions"]
    ImageClassif --> ImgClassOpts["ApiKserveV2ImageClassificationEngineOptions"]

    Client1 -.-> CommonOpts["KserveV2OptionsMixin"]
    Client2 -.-> CommonOpts
    Client3 -.-> CommonOpts

    class OCROpts,ObjDetOpts,ImgClassOpts,CommonOpts fill:#fff,stroke:#000,stroke-width:1px
```

---

## Summary

Docling’s KServe v2 integration provides robust, standardized remote inference capabilities over gRPC and HTTP for three main model families: object detection, image classification, and OCR. A common options mixin unifies configuration, enabling secure, flexible connections with authentication and customizations. The modular client implementations handle transport, while engine classes locally preprocess inputs and post-process outputs. This architecture facilitates scalable distributed document AI workflows leveraging controller-managed KServe endpoints.

---

## Sources

- [docling/models/inference_engines/object_detection/api_kserve_v2_engine.py:36-150]()
- [docling/models/inference_engines/image_classification/api_kserve_v2_engine.py:35-136]()
- [docling/models/stages/ocr/kserve_v2_ocr_model.py:34-171]()
- [docling/datamodel/kserve_v2_options.py:12-103]()
- [docling/models/inference_engines/common/kserve_v2_grpc.py:42-138]()
- [docling/models/inference_engines/common/kserve_v2_grpc.py:180-192]()
- [docling/models/inference_engines/common/kserve_v2_http.py:34-202]()
- [docling/datamodel/kserve_transport_utils.py:9-17]()

---

# Page: docling-slim Package

# docling-slim Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-packages.sh](.github/scripts/build-packages.sh)
- [.github/scripts/release.sh](.github/scripts/release.sh)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.plans/active/.gitkeep](.plans/active/.gitkeep)
- [.plans/active/docling-slim.md](.plans/active/docling-slim.md)
- [.plans/archived/.gitkeep](.plans/archived/.gitkeep)
- [.plans/completed/.gitkeep](.plans/completed/.gitkeep)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/docling-client/README.md](packages/docling-client/README.md)
- [packages/docling-client/pyproject.toml](packages/docling-client/pyproject.toml)
- [packages/docling/pyproject.toml](packages/docling/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The `docling-slim` package is a modular, lightweight version of the Docling SDK and CLI. It provides the same core functionality as the standard `docling` package but with a minimal base dependency set, allowing users to install only the specific components (OCR engines, format backends, ML frameworks) required for their target environment.

## Overview

The introduction of `docling-slim` addresses the need for smaller deployment footprints, particularly in serverless and containerized environments. While the standard `docling` package remains available as a "meta-package" that installs a comprehensive set of defaults, `docling-slim` serves as the foundation for fine-grained dependency and feature management.

### Key Characteristics

- **Minimal Base**: The core package includes only 8 mandatory dependencies (~50MB), focusing on core data models, core I/O, and plugin infrastructure [pyproject.toml:48-59]().
- **Fine-grained Optional Extras**: Support for specialized formats (PDF, Office, Web), OCR engines, ML models, and CLI features are available as optional extras that users can select individually [pyproject.toml:75-232]().
- **Shared Source Code**: Both `docling` and `docling-slim` share the same underlying source code located in the `docling/` directory [packages/docling/pyproject.toml:50-55]().
- **Backwards Compatibility via Meta-Packages**: The traditional `docling` package acts as a meta-package depending on `docling-slim[standard]`, ensuring a smooth transition for existing users [packages/docling/pyproject.toml:50-55]().

These characteristics ensure a flexible and efficient deployment strategy tailored to user needs.

Sources: [pyproject.toml:5-59](), [packages/docling/pyproject.toml:5-55]()

---

## uv Workspace Structure

The Docling project uses a `uv` workspace to manage multiple related packages and enable seamless local development. This workspace includes:

- **`docling-slim`** (the base modular package) [pyproject.toml:6-6]()
- **`docling`** (meta-package depending on `docling-slim[standard]`) [packages/docling/pyproject.toml:6-55]()
- **`docling-client`** (meta-package depending on `docling-slim[service-client]` for remote conversion support) [packages/docling-client/pyproject.toml:6-51]()

The workspace allows these packages to reference the same source tree (`docling/`), enabling coordinated development and versioning.

### Repository Layout Diagram

```mermaid
graph TD
    subgraph Workspace_Root ["Workspace Root (docling-project/docling)"]
        W_PY["pyproject.toml (docling-slim config)"]
        UV_L["uv.lock"]
        
        subgraph Source_Code ["Source Code"]
            DC["docling/ (Python Module)"]
            CLI["docling/cli/"]
            DM["docling/datamodel/"]
        end

        subgraph Packages_Dir ["packages/"]
            direction TB
            D_META["packages/docling/pyproject.toml"]
            C_META["packages/docling-client/pyproject.toml"]
        end
    end

    W_PY -- "Defines Package: docling-slim" --> DC
    D_META -- "Depends on docling-slim[standard]" --> W_PY
    D_META -- "Provides Meta-Package: docling" --> DC
    C_META -- "Depends on docling-slim[service-client]" --> W_PY
    C_META -- "Provides Meta-Package: docling-client" --> DC

    style DC stroke-width:4px
```

This structure provides clear separation between core implementations, meta-packages, and manifests consistent dependency resolution using the `uv` lock file for reproducible builds.

Sources: [uv.lock:23-28](), [packages/docling/pyproject.toml:5-55](), [packages/docling-client/pyproject.toml:5-51]()

---

## Dependency Categorization

The `docling-slim` package organizes dependencies into a minimal base set plus various optional extras grouped by functionality.

### Minimal Base Dependencies

The minimal install includes core dependencies, delivering the fundamental SDK features:

| Dependency           | Purpose                                  |
|---------------------|------------------------------------------|
| `pydantic`          | Data validation and models [pyproject.toml:50-50]() |
| `pydantic-settings` | Configuration management [pyproject.toml:52-52]() |
| `docling-core`      | Core docling data structures and logic [pyproject.toml:51-51]() |
| `filetype`          | File type detection utility [pyproject.toml:53-53]() |
| `requests`          | HTTP client for remote services [pyproject.toml:54-54]() |
| `certifi`           | SSL certificate bundle [pyproject.toml:55-55]() |
| `pluggy`            | Plugin system for extensibility [pyproject.toml:56-56]() |
| `tqdm`              | Progress bars for CLI and processing loops [pyproject.toml:57-57]() |
| `langcodes`         | Language code standardization [pyproject.toml:58-58]() |

This ensures a compact (~50MB) base install with core capabilities.

Sources: [pyproject.toml:48-59]()

### Optional Extras Groups

The optional extras allow users to selectively add functionality. Below is a tabular summary:

| Category       | Extra Name                | Key Dependencies / Features                    |
|----------------|---------------------------|-----------------------------------------------|
| **Core**       | `convert-core`            | `numpy`, `pillow`, `rtree`, `scipy` <br> Fundamental image processing, numerical computation, and spatial indexing [pyproject.toml:79-84]() |
| **PDF**        | `format-pdf`              | `docling-parse`, `pypdfium2` <br> Advanced PDF parsing and rendering backend [pyproject.toml:96-105]() |
| **Office**     | `format-office`           | `python-docx`, `python-pptx`, `openpyxl` <br> DOCX, PPTX, XLSX extraction [pyproject.toml:108-123]() |
| **Web**        | `format-web`              | `beautifulsoup4`, `marko` <br> HTML and Markdown parsing [pyproject.toml:131-141]() |
| **Audio/Video**| `format-audio`, `format-video` | Whisper ASR models, speaker diarization, audio transcription [pyproject.toml:180-194]() |
| **OCR**        | `feat-ocr-rapidocr`, `feat-ocr-easyocr`, `feat-ocr-tesserocr` | Multiple OCR engines including RapidOCR, EasyOCR, and TesserOCR [pyproject.toml:199-221]() |

Sources: [pyproject.toml:48-232]()

---

## CLI and Dependency Integration

The CLI scripts `docling` and `docling-tools` are implemented in the `docling-slim` package [pyproject.toml:71-73](). However, to keep the base package minimal, CLI extra dependencies are optional and only installed if requested.

The `docling` meta-package re-declares these scripts to ensure proper linking in user environments (particularly for `uv tool install`) but delegates the implementation to `docling-slim` [packages/docling/pyproject.toml:63-69]().

### CLI Entry Point and Package Metadata Mapping

```mermaid
flowchart TD
    subgraph CLI_Entity_Space ["Code Entity Space"]
        CMD_MAIN["docling.cli.main:app"]
        CMD_TOOLS["docling.cli.tools:app"]
    end

    subgraph Package_Space ["Package Metadata"]
        SLIM_PY["pyproject.toml"]
        META_PY["packages/docling/pyproject.toml"]
    end

    SLIM_PY -- "defines project.scripts" --> CMD_MAIN
    SLIM_PY -- "defines project.scripts" --> CMD_TOOLS
    META_PY -- "re-declares project.scripts" --> CMD_MAIN
    META_PY -- "re-declares project.scripts" --> CMD_TOOLS
```

This arrangement provides a consistent CLI experience regardless of whether users install `docling` or just `docling-slim`.

Sources: [pyproject.toml:71-73](), [packages/docling/pyproject.toml:63-69]()

---

## Migration Guide

For existing `docling` users, migration to the new modular system is straightforward as `docling` acts as a meta-package pulling in the default standard extras of `docling-slim` [packages/docling/pyproject.toml:50-55]().

### From `docling` to `docling-slim`

If you previously installed with `pip install docling`, no action is necessary; you implicitly get `docling-slim[standard]`. However, for users who want finer control or a smaller installation, switching to installing `docling-slim` directly is recommended.

### Extras Mapping Table

| Old Extra          | New `docling-slim` Extra              | Description                             |
|--------------------|-------------------------------------|---------------------------------------|
| `easyocr`          | `feat-ocr-easyocr`                  | EasyOCR engine support [packages/docling/pyproject.toml:77-77]() |
| `vlm`              | `models-vlm-inline`                 | Vision Language Model inline support [packages/docling/pyproject.toml:80-80]() |
| `asr`              | `format-audio`                     | Audio transcription support [packages/docling/pyproject.toml:82-82]() |
| `remote-serving`   | `models-remote`                    | Remote model serving and inference [packages/docling/pyproject.toml:84-84]() |

Sources: [packages/docling/pyproject.toml:76-86]()

---

## Package Build and Release Workflow

The build and release process is centrally managed using `hatchling` and the `uv` tool:

- The `docling-slim` package is the main build target and contains all source code [pyproject.toml:1-6]().
- The `docling` and `docling-client` packages are meta-packages that ship no Python modules but manage dependency pins and extras [packages/docling/pyproject.toml:88-93](), [packages/docling-client/pyproject.toml:63-66]().
- Build artifacts are generated into separate `dist` subdirectories for each package for clean PyPI uploads [.github/workflows/pypi.yml:25-31]().
- Release scripts automatically sync version numbers across all three packages and update all `docling-slim` dependency pins to the release version [.github/scripts/release.sh:16-40]().

### Build and Release Diagram

```mermaid
flowchart TD
    subgraph Build_Steps
        B1["Build docling-slim"]
        B2["Build docling meta-package"]
        B3["Build docling-client meta-package"]
        R1["Update all versions to target release"]
        R2["Pin docling-slim deps in meta-packages"]
        R3["Upload to PyPI"]
    end

    B1 --> B2
    B1 --> B3
    B2 --> R1
    B3 --> R1
    R1 --> R2
    R2 --> R3
```

Sources: [.github/scripts/build-packages.sh](), [.github/scripts/release.sh:12-40](), [pyproject.toml:1-3](), [packages/docling/pyproject.toml:88-93](), [packages/docling-client/pyproject.toml:63-66]()

---

## Natural Language to Code Entity Mapping for docling-slim

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        NL_Description["docling-slim minimal base package"]
        NL_Extras["Optional extras (PDF, OCR, Office, Web, etc.)"]
        NL_Meta["docling and docling-client meta-packages"]
        NL_CLI["CLI commands: docling, docling-tools"]
        NL_Build["Build and Release"]
    end

    subgraph Code_Entity_Space
        CE_PYPROJ_S["pyproject.toml"]
        CE_PYPROJ_D["packages/docling/pyproject.toml"]
        CE_PYPROJ_DC["packages/docling-client/pyproject.toml"]
        CE_UVLOCK["uv.lock"]
        CE_CLI_MAIN["docling.cli.main:app"]
        CE_CLI_TOOLS["docling.cli.tools:app"]
        CE_RELEASE_SCRIPT[".github/scripts/release.sh"]
    end

    NL_Description --> CE_PYPROJ_S
    NL_Meta --> CE_PYPROJ_D
    NL_Meta --> CE_PYPROJ_DC
    NL_Extras --> CE_PYPROJ_S
    NL_CLI --> CE_CLI_MAIN
    NL_CLI --> CE_CLI_TOOLS
    NL_Build --> CE_RELEASE_SCRIPT

    CE_PYPROJ_D -- "depends on" --> CE_PYPROJ_S
    CE_PYPROJ_DC -- "depends on" --> CE_PYPROJ_S
    CE_PYPROJ_S -- "controlled by" --> CE_UVLOCK
```

Sources: [pyproject.toml](), [packages/docling/pyproject.toml](), [packages/docling-client/pyproject.toml](), [uv.lock](), [.github/scripts/release.sh]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/review/SKILL.md](.agents/skills/review/SKILL.md)
- [.agents/skills/skill-router.json](.agents/skills/skill-router.json)
- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check_skill_routes.py](.github/scripts/check_skill_routes.py)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/integrations/apify.md](docs/integrations/apify.md)
- [docs/reference/docling_document.md](docs/reference/docling_document.md)
- [docs/v2.md](docs/v2.md)
- [tests/test_api_vlm_engine.py](tests/test_api_vlm_engine.py)
- [tests/test_check_skill_routes.py](tests/test_check_skill_routes.py)
- [tests/test_e2e_ocr_conversion.py](tests/test_e2e_ocr_conversion.py)
- [tests/test_verify_utils.py](tests/test_verify_utils.py)
- [tests/verify_utils.py](tests/verify_utils.py)

</details>



This page provides a high-level guide for developers contributing to Docling. It covers the development environment setup, testing framework, ground truth data system, and continuous integration/continuous deployment (CI/CD) workflow. Detailed technical specifics are provided in the linked child pages.

---

## Development Environment Setup

Docling uses [uv](https://docs.astral.sh/uv/) as the primary package and project manager to ensure consistent environments and dependencies [AGENTS.md:46-51](). Setup typically includes:

```bash
# Clone repository and install all dependencies with extras
uv sync --frozen --group dev --all-extras --no-group docs --no-group examples

# Install pre-commit hooks and code quality enforcement
uv run prek install
```

The project enforces coding standards with **Ruff** for linting and formatting [ât .pre-commit-config.yaml:27-37](), **Tach** for module boundary checking [ât .pre-commit-config.yaml:51-56](), and **ty** for type checking [ât .pre-commit-config.yaml:46-50](), integrated with pre-commit hooks.

**Sources:** [`AGENTS.md:46-51`](), [`.pre-commit-config.yaml:27-56`](), [`Makefile:6-10`]()

---

## Testing Framework Architecture

Docling’s testing framework validates document conversion results across many input formats by comparing outputs against curated ground truth reference data [tests/test_e2e_ocr_conversion.py:123-130](). The framework supports both strict and fuzzy matching strategies to accommodate differences inherent in OCR and layout extraction outputs [tests/verify_utils.py:32-35]().

The test suite is managed with `pytest` [Makefile:59-60](), covering end-to-end conversions, ML models, and backend-specific exports [tests/test_e2e_ocr_conversion.py:31](). Pytest markers (e.g., `ml_ocr`) allow selective execution of resource-heavy tests [tests/test_e2e_ocr_conversion.py:31]().

### Conversion and Verification Flow Diagram

```mermaid
graph TB
    subgraph "TestInputs"
        inputData["tests/data/"] --> ocrTest["tests/test_e2e_ocr_conversion.py"]
        docData["tests/data/docx/"] --> wordTest["tests/test_backend_msword.py"]
    end

    subgraph "DocumentConversion"
        converter["DocumentConverter.convert()"] --> result["ConversionResult"]
    end

    subgraph "VerificationLogic"
        verifyV2["verify_conversion_result_v2()"] --> verifyDoc["verify_document()"]
        verifyDoc --> verifyText["verify_text()"]
        verifyText --> lev["levenshtein()"]
    end

    subgraph "GroundTruthStorage"
        jsonGt["*.json (DoclingDocument)"]
        mdGt["*.md, *.itxt"]
    end

    ocrTest --> converter
    result --> verifyV2
    jsonGt -.-> verifyDoc
    mdGt -.-> verifyV2
```

**Sources:** [`tests/test_e2e_ocr_conversion.py:31-131`](), [`tests/verify_utils.py:28-152`]()

---

## Verification Framework Overview

The verification framework ensures that Docling’s output matches expected results with high fidelity [tests/verify_utils.py:28-197](). Key components in [`tests/verify_utils.py`]():

| Name | Location | Description |
| :--- | :--- | :--- |
| `verify_conversion_result_v2` | [`tests/verify_utils.py:28`] | Entry point function to validate full conversion results against ground truth. |
| `verify_text` | [`tests/verify_utils.py:137`] | Compares text with optional fuzzy Levenshtein distance matching. |
| `levenshtein` | [`tests/verify_utils.py:113`] | Computes edit distance for fuzzy text matching. |
| `verify_table_v2` | [`tests/verify_utils.py:172`] | Validates table structures and cell contents. |
| `_assert_bbox_close` | [`tests/verify_utils.py:62`] | Checks bounding box coordinate closeness with tolerance. |

Several tolerance constants modulate strict versus fuzzy verification modes [tests/verify_utils.py:30-36]():
- `STRICT_BBOX_TOL_RATIO = 0.0025` [tests/verify_utils.py:32]()
- `FUZZY_BBOX_TOL_RATIO = 0.08` [tests/verify_utils.py:33-35]()
- `IMAGE_SIZE_TOL_RATIO = 0.015` [tests/verify_utils.py:36]()

For details, see [Testing Framework](#10.1).

**Sources:** [`tests/verify_utils.py:28-197`]()

---

## Ground Truth Data System

Ground truth (GT) data underpins regression testing and correctness validation by providing canonical document representations. GT files reside in `tests/data/` directories, including JSON files representing full `DoclingDocument` objects, Markdown (`*.md`) files, and indented text (`*.itxt`) [tests/verify_utils.py:4-20]().

Developers can regenerate GT data by setting environment variables during pytest execution [AGENTS.md:71-72]():
```bash
DOCLING_GEN_TEST_DATA=1 uv run pytest
```

For details, see [Ground Truth Data](#10.2).

**Sources:** [`tests/verify_utils.py:4-20`](), [`AGENTS.md:71-72`]()

---

## Continuous Integration and Development Workflow

Docling’s CI/CD pipeline uses GitHub Actions to run linting, formatting, type checking (`ty`), module boundary analysis (`Tach`), and test suites [ât .github/workflows/checks.yml](), [ât .pre-commit-config.yaml:46-62]().

Developers can run local checks via the Makefile:
```bash
make check      # Run read-only local checks
make validate   # Run hooks on current changeset
make test       # Run pytest suite
```

For details, see [CI/CD and Development Workflow](#10.3).

### CI/CD Workflow Overview Diagram

```mermaid
graph LR
    subgraph GitHubActions
        changes["CodeChanges"] --> lintJob["LintJob"]
        changes --> testJob["TestJob"]
    end

    subgraph DevTools
        ruffPrek["Ruff + prek"] --> lintJob
        pytestSuite["pytest tests/"] --> testJob
        tachCheck["Tach / ty check"] --> lintJob
    end
```

**Sources:** [`.github/workflows/checks.yml`](), [`Makefile:12-23`](), [ât .pre-commit-config.yaml:46-62]()

---

## Summary and Next Steps

This page introduced Docling’s development and testing infrastructure. Consult the child pages for complete technical specifications:
- [Testing Framework](#10.1) — Verification architecture, fuzzy matching, pytest markers, and test organization.
- [Ground Truth Data](#10.2) — Formats, generation, validation, and management of ground truth datasets.
- [CI/CD and Development Workflow](#10.3) — GitHub Actions configuration, linting, test matrix, and automation scripts.

---

# Bridging Natural Language Concepts to Core Code Entities

### Diagram 1: Conversion and Verification Pipeline Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        nlConv["Docling Document Conversion"]
        nlGT["Ground Truth Data"]
        nlVerify["Verification Framework"]
        nlTest["Test Execution"]
    end

    subgraph CodeEntitySpace
        codeConv["DocumentConverter.convert() (docling/document_converter.py)"]
        codeResult["ConversionResult (docling/document_converter.py)"]
        codeVerify["verify_conversion_result_v2() (tests/verify_utils.py:28)"]
        codeLev["levenshtein() (tests/verify_utils.py:113)"]
        codeGt["tests/data/.../groundtruth/*.json"]
        codeTest["tests/test_e2e_ocr_conversion.py"]
    end

    nlConv --> codeConv
    codeConv --> codeResult
    codeResult --> codeVerify
    codeVerify --> codeLev
    nlGT --> codeGt
    nlTest --> codeTest
    codeTest --> codeConv
```

### Diagram 2: CI/CD and Development Tools Association

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        nlCi["CI/CD Pipeline"]
        nlLint["Code Quality Enforcement"]
        nlTestRun["Test Execution"]
        nlBound["Module Boundaries"]
    end

    subgraph CodeEntitySpace
        codeActions[".github/workflows/checks.yml"]
        codeRuff["Ruff (pyproject.toml)"]
        codeTach["Tach (tach.toml)"]
        codePytest["pytest (tests/)"]
    end

    nlCi --> codeActions
    nlLint --> codeRuff
    nlTestRun --> codePytest
    nlBound --> codeTach
```

**Sources:**  
[`tests/verify_utils.py:28-197`](),  
[`tests/test_e2e_ocr_conversion.py:31-131`](),  
[`.pre-commit-config.yaml:27-62`](),  
[`Makefile:12-23`]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/integrations/apify.md](docs/integrations/apify.md)
- [docs/reference/docling_document.md](docs/reference/docling_document.md)
- [docs/v2.md](docs/v2.md)
- [tests/test_e2e_conversion.py](tests/test_e2e_conversion.py)
- [tests/test_e2e_ocr_conversion.py](tests/test_e2e_ocr_conversion.py)
- [tests/test_interfaces.py](tests/test_interfaces.py)
- [tests/test_verify_utils.py](tests/test_verify_utils.py)
- [tests/verify_utils.py](tests/verify_utils.py)

</details>



This page details Docling's verification infrastructure, covering verification utilities like `verify_conversion_result_v2` [tests/verify_utils.py](), fuzzy matching algorithms [tests/verify_utils.py:113-152](), pytest markers [tests/test_e2e_ocr_conversion.py:31](), fakes, and overall test organization patterns. For related topics, see [10.2 Ground Truth Data]() and [10.3 CI/CD and Development Workflow]().

## Purpose and Scope

The testing framework validates that Docling's conversions produce expected outputs across document formats and pipelines. It provides:
- Precision control and fuzzy matching for text, bounding boxes, and images [tests/verify_utils.py:30-36]().
- A hierarchy of verification functions validating documents at multiple abstraction levels [tests/verify_utils.py]().
- Test patterns for format-specific backends, pipelines, and VLM models [tests/test_e2e_ocr_conversion.py:64-130]().
- Use of pytest markers for selective execution of subset tests (e.g., ML-based OCR or VLM tests) [tests/test_e2e_ocr_conversion.py:31]().
- Fakes and mocks for external services [tests/test_interfaces.py:84-100]().

Sources: [tests/verify_utils.py:1-225](), [tests/test_e2e_ocr_conversion.py:1-130]()

## Core Verification Architecture

Docling employs a compositional verification strategy for asserting conversion correctness. High-level tests invoke `verify_conversion_result_v2` to validate a `ConversionResult` [tests/datamodel/document.py]() instance, which internally dispatches comparisons of pages, tables, pictures, and text items.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL["Run E2E OCR Conversion Tests"]
    end

    subgraph "TestEntryPoints"
        TE["test_e2e_conversions() <br/> [tests/test_e2e_ocr_conversion.py:64-131]"]
        DC["DocumentConverter.convert() <br/> [docling/document_converter.py]"]
        CR["ConversionResult <br/> [docling/datamodel/document.py]"]
    end

    subgraph "TopLevelVerification"
        VCv2["verify_conversion_result_v2() <br/> [tests/verify_utils.py]"]
    end

    subgraph "ComponentVerification"
        VC["verify_cells() <br/> [tests/verify_utils.py:154-169]"]
        VD["verify_docitems() <br/> [tests/verify_utils.py]"]
        VT["verify_table_v2() <br/> [tests/verify_utils.py:172-197]"]
    end

    subgraph "PrimitiveOperations"
        VText["verify_text() <br/> [tests/verify_utils.py:137-152]"]
        Lev["levenshtein() <br/> [tests/verify_utils.py:113-134]"]
    end

    NL --> TE
    TE --> DC
    DC --> CR
    CR --> VCv2
    VCv2 --> VC
    VCv2 --> VD
    VD --> VT
    VD --> VText
    VT --> VText
    VText --> Lev
```

**Data flow explanation**:
- Test routines call `DocumentConverter.convert()` to produce a `ConversionResult` [tests/test_e2e_ocr_conversion.py:121]().
- `verify_conversion_result_v2` inspects status, page counts, and structural items.
- It delegates to component-level checks (`verify_cells`, `verify_docitems`, `verify_table_v2`) [tests/verify_utils.py:154-197]().
- Text verification uses `verify_text` with Levenshtein distance calculations for fuzzy comparisons [tests/verify_utils.py:113-152]().

Sources: [tests/verify_utils.py:1-225](), [tests/test_e2e_ocr_conversion.py:64-130]()

## Precision and Configuration Constants

Global constants defined in test utilities control numerical precision and layout tolerance ratios:

| Constant | Value | Description |
| --- | --- | --- |
| `COORD_PREC` | `2` | Decimal places for bounding box coordinate rounding [tests/verify_utils.py:30]() |
| `CONFID_PREC` | `3` | Decimal places for confidence score rounding [tests/verify_utils.py:31]() |
| `STRICT_BBOX_TOL_RATIO` | `0.0025` | Relative tolerance for bounding box differences in strict mode [tests/verify_utils.py:32]() |
| `FUZZY_BBOX_TOL_RATIO` | `0.08` | Higher tolerance for bounding box differences in fuzzy OCR mode [tests/verify_utils.py:33-35]() |
| `IMAGE_SIZE_TOL_RATIO` | `0.015` | Approximate allowance (~1.5%) for image size cross-platform variance [tests/verify_utils.py:36]() |

Sources: [tests/verify_utils.py:30-36]()

## Text Verification and Fuzzy Matching

Text verification switches between strict equality and approximate matching depending on the `fuzzy` flag and threshold.

### Levenshtein Distance Implementation

An optimized edit distance algorithm `levenshtein()` [tests/verify_utils.py:113-134]() uses rolling row buffers (`previous_row`, `current_row`) to reduce memory overhead:

```mermaid
graph LR
    A["verify_text(gt, pred, fuzzy) <br/> [tests/verify_utils.py:137-152]"] --> B{"len(gt) == 0 or not fuzzy?"}
    B -- "Yes" --> C["Assert exact line equality"]
    B -- "No" --> D["levenshtein(gt, pred) <br/> [tests/verify_utils.py:113-134]"]
    D --> E["Calculate diff = dist / len(gt)"]
    E --> F{"diff < fuzzy_threshold?"}
    F -- "Yes" --> G["Pass"]
    F -- "No" --> H["AssertionError"]
```

Sources: [tests/verify_utils.py:113-152]()

## Document-Level Verification Functions

### verify_docitems and Image/BBox Validation

`verify_docitems` [tests/test_verify_utils.py:13-15]() inspects text items, table structures, and picture nodes within a `DoclingDocument`:
- **Image Size Verification**: Evaluates true vs predicted image dimensions [tests/test_verify_utils.py:145-170](). Strict mode enforces a 1.5% maximum difference threshold. Fuzzy mode bypasses image size checks to accommodate LibreOffice rendering variations across platforms [tests/test_verify_utils.py:172-187]().
- **Bounding Box Comparison**: `_assert_bbox_close()` validates coordinate origins and edge values (`l`, `t`, `r`, `b`) against defined tolerances [tests/verify_utils.py:62-94]().

Sources: [tests/verify_utils.py:62-94](), [tests/test_verify_utils.py:13-187]()

## Top-Level Conversion Result Verification

### verify_conversion_result_v2

`verify_conversion_result_v2` serves as the primary verification entry point in end-to-end tests (e.g., `tests/test_e2e_ocr_conversion.py` and `tests/test_interfaces.py`). It validates:
- Conversion status success [tests/verify_utils.py]().
- Document content items via `verify_docitems` [tests/verify_utils.py]().
- Cell counts via `verify_cells` [tests/verify_utils.py:154-169]().

Sources: [tests/verify_utils.py:154-225](), [tests/test_e2e_ocr_conversion.py:123-130]()

## Test Organization and Examples

### E2E OCR and Pipeline Tests

End-to-end suites like `tests/test_e2e_ocr_conversion.py` test combinations of OCR options (`TesseractOcrOptions`, `EasyOcrOptions`, `RapidOcrOptions`, `OcrMacOptions`) [tests/test_e2e_ocr_conversion.py:68-84](). They instantiate a `DocumentConverter` with custom `PdfPipelineOptions` and verify outputs using `verify_conversion_result_v2` with `fuzzy=True` [tests/test_e2e_ocr_conversion.py:44-130]().

### Pytest Markers and Fakes

- **Markers**: Tests use markers such as `pytest.mark.ml_ocr` to group machine learning OCR tests [tests/test_e2e_ocr_conversion.py:31]().
- **Mocks and Fakes**: Lightweight classes like `_DummyVlm` mock model behaviors for testing interface contracts without heavy model weights [tests/test_interfaces.py:84-100]().

```mermaid
graph TD
    subgraph "SystemComponents"
        DC["DocumentConverter <br/> [docling/document_converter.py]"]
        CR["ConversionResult <br/> [docling/datamodel/document.py]"]
        VC2["verify_conversion_result_v2() <br/> [tests/verify_utils.py]"]
        VD["verify_docitems() <br/> [tests/verify_utils.py]"]
        VT["verify_table_v2() <br/> [tests/verify_utils.py:172-197]"]
        VTXT["verify_text() <br/> [tests/verify_utils.py:137-152]"]
    end

    DC -->|"produces"| CR
    CR -->|"verified by"| VC2
    VC2 -->|"dispatches to"| VD
    VD -->|"checks table grid"| VT
    VD -->|"checks text content"| VTXT
    VT -->|"compares cells"| VTXT
```

Sources: [tests/test_e2e_ocr_conversion.py:31-130](), [tests/test_interfaces.py:84-100](), [tests/verify_utils.py:137-197]()

---

# Page: Ground Truth Data

# Ground Truth Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/epub/groundtruth/epub_purvis_poetry.epub.json](tests/data/epub/groundtruth/epub_purvis_poetry.epub.json)
- [tests/data/epub/groundtruth/epub_purvis_poetry.epub.md](tests/data/epub/groundtruth/epub_purvis_poetry.epub.md)
- [tests/data/html/groundtruth/hyperlink_05.html.json](tests/data/html/groundtruth/hyperlink_05.html.json)
- [tests/data/html/groundtruth/wiki_duck.html.itxt](tests/data/html/groundtruth/wiki_duck.html.itxt)
- [tests/data/html/groundtruth/wiki_duck.html.json](tests/data/html/groundtruth/wiki_duck.html.json)
- [tests/data/html/groundtruth/wiki_duck.html.md](tests/data/html/groundtruth/wiki_duck.html.md)
- [tests/data/pdf/groundtruth/2203.01017v2.json](tests/data/pdf/groundtruth/2203.01017v2.json)
- [tests/data/pdf/groundtruth/2203.01017v2.md](tests/data/pdf/groundtruth/2203.01017v2.md)
- [tests/data/pdf/groundtruth/2206.01062.json](tests/data/pdf/groundtruth/2206.01062.json)
- [tests/data/pdf/groundtruth/2206.01062.md](tests/data/pdf/groundtruth/2206.01062.md)
- [tests/data/pdf/groundtruth/2305.03393v1.json](tests/data/pdf/groundtruth/2305.03393v1.json)
- [tests/data/pdf/groundtruth/2305.03393v1.md](tests/data/pdf/groundtruth/2305.03393v1.md)
- [tests/data/pdf/groundtruth/redp5110_sampled.json](tests/data/pdf/groundtruth/redp5110_sampled.json)
- [tests/data/pdf/groundtruth/redp5110_sampled.md](tests/data/pdf/groundtruth/redp5110_sampled.md)
- [tests/data/pdf/groundtruth/table_misidentified_as_form.json](tests/data/pdf/groundtruth/table_misidentified_as_form.json)
- [tests/data/pdf/groundtruth/table_misidentified_as_form.md](tests/data/pdf/groundtruth/table_misidentified_as_form.md)
- [tests/data/pdf/groundtruth/table_mislabeled_as_picture.json](tests/data/pdf/groundtruth/table_mislabeled_as_picture.json)
- [tests/data/pdf/groundtruth/table_mislabeled_as_picture.md](tests/data/pdf/groundtruth/table_mislabeled_as_picture.md)
- [tests/data/ppt/groundtruth/legacy_sample.ppt.json](tests/data/ppt/groundtruth/legacy_sample.ppt.json)
- [tests/data/pptx/groundtruth/powerpoint_bad_text.pptx.json](tests/data/pptx/groundtruth/powerpoint_bad_text.pptx.json)
- [tests/data/pptx/groundtruth/powerpoint_comments.pptx.json](tests/data/pptx/groundtruth/powerpoint_comments.pptx.json)
- [tests/data/pptx/groundtruth/powerpoint_issue_2663.pptx.json](tests/data/pptx/groundtruth/powerpoint_issue_2663.pptx.json)
- [tests/data/pptx/groundtruth/powerpoint_malformed_pictures.pptx.json](tests/data/pptx/groundtruth/powerpoint_malformed_pictures.pptx.json)
- [tests/data/pptx/groundtruth/powerpoint_sample.pptx.json](tests/data/pptx/groundtruth/powerpoint_sample.pptx.json)
- [tests/data/pptx/groundtruth/powerpoint_unrecognized_shape.pptx.json](tests/data/pptx/groundtruth/powerpoint_unrecognized_shape.pptx.json)
- [tests/data/pptx/groundtruth/pptx_chart.pptx.itxt](tests/data/pptx/groundtruth/pptx_chart.pptx.itxt)
- [tests/data/pptx/groundtruth/pptx_chart.pptx.json](tests/data/pptx/groundtruth/pptx_chart.pptx.json)
- [tests/data/pptx/groundtruth/pptx_chart.pptx.md](tests/data/pptx/groundtruth/pptx_chart.pptx.md)
- [tests/data/pptx/sources/pptx_chart.pptx](tests/data/pptx/sources/pptx_chart.pptx)

</details>



This page documents the ground truth data system used for testing and validating Docling's document conversion pipelines. Ground truth files serve as reference outputs for regression testing, ensuring that changes to backends, models, or pipelines produce consistent, expected results.

For information about the testing framework that uses this ground truth data, see [Testing Framework](#10.1). For details on CI/CD workflows, see [CI/CD and Development Workflow](#10.3).

## Purpose and Scope

The ground truth system provides:
- **Reference outputs** in multiple formats (JSON, Markdown, DocTags, Indented Text, pages metadata) for test documents.
- **Verification infrastructure** (`[tests/verify_utils.py]`) to compare conversion results against expected outputs.
- **Fuzzy matching** techniques to tolerate minor deviations in OCR and other non-deterministic text extraction.
- **Regeneration capabilities** (`GEN_TEST_DATA`) to update ground truth data when intentional changes occur in conversion behavior.

Ground truth files are stored alongside test data, version-controlled for traceability, and used in both unit and end-to-end tests to ensure stable results.

Sources: [tests/verify_utils.py:1-45](), [tests/data/pdf/groundtruth/2206.01062.json:1-9]()

---

## Ground Truth File Types

Docling's ground truth data covers several complementary file formats per document test case, each providing different views or layers of the expected output for validation.

### Summary of Ground Truth Formats

```mermaid
graph TB
    InputDoc["InputDocument<br/>(PDF, DOCX, XLSX, etc.)"]
    
    subgraph "Code Entity & File Space"
        GTJson["JSON Ground Truth<br/>schema_name: DoclingDocument<br/>{filename}.json"]
        GTMarkdown["Markdown Ground Truth<br/>Markdown Export<br/>{filename}.md"]
        GTDocTags["DocTags GT<br/>Tagged Layout Structure<br/>{filename}.doctags.txt"]
        GTIndentedText["Indented Text GT<br/>Outline Structure<br/>{filename}.itxt"]
        GTPagesMeta["Pages Metadata<br/>_TestPagesMeta<br/>{filename}.pages.meta.json"]
    end
    
    subgraph "Engine-Specific Variants"
        GTJsonOCR["OCR JSON Variant<br/>{filename}.{engine}.json"]
        GTMarkdownOCR["OCR Markdown Variant<br/>{filename}.{engine}.md"]
    end
    
    InputDoc --> GTJson
    InputDoc --> GTMarkdown
    InputDoc --> GTDocTags
    InputDoc --> GTIndentedText
    InputDoc --> GTPagesMeta
    
    InputDoc -.->|OCR Pipeline Tests| GTJsonOCR
    InputDoc -.->|OCR Pipeline Tests| GTMarkdownOCR
```

- **JSON Ground Truth (`.json`)**: Full `DoclingDocument` serialization capturing all layers — text, tables, pictures, groups, provenance (page numbers, bounding boxes) [tests/data/pdf/groundtruth/2206.01062.json:1-9]().
- **Markdown Ground Truth (`.md`)**: Human-readable text export reflecting high-level content structure [tests/data/pdf/groundtruth/2206.01062.md:1-20]().
- **DocTags (`.doctags.txt`)**: Tagged representation with embedded spatial coordinates for layout validation [tests/data/pdf/groundtruth/2206.01062.doctags.txt:1-24]().
- **Indented Text (`.itxt`)**: Plain text outline showing hierarchical structure via indentation [tests/data/pptx/groundtruth/pptx_chart.pptx.itxt:1-9]().
- **Pages Metadata (`.pages.meta.json`)**: Summary per page of extracted cells count for low-level verification (`_TestPagesMeta`).

For OCR-powered pipelines, per-engine variants of `.json` and `.md` ground truth files exist, e.g., `filename.easyocr.json`.

Sources: [tests/data/pdf/groundtruth/2206.01062.json:1-9](), [tests/data/pdf/groundtruth/2206.01062.md:1-20](), [tests/data/pptx/groundtruth/pptx_chart.pptx.itxt:1-9](), [tests/verify_utils.py:35-41]()

---

## File Structure and Locations

Ground truth files are organized under `tests/data/` following the input format and document type hierarchy:

```
tests/data/
├── pdf/
│   └── groundtruth/
│       ├── 2206.01062.json                # JSON DoclingDocument output
│       ├── 2206.01062.md                  # Markdown text export
│       └── 2206.01062.doctags.txt         # DocTags structural and layout tags
├── docx/
│   └── groundtruth/
│       ├── unit_test_formatting.docx.json # JSON DoclingDocument for DOCX
│       └── unit_test_formatting.docx.md   # Markdown representation
└── xlsx/
    └── groundtruth/
        ├── xlsx_01.xlsx.json              # Excel JSON ground truth
        └── xlsx_01.xlsx.itxt              # Indented text view
```

Each test document typically has a parallel set of ground truth files capturing multiple export formats for cross-verification and robust testing.

Sources: [tests/data/pdf/groundtruth/2206.01062.json:1-4](), [tests/data/pdf/groundtruth/2203.01017v2.json:1-4](), [tests/data/pdf/groundtruth/redp5110_sampled.json:1-4]()

---

## JSON Ground Truth Format

### DoclingDocument JSON Schema Overview

The core ground truth format is a JSON serialization of the `DoclingDocument` data model version `"1.10.0"`. This captures document content with hierarchical relations and rich metadata.

```mermaid
graph TB
    subgraph "DoclingDocument Model"
        Schema["schema_name: 'DoclingDocument'<br/>version: '1.10.0'"]
        Name["name: document identifier"]
        Origin["origin: DocumentOrigin<br/>- mimetype<br/>- binary_hash<br/>- filename"]
    end
    
    subgraph "Content Layers"
        Body["body: GroupItem<br/>Main semantic content flow"]
        Furniture["furniture: GroupItem<br/>Headers, footers, decorations"]
    end
    
    subgraph "Content Collections"
        Texts["texts: List[TextItem]<br/>Paragraphs, headers, list items"]
        Tables["tables: List[TableItem]<br/>Full table data and cells"]
        Pictures["pictures: List[PictureItem]<br/>Images with classification"]
        Groups["groups: List[GroupItem]<br/>Structural units: sheets, lists, form areas"]
    end
    
    subgraph "Item Properties"
        Prov["prov: List[ProvenanceItem]<br/>page_no, bbox, charspan"]
        Label["label: DocItemLabel<br/>Item classification"]
        TextContent["text / orig: str<br/>Content string"]
        Enum["enumerated / marker: bool / str<br/>List item flags"]
    end
    
    Schema --> Name
    Schema --> Origin
    Schema --> Body
    Schema --> Furniture
    
    Body --> Texts
    Body --> Tables
    Body --> Pictures
    Body --> Groups
    
    Texts --> Prov
    Texts --> Label
    Texts --> TextContent
    Texts --> Enum
```

- Each top-level collection (`texts`, `tables`, `pictures`, `groups`) stores relevant content nodes.
- References (`$ref`) connect hierarchical structures, e.g., body children list refer to `texts` or `groups`.
- Provenance includes bounding boxes with coordinates (`l`, `t`, `r`, `b`) in a fixed coordinate system (`TOPLEFT` or `BOTTOMLEFT`).
- List items include enumeration flags and textual markers (e.g., bullets or numbers).
- Spatial and content fidelity is preserved to enable accurate verification and downstream use.

| Field               | Description                   | Example                                                    |
|---------------------|-------------------------------|------------------------------------------------------------|
| `schema_name`        | Document schema identifier    | `"DoclingDocument"`                                        |
| `version`            | Schema version string         | `"1.10.0"`                                                |
| `origin.binary_hash` | Hash of source file binary    | `7156212269791437020`                                      |
| `body.children`      | List of references to content nodes | `{"$ref": "#/texts/0"}`                                |
| `texts[n].label`     | Classification label of item  | `"list_item"`, `"section_header_level_1"`                 |
| `texts[n].prov`      | Provenance objects            | `{ "page_no": 1, "bbox": {"l": 129.78, ...} }`            |

Example JSON ground truth documents can reference thousands of content items hierarchically connected via JSON pointers.

Sources: [tests/data/pdf/groundtruth/2206.01062.json:1-329](), [tests/data/pptx/groundtruth/pptx_chart.pptx.json:1-125]()

---

## DocTags Ground Truth Format

The `.doctags.txt` format offers a tagged hierarchical text representation with embedded spatial location metadata via tags `<loc_xxx>`.

Example snippet from `2206.01062.doctags.txt`:

```text
<section_header_level_1><loc_88><loc_53><loc_413><loc_75>DocLayNet: A Large Human-Annotated Dataset for Document-Layout Analysis</section_header_level_1>
<picture><loc_263><loc_156><loc_454><loc_333><caption><loc_260><loc_341><loc_457><loc_353>Figure 1: Four examples of complex page layouts across different document categories</caption></picture>
```

- Tags such as `<section_header_level_1>`, `<picture>`, `<caption>` denote semantic and structural elements.
- Location tags `<loc_start><loc_end>` encode element bounding coordinates.
- This format is designed for visual debugging and precise layout verification of structural elements.

Sources: [tests/data/pdf/groundtruth/2206.01062.doctags.txt:1-10]()

---

## Verification System Architecture

Docling's verification system uses a layered verification process that compares a `ConversionResult` produced by pipelines with ground truth files via functions defined in `[tests/verify_utils.py]()`.

```mermaid
graph TB
    subgraph "Test Execution Space"
        TestFunc["End-to-End Test<br/>test_e2e_*"]
        Converter["DocumentConverter<br/>.convert()"]
        ConvResult["ConversionResult<br/>(document, pages, status)"]
    end
    
    subgraph "Verification Orchestrator"
        MainVerify["verify_conversion_result_v2()<br/>[tests/verify_utils.py]"]
        VerifyDoc["verify_document()<br/>[tests/verify_utils.py]"]
        GenFlag["GEN_TEST_DATA: bool<br/>Regeneration Flag"]
    end
    
    subgraph "Specialized Validators"
        VerifyDocItems["verify_docitems()<br/>[tests/verify_utils.py]"]
        VerifyCells["verify_cells()<br/>[tests/verify_utils.py]"]
        VerifyExport["verify_export()<br/>[tests/verify_utils.py]"]
    end
    
    subgraph "Content & Entity Validators"
        VerifyText["verify_text()<br/>[tests/verify_utils.py]"]
        VerifyTable["verify_table_v2()<br/>[tests/verify_utils.py]"]
        VerifyImage["verify_picture_image_v2()<br/>[tests/verify_utils.py]"]
        Levenshtein["levenshtein()<br/>Fuzzy Edit Distance"]
    end
    
    TestFunc --> Converter
    Converter --> ConvResult
    ConvResult --> MainVerify
    
    MainVerify --> VerifyDoc
    VerifyDoc --> VerifyDocItems
    VerifyDoc --> VerifyCells
    
    VerifyDocItems --> VerifyText
    VerifyDocItems --> VerifyTable
    VerifyDocItems --> VerifyImage
    
    TestFunc --> VerifyExport
```

- `verify_conversion_result_v2()` is the principal function called after conversion [tests/verify_utils.py:118-133](). It dispatches checks to document structure, pages metadata, and export validations.
- Text verification accounts for OCR variability using `levenshtein()` distance fuzzy matching thresholds [tests/verify_utils.py:27-75]().
- Tables and images receive specialized validation comparing grid structure, headers, cell labels, image modes and sizes via `verify_table_v2()` and `verify_picture_image_v2()`.
- The regeneration mode (`GEN_TEST_DATA`) allows automatic overwrite of ground truth files when intentional changes to parsing behavior occur.

Sources: [tests/verify_utils.py:27-203]()

---

## Core Verification Workflows

### 1. Structure Verification (`verify_docitems`)

- Iterates all `DoclingDocument` items (texts, tables, pictures, groups).
- Verifies bounding boxes with configurable tolerances relative to page dimensions:
  - Standard tolerance roughly 0.25%.
  - Fuzzy tolerance up to 0.6% for OCR or unstable pipelines.
- Checks table structures including row/column counts, cell text content, column/row header flags, and section headers within rows via `verify_table_v2()`.
- Validates picture items comparing image mode (e.g. RGB, L) and size ranges via `verify_picture_image_v2()`.
- Text verification applies Levenshtein fuzzy matching (`verify_text()`) to accommodate minor OCR errors.

### 2. Fuzzy Text Matching

- Employs `levenshtein()` edit distance between ground truth and output strings.
- Default threshold around 0.4 permits some character errors while flagging major mismatches.
- Adaptive for OCR pipelines that are inherently probabilistic.

### 3. Page Metadata Verification (`verify_cells`)

- Uses `_TestPagesMeta` tracking structure to count `num_cells` extracted per page.
- Ensures consistent low-level page parsing and cell detection.
- Validates that code updates do not silently cause missing or added page cells.

Sources: [tests/verify_utils.py:27-115](), [tests/test_backend_msword.py:31-36]()

---

## Ground Truth Generation Workflow

Developers regenerate ground truth data when pipeline updates or backend fixes require refreshing the baseline outputs.

Typical workflow to regenerate ground truth:

```mermaid
graph TB
    Setup["Initialize DocumentConverter<br/>with PipelineOptions"]
    Convert["Convert input document<br/>producing DoclingDocument"]
    Generate["Generate & Save GT Files:<br/>.json, .md, .doctags.txt, .itxt, .pages.meta.json"]
    
    Setup --> Convert --> Generate
```

- Setting the `GEN_TEST_DATA` configuration flag enables regeneration via verification code paths [tests/test_backend_msword.py:31-36]().
- Ground truth files are saved atomically to appropriate test data directories under `tests/data/`.
- Regeneration occurs primarily from CLI or test utilities in CI or development environments.
- Developers should review git diffs carefully to confirm intentional changes before committing updated ground truth files.

Sources: [tests/test_backend_msword.py:31-36](), [tests/test_e2e_ocr_conversion.py:41-58](), [tests/verify_utils.py:23-24]()

---

# Summary

The ground truth data system in Docling provides a comprehensive, multi-format baseline for verifying document conversions across PDF, Office, and other document backends. It supports textual, structural, and visual verification with a flexible regeneration workflow essential for continuous delivery and improvement.

This leaf page completes section 10.2, detailing the ground truth file formats, storage layout, and verification infrastructure. For related topics, explore the [Testing Framework](#10.1) page on verification and tests, and [CI/CD and Development Workflow](#10.3) on automated testing pipelines.

---

# References for This Page

- `tests/data/pdf/groundtruth/2206.01062.json:1-329`  
- `tests/data/pdf/groundtruth/2206.01062.md:1-20`  
- `tests/data/pdf/groundtruth/2206.01062.doctags.txt:1-24`  
- `tests/data/pdf/groundtruth/2203.01017v2.json:1-350`  
- `tests/data/pptx/groundtruth/pptx_chart.pptx.itxt:1-9`
- `tests/verify_utils.py:23-115,118-203`  
- `tests/test_backend_msword.py:31-36,79-126`  
- `tests/test_e2e_ocr_conversion.py:41-58,114-119`

---

# Page: CI/CD and Development Workflow

# CI/CD and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CI_LABELS.md](.github/CI_LABELS.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/actions/run-bobshell/action.yml](.github/actions/run-bobshell/action.yml)
- [.github/ai-triage/custom_modes.yaml](.github/ai-triage/custom_modes.yaml)
- [.github/ai-triage/review-prompt.md](.github/ai-triage/review-prompt.md)
- [.github/ai-triage/triage-prompt.md](.github/ai-triage/triage-prompt.md)
- [.github/dco.yml](.github/dco.yml)
- [.github/dprint.json](.github/dprint.json)
- [.github/mergify.yml](.github/mergify.yml)
- [.github/scripts/ai_pr_event.py](.github/scripts/ai_pr_event.py)
- [.github/scripts/ai_pr_review.py](.github/scripts/ai_pr_review.py)
- [.github/scripts/ai_pr_triage.py](.github/scripts/ai_pr_triage.py)
- [.github/scripts/build-packages.sh](.github/scripts/build-packages.sh)
- [.github/scripts/groundtruth_diff.py](.github/scripts/groundtruth_diff.py)
- [.github/scripts/pr_approval_reminder.py](.github/scripts/pr_approval_reminder.py)
- [.github/scripts/pr_topic_labels.py](.github/scripts/pr_topic_labels.py)
- [.github/scripts/release.sh](.github/scripts/release.sh)
- [.github/scripts/run_pr_fast_checks.py](.github/scripts/run_pr_fast_checks.py)
- [.github/workflows/ai-pr-triage.yml](.github/workflows/ai-pr-triage.yml)
- [.github/workflows/cd-docs.yml](.github/workflows/cd-docs.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci-main.yml](.github/workflows/ci-main.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dco-advisor.yml](.github/workflows/dco-advisor.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pr-fast-checks.yml](.github/workflows/pr-fast-checks.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.plans/active/.gitkeep](.plans/active/.gitkeep)
- [.plans/active/docling-slim.md](.plans/active/docling-slim.md)
- [.plans/archived/.gitkeep](.plans/archived/.gitkeep)
- [.plans/completed/.gitkeep](.plans/completed/.gitkeep)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [packages/docling-client/README.md](packages/docling-client/README.md)
- [perfs/iterate_pdf_pages.py](perfs/iterate_pdf_pages.py)
- [perfs/plot_memory_metrics.py](perfs/plot_memory_metrics.py)
- [tests/test_ai_pr_event.py](tests/test_ai_pr_event.py)
- [tests/test_ai_pr_review.py](tests/test_ai_pr_review.py)
- [tests/test_ai_pr_triage.py](tests/test_ai_pr_triage.py)
- [tests/test_groundtruth_diff.py](tests/test_groundtruth_diff.py)
- [tests/test_pr_approval_reminder.py](tests/test_pr_approval_reminder.py)
- [tests/test_pr_topic_labels.py](tests/test_pr_topic_labels.py)
- [tests/test_run_pr_fast_checks.py](tests/test_run_pr_fast_checks.py)

</details>



This document describes the Continuous Integration/Continuous Deployment (CI/CD) infrastructure and development workflows for the Docling project. It covers the GitHub Actions-based testing pipeline, linting processes, module boundary enforcement with `tach`, example execution, AI PR triage and review automation, release scripts, documentation deployment, performance benchmarks, and helper scripts.

For information about the testing framework itself and ground truth verification, see [Testing Framework](10.1). For details on ground truth data formats and generation, see [Ground Truth Data](10.2).

## Overview

The Docling CI/CD infrastructure is a multi-layered system designed to validate code quality, functional correctness across multiple Python versions (3.10–3.14), and package integrity [README.md:16-17](), [.github/workflows/checks.yml:39](). The workflow utilizes `uv` for high-performance dependency management [README.md:17](), automated style enforcement via `pre-commit` compatible hooks [docs/index.md:12](), and architecture boundary checks using `tach` [.github/workflows/checks.yml:132]().

Key capabilities include:

- **Path-aware execution**: Running only relevant tests based on modified files using `dorny/paths-filter` [.github/workflows/checks.yml:88-133]().
- **PR Fast Checks**: Immediate feedback on linting, static analysis, and typing for Pull Requests before full CI execution [.github/workflows/pr-fast-checks.yml:1-57]().
- **AI PR Triage & Review**: Advisory automated PR analysis for duplicate detection, CI safety rules, topic labeling, and inline review comments [.github/workflows/ai-pr-triage.yml:1-45](), [.github/CI_LABELS.md:41-89]().
- **Module Boundary Enforcement**: Enforcing layered architecture and preventing circular dependencies using `tach` [.github/workflows/checks.yml:132]().
- **Documentation CI**: Specialized workflows for rendering notebooks and CLI references into the documentation site [.github/workflows/docs.yml:30-40]().
- **Multi-package releases**: Coordinated release of `docling-slim` core package, `docling` meta-package, and `docling-client` [.github/workflows/cd.yml:35-68]().

Sources: [README.md:16-17](), [docs/index.md:12](), [.github/workflows/checks.yml:39, 88-133](), [.github/workflows/ai-pr-triage.yml:1-45](), [.github/CI_LABELS.md:41-89]()

---

## CI/CD Pipeline Architecture

Docling's CI/CD workflows consist of several core orchestrating pipelines and reusable components:

- **PR Fast Checks** (`pr-fast-checks.yml`): Early syntax and type checks on changed files.
- **AI PR Triage** (`ai-pr-triage.yml`): Advisory security and duplicate checks on PR events.
- **Run CI** (`ci.yml`): Reusable test matrix across Python versions with path filtering [.github/workflows/ci.yml:1-185]().
- **Checks Workflow** (`checks.yml`): Reusable workflow handling linting, testing, and example suites [.github/workflows/checks.yml:1-162]().
- **Run CD** (`cd.yml`): Semantic version printing and release execution [.github/workflows/cd.yml:1-68]().

### High-Level Workflow Diagram

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        PushMain["Push to main branch"]
        Manual["Manual workflow_dispatch"]
    end

    subgraph "PR Fast Checks [.github/workflows/pr-fast-checks.yml]"
        FastLint["run_pr_fast_checks.py"]
    end

    subgraph "AI PR Triage [.github/workflows/ai-pr-triage.yml]"
        AITriage["ai_pr_triage.py & ai_pr_review.py"]
    end

    subgraph "Run CI [.github/workflows/ci.yml]"
        ChangesFilter["dorny/paths-filter"]
        CodeChecks[".github/workflows/checks.yml"]
        LintJob["Linting & Tach Boundaries"]
        TestLanes["Test Suites Python 3.10-3.14"]
    end

    subgraph "Run CD [.github/workflows/cd.yml]"
        CDCodeChecks[".github/workflows/checks.yml"]
        PreReleaseCheck["semantic-release print-version"]
        ReleaseJob["release.sh"]
    end

    PR -- "pull_request" --> ChangesFilter
    PR -- "pull_request_target" --> AITriage
    ChangesFilter --> CodeChecks
    CodeChecks --> LintJob
    CodeChecks --> TestLanes
    Manual -- "workflow_dispatch" --> CDCodeChecks
    CDCodeChecks --> PreReleaseCheck
    PreReleaseCheck --> ReleaseJob
```

Sources: [.github/workflows/checks.yml:1-162](), [.github/workflows/ci.yml:1-185](), [.github/workflows/cd.yml:1-68](), [.github/workflows/ai-pr-triage.yml:1-45]()

---

## Linting, Static Analysis, and Tach Boundaries

Docling enforces strict code formatting, typing rules, and modular boundaries through automated checks.

### Tooling and Architecture Checks

| Natural Language Space | Code Entity Space (Commands, Files, Scripts) |
|---|---|
| Code Formatting | `ruff check` / `ruff format` |
| Type Safety | `ty check` |
| Module Boundaries | `tach check` using `tach.toml` [.github/workflows/checks.yml:132]() |
| File Length Limits | `scripts/check_max_lines.py` [.github/workflows/ci.yml:100]() |
| Module Coverage | `scripts/check_tach_module_coverage.py` [.github/workflows/checks.yml:130]() |

### Natural Language to Code Entity Mapping: Linting & Architecture

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Boundaries["Module Architecture Boundaries"]
        NL_Types["Type Safety Validation"]
        NL_Lint["Static Analysis & Formatting"]
        NL_Coverage["Tach Module Coverage"]
    end

    subgraph "CodeEntitySpace"
        CE_Tach["tach.toml & check_tach_module_coverage.py"]
        CE_Ty["ty check"]
        CE_Ruff["ruff check"]
        CE_Cover["scripts/check_tach_module_coverage.py"]
    end

    NL_Boundaries --- CE_Tach
    NL_Types --- CE_Ty
    NL_Lint --- CE_Ruff
    NL_Coverage --- CE_Cover
```

Sources: [.github/workflows/checks.yml:130-132](), [.github/workflows/ci.yml:100]()

---

## Test Groups, ML Suite Segmentation, and Example Execution

The main testing workflow supports splitting expensive machine learning test suites from core unit tests using pytest markers [.github/CI_LABELS.md:13-33]().

### ML Test Segmentation
Expensive ML test modules are tagged with module-level pytest markers [.github/CI_LABELS.md:13-33]():
- `pytest.mark.ml_ocr` [.github/CI_LABELS.md:18]()
- `pytest.mark.ml_pdf_model` [.github/CI_LABELS.md:19]()
- `pytest.mark.ml_vlm` [.github/CI_LABELS.md:20]()
- `pytest.mark.ml_asr` [.github/CI_LABELS.md:21]()

The test matrix builder script `.github/scripts/pytest_marker_selection.py` evaluates code changes and configures the execution matrix dynamically [.github/workflows/checks.yml:134-143]().

### Example Execution Filters
Example scripts in `docs/examples/` are categorized in workflow environment variables [.github/workflows/checks.yml:50-51]():
- `EXAMPLES_HEAVY`: Resource-intensive examples executed selectively [.github/workflows/checks.yml:50]().
- `EXAMPLES_UNSUPPORTED_IN_CI`: Examples requiring external GPU resources or specialized services omitted from standard CI [.github/workflows/checks.yml:51]().

Sources: [.github/workflows/checks.yml:50-143](), [.github/CI_LABELS.md:13-33]()

---

## AI PR Triage and Review Automation

The AI PR Triage workflow (`ai-pr-triage.yml`) provides advisory automation for pull requests before maintainer review [.github/workflows/ai-pr-triage.yml:1-45](), [.github/CI_LABELS.md:41-89]().

### Architecture and Data Flow

1. **Context & Preparation**: `.github/workflows/ai-pr-triage.yml` invokes `.github/scripts/ai_pr_triage.py prepare` to collect PR metadata, compute duplicate candidates via shared issue references and overlapping diff hunks, and evaluate deterministic safety rules against `SENSITIVE_PATHS` [.github/workflows/ai-pr-triage.yml:141-175](), [.github/scripts/ai_pr_triage.py:61-84]().
2. **Review Execution**: `.github/scripts/ai_pr_review.py` performs a first-pass review with inline comments matching severity levels (`blocker`, `question`, `suggestion`) [.github/scripts/ai_pr_review.py:75-78]().
3. **Publishing**: Automatically applies advisory labels (`ai:ci-safe`, `ai:ci-needs-care`, `ai:possible-duplicate`, `ai:review-lgtm`, `ai:review-changes`) and posts a sticky summary comment [.github/CI_LABELS.md:41-61]().

### Natural Language to Code Entity Mapping: AI PR Triage

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Triage["PR Duplicate & Safety Triage"]
        NL_Review["Advisory AI Review Comments"]
        NL_Labels["AI Topic & Status Labeling"]
        NL_Reminders["Daily PR Approval Reminders"]
    end

    subgraph "CodeEntitySpace"
        CE_TriagePy["ai_pr_triage.py"]
        CE_ReviewPy["ai_pr_review.py"]
        CE_Topics["pr_topic_labels.py"]
        CE_Remind["pr_approval_reminder.py"]
    end

    NL_Triage --- CE_TriagePy
    NL_Review --- CE_ReviewPy
    NL_Labels --- CE_Topics
    NL_Reminders --- CE_Remind
```

Sources: [.github/workflows/ai-pr-triage.yml:1-177](), [.github/scripts/ai_pr_triage.py:1-197](), [.github/scripts/ai_pr_review.py:1-105](), [.github/CI_LABELS.md:41-89]()

---

## Documentation Workflow and Performance Benchmarks

### Documentation Build (`docs.yml`)
The documentation workflow handles notebook rendering, CLI reference generation, and static site assembly [.github/workflows/docs.yml:1-40]():
- Notebooks under `docs/examples/` are rendered via `scripts/render_notebooks.py` [.github/workflows/docs.yml:30-31]().
- CLI reference documentation is generated via `scripts/render_cli_reference.py` [.github/workflows/docs.yml:32-33]().
- The static site is built using `zensical build` and uploaded as a GitHub Pages artifact [.github/workflows/docs.yml:34-40]().

### Performance Benchmarks (`perfs/`)
The `perfs/` directory contains performance and memory profiling scripts (such as `perfs/iterate_pdf_pages.py` and `perfs/plot_memory_metrics.py`) used to benchmark pipeline execution throughput and memory utilization across PDF parsing runs.

Sources: [.github/workflows/docs.yml:1-40]()

---

## Release, Deployment (CD), and Package Publishing

Release automation is coordinated via `cd.yml` and `pypi.yml` [.github/workflows/cd.yml:1-68](), [.github/workflows/pypi.yml:1-106]().

### Release Workflow (`cd.yml`)
- Triggered manually via `workflow_dispatch` [.github/workflows/cd.yml:4]().
- Verifies package versions using `semantic-release print-version` [.github/workflows/cd.yml:35-38]().
- Executes `.github/scripts/release.sh` to update version identifiers across `pyproject.toml` files, generate changelog entries in `CHANGELOG.md`, and push git tags [.github/workflows/cd.yml:62-68]().

### Package Publishing (`pypi.yml`)
- Publishes packages in dependency order upon release creation:
  1. Core `docling-slim` package [.github/workflows/pypi.yml:33-53]().
  2. `docling` meta-package and `docling-client` [.github/workflows/pypi.yml:54-106]().

Sources: [.github/workflows/cd.yml:1-68](), [.github/workflows/pypi.yml:1-106]()

---

## Makefile Targets and Helper Scripts

Development and CI workflows rely on helper scripts and Makefile targets for localized task execution:
- Linting and formatting via Ruff and Pre-commit hooks.
- Test matrix generation via `pytest_marker_selection.py` [.github/workflows/checks.yml:134-143]().
- Package building via `.github/scripts/build-packages.sh`.

Sources: [.github/workflows/checks.yml:134-143](), [.github/workflows/cd.yml:1-68]()

---

# References

- Workflow Files: [.github/workflows/checks.yml](), [.github/workflows/ci.yml](), [.github/workflows/cd.yml](), [.github/workflows/ai-pr-triage.yml](), [.github/workflows/docs.yml]()
- Scripts: [.github/scripts/ai_pr_triage.py](), [.github/scripts/ai_pr_review.py](), [.github/scripts/pytest_marker_selection.py](), [.github/scripts/release.sh]()
- Guidance: [.github/CI_LABELS.md]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



## Purpose and Scope

This page provides a technical overview of deploying Docling in production environments. It focuses on the high-level orchestration of models, environment configuration, and deployment patterns. Docling is designed to be flexible, supporting everything from local CPU-based processing to GPU-accelerated containerized clusters.

For detailed technical specifications on sub-topics, refer to the following child pages:

- **[Model Artifacts Management](#11.1)**: Detailed guide on pre-fetching model weights, HuggingFace Hub integration, and managing the `artifacts_path` for air-gapped or restricted environments.
- **[Production Considerations](#11.2)**: In-depth coverage of performance tuning, resource allocation, concurrency limits, and scaling strategies using distributed processing.

---

## Deployment Architecture Overview

### System Entity Mapping

This diagram bridges the high-level deployment concepts in natural language to the corresponding specific code entities and configuration settings in the Docling codebase:

```mermaid
graph TB
    subgraph "Application_Layer"
        DC["DocumentConverter<br/>docling/document_converter.py"]
        PO["PipelineOptions<br/>docling/datamodel/pipeline_options.py"]
        SET["settings (AppSettings)<br/>docling/datamodel/settings.py"]
    end
    
    subgraph "Model_Provisioning"
        DM["download_models()<br/>docling/utils/model_downloader.py"]
        DHF["download_hf_model()<br/>docling/models/utils/hf_model_download.py"]
        CACHE["Local model artifacts cache<br/>settings.cache_dir / 'models'"]
    end
    
    subgraph "Model_Implementations"
        LAYOUT["LayoutObjectDetectionModel<br/>docling/models/stages/layout/layout_model.py"]
        TABLE_V2["TableStructureModel<br/>docling/models/stages/table_structure/table_structure_model.py"]
        OCR["RapidOcrModel<br/>docling/models/stages/ocr/rapid_ocr_model.py"]
        CODE_FORMULA["CodeFormulaModel<br/>docling/models/stages/code_formula/code_formula_model.py"]
    end
    
    subgraph "Runtime_Configuration"
        BATCH["BatchConcurrencySettings<br/>docling/datamodel/settings.py"]
        INF["InferenceSettings<br/>docling/datamodel/settings.py"]
    end
    
    DC --> PO
    DC --> SET
    
    PO --> LAYOUT
    PO --> TABLE_V2
    PO --> OCR
    
    LAYOUT --> DM
    TABLE_V2 --> DM
    OCR --> DM
    CODE_FORMULA --> DM
    
    DM --> DHF
    DHF --> CACHE
    
    SET --> BATCH
    SET --> INF
```

- The `DocumentConverter` class [docling/document_converter.py:65-71]() orchestrates document processing by selecting pipelines and models based on `PipelineOptions` configured from `settings` [docling/datamodel/settings.py:61-74]().
- Models like layout detection, `TableStructureModel`, and `RapidOcrModel` declare their artifact dependencies and are fetched via `download_models()` [docling/utils/model_downloader.py:149-185]().
- Model artifacts are cached locally, defaulting under the `settings.cache_dir / "models"` directory.
- Runtime concurrency and inference settings are managed globally through `BatchConcurrencySettings` and `InferenceSettings` in the `settings` singleton.

Sources: [docling/document_converter.py:65-150](), [docling/datamodel/settings.py:61-74](), [docling/utils/model_downloader.py:149-185]()

---

## Model Management Overview

Docling depends on several families of ML models for key functions — layout analysis, OCR, table parsing, enrichment, and vision-language understanding. Managing these efficiently is critical for production readiness.

### Model Download and Caching Lifecycle

```mermaid
graph LR
    CLI["docling models download CLI<br/>docling/cli/models.py"]
    DM_FUNC["download_models() API<br/>docling/utils/model_downloader.py"]
    HF_DL["download_hf_model() utility<br/>docling/models/utils/hf_model_download.py"]
    CACHE["Local artifacts cache<br/>settings.artifacts_path or settings.cache_dir"]
    
    CLI --> DM_FUNC
    DM_FUNC --> HF_DL
    HF_DL --> CACHE
```

- The `download_models()` utility provides a comprehensive way to prefetch various model artifact sets, including layout detection, table structure recognition, OCR engines (`RapidOcrModel`, `EasyOcrModel`, `NemotronOcrModel`), enrichment models, and Vision-Language Models (VLMs) [docling/utils/model_downloader.py:149-185]().
- Artifacts are locally cached, with a default location under `settings.cache_dir / "models"`. This location can be overridden by specifying `artifacts_path` or setting the `DOCLING_ARTIFACTS_PATH` environment variable [docs/usage/advanced_options.md:70-97]().
- The Docling CLI exposes `docling models download` via `docling/cli/models.py` to simplify downloading model sets with optional flags for customization, language selections, and forced updates [docling/cli/models.py:126-195]().

Sources: [docling/utils/model_downloader.py:149-185](), [docling/cli/models.py:126-195](), [docs/usage/advanced_options.md:70-97]()

---

## Dependency Management and Packaging

Docling provides two main installation packaging options allowing deployment teams to tailor dependency footprints to their needs:

| Package          | Description                                                     | Relevant Code References                                         |
|------------------|-----------------------------------------------------------------|-----------------------------------------------------------------|
| `docling`        | Full-featured package; all optional extras included by default. | Requires `typer` and `rich` for CLI [docling/cli/models.py:12-29]() |
| `docling-slim`   | Minimal base package; requires explicit extras for features.    | Requires explicit `ocr`, `vlm`, `cli` extras to enable models   |

The extras tags control optional dependencies such as OCR toolkits (`easyocr`, `rapidocr`, `tesserocr`, `ocrmac`), vision-language models (`vlm`), audio processing (`asr`), and CLI command support, enabling customized deployments that keep resource usage minimal [docs/getting_started/installation.md:77-87]().

Sources: [docling/cli/models.py:12-29](), [docs/getting_started/installation.md:77-87]()

---

## Environment and Runtime Configuration

### Centralized Configuration via `settings`

Docling uses a singleton `settings` instance of `AppSettings` to aggregate runtime configuration, populated from environment variables prefixed by `DOCLING_`. Key configurable parameters include:

| Setting               | Env Variable                         | Default                                | Description                                                       |
|-----------------------|------------------------------------|--------------------------------------|-------------------------------------------------------------------|
| `artifacts_path`       | `DOCLING_ARTIFACTS_PATH`            | `None`                               | Overrides default model cache directory for artifact storage [docling/datamodel/settings.py:71]() |
| `cache_dir`            | `DOCLING_CACHE_DIR`                  | `~/.cache/docling`                   | Base directory for caching models and other pipeline artifacts [docling/datamodel/settings.py:70]() |
| `compile_torch_models` | `DOCLING_INFERENCE_COMPILE_TORCH_MODELS` | `False`                       | Enable PyTorch JIT compilation acceleration for supported models [docling/datamodel/settings.py:58]() |

Temporary configuration overrides at runtime are supported via the `settings.scoped()` context manager [docling/datamodel/settings.py]() for diagnostics or performance experiments.

### Concurrency and Resource Allocation

Batch processing and concurrency are controlled via `BatchConcurrencySettings` in `settings.perf` [docling/datamodel/settings.py]() with parameters controlling document-level batches, page-level batching, and micro-batches for model inference. For CPU-bound usage, it is recommended to set `OMP_NUM_THREADS=1` in the environment to avoid thread oversubscription during model inference.

Sources: [docling/datamodel/settings.py](), [docs/usage/advanced_options.md:70-97]()

---

## Summary

Deploying Docling in production involves coordinated management across model provisioning, environment configuration, and runtime execution:

1. **Model Management**: Use the `download_models()` API or `docling models download` CLI to prefetch and cache required model artifacts [docling/utils/model_downloader.py:149-185](), [docling/cli/models.py:126-195](). This ensures predictable startup times and supports offline or restricted environments through configurable artifact paths [docs/usage/advanced_options.md:70-97]().

2. **Configuration**: Tune concurrency, batch sizes, and hardware acceleration options via the `settings` singleton [docling/datamodel/settings.py](), driven by environment variables and optionally overridden in scoped contexts at runtime.

3. **Pipeline and Resource Control**: Align batch concurrency and stage settings with available hardware resources, leveraging threading controls and profiling (covered in [Production Considerations](#11.2)).

For comprehensive details on these deployment aspects, refer to the child pages:

- **[Model Artifacts Management](#11.1)**
- **[Production Considerations](#11.2)**

---

# Child Pages

## 11.1 Model Artifacts Management

Covers:

- Downloading and caching HuggingFace model weights.
- Using `artifacts_path` to configure local storage of models.
- Managing updates and offline deployment workflows.

## 11.2 Production Considerations

Covers:

- Optimizing performance and profiling pipeline stages.
- Configuring batch sizes, concurrency, and resource budgets.
- Managing timeouts and error handling for robust production use.
- Employing Jobkit for horizontally scaling workload distribution.

---

Sources:  
[docling/utils/model_downloader.py:149-185](),  
[docling/cli/models.py:126-195](),  
[docling/datamodel/settings.py](),  
[docling/document_converter.py:65-150](),  
[docs/getting_started/installation.md:77-87](),  
[docs/usage/advanced_options.md:70-97]()

---

# Page: Model Artifacts Management

# Model Artifacts Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/datamodel/vlm_model_specs.py](docling/datamodel/vlm_model_specs.py)
- [docling/models/extraction/nuextract_transformers_model.py](docling/models/extraction/nuextract_transformers_model.py)
- [docling/models/extraction/transformers_extraction_model.py](docling/models/extraction/transformers_extraction_model.py)
- [docling/models/inference_engines/vlm/mlx_engine.py](docling/models/inference_engines/vlm/mlx_engine.py)
- [docling/models/inference_engines/vlm/vllm_engine.py](docling/models/inference_engines/vlm/vllm_engine.py)
- [docling/models/utils/hf_model_download.py](docling/models/utils/hf_model_download.py)
- [docling/models/vlm_pipeline_models/hf_transformers_model.py](docling/models/vlm_pipeline_models/hf_transformers_model.py)
- [docling/models/vlm_pipeline_models/mlx_model.py](docling/models/vlm_pipeline_models/mlx_model.py)
- [docling/models/vlm_pipeline_models/vllm_model.py](docling/models/vlm_pipeline_models/vllm_model.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)
- [tests/test_mlx_vlm_engine.py](tests/test_mlx_vlm_engine.py)

</details>



## Purpose and Scope

This document details the management of AI/ML model artifacts within Docling, encompassing their downloading, caching, local storage, and configuration. It covers the mechanisms for fetching pretrained models and assets from the HuggingFace Hub, maintaining offline caches, and configuring artifact paths (`artifacts_path`) for flexible execution environments, including HuggingFace model-centric VLM inference engines and native ASR checkpoints.

For configuring model usage in pipelines, see [Configuration and Pipeline Options](2.3). For concrete model behavior, see [AI and ML Models](4).

---

## Overview

Docling relies on various AI/ML models to convert and analyze documents, utilizing pretrained weights and ancillary configuration files referred to as **model artifacts** (e.g., weights, config files, tokenizers). These artifacts must be available locally for inference stages.

The artifact management subsystem supports:
- **Automatic and selective downloading** from HuggingFace Hub and external sources via `download_models()` [docling/utils/model_downloader.py:149-187]() and `download_hf_model()`.
- **Local caching** using default directories or customized local paths.
- **Explicit offline operation** by specifying `artifacts_path` in pipeline options [docs/usage/advanced_options.md:70-83]() or via the `DOCLING_ARTIFACTS_PATH` environment variable [docs/usage/advanced_options.md:91-96]().
- **CLI interfaces** via `docling-tools models download` [docs/usage/advanced_options.md:9-20]() and `download-hf-repo` [docs/usage/advanced_options.md:61-66]().

### Model Artifact Lifecycle Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserInput["User CLI or Pipeline Config"]
    end
    subgraph "Code Entity Space"
        CheckCache["resolve_model_artifacts_path"]
        DownloadModels["docling/utils/model_downloader.py:download_models"]
        HFDownload["docling/models/utils/hf_model_download.py:download_hf_model"]
        EngineInit["MlxVlmEngine / VllmVlmEngine / TransformersVlmModel"]
    end

    UserInput --> CheckCache
    CheckCache -->|Missing| DownloadModels
    DownloadModels --> HFDownload
    HFDownload --> EngineInit
    CheckCache -->|Exists| EngineInit
```
Sources: `docling/utils/model_downloader.py:149-187`, `docling/models/inference_engines/vlm/vllm_engine.py:189-195`, `docs/usage/advanced_options.md:1-20`

---

## Artifact Storage Locations

### Resolution Hierarchy

When initializing a model stage or runtime engine, the location of model artifacts is resolved according to the following priority:
1. **Explicit `artifacts_path` parameter** passed directly to pipeline options (e.g., `PdfPipelineOptions(artifacts_path=...)`) [docs/usage/advanced_options.md:70-83]().
2. **Environment variable** `DOCLING_ARTIFACTS_PATH` [docs/usage/advanced_options.md:91-96]().
3. **Default cache directory**, defined as `settings.cache_dir / "models"` [docling/cli/models.py:128-136]().

### Artifact Resolution Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
        Opts["PdfPipelineOptions(artifacts_path)"]
        EnvVar["DOCLING_ARTIFACTS_PATH"]
        DefaultCache["settings.cache_dir / 'models'"]
        Resolver["resolve_model_artifacts_path()"]
        DiskCheck["Path.exists() / Folder Check"]
        Downloader["HuggingFaceModelDownloadMixin.download_models()"]
    end

    Opts --> Resolver
    EnvVar --> Resolver
    DefaultCache --> Resolver
    Resolver --> DiskCheck
    DiskCheck -->|Found| UseLocal["Load Local Artifacts"]
    DiskCheck -->|Missing| Downloader
```
Sources: `docling/utils/model_downloader.py:128-136`, `docling/models/inference_engines/vlm/vllm_engine.py:189-195`, `docs/usage/advanced_options.md:70-96`

### Model Repository Directory Naming

Downloaded HuggingFace repository models are stored in subfolders within the artifacts path named by replacing forward slashes (`/`) with double dashes (`--`) [docling/models/inference_engines/vlm/mlx_engine.py:144-159](). For instance, `ibm-granite/granite-vision-3.2-2b` is mapped to `ibm-granite--granite-vision-3.2-2b`.

Sources: `docling/models/inference_engines/vlm/mlx_engine.py:144-177`, `docling/models/vlm_pipeline_models/hf_transformers_model.py:113-140`

---

## Model Prefetching and Offline Usage

For air-gapped or offline environments, models can be prefetched using the `docling-tools models download` CLI command [docs/usage/advanced_options.md:1-20]() or the programmatic `download_models()` function [docling/utils/model_downloader.py:149-187]().

### CLI Prefetching Examples

To download default layout, table structure, and OCR models:
```bash
docling-tools models download --output-dir /models
```
Sources: `docs/usage/advanced_options.md:9-20`, `docling/cli/models.py:126-136`

To download language-specific EasyOCR models or arbitrary HuggingFace repositories:
```bash
docling-tools models download easyocr --easyocr-lang iso:zh-Hans --easyocr-lang ja
docling-tools models download-hf-repo ds4sd/SmolDocling-256M-preview
```
Sources: `docs/usage/advanced_options.md:22-28`, `docs/usage/advanced_options.md:61-66`

### Native ASR and Distil-Whisper Checkpoints

Native ASR checkpoints (such as Whisper or Distil-Whisper) are managed separately via the `--asr` flag and stored directly in target directories for use with `--artifacts-path` [docs/usage/advanced_options.md:30-57]().

Sources: `docs/usage/advanced_options.md:30-57`, `docling/utils/model_downloader.py:61-147`

---

## VLM Engines and Artifact Management

Vision-Language Model (VLM) runtime engines tightly integrate model artifact resolution, utilizing specialized download mixins and backend-specific loaders.

- **Transformers Engine (`HuggingFaceTransformersVlmModel`)**: Resolves paths via `download_models()` and instantiates processors using `AutoProcessor.from_pretrained()` [docling/models/vlm_pipeline_models/hf_transformers_model.py:115-165]().
- **MLX Engine (`MlxVlmEngine` / `HuggingFaceMlxModel`)**: Enforces explicit local paths or triggers `HuggingFaceModelDownloadMixin` on Apple Silicon, raising a `FileNotFoundError` with remediation instructions if artifacts are absent [docling/models/inference_engines/vlm/mlx_engine.py:144-179](), [docling/models/vlm_pipeline_models/mlx_model.py:71-96]().
- **vLLM Engine (`VllmVlmEngine`)**: Separates extra configurations into load-time engine parameters and runtime sampling parameters, leveraging `resolve_model_artifacts_path()` [docling/models/inference_engines/vlm/vllm_engine.py:189-202]().

### VLM Engine Initialization & Artifact Routing

```mermaid
graph TD
    subgraph "Code Entity Space"
        BaseEng["BaseVlmEngine"]
        MlxEng["MlxVlmEngine"]
        VllmEng["VllmVlmEngine"]
        TransEng["HuggingFaceTransformersVlmModel"]
        Mixin["HuggingFaceModelDownloadMixin"]
        Resolver["resolve_model_artifacts_path()"]
    end

    BaseEng --> MlxEng
    BaseEng --> VllmEng
    BaseEng --> TransEng
    MlxEng --> Mixin
    VllmEng --> Resolver
    TransEng --> Mixin
```
Sources: `docling/models/inference_engines/vlm/mlx_engine.py:68-107`, `docling/models/inference_engines/vlm/vllm_engine.py:94-123`, `docling/models/vlm_pipeline_models/hf_transformers_model.py:58-65`

---

### Sources

- `docs/usage/advanced_options.md:1-161`
- `docling/utils/model_downloader.py:1-187`
- `docling/cli/models.py:1-195`
- `docling/datamodel/vlm_model_specs.py:1-208`
- `docling/models/inference_engines/vlm/mlx_engine.py:68-179`
- `docling/models/vlm_pipeline_models/mlx_model.py:41-96`
- `docling/models/inference_engines/vlm/vllm_engine.py:94-202`
- `docling/models/vlm_pipeline_models/hf_transformers_model.py:58-165`
- `tests/test_cli_tools.py:103-170`
- `tests/test_mlx_vlm_engine.py:36-74`

---

# Page: Production Considerations

# Production Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/service/callbacks.py](docling/datamodel/service/callbacks.py)
- [docling/datamodel/service/sources.py](docling/datamodel/service/sources.py)
- [docling/datamodel/service/targets.py](docling/datamodel/service/targets.py)
- [docling/datamodel/service/tasks.py](docling/datamodel/service/tasks.py)
- [docling/datamodel/settings.py](docling/datamodel/settings.py)
- [docling/pipeline/threaded_standard_pdf_pipeline.py](docling/pipeline/threaded_standard_pdf_pipeline.py)
- [docs/faq/index.md](docs/faq/index.md)
- [docs/usage/jobkit.md](docs/usage/jobkit.md)
- [tests/test_service_callbacks.py](tests/test_service_callbacks.py)
- [tests/test_settings_load.py](tests/test_settings_load.py)
- [tests/test_threaded_pipeline.py](tests/test_threaded_pipeline.py)

</details>



## Purpose and Scope

This page details technical considerations for deploying Docling in production environments. It covers performance optimization strategies, profiling and debug capabilities, configuration and resource management options, timeout handling, and scaling approaches including distributed processing with Docling Jobkit and remote services. Its goal is to help developers and operators achieve robust, efficient, and scalable document parsing workflows using Docling.

---

## 1. Performance Optimization

### Threaded Pipeline Architecture

Docling uses a multi-stage threaded pipeline for PDF processing to maximize throughput, isolating execution runs for thread safety. The `StandardPdfPipeline` class [docling/pipeline/standard_pdf_pipeline.py:20-48]() can be executed concurrently via `ThreadedStandardPdfPipeline` [docling/pipeline/threaded_standard_pdf_pipeline.py:4-8](). Each pipeline stage runs worker threads consuming input and output queues. This allows parallel execution of preprocessing, OCR, layout detection, table structure recognition, and final assembly operations.

Title: Pipeline Threading and Concurrency Code Mapping
```mermaid
graph TD
    subgraph "Pipeline Orchestration [docling/pipeline/standard_pdf_pipeline.py]"
        StandardPdfPipeline["StandardPdfPipeline"] --> Pre["PagePreprocessingModel"]
        Pre --> OCR["OcrModel"]
        OCR --> Layout["LayoutModel"]
        Layout --> Table["TableStructureModel"]
        Table --> Assemble["PageAssembleModel"]
    end

    subgraph "Threading Infrastructure [docling/pipeline/standard_pdf_pipeline.py]"
        ThreadedPipelineStage["ThreadedPipelineStage"] --> ThreadedItem["ThreadedItem"]
    end

    subgraph "Backend Engines [docling/backend/docling_parse_backend.py]"
        ThreadedDoclingParseDocumentBackend["ThreadedDoclingParseDocumentBackend"] --> PdfBackendOptions["PdfBackendOptions"]
    end

    StandardPdfPipeline -.-> ThreadedPipelineStage
    ThreadedDoclingParseDocumentBackend -.-> StandardPdfPipeline
```

**Key Implementation Details:**

- `ThreadedPipelineStage` manages threads, input/output queues, and timeouts for each pipeline stage [tests/test_threaded_pipeline.py:185-192]().
- Pipeline stages process pages concurrently, improving throughput despite Python's GIL by isolating I/O and CPU-heavy steps.
- The default backend, `ThreadedDoclingParseDocumentBackend`, supports thread-safe concurrent extraction of PDF pages [tests/test_threaded_pipeline.py:12-14]().
- `shutdown_timeout` controls the wait duration for thread termination during graceful shutdowns [tests/test_threaded_pipeline.py:173-192]().
- Pipeline run isolation via separate queue and thread instances avoids data races during concurrent conversions.

Sources:  
`docling/pipeline/standard_pdf_pipeline.py:20-48`(),  
`docling/pipeline/threaded_standard_pdf_pipeline.py:4-8`(),  
`tests/test_threaded_pipeline.py:12-30, 173-192`()

---

### Batch Size and Concurrency Tuning

Performance depends heavily on tuning batch sizes and concurrency parameters defined in `BatchConcurrencySettings` within the global application settings [docling/datamodel/settings.py:32-41]():

| Setting               | Default | Description                                                                                   |
|-----------------------|---------|-----------------------------------------------------------------------------------------------|
| `doc_batch_size`       | 1       | Number of full documents processed per batch [docling/datamodel/settings.py:33]().            |
| `doc_batch_concurrency`| 1       | Number of parallel threads processing distinct documents concurrently [docling/datamodel/settings.py:34](). |
| `page_batch_size`      | 4       | Number of pages processed per batch internally [docling/datamodel/settings.py:35]().           |
| `elements_batch_size`  | 16      | Batch size for elements in enrichment models [docling/datamodel/settings.py:37-39]().          |

To reduce CPU/GPU contention and avoid slowdown, best practice includes exporting `OMP_NUM_THREADS=1` for single-core model execution when running multiple threads concurrently [docling/datamodel/settings.py:41]().

Sources:  
`docling/datamodel/settings.py:32-41`()

---

## 2. Resource Management

### Hardware Acceleration and Device Selection

Docling supports various hardware accelerators for inference. Best practice is explicit device configuration in production to avoid fallback detection overhead or inconsistent behavior:

- Highest priority to CUDA-capable NVIDIA GPUs.
- Apple Silicon GPUs via MPS backend.
- Fallbacks to CPU and generic XPU devices.

Setting `compile_torch_models=True` in `InferenceSettings` [docling/datamodel/settings.py:57-60]() enables TorchScript compilation to accelerate supported models at some startup cost but better runtime efficiency [tests/test_settings_load.py:39-58]().

### Configuration via Environment Variables and AppSettings

Docling employs a hierarchical configuration model leveraging `pydantic-settings` via `AppSettings` [docling/datamodel/settings.py:61-74](). Environment settings use the prefix `DOCLING_` for runtime tuning [docling/datamodel/settings.py:62-64]().

Title: AppSettings Configuration and Scoped Context Mapping
```mermaid
graph TD
    subgraph "Settings Module [docling/datamodel/settings.py]"
        AppSettings["AppSettings"] --> Perf["BatchConcurrencySettings"]
        AppSettings --> Debug["DebugSettings"]
        AppSettings --> Inference["InferenceSettings"]
        AppSettings --> Limits["DocumentLimits"]
        AppSettings --> Scoped["scoped()"]
    end

    subgraph "Environment Mapping"
        EnvPrefix["DOCLING_ PREFIX"] -.-> AppSettings
    end
```

For temporary runtime overrides, the `scoped()` context manager safely reverts changed settings after scope exit [docling/datamodel/settings.py:82-108]().

### Document Limits

To prevent resource exhaustion from large or malformed input, Docling uses the `DocumentLimits` configuration class [docling/datamodel/settings.py:26-30]() enabling control over:

- `max_num_pages`: Maximum pages allowed in document conversion [docling/datamodel/settings.py:27]().
- `max_file_size`: Byte size cap of input files [docling/datamodel/settings.py:28]().
- `page_range`: Validated page subset for conversion [docling/datamodel/settings.py:13-21, 29]().

Sources:  
`docling/datamodel/settings.py:13-30, 57-108`(),  
`tests/test_settings_load.py:16-89`()

---

## 3. Timeout and Profiling

### Timeout Configuration

Timeouts safeguard against hanging or extremely slow conversions:

- Threaded pipeline stages employ `shutdown_timeout` parameters to ensure clean worker thread shutdown rather than blocking indefinitely [tests/test_threaded_pipeline.py:173-192]().
- Service client SDKs provide configurable timeouts for network boundaries and long-running jobs.

### Profiling and Debug Visualizations

The `DebugSettings` flag `profile_pipeline_timings` enables detailed profiling of pipeline stage runtimes [docling/datamodel/settings.py:51](). When enabled, timing information is included in conversion results for performance analysis.

Additional debug flags activate visual output overlays for OCR, extracted layout cells, and tables (`visualize_cells`, `visualize_ocr`, `visualize_layout`, `visualize_raw_layout`, `visualize_tables`) [docling/datamodel/settings.py:44-50](). These outputs store to a filesystem path configured by `debug_output_path` [docling/datamodel/settings.py:54]().

Sources:  
`docling/datamodel/settings.py:44-54`(),  
`tests/test_threaded_pipeline.py:173-192`()

---

## 4. Scaling Strategies

### Remote Processing and Service Integration

Docling supports horizontal scaling via remote conversion services accessed through synchronous and asynchronous client SDKs, interacting with `docling-serve` server instances. Job tracking is supported through structured datamodels such as `TaskProcessingMeta` [docling/datamodel/service/tasks.py:14-19]() and progress callback requests/responses [docling/datamodel/service/callbacks.py:87-99]().

Sources:  
`docling/datamodel/service/tasks.py:1-20`(),  
`docling/datamodel/service/callbacks.py:87-100`()

---

### Distributed Batch Processing with Jobkit

For cloud and large-scale batch processing, Docling integrates with Docling Jobkit — a separate library enabling distributed document conversion pipelines [docs/usage/jobkit.md:1-7]().

**Features:**

- Supports running jobs locally, via Kubeflow pipelines, or on Ray clusters [docs/usage/jobkit.md:5]().
- Connectors to ingest source documents from HTTP, S3-compatible storage (`S3Coordinates`) [docling/datamodel/service/sources.py:45-134](), Google Drive, Azure Blob storage (`AzureBlobCoordinates`) [docling/datamodel/service/sources.py:137-162](), and Google Cloud Storage (`GoogleCloudStorageServiceAccountInfo`) [docling/datamodel/service/sources.py:164-230]().
- Export conversion results back to targets like `S3Target`, `AzureBlobTarget`, and `GoogleCloudStorageTarget` [docling/datamodel/service/targets.py:24-34]().

Example YAML configuration snippet:

```yaml
options:               # Docling conversion settings
  do_ocr: false         
sources:               # Document input source (Google Drive)
  - kind: google_drive
    path_id: 1X6B3j7GWlHfIPSF9VUkasN-z49yo1sGFA9xv55L2hSE
    token_path: "./dev/google_drive/google_drive_token.json" 
    credentials_path: "./dev/google_drive/google_drive_credentials.json"
target:                # Conversion output to S3
  kind: s3
  endpoint: localhost:9000
  verify_ssl: false
  bucket: docling-target
  access_key: minioadmin
  secret_key: minioadmin
```

Run locally with [docs/usage/jobkit.md:15]():

```bash
uv run docling-jobkit-local [configuration-file-path]
```

Sources:  
`docs/usage/jobkit.md:1-53`(),  
`docling/datamodel/service/sources.py:45-230`(),  
`docling/datamodel/service/targets.py:24-34`()

---

## Summary

A production deployment of Docling should carefully tune pipeline threading, batch concurrency, and hardware acceleration. Robust configuration via environment variables or runtime settings controls resource use and enables profiling. Timeout configuration protects against stalls in conversion jobs. Horizontal scalability is achieved via remote conversion services, while massive document conversion workloads benefit from Docling Jobkit's distributed execution framework and comprehensive connector support.

---

# End of 11.2 Production Considerations

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/html_backend.py](docling/backend/html_backend.py)
- [docling/backend/md_backend.py](docling/backend/md_backend.py)
- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/backend_options.py](docling/datamodel/backend_options.py)
- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/data/md/groundtruth/inline_and_formatting.md.md](tests/data/md/groundtruth/inline_and_formatting.md.md)
- [tests/data/md/groundtruth/inline_and_formatting.md.yaml](tests/data/md/groundtruth/inline_and_formatting.md.yaml)
- [tests/data/md/sources/inline_and_formatting.md](tests/data/md/sources/inline_and_formatting.md)
- [tests/test_backend_html.py](tests/test_backend_html.py)
- [tests/test_backend_markdown.py](tests/test_backend_markdown.py)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Docling codebase. It is intended for onboarding engineers to bridge the gap between high-level document processing concepts and their specific implementations in the code.

---

## Core System Entities

### DocumentConverter
The primary orchestrator of the Docling SDK. It manages the conversion lifecycle, including format detection, routing, backend selection, and execution of processing pipelines.

- **Implementation**: The `DocumentConverter` class is defined in [docling/document_converter.py:1-193]() and used notably in [docling/document_converter.py:300-360]().

- **Key Functionality**:
  - Accepts diverse input sources (file paths, streams, URLs).
  - Detects document format using MIME types, file extensions, and content heuristics.
  - Selects the appropriate backend and processing pipeline based on the input format.
  - Executes the pipeline to parse the document and produce a structured representation.
  - Returns a `ConversionResult` that includes the parsed `DoclingDocument` and metadata.

- **Customization**: Conversion pipelines and backends are configurable via `FormatOption` subclasses, e.g. `PdfFormatOption`, `WordFormatOption`, which specify the pipeline class and backend options [docling/document_converter.py:116-193]().

Sources: [docling/document_converter.py:1-193]()

### DoclingDocument
The canonical unified, hierarchical representation of all parsed documents in Docling. It encapsulates both content and structure in a format-agnostic manner suitable for AI/ML applications.

- **Implementation**: Defined primarily in `docling_core.types.doc` and re-exposed in [docling/datamodel/document.py:30-38]().

- **Data Model**:
  - Includes collections of content items such as `TextItem`, `TableItem`, `PictureItem`, and `SectionHeaderItem`, each extending from `DocItem`.
  - Differentiates between the _body_ of the document and _furniture_ (decorative elements like headers, footers).
  - Supports grouping via `groups`—containers for lists, chapters, or other logical units.
  - Stores layout information like bounding boxes, orientation, and provenance metadata for traceability.

- **Role**: Serves as the normalized, machine-readable output document for downstream processing workflows.

Sources: [docling/datamodel/document.py:30-38]()

### ConversionResult
Encapsulates the outcome of a document conversion attempt.

- **Implementation**: `ConversionResult` is a Pydantic model located in [docling/datamodel/document.py:270-300]().

- **Contents**:
  - The parsed `DoclingDocument` (if conversion successful).
  - A conversion `status` value from the `ConversionStatus` enum indicating the result (`SUCCESS`, `FAILURE`, `PARTIAL_SUCCESS`, etc.).
  - A list of error objects (`ErrorItem`) describing issues encountered.
  - Performance profiling and provenance information.

- **Status Enum**: See `ConversionStatus` enum defined in [docling/datamodel/base_models.py:88-94]().

Sources: [docling/datamodel/document.py:270-300](), [docling/datamodel/base_models.py:88-94]()

---

## Architectural Patterns

### Document Backend
Backends implement document source parsing and provide data to pipelines in a uniform way.

- **`AbstractDocumentBackend`**: The foundational interface for all backends specifying lifecycle and parsing methods [docling/backend/abstract_backend.py:30-70]().

- **`PaginatedDocumentBackend`**: Specialization for backends that handle page-based documents (notably PDFs) with explicit page iteration API [docling/datamodel/document.py:53-56]().

- **`DeclarativeDocumentBackend`**: Backend type focused on formats with structural semantics, producing structured representations without complex pipelines [docling/backend/html_backend.py:63-65]().

- **Key PDF Backends**:
  - `ThreadedDoclingParseDocumentBackend`: The default multi-threaded parser backend using the `docling-parse` library, optimized for high performance parsing of PDFs [docling/document_converter.py:36-38]().
  - `PyPdfiumDocumentBackend`: A backend leveraging `pypdfium2` for PDF rendering, text, and shape extraction [tests/test_input_doc.py:17-17]().

Sources: [docling/backend/abstract_backend.py:30-70](), [docling/datamodel/document.py:53-56](), [docling/backend/html_backend.py:63-65](), [docling/document_converter.py:36-38](), [tests/test_input_doc.py:17-17]()

### Processing Pipeline
Pipelines define sequences of stages transforming backend data into final `DoclingDocument` output.

- **`BasePipeline`**: Abstract base class for all pipelines, handles lifecycle, caching, and stage orchestration [docling/pipeline/base_pipeline.py:1-50]().

- **`StandardPdfPipeline`**: Complex multi-stage PDF processing pipeline including preprocessing, OCR, layout detection, table structure recognition, document assembly, and enrichment [docling/pipeline/standard_pdf_pipeline.py:84-158]().

- **`SimplePipeline`**: Pipeline for declarative backends that directly produce a `DoclingDocument` without ML models or multi-stage processing [docling/document_converter.py:124-124]().

- **`VlmPipeline`**: Pipeline employing Vision Language Models for enhanced document understanding, supporting multiple inference engines and response formats [docling/pipeline/vlm_pipeline.py:76-177]().

- **`AsrPipeline`**: Handles Automatic Speech Recognition for audio documents using Whisper models [docling/document_converter.py:121-121]().

- **`VideoPipeline`**: Processes video documents by extracting audio for transcription and optionally extracting key video frames [docling/document_converter.py:126-126]().

Sources: [docling/pipeline/base_pipeline.py:1-50](), [docling/pipeline/standard_pdf_pipeline.py:84-158](), [docling/document_converter.py:121-126](), [docling/pipeline/vlm_pipeline.py:76-177]()

---

## Data Flow: From Input to Output

This diagram illustrates the flow of data from the conceptual natural language domain entities to the concrete code entities involved in document conversion.

**Document Conversion Data Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputDoc["Input Document\n(PDF, DOCX, HTML, Audio, Video)"]
        ConversionRes["Conversion Result\n(ConversionResult)"]
        StructuredDoc["DoclingDocument\n(Unified representation)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DocConv["DocumentConverter\n(class DocumentConverter)"]
        InputDocModel["InputDocument\n(class InputDocument)"]
        Backend["AbstractDocumentBackend\n(e.g. ThreadedDoclingParseDocumentBackend)"]
        Pipeline["BasePipeline & Subclasses\n(StandardPdfPipeline, SimplePipeline, VlmPipeline)"]
        OutputDoc["DoclingDocument\n(from docling_core.types.doc)"]
        ConvResult["ConversionResult\n(class ConversionResult)"]
    end

    InputDoc -- "Presented to" --> DocConv
    DocConv -- "Creates" --> InputDocModel
    InputDocModel -- "Instantiates" --> Backend
    Backend -- "Feeds data to" --> Pipeline
    Pipeline -- "Generates" --> OutputDoc
    OutputDoc -- "Wrapped into" --> ConvResult
    ConvResult -- "Returned as" --> ConversionRes
```
Sources: [docling/document_converter.py:1-193](), [docling/datamodel/document.py:130-204](), [docling/pipeline/standard_pdf_pipeline.py:84-158]()

---

## Domain Specific Terms

| Term                   | Definition                                                                                     | Code Pointer                                   |
| ---------------------- | ---------------------------------------------------------------------------------------------- | ----------------------------------------------|
| **OCR Options**         | Configuration objects controlling OCR engine usage with parameters for Tesseract, EasyOCR, RapidOCR, etc. | [docling/datamodel/pipeline_options.py:196-199]() |
| **Layout Model**        | Machine learning models for detecting document regions such as headers, footers, tables, etc.  | [docling/pipeline/standard_pdf_pipeline.py:64-67]() |
| **Furniture**           | Document parts not forming main body content, e.g., headers, footers, page numbers, footnotes; treated as decorative | [docling/datamodel/document.py:89-108]()       |
| **InputFormat**         | Enumerated constants defining supported document input formats like PDF, DOCX, AUDIO, VIDEO, JATS XML, etc.  | [docling/datamodel/base_models.py:97-137]()    |
| **Accelerator**         | Hardware acceleration configuration for machine learning pipelines (CPU, CUDA, MPS, XPU)       | [docling/datamodel/pipeline_options.py:33-33]() |
| **RunContext**          | Execution context object isolating mutable state during threaded pipeline processing           | [docling/pipeline/standard_pdf_pipeline.py:133-144]() |

Sources: [docling/datamodel/pipeline_options.py:33-199](), [docling/pipeline/standard_pdf_pipeline.py:64-144](), [docling/datamodel/document.py:89-108](), [docling/datamodel/base_models.py:97-137]()

---

## Technical Jargon & Abbreviations

* **ASR**  
  Automatic Speech Recognition; implemented via the `AsrPipeline` and Whisper models for converting audio to text.  
  Ref: [docling/document_converter.py:121-121]().

* **VLM (Vision Language Model)**  
  Models combining image and text modalities to understand documents; Docling supports inline (HuggingFace Transformers, MLX, vLLM) and API-based engines (OpenAI-compatible).  
  Ref: [docling/datamodel/pipeline_options_vlm_model.py:60-65](), [docling/pipeline/vlm_pipeline.py:89-99]().

* **JATS**  
  Journal Article Tag Suite, a standard XML format for scholarly articles. Parsed with `JatsDocumentBackend`.  
  Ref: [docling/document_converter.py:65-65]().

* **XBRL**  
  eXtensible Business Reporting Language; an XML format for financial reports parsed with `XBRLDocumentBackend`.  
  Ref: [docling/document_converter.py:67-67]().

* **USPTO**  
  The US Patent and Trademark Office XML format for patent documents, handled by `PatentUsptoDocumentBackend`.  
  Ref: [docling/document_converter.py:66-66]().

* **OTSL**  
  Optimized Table Structure Language, an internal format used by advanced table structure recognition models such as GraniteVision and TableFormer.  
  Ref: [docling/datamodel/pipeline_options.py:178-194]().

* **EBCDIC**  
  Extended Binary Coded Decimal Interchange Code, a mainframe fixed-width encoding format for data files; supported via `EbcdicDocumentBackend`.  
  Ref: [docling/document_converter.py:39-39]().

Sources: [docling/document_converter.py:39-121](), [docling/datamodel/pipeline_options_vlm_model.py:60-65](), [docling/pipeline/vlm_pipeline.py:89-99](), [docling/datamodel/pipeline_options.py:178-194]()

---

## Internal Components & Registry

Docling uses a plugin-based architecture employing factories to enable modular loading and extension of OCR, layout, and table structure components.

**Factory and Plugin Architecture**
```mermaid
graph LR
    subgraph RegistrySystem ["Registry System"]
        BaseF["BaseFactory"]
        OcrF["get_ocr_factory\n(docling.models.factories)"]
        LayoutF["get_layout_factory\n(docling.models.factories)"]
        TableF["get_table_structure_factory\n(docling.models.factories)"]
    end

    subgraph Plugins ["Plugins and Models"]
        TesseractP["Tesseract OCR Model"]
        EasyOcrP["EasyOCR Model"]
        RapidOcrP["RapidOCR Model"]
    end

    OcrF -- "Loads" --> TesseractP
    OcrF -- "Loads" --> EasyOcrP
    OcrF -- "Loads" --> RapidOcrP

    DocConv["DocumentConverter\n(class DocumentConverter)"] -- "Uses via factories" --> OcrF
    DocConv -- "Uses via factories" --> LayoutF
    DocConv -- "Uses via factories" --> TableF
```
Sources: [docling/document_converter.py:1-193](), [docling/pipeline/standard_pdf_pipeline.py:63-67]()

- The pipeline system leverages robust input routing via enums `InputFormat` and dictionaries mapping extensions and mime types [docling/datamodel/base_models.py:153-217]().
- KServe v2 integration provides remote gRPC/HTTP based inference serving capabilities for models such as OCR and object detection [docling/datamodel/pipeline_options.py:40-40]().
- The `ThreadedDoclingParseDocumentBackend` is an advanced, performant PDF parser backend implementing multi-threaded parsing using the `docling-parse` library [docling/document_converter.py:36-38]().

Sources: [docling/datamodel/base_models.py:153-217](), [docling/datamodel/pipeline_options.py:40-40](), [docling/document_converter.py:36-38]()

---

## Additional Notes

**Supported Formats Overview**

Docling supports an extensive variety of input and output formats unified by the `InputFormat` and `OutputFormat` enumerations. Input formats include:

- Office documents: DOCX, XLSX, PPTX, and legacy DOC, XLS, PPT
- Markup: Markdown, AsciiDoc, HTML, MHTML
- PDF and images: PDF, JPG, PNG, TIFF, GIF, WEBP
- Audio and video: WAV, MP3, MP4, MOV, and transcription outputs via ASR
- Specialized XML schemas: JATS, USPTO, XBRL, DocLang
- Others: EBCDIC, BoxNote, Email, AFP, EPUB, and iWork Documents

Output formats include Markdown, JSON, HTML, DocLang XML, plain text, doctags, chunks, WebVTT, and LaTeX.

Sources: [docling/datamodel/base_models.py:97-152]()

---

# Summary

This glossary page serves as a reference to understand the key terms, domain concepts, technical jargon, and architectural components of the Docling codebase. It clarifies how documents traverse from raw inputs through backend abstractions, pipeline stages, and finally into rich, structured representations (`DoclingDocument`) suitable for downstream AI and ML workflows.

New engineers can leverage the code pointers and diagrams to quickly map domain-level ideas to precise implementations, facilitating effective navigation and extension of the system.

**Sources**:  
- [docling/document_converter.py:1-193]()  
- [docling/datamodel/document.py:30-38]()  
- [docling/datamodel/base_models.py:88-217]()  
- [docling/backend/abstract_backend.py:30-70]()  
- [docling/pipeline/standard_pdf_pipeline.py:63-158]()  
- [docling/pipeline/vlm_pipeline.py:76-177]()