# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/models.py](marker/models.py)
- [marker/settings.py](marker/settings.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides installation instructions, system requirements, and quickstart examples for using Marker to convert documents to markdown, JSON, HTML, and other formats. After completing this guide, you will have Marker installed and be able to run your first document conversions.

For detailed configuration options, see **3.4. Configuration System**. For advanced usage patterns and features, see **3. User Guide**. For information about extending Marker with custom components, see **7. Development Guide**.

---

## System Requirements

### Python Version

Marker requires **Python 3.10 or higher** [pyproject.toml:10-10](). The package is tested on Python 3.10 through 3.12 [uv.lock:3-28]().

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **RAM** | 8GB | 16GB+ |
| **VRAM** (GPU) | 8GB | 16GB+ for batch processing |
| **Storage** | 5GB for models | 10GB+ |
| **CPU** | 4 cores | 8+ cores for parallel processing |

### Compute Device Support

Marker automatically detects and uses the best available compute device for local torch models (like OCR error detection and fast layout) using the `Settings` class [marker/settings.py:10-52](). Heavy VLM models run on a separate inference server [marker/models.py:23-42]().

**Device Selection Logic**
```mermaid
graph TD
    ["Start"] --> ["ManualOverride"]
    ["ManualOverride"] -- "Yes" --> ["UseManual"]
    ["ManualOverride"] -- "No" --> ["CheckCUDA"]
    ["CheckCUDA"] -- "Yes" --> ["UseCUDA"]
    ["CheckCUDA"] -- "No" --> ["CheckMPS"]
    ["CheckMPS"] -- "Yes" --> ["UseMPS"]
    ["CheckMPS"] -- "No" --> ["UseCPU"]

    subgraph "DeviceSelectionLogic [marker/settings.py:33-45]"
        ["ManualOverride"]{"TORCH_DEVICE set?"}
        ["CheckCUDA"]{"CUDA Available?"}
        ["CheckMPS"]{"MPS Available?"}
        ["UseManual"]["Use Specified Device"]
        ["UseCUDA"]["Use CUDA"]
        ["UseMPS"]["Use MPS"]
        ["UseCPU"]["Use CPU"]
    end
```

**Sources:** [marker/settings.py:29-45]()

| Device | Performance | Notes |
|--------|-------------|-------|
| **CUDA (NVIDIA GPU)** | Best | Requires `vllm` for the inference server [README.md:89-91]() |
| **MPS (Apple Silicon)** | Good | Requires `llama.cpp` for the inference server [README.md:92-96]() |
| **CPU** | Functional | Requires `llama.cpp` for the inference server [README.md:92-96]() |

You can override automatic detection for local models by setting the `TORCH_DEVICE` environment variable [marker/settings.py:29-31]().

---

## Installation

### Prerequisites

Before installing Marker, ensure you have PyTorch installed. Visit [PyTorch's installation page](https://pytorch.org/get-started/locally/) to install the version appropriate for your hardware [README.md:73-79]().

### Inference Backend Prerequisites
Marker uses Surya, which requires an external inference server for VLM tasks [README.md:107-107]().
- **NVIDIA GPU**: Install [Docker](https://docs.docker.com/get-docker/) and the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) for `vllm` support [README.md:91-91]().
- **CPU / Apple Silicon**: Install `llama.cpp` (e.g., `brew install llama.cpp`) [README.md:92-96]().

### Basic Installation

For core PDF and image conversion:

```bash
pip install marker-pdf
```

This installs core dependencies including `surya-ocr` for layout/OCR, `pdftext` for extraction, and `transformers` [pyproject.toml:12-34]().

### Full Installation

To support additional document formats (DOCX, PPTX, XLSX, HTML, EPUB):

```bash
pip install marker-pdf[full]
```

This adds optional dependencies defined in the `full` extra [pyproject.toml:39-46]():

| Dependency | Purpose |
|------------|---------|
| `mammoth` | DOCX file conversion [pyproject.toml:41]() |
| `python-pptx` | PPTX file handling [pyproject.toml:43]() |
| `openpyxl` | XLSX spreadsheet conversion [pyproject.toml:42]() |
| `ebooklib` | EPUB ebook processing [pyproject.toml:44]() |
| `weasyprint` | HTML/CSS rendering [pyproject.toml:45]() |

**Sources:** [pyproject.toml:39-46](), [README.md:81-85]()

---

## Command-Line Interface Overview

Marker provides several CLI entry points registered via `project.scripts` [pyproject.toml:48-52]().

```mermaid
graph LR
    subgraph "CLI Entry Points [pyproject.toml:48-52]"
        ["marker"] --> ["batch"]
        ["marker_single"] --> ["single"]
        ["marker_gui"] --> ["interactive"]
        ["marker_server"] --> ["api"]
    end
    
    subgraph "Use Cases"
        ["batch"]["Batch Processing [marker/scripts/convert.py]"]
        ["single"]["Single File Conversion [marker/scripts/convert_single.py]"]
        ["interactive"]["Streamlit Web UI [marker/scripts/run_streamlit_app.py]"]
        ["api"]["FastAPI Server [marker/scripts/server.py]"]
    end
```

**Sources:** [pyproject.toml:48-52](), [convert.py:1-4](), [convert_single.py:1-4]()

---

## Quick Start: Single File Conversion

### Basic PDF Conversion

Convert a PDF to markdown (default) using the `marker_single` script [pyproject.toml:50]():

```bash
marker_single /path/to/document.pdf
```

### Conversion Modes
Marker supports two primary modes that balance speed and accuracy [README.md:102-106]():
- **Balanced**: Uses the Surya VLM for layout and OCRs the whole page if text quality is low. Default on GPU [README.md:103-103]().
- **Fast**: Uses a lightweight `rf-detr` layout detector and `pdftext` for extraction. Default on CPU/MPS [README.md:104-104]().

### Common CLI Options

| Flag | Description |
|------|-------------|
| `--mode` | Choice of `balanced` or `fast` [README.md:102]() |
| `--output_format` | Choice of `markdown`, `json`, `html`, etc. [README.md:23]() |
| `--use_llm` | Enables LLM-based accuracy boost (e.g., table merging) [README.md:51-53]() |
| `--disable_ocr` | Turns off all VLM calls for pure text-layer extraction [README.md:106]() |

**Sources:** [README.md:102-108](), [marker/builders/layout.py:26-36]()

---

## Model Initialization

When Marker runs for the first time, it initializes predictors. The `create_model_dict` function in `marker/models.py` orchestrates the loading of thin clients that communicate with the inference servers [marker/models.py:8-61]().

```mermaid
graph TD
    ["create_model_dict"] --> ["layout_model"]
    ["create_model_dict"] --> ["fast_layout_model"]
    ["create_model_dict"] --> ["recognition_model"]
    ["create_model_dict"] --> ["ocr_error_model"]

    subgraph "ModelDictionary [marker/models.py:44-61]"
        ["create_model_dict"]["create_model_dict()"]
        ["layout_model"]["LayoutPredictor (VLM Client)"]
        ["fast_layout_model"]["FastLayoutPredictor (rf-detr)"]
        ["recognition_model"]["RecognitionPredictor (OCR Client)"]
        ["ocr_error_model"]["OCRErrorPredictor (DistilBert Client)"]
    end
```

**Sources:** [marker/models.py:8-61]()

---

## Quick Start: Python API

You can use Marker programmatically by instantiating a converter and providing the model dictionary.

**Basic Example:**

```python
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict

# 1. Initialize models/clients
model_dict = create_model_dict()

# 2. Initialize the converter (defaults to balanced or fast based on device)
converter = PdfConverter(
    artifact_dict=model_dict
)

# 3. Run conversion
rendered = converter("document.pdf")

# 4. Access output (e.g., markdown)
print(rendered.markdown)
```

**Sources:** [marker/models.py:8-42](), [marker/builders/layout.py:26-36]()

---

## Environment Configuration

Marker uses `pydantic-settings` to manage configuration via environment variables or a `local.env` file [marker/settings.py:10-52]().

| Variable | Description | Default |
|----------|-------------|---------|
| `TORCH_DEVICE` | Force device for local models (e.g., `cuda`, `cpu`, `mps`) | Auto-detected |
| `GOOGLE_API_KEY` | Key for Gemini models (if using LLM mode) | `""` |
| `OUTPUT_DIR` | Where results are saved | `conversion_results` |
| `DEBUG_DATA_FOLDER` | Where debug artifacts are saved | `debug_data` |

**Sources:** [marker/settings.py:12-48]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/config/parser.py](marker/config/parser.py)
- [marker/config/printer.py](marker/config/printer.py)
- [marker/scripts/convert.py](marker/scripts/convert.py)
- [marker/scripts/server.py](marker/scripts/server.py)
- [marker/scripts/streamlit_app.py](marker/scripts/streamlit_app.py)
- [marker/settings.py](marker/settings.py)
- [marker/utils/batch.py](marker/utils/batch.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides comprehensive instructions for end users on how to use Marker to convert documents through its various interfaces. It covers the available user interfaces, basic workflows, configuration options, and output formats.

For architectural details about how Marker works internally, see [Architecture Overview](#4). For information on extending or customizing Marker's behavior, see [Development Guide](#7).

---

## Overview of User Interfaces

Marker provides multiple interfaces for document conversion, each suited to different use cases:

### Command-Line Tools

Marker provides several CLI commands defined as entry points in the project configuration:

| Command | Purpose | Entry Point |
|---------|---------|-------------|
| `marker` | Batch convert multiple documents | [marker/scripts/convert.py:153-206]() |
| `marker_single` | Convert a single document | [marker/scripts/convert_single.py:1-4]() |
| `marker_gui` | Launch Streamlit interface | [marker/scripts/run_streamlit_app.py:1-4]() |
| `marker_server` | Start FastAPI server | [marker/scripts/server.py:173-185]() |

Detailed documentation for CLI usage is in [Command Line Interface](#3.1).

**Sources:** [pyproject.toml:48-52](), [convert.py:1-4](), [convert_single.py:1-4](), [marker/scripts/convert.py:153-206]()

### Python API

For programmatic usage, users instantiate converter classes and provide a model dictionary:

```python
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict

# Create the model dictionary with predictors
artifact_dict = create_model_dict() 

# Initialize converter
converter = PdfConverter(
    config=config_dict,
    artifact_dict=artifact_dict
)

# Execute conversion
rendered = converter("path/to/document.pdf")
```

The Python API provides full control over configuration, processors, and renderers. See [Python API](#3.2) for complete documentation.

**Sources:** [marker/scripts/server.py:104-112](), [marker/scripts/streamlit_app.py:32-40](), [README.md:107-108]()

### Web Interfaces

Two web-based interfaces are available for interactive use and remote integration:

- **Streamlit GUI** (`marker_gui`): Interactive upload and conversion with real-time preview and option adjustment via `marker/scripts/streamlit_app.py` [marker/scripts/streamlit_app.py:60-186]().
- **FastAPI Server** (`marker_server`): A RESTful API allowing remote document processing using the `FastAPI` framework [marker/scripts/server.py:42-170]().

See [Web Interfaces](#3.3) for details on deployment and usage.

**Sources:** [pyproject.toml:51-52](), [marker/scripts/server.py:42-170](), [marker/scripts/streamlit_app.py:60-186]()

---

## User Interface Architecture

The following diagram shows how different user interfaces connect to the core conversion engine through the `ConfigParser` and `create_model_dict` utilities.

### Interface to Core Engine Mapping
```mermaid
graph TB
    subgraph "User_Entry_Points"
        [marker_single] --> [convert_single_cli]
        [marker] --> [convert_cli]
        [marker_server] --> [server_cli]
        [marker_gui] --> [streamlit_app_cli]
    end
    
    subgraph "Configuration_and_Models"
        [convert_single_cli] --> [ConfigParser]
        [convert_cli] --> [ConfigParser]
        [server_cli] --> [ConfigParser]
        [streamlit_app_cli] --> [ConfigParser]
        
        [ConfigParser] -- "generate_config_dict()" --> [PdfConverter]
        [create_model_dict] -- "artifact_dict" --> [PdfConverter]
    end
    
    subgraph "Core_Conversion_Logic"
        [PdfConverter] -- "orchestrates" --> [PdfProvider]
        [PdfConverter] -- "orchestrates" --> [DocumentBuilder]
        [PdfConverter] -- "orchestrates" --> [BaseRenderer]
    end

    subgraph "Inference_Layer"
        [create_model_dict] -- "loads_local_models" --> [OCRErrorModel]
        [SuryaInferenceManager] -- "spawns_server" --> [vLLM_or_llama.cpp]
    end
```

**Sources:** [marker/config/parser.py:19-21](), [marker/scripts/convert.py:45-48](), [marker/scripts/convert.py:192-196](), [marker/scripts/server.py:101-112](), [marker/scripts/streamlit_app.py:29-40]()

---

## Basic Conversion Workflow

The following diagram illustrates the typical workflow when using Marker, from input files to final output generation using the `save_output` utility.

### Data Flow Workflow
```mermaid
graph LR
    subgraph "Input_Phase"
        [Input_Files] -- "PDF/Images/DOCX" --> [PdfConverter]
        [CLI_Options] -- "ConfigParser.generate_config_dict" --> [PdfConverter]
    end
    
    subgraph "Execution_Phase"
        [PdfConverter] -- "__call__" --> [Rendered_Object]
    end
    
    subgraph "Output_Phase"
        [Rendered_Object] -- "text_from_rendered" --> [text_and_images]
        [text_and_images] -- "save_output" --> [Filesystem]
    end
```

**Sources:** [marker/scripts/convert.py:88-97](), [marker/config/parser.py:95-132](), [marker/scripts/streamlit_app.py:156-160](), [marker/scripts/server.py:112-113]()

---

## Configuration System Overview

Marker uses a hierarchical configuration system. The `ConfigParser` class handles merging CLI flags and JSON configs, while `Settings` manages environment-level defaults.

### Key Configuration Categories

| Category | Example Options | Description |
|----------|----------------|-------------|
| **Output Control** | `--output_format`, `--output_dir` | Handled by `get_renderer` and `get_output_folder` in `ConfigParser` [marker/config/parser.py:144-189](). |
| **Processing Modes** | `--mode`, `--use_llm`, `--disable_ocr` | Flags that trigger specific logic in `generate_config_dict` [marker/config/parser.py:85-132](). |
| **Device Settings** | `TORCH_DEVICE` | Managed by the `Settings` class via `pydantic-settings` [marker/settings.py:29-45](). |
| **LLM Configuration** | `GOOGLE_API_KEY`, `--llm_service` | Configures `get_llm_service` for hybrid mode [marker/config/parser.py:134-142](). |

For complete configuration documentation, see [Configuration System](#3.4).

**Sources:** [marker/config/parser.py:19-194](), [marker/settings.py:10-52]()

---

## Supported Input Formats

Marker supports conversion of multiple document formats, with some requiring the `full` extra installation.

| Format | Extension | Requirements |
|--------|-----------|--------------|
| **PDF** | `.pdf` | Core functionality |
| **Images** | `.png`, `.jpg`, `.jpeg` | Core functionality |
| **PowerPoint** | `.pptx` | `python-pptx` (optional) [pyproject.toml:43-43]() |
| **Word** | `.docx` | `mammoth` (optional) [pyproject.toml:41-41]() |
| **Excel** | `.xlsx` | `openpyxl` (optional) [pyproject.toml:42-42]() |
| **EPUB** | `.epub` | `ebooklib` (optional) [pyproject.toml:44-44]() |
| **HTML** | `.html` | `weasyprint` (optional) [pyproject.toml:45-45]() |

To install with full format support:
`pip install marker-pdf[full]` [README.md:81-85]()

---

## Output Format Options

The `get_renderer` method in `ConfigParser` maps the `--output_format` flag to specific renderer classes:

- **Markdown** (`MarkdownRenderer`): Default format for high-speed LLM ingestion [marker/config/parser.py:149-149]().
- **JSON** (`JSONRenderer`): Hierarchical block structure with metadata [marker/config/parser.py:147-147]().
- **HTML** (`HTMLRenderer`): Semantic web-ready markup [marker/config/parser.py:151-151]().
- **Chunks** (`ChunkRenderer`): Flattened blocks for RAG (Retrieval-Augmented Generation) [marker/config/parser.py:153-153]().

The utility `text_from_rendered` handles the extraction of text and image data from these rendered objects [marker/output.py:26-26]().

For detailed format specifications, see [Output Formats and Options](#3.5).

**Sources:** [marker/config/parser.py:144-156](), [marker/scripts/server.py:113-113](), [marker/scripts/streamlit_app.py:160-160]()

---

## Environment Configuration

Key environment variables managed by `marker/settings.py`:

- `TORCH_DEVICE`: Override automatic detection of `cuda`, `mps`, or `cpu` [marker/settings.py:29-31]().
- `GOOGLE_API_KEY`: Required for the default `GoogleGeminiService` [marker/settings.py:26-26]().
- `OUTPUT_DIR`: Default location for saved files [marker/settings.py:13-13]().
- `DEBUG_DATA_FOLDER`: Directory for diagnostic outputs when `--debug` is used [marker/settings.py:15-15]().

**Sources:** [marker/settings.py:10-52]()

---

## Next Steps

- For detailed CLI documentation, see [Command Line Interface](#3.1)
- For Python API reference, see [Python API](#3.2)
- For web interface setup, see [Web Interfaces](#3.3)
- For advanced configuration, see [Configuration System](#3.4)
- For output format specifications, see [Output Formats and Options](#3.5)

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/converters/__init__.py](marker/converters/__init__.py)
- [marker/processors/llm/llm_meta.py](marker/processors/llm/llm_meta.py)
- [marker/scripts/__init__.py](marker/scripts/__init__.py)
- [marker/scripts/common.py](marker/scripts/common.py)
- [marker/scripts/convert.py](marker/scripts/convert.py)
- [marker/scripts/convert_single.py](marker/scripts/convert_single.py)
- [marker/scripts/run_streamlit_app.py](marker/scripts/run_streamlit_app.py)
- [marker/scripts/server.py](marker/scripts/server.py)
- [marker/scripts/streamlit_app.py](marker/scripts/streamlit_app.py)
- [marker/settings.py](marker/settings.py)
- [marker/utils/batch.py](marker/utils/batch.py)
- [marker_app.py](marker_app.py)
- [marker_server.py](marker_server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed technical documentation for the command-line tools provided by the Marker system. These tools facilitate high-speed document conversion, batch processing, interactive exploration, and server-side deployment.

For information about using Marker as a Python library, see [Python API](#3.2). For details on the underlying configuration logic, see [Configuration System](#3.4).

## CLI Tools Overview

Marker defines its CLI tools as console script entry points in `pyproject.toml`. The following diagram maps the Natural Language commands to their internal Code Entity implementations and the primary configuration flow.

**CLI Tools to Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI Entry Points (Natural Language Space)"
        marker_single["`marker_single`<br/>convert_single_cli"]
        marker_cmd["`marker`<br/>convert_cli"]
        marker_gui["`marker_gui`<br/>streamlit_app_cli"]
        marker_server["`marker_server`<br/>server_cli"]
    end
    
    subgraph "Core Code Entities (Code Space)"
        ConfigParser["marker.config.parser.ConfigParser"]
        CustomClickPrinter["marker.config.printer.CustomClickPrinter"]
        PdfConverter["marker.converters.pdf.PdfConverter"]
        create_model_dict["marker.models.create_model_dict"]
        SuryaInferenceManager["surya.inference.SuryaInferenceManager"]
    end
    
    marker_single -- "uses" --> CustomClickPrinter
    marker_cmd -- "uses" --> CustomClickPrinter
    marker_cmd -- "manages" --> SuryaInferenceManager
    
    marker_single -- "instantiates" --> ConfigParser
    marker_cmd -- "instantiates" --> ConfigParser
    
    ConfigParser -- "resolves" --> PdfConverter
    
    marker_single -- "loads" --> create_model_dict
    marker_cmd -- "loads (per worker)" --> create_model_dict
```

Sources: [pyproject.toml:48-52](), [marker/scripts/convert.py:68-94](), [marker/scripts/convert_single.py:1-4](), [marker/scripts/server.py:101-112](), [marker/config/parser.py:32-32]()

## Script Entry Points

The following table lists the primary CLI commands and their corresponding implementation functions as defined in the project configuration:

| Command | Module Path | Entry Function |
|---------|-------------|----------------|
| `marker` | `marker.scripts.convert` | `convert_cli` |
| `marker_single` | `marker.scripts.convert_single` | `convert_single_cli` |
| `marker_gui` | `marker.scripts.run_streamlit_app` | `streamlit_app_cli` |
| `marker_server` | `marker.scripts.server` | `server_cli` |

Sources: [pyproject.toml:48-52](), [marker/scripts/convert.py:153](), [marker/scripts/convert_single.py:1-4](), [marker/scripts/server.py:176](), [marker/scripts/run_streamlit_app.py:6]()

## Single File Conversion (`marker_single`)

The `marker_single` tool is designed for processing a single document (PDF, image, or office format) with full control over the conversion pipeline via CLI flags. It uses `CustomClickPrinter` to dynamically expose options from all available builders and processors.

### Core Configuration Options
These options are defined in `ConfigParser.common_options` and are shared across most CLI tools.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--output_dir` | Path | `settings.OUTPUT_DIR` | Directory to save the converted output. |
| `--output_format` | Choice | `markdown` | Supports `markdown`, `json`, `html`, `chunks`. |
| `--page_range` | String | None | Comma-separated pages or ranges (e.g., `0,5-10`). |
| `--use_llm` | Flag | False | Uses an LLM to improve accuracy. |
| `--force_ocr` | Flag | False | Force OCR on the entire document. |
| `--mode` | Choice | `auto` | `balanced` (VLM layout) or `fast` (CPU layout). |
| `--debug` | Flag | False | Enables layout/PDF images and JSON debug data. |

Sources: [README.md:102-117](), [marker/settings.py:13-13](), [marker/scripts/streamlit_app.py:96-128](), [marker/scripts/server.py:81-92]()

## Batch Processing (`marker`)

The `marker` command handles bulk conversion of documents within a folder. It utilizes `torch.multiprocessing` to parallelize workloads.

### Execution Flow
1. **Initialization**: The script identifies all files in the `in_folder` [marker/scripts/convert.py:155-157]().
2. **Inference Management**: Spawns (or attaches to) a shared `SuryaInferenceManager` server. Workers communicate via `SURYA_INFERENCE_URL` [marker/scripts/convert.py:192-196]().
3. **Worker Pooling**: Spawns a `mp.Pool` using the `spawn` start method, required for CUDA compatibility [marker/scripts/convert.py:174-193]().
4. **Per-File Processing**: Each worker calls `process_single_pdf`, which initializes local models (like OCR error detection) via `worker_init` and instantiates a `PdfConverter` [marker/scripts/convert.py:42-95]().

### Batch Specific Flags
| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--workers` | Int | None | Number of parallel worker processes (calculated via `get_worker_count`). |
| `--max_tasks_per_worker` | Int | 200 | Tasks per process before recycling to prevent memory leaks. |
| `--skip_existing` | Flag | False | Skip files if output already exists in `output_dir`. |
| `--chunk_idx` | Int | 0 | Shard index for multi-node runs. |
| `--num_chunks` | Int | 1 | Total shards to split the file list into. |

Sources: [marker/scripts/convert.py:115-151](), [marker/utils/batch.py:8-29]()

## Interactive and Web Tools

### `marker_gui` (Streamlit)
Launches a web interface for interactive document exploration. It allows users to visualize layout detection and OCR results side-by-side with the generated Markdown.

- **Implementation**: Wraps `marker/scripts/streamlit_app.py` using a subprocess call [marker/scripts/run_streamlit_app.py:6-21]().
- **Logic**: Converts uploaded files using `PdfConverter` and displays results in a two-column layout [marker/scripts/streamlit_app.py:29-40](), [marker/scripts/streamlit_app.py:61-61]().
- **Debug View**: If `debug` is active, it displays layout and PDF debug images from the `debug_data_path` [marker/scripts/streamlit_app.py:172-185]().

### `marker_server` (FastAPI)
Provides a RESTful API for integrating Marker into other services.

- **Endpoints**:
    - `POST /marker`: Converts a PDF via a JSON body containing a `filepath` [marker/scripts/server.py:139-141]().
    - `POST /marker/upload`: Accepts a multipart file upload for conversion [marker/scripts/server.py:144-170]().
- **Lifespan**: The `lifespan` context manager handles model loading via `create_model_dict` and clean shutdown [marker/scripts/server.py:29-40]().

Sources: [marker/scripts/server.py:29-170](), [marker/scripts/streamlit_app.py:60-186]()

## Data Flow and Conversion Pipeline

The following diagram illustrates the data flow from a CLI command through the configuration parser to the final rendered output.

**Marker CLI Data Flow**

```mermaid
flowchart TD
    Input["Input File / Folder"] --> CLI["CLI Entry (convert_single_cli / convert_cli)"]
    CLI --> Args["kwargs (CLI Flags)"]
    
    subgraph "Config Resolution"
        Args --> CP["ConfigParser"]
        CP --> ConfigDict["config_dict (Dict)"]
        CP --> Renderer["Renderer Instance"]
        CP --> ConverterCls["Converter Class (PdfConverter)"]
    end
    
    ConfigDict --> Converter["Converter Instance"]
    Renderer --> Converter
    
    subgraph "Execution"
        Converter --> Rendered["Rendered Object"]
        Rendered --> Save["save_output()"]
    end
    
    Save --> Disk["Markdown / JSON / Images"]
    Save --> Meta["_meta.json"]
```

Sources: [marker/scripts/convert.py:85-97](), [marker/scripts/streamlit_app.py:155-160](), [marker/scripts/server.py:101-114]()

## Environment Variables
The CLI behavior is influenced by environment variables for hardware acceleration and thread management.

- `TORCH_DEVICE`: Overrides automatic device detection (e.g., `cuda`, `cpu`, `mps`) [marker/settings.py:29-31]().
- `SURYA_INFERENCE_URL`: Points to a running VLM inference server [marker/scripts/convert.py:196]().
- `PYTORCH_ENABLE_MPS_FALLBACK="1"`: Enables fallback for ops not supported on Apple Silicon [marker/scripts/convert.py:12]().
- `IN_STREAMLIT="true"`: Disables internal multiprocessing within surya to prevent hangs [marker/scripts/convert.py:22]().
- `OMP_NUM_THREADS="2"`: Limits OpenMP threads to avoid contention in multiprocessing pools [marker/scripts/convert.py:17]().

Sources: [marker/settings.py:29-45](), [marker/scripts/convert.py:12-22](), [marker/scripts/streamlit_app.py:11-12]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/__init__.py](marker/converters/__init__.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/output.py](marker/output.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_meta.py](marker/processors/llm/llm_meta.py)
- [marker/renderers/__init__.py](marker/renderers/__init__.py)
- [marker/renderers/html.py](marker/renderers/html.py)
- [marker/scripts/convert_single.py](marker/scripts/convert_single.py)

</details>



This page explains how to use Marker programmatically as a Python library. It covers instantiating converters, configuring them, processing documents, and working with the `Document` object.

---

## Overview

Marker's Python API provides programmatic access to document conversion capabilities. The core pattern involves:

1.  Creating a model dictionary with `create_model_dict()` [marker/scripts/convert_single.py:26]().
2.  Instantiating a converter (e.g., `PdfConverter`) [marker/converters/pdf.py:114-121]().
3.  Calling the converter on a file path or `io.BytesIO` object [marker/converters/pdf.py:172-176]().
4.  Processing the rendered output using `text_from_rendered()` [marker/output.py:58-72]().

**Diagram: Core API Flow**

```mermaid
graph LR
    subgraph "Initialization"
        [create_model_dict] --> [PdfConverter]
    end
    subgraph "Execution"
        [PdfConverter] --> [PdfConverter_call]
        [PdfConverter_call] --> [Rendered_Output_BaseModel]
    end
    subgraph "Output Processing"
        [Rendered_Output_BaseModel] --> [text_from_rendered]
        [text_from_rendered] --> [Text_Metadata_Images]
    end
```

Sources: [marker/converters/pdf.py:114-176](), [marker/scripts/convert_single.py:26-40](), [marker/output.py:58-72]()

---

## Basic Usage

### Minimal Example

The simplest usage requires model initialization, converter instantiation, and file processing.

```python
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered

# Initialize models
artifact_dict = create_model_dict()

# Instantiate converter
converter = PdfConverter(
    artifact_dict=artifact_dict,
)

# Convert document
rendered = converter("path/to/file.pdf")

# Extract text output
text, ext, images = text_from_rendered(rendered)
```

**Table: Basic API Components**

| Component | Module Path | Purpose |
| :--- | :--- | :--- |
| `create_model_dict()` | `marker.models` | Creates artifact dictionary containing Surya models. |
| `PdfConverter` | `marker.converters.pdf` | Main converter for full document processing [marker/converters/pdf.py:59-62](). |
| `text_from_rendered()` | `marker.output` | Extracts text, extension, and images from rendered output [marker/output.py:58-72](). |
| `save_output()` | `marker.output` | Persists text, metadata, and images to disk [marker/output.py:81-103](). |

Sources: [marker/converters/pdf.py:59-166](), [marker/output.py:58-103]()

---

## Converter Lifecycle

The `PdfConverter` orchestrates the full pipeline from raw input to formatted output.

### Initialization and Dependency Resolution
When a converter is initialized, it resolves its internal components using `resolve_dependencies` [marker/converters/__init__.py:24-41](). This method inspects the constructor of a class (like a processor or service) and injects the `config` and required models from the `artifact_dict`.

### Processor Initialization
Marker uses `initialize_processors` to set up the execution pipeline [marker/converters/__init__.py:43-63](). 
*   It distinguishes between standard processors and `BaseLLMSimpleBlockProcessor` types.
*   Simple LLM processors are grouped into an `LLMSimpleBlockMetaProcessor` to enable parallel execution of API calls [marker/converters/__init__.py:57-62]().

**Diagram: Converter Initialization and Data Flow**

```mermaid
graph TD
    [PdfConverter_init] --> [resolve_dependencies]
    [resolve_dependencies] --> [initialize_processors]
    [initialize_processors] --> [LLMSimpleBlockMetaProcessor]
    [PdfConverter_init] --> [MarkdownRenderer]
    [PdfConverter_init] --> [GoogleGeminiService]
    
    subgraph "Artifact Injection"
        [artifact_dict] --> [LLM_Service_Injection]
        [LLM_Service_Injection] --> [BaseProcessor_instances]
    end
```

Sources: [marker/converters/pdf.py:114-166](), [marker/converters/__init__.py:24-63](), [marker/processors/llm/llm_meta.py:14-26]()

---

## Configuration

Configuration is managed via a dictionary passed to the converter's `__init__` method.

```python
config = {
    "use_llm": True,
    "mode": "balanced",
    "paginate_output": True
}

converter = PdfConverter(
    artifact_dict=artifact_dict,
    config=config
)
```

**Table: Key Configuration Options**

| Key | Type | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `use_llm` | `bool` | `False` | Enable LLM-based accuracy improvements [marker/converters/pdf.py:71-74](). |
| `mode` | `str` | `None` | `balanced` (GPU default) or `fast` (CPU default) [marker/converters/pdf.py:75-81](). |
| `max_concurrency` | `int` | `3` | Concurrent requests for LLM processors [marker/processors/llm/__init__.py:42-45](). |
| `paginate_output` | `bool` | `False` | Wraps output in page-based `div` tags (HTML) [marker/renderers/html.py:39-42](). |

Sources: [marker/converters/pdf.py:71-136](), [marker/processors/llm/__init__.py:42-45](), [marker/renderers/html.py:35-42]()

---

## Working with Renderers

Renderers transform the `Document` object into specific formats. The `BaseRenderer` provides shared utilities for image extraction and metadata generation [marker/renderers/__init__.py:20-38]().

*   **HTMLRenderer**: Generates structured HTML. It uses `splice_content_refs` to resolve `<content-ref>` placeholders by string substitution, which is more performant than per-node BeautifulSoup parsing [marker/renderers/html.py:90-127]().
*   **JSON Conversion**: The utility `json_to_html` allows converting JSON block outputs back to HTML, resolving placeholders for LLM processor loops [marker/output.py:39-48]().

Sources: [marker/renderers/__init__.py:20-46](), [marker/renderers/html.py:30-161](), [marker/output.py:39-48]()

---

## LLM Integration

If `use_llm` is enabled, the system uses specialized processors to enhance document quality.

### LLM Meta Processor
The `LLMSimpleBlockMetaProcessor` acts as a wrapper for multiple simple LLM processors (like equations or headers). It collects all prompts and executes them in parallel using a `ThreadPoolExecutor` [marker/processors/llm/llm_meta.py:14-65]().

### Processor Hierarchy
1.  **BaseLLMProcessor**: Provides utilities like `normalize_block_json` (scaling bboxes to 0-1000) and `extract_image` [marker/processors/llm/__init__.py:37-105]().
2.  **BaseLLMComplexBlockProcessor**: Handles complex rewriting logic where blocks might be processed sequentially or require specific page context [marker/processors/llm/__init__.py:132-176]().
3.  **BaseLLMSimpleBlockProcessor**: Designed for single-block rewrites (e.g., OCR correction, math conversion) [marker/processors/llm/__init__.py:177-207]().

**Diagram: LLM Execution Flow**

```mermaid
graph TD
    [LLMSimpleBlockMetaProcessor_call] --> [block_prompts]
    [block_prompts] --> [executor_submit_get_response]
    [executor_submit_get_response] --> [BaseService_call]
    [BaseService_call] --> [processor_rewrite_block]
    [processor_rewrite_block] --> [Document_Update]
```

Sources: [marker/processors/llm/__init__.py:37-207](), [marker/processors/llm/llm_meta.py:14-74](), [marker/converters/__init__.py:48-63]()

---

# Page: Web Interfaces

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/scripts/__init__.py](marker/scripts/__init__.py)
- [marker/scripts/common.py](marker/scripts/common.py)
- [marker/scripts/convert.py](marker/scripts/convert.py)
- [marker/scripts/run_streamlit_app.py](marker/scripts/run_streamlit_app.py)
- [marker/scripts/server.py](marker/scripts/server.py)
- [marker/scripts/streamlit_app.py](marker/scripts/streamlit_app.py)
- [marker/utils/batch.py](marker/utils/batch.py)
- [marker_app.py](marker_app.py)
- [marker_server.py](marker_server.py)

</details>



Marker provides two web-based interfaces for document conversion: an interactive Streamlit application for demonstrations and testing, and a FastAPI-based REST server for programmatic access. Both interfaces provide access to the full document processing pipeline with configurable options.

For command-line usage, see [Command Line Interface](3.1). For direct Python API usage, see [Python API](3.2).

## Streamlit Interactive Interface

The Streamlit interface provides an interactive web UI for testing and demonstrating Marker's capabilities. It offers a visual interface with real-time preview and debugging features.

### Application Structure

The Streamlit app is implemented in `marker/scripts/streamlit_app.py` and provides a side-by-side interface for document upload, configuration, and output preview.

**Streamlit UI Data Flow**
```mermaid
graph TD
    subgraph "Streamlit UI Components [marker/scripts/streamlit_app.py]"
        UPLOAD["st.sidebar.file_uploader()"]
        PREVIEW["st.image() Preview"]
        OPTIONS["Sidebar Controls"]
        OUTPUT["col2 Output Display"]
    end
    
    subgraph "Configuration Mapping"
        PAGE_RANGE["page_range"]
        OUTPUT_FORMAT["output_format"]
        USE_LLM["use_llm"]
        FORCE_OCR["force_ocr"]
        DEBUG["debug"]
        MODE["mode"]
    end
    
    subgraph "Processing Pipeline [marker/converters/pdf.py]"
        CONFIG_PARSER["ConfigParser"]
        PDF_CONVERTER["PdfConverter"]
        RENDER["text_from_rendered()"]
    end
    
    UPLOAD --> PREVIEW
    OPTIONS --> PAGE_RANGE
    OPTIONS --> OUTPUT_FORMAT
    OPTIONS --> USE_LLM
    OPTIONS --> FORCE_OCR
    OPTIONS --> DEBUG
    OPTIONS --> MODE
    
    PAGE_RANGE --> CONFIG_PARSER
    OUTPUT_FORMAT --> CONFIG_PARSER
    USE_LLM --> CONFIG_PARSER
    FORCE_OCR --> CONFIG_PARSER
    DEBUG --> CONFIG_PARSER
    MODE --> CONFIG_PARSER
    
    CONFIG_PARSER --> PDF_CONVERTER
    PDF_CONVERTER --> RENDER
    RENDER --> OUTPUT
```
Sources: [marker/scripts/streamlit_app.py:60-171](), [marker/scripts/streamlit_app.py:29-41]()

### Key Features

The interface supports multiple file types and provides comprehensive configuration options:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| File Upload | Supports PDF, images, Office documents, HTML, EPUB | `st.sidebar.file_uploader` [marker/scripts/streamlit_app.py:74-77]() |
| Page Preview | Visual preview of selected pages | `get_page_image()` and `st.image()` [marker/scripts/streamlit_app.py:89-90]() |
| Format Selection | Markdown, JSON, HTML, chunks output formats | `st.sidebar.selectbox` [marker/scripts/streamlit_app.py:96-98]() |
| Mode Selection | auto, balanced (GPU), fast (CPU) | `st.sidebar.selectbox` [marker/scripts/streamlit_app.py:99-106]() |
| LLM Integration | Optional AI enhancement toggle | `use_llm` checkbox [marker/scripts/streamlit_app.py:109-111]() |
| Debug Mode | Shows intermediate processing images | `debug` checkbox [marker/scripts/streamlit_app.py:128-128]() |

### Conversion Flow

The `convert_pdf` function in the script orchestrates the conversion process by initializing a `PdfConverter` with the provided `ConfigParser` and `model_dict`.

**Conversion Sequence**
```mermaid
sequenceDiagram
    participant USER as "User Interface"
    participant APP as "marker/scripts/streamlit_app.py"
    participant PARSER as "marker/config/parser.py:ConfigParser"
    participant CONV as "marker/converters/pdf.py:PdfConverter"
    participant RENDER as "marker/output.py:text_from_rendered"
    
    USER->>APP: "Upload file + Click Run Marker"
    APP->>PARSER: "ConfigParser(cli_options)"
    PARSER->>CONV: "PdfConverter(config, artifact_dict, ...)"
    CONV->>CONV: "__call__(fname)"
    CONV->>RENDER: "text_from_rendered(rendered)"
    RENDER->>APP: "text, ext, images"
    APP->>USER: "Display col2 (Markdown/JSON/HTML)"
```
Sources: [marker/scripts/streamlit_app.py:29-41](), [marker/scripts/streamlit_app.py:134-160]()

### Debug Visualization

When debug mode is enabled, the interface displays intermediate processing artifacts extracted from the `debug_data_path` metadata field:

- PDF page images (e.g., `pdf_page_0.png`) [marker/scripts/streamlit_app.py:176-178]()
- Layout detection visualization (e.g., `layout_page_0.png`) [marker/scripts/streamlit_app.py:179-183]()
- Raw output code block [marker/scripts/streamlit_app.py:184-185]()

### Entry Point

The Streamlit application is launched through the `marker/scripts/run_streamlit_app.py` script, which wraps the `streamlit run` command in a subprocess.

**Launcher Logic**
```mermaid
graph LR
    ENTRY["marker_app.py"] --> CLI["streamlit_app_cli()"]
    CLI --> SUBPROCESS["subprocess.run()"]
    SUBPROCESS --> STREAMLIT["streamlit run marker/scripts/streamlit_app.py"]
```
Sources: [marker_app.py:1-4](), [marker/scripts/run_streamlit_app.py:6-22]()

## FastAPI REST Server

The FastAPI server provides a RESTful API for programmatic document conversion with two main endpoints for different input methods.

### Server Architecture

The server uses a FastAPI lifespan context manager to load models into `app_data["models"]` using `create_model_dict()` upon startup and clear them on shutdown via `shutdown_models()`.

**FastAPI Internal Structure**
```mermaid
graph TD
    subgraph "FastAPI Application [marker/scripts/server.py]"
        APP["FastAPI(lifespan=lifespan)"]
        LIFESPAN["lifespan() asynccontextmanager"]
        MODELS["app_data['models'] = create_model_dict()"]
        SHUTDOWN["shutdown_models(app_data['models'])"]
    end
    
    subgraph "API Endpoints"
        ROOT["GET /"]
        MARKER["POST /marker"]
        UPLOAD["POST /marker/upload"]
    end
    
    subgraph "Request Logic"
        PARAMS["CommonParams (Pydantic)"]
        CONVERT["_convert_pdf()"]
        RESPONSE["JSON Response"]
    end
    
    APP --> LIFESPAN
    LIFESPAN --> MODELS
    LIFESPAN -- "on shutdown" --> SHUTDOWN
    
    ROOT --> APP
    MARKER --> APP
    UPLOAD --> APP
    
    MARKER --> PARAMS
    UPLOAD --> PARAMS
    PARAMS --> CONVERT
    CONVERT --> RESPONSE
```
Sources: [marker/scripts/server.py:29-42](), [marker/scripts/server.py:45-55](), [marker/scripts/server.py:139-170]()

### API Endpoints

#### `/marker` Endpoint
Accepts a JSON payload matching the `CommonParams` schema, specifically requiring a `filepath` to a document already present on the server's filesystem.
Sources: [marker/scripts/server.py:139-141]()

#### `/marker/upload` Endpoint
Accepts multipart form-data. It saves the uploaded `file` to a local `UPLOAD_DIRECTORY`, processes it via `_convert_pdf`, and then deletes the temporary file using `os.remove()`.
Sources: [marker/scripts/server.py:144-170]()

### Request Parameters

The `CommonParams` Pydantic model defines the API contract:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `filepath` | `str` | Path to the document file | Required |
| `page_range` | `str` | Comma-separated page numbers or ranges | `None` |
| `force_ocr` | `bool` | Force OCR on all pages | `False` |
| `paginate_output` | `bool` | Separate pages with horizontal rules | `False` |
| `output_format` | `str` | Output format: markdown/json/html/chunks | `"markdown"` |
| `mode` | `str` | Conversion mode: balanced or fast | `None` |

Sources: [marker/scripts/server.py:58-93]()

### Conversion Process

The internal `_convert_pdf` function implements the server-side conversion logic:

1. Validates the `output_format`. [marker/scripts/server.py:96-98]()
2. Initializes `ConfigParser` and `PdfConverter`. [marker/scripts/server.py:101-111]()
3. Executes conversion and extracts text/images using `text_from_rendered`. [marker/scripts/server.py:112-113]()
4. Encodes images to Base64 using `base64.b64encode` and `settings.OUTPUT_ENCODING`. [marker/scripts/server.py:122-128]()

### Response Format

The API returns structured JSON:
- `format`: The requested output format.
- `output`: The converted text string.
- `images`: A dictionary mapping image filenames to Base64 strings.
- `metadata`: Metadata from the `rendered` object.
- `success`: Boolean indicating completion.

Sources: [marker/scripts/server.py:130-136]()

## Integration with Core System

Both web interfaces integrate with Marker's core processing pipeline through the same configuration and conversion system.

**Unified Integration Diagram**
```mermaid
graph TD
    subgraph "Web Layer"
        STREAMLIT["marker/scripts/streamlit_app.py"]
        FASTAPI["marker/scripts/server.py"]
    end
    
    subgraph "Config & Models"
        CONFIG_PARSER["marker/config/parser.py:ConfigParser"]
        MODELS["marker/models.py:create_model_dict"]
    end
    
    subgraph "Core Converter"
        CONVERTER["marker/converters/pdf.py:PdfConverter"]
    end
    
    subgraph "Output Layer"
        TEXT_EXTRACT["marker/output.py:text_from_rendered"]
    end
    
    STREAMLIT --> CONFIG_PARSER
    FASTAPI --> CONFIG_PARSER
    STREAMLIT --> MODELS
    FASTAPI --> MODELS
    
    CONFIG_PARSER --> CONVERTER
    MODELS --> CONVERTER
    
    CONVERTER --> TEXT_EXTRACT
```
Sources: [marker/scripts/streamlit_app.py:29-41](), [marker/scripts/server.py:95-112](), [marker/converters/pdf.py:23-50]()

## Deployment and Configuration

### Streamlit Deployment
Launched via `marker_app.py`. It sets `os.environ["IN_STREAMLIT"] = "true"` to prevent nested multiprocessing issues within the `surya` library components and uses `subprocess.run` to call `streamlit run`.
Sources: [marker/scripts/run_streamlit_app.py:21](), [marker/scripts/streamlit_app.py:12](), [marker_app.py:1-4]()

### FastAPI Deployment
Launched via `marker_server.py`. It uses `uvicorn` to serve the `app` instance. The server CLI allows overriding the `host` (default `127.0.0.1`) and `port` (default `8000`).
Sources: [marker/scripts/server.py:173-184](), [marker_server.py:1-4]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [marker/config/crawler.py](marker/config/crawler.py)
- [marker/config/parser.py](marker/config/parser.py)
- [marker/config/printer.py](marker/config/printer.py)
- [marker/providers/registry.py](marker/providers/registry.py)
- [marker/util.py](marker/util.py)

</details>



This document describes Marker's configuration system, which manages settings from multiple sources (CLI flags, JSON files, environment variables, and defaults) and orchestrates component selection (converters, processors, renderers, and LLM services).

## Overview

Marker's configuration system provides a flexible, hierarchical approach to managing settings across the conversion pipeline. The system handles three primary responsibilities:

1.  **Configuration aggregation** - Merging settings from multiple sources with defined precedence.
2.  **Component selection** - Choosing appropriate converters, processors, renderers, and LLM services based on configuration.
3.  **Validation and transformation** - Converting user-provided values into internal configuration formats.

The configuration system is primarily implemented in `marker/config/parser.py` [marker/config/parser.py:19-194](), with CLI option generation handled by `marker/config/printer.py` [marker/config/printer.py:8-112](), and global settings managed via `pydantic-settings` in `marker/settings.py`.

**Sources:** [marker/config/parser.py:19-194](), [marker/config/printer.py:8-112]()

## Configuration Architecture

### Configuration Flow

The following diagram illustrates how data flows from various sources through the `ConfigParser` to initialize system components.

Title: Configuration Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "Configuration Sources (Precedence: Low to High)"
        DEFAULT["Settings Defaults<br/>marker/settings.py<br/>BaseSettings"]
        ENV["Environment Variables<br/>TORCH_DEVICE<br/>GOOGLE_API_KEY"]
        JSON["JSON Config File<br/>--config_json<br/>Custom Settings"]
        CLI["CLI Flags<br/>--debug<br/>--output_format<br/>--use_llm"]
    end
    
    subgraph "ConfigParser Entity Space"
        INIT["ConfigParser.__init__(cli_options: dict)"]
        GEN["ConfigParser.generate_config_dict()"]
        
        subgraph "Transformations"
            DEBUG["debug flag → debug_pdf_images<br/>debug_layout_images<br/>debug_json"]
            PAGE["page_range → parse_range_str()"]
            JSON_LOAD["config_json → json.load()"]
            MULTI["disable_multiprocessing<br/>→ pdftext_workers=1"]
            IMG["disable_image_extraction<br/>→ extract_images=False"]
        end
    end
    
    subgraph "Component Selection"
        CONV["get_converter_cls()"]
        PROC["get_processors()"]
        REND["get_renderer()"]
        LLM["get_llm_service()"]
    end
    
    subgraph "Output Components"
        BCONV["BaseConverter Instance"]
        BPROC["BaseProcessor List"]
        BREND["BaseRenderer Instance"]
        BSERV["BaseService (LLM)"]
    end
    
    DEFAULT --> INIT
    ENV --> INIT
    CLI --> INIT
    
    INIT --> GEN
    JSON --> GEN
    
    GEN --> DEBUG
    GEN --> PAGE
    GEN --> JSON_LOAD
    GEN --> MULTI
    GEN --> IMG
    
    INIT --> CONV
    INIT --> PROC
    INIT --> REND
    INIT --> LLM
    
    CONV --> BCONV
    PROC --> BPROC
    REND --> BREND
    LLM --> BSERV
```

**Sources:** [marker/config/parser.py:19-177](), [marker/config/crawler.py:16-29]()

### Configuration Precedence

Configuration values are resolved in order of precedence (highest to lowest):

| Priority | Source | Example | Implementation |
| :--- | :--- | :--- | :--- |
| 1 (Highest) | CLI Flags | `--output_format json` | `cli_options` dict in `ConfigParser` [marker/config/parser.py:21-21]() |
| 2 | JSON Config File | `{"output_format": "json"}` | Loaded in `generate_config_dict` [marker/config/parser.py:115-118]() |
| 3 | Environment Variables | `GOOGLE_API_KEY=...` | Loaded by `pydantic-settings` and mapped in `ConfigParser` [marker/config/parser.py:129-130]() |
| 4 (Lowest) | Settings Defaults | `OUTPUT_DIR` | Defined in `settings` object [marker/config/parser.py:29-29]() |

**Sources:** [marker/config/parser.py:21-132]()

## ConfigParser Class

The `ConfigParser` class [marker/config/parser.py:19-194]() is the central orchestrator of the configuration system.

### Core Methods

*   `common_options(fn)`: A static method decorator that adds standard Marker CLI options (output_dir, debug, output_format, etc.) to a Click function [marker/config/parser.py:24-93]().
*   `generate_config_dict()`: Transforms raw CLI options into a finalized dictionary. It handles specific logic for the `--debug` flag (enabling multiple debug output types) [marker/config/parser.py:106-111](), `--page_range` (parsing strings via `parse_range_str`) [marker/config/parser.py:112-114](), and backward compatibility for API keys [marker/config/parser.py:129-130]().
*   `get_renderer()`: Maps the `output_format` string to a specific renderer class: `JSONRenderer`, `MarkdownRenderer`, `HTMLRenderer`, or `ChunkRenderer` [marker/config/parser.py:144-156]().
*   `get_processors()`: Splits a comma-separated string of processor paths and validates them using `strings_to_classes` [marker/config/parser.py:158-169]().
*   `get_converter_cls()`: Resolves the converter class from a string path, defaulting to `PdfConverter` [marker/config/parser.py:171-182]().
*   `get_llm_service()`: Returns the requested LLM service class path if `use_llm` is enabled, defaulting to Gemini if unspecified [marker/config/parser.py:134-142]().

**Sources:** [marker/config/parser.py:19-182](), [marker/util.py:71-81]()

## Dynamic Configuration Discovery

Marker uses a "crawler" system to automatically discover configurable attributes across its component hierarchy.

### ConfigCrawler and class_config_map

The `ConfigCrawler` class [marker/config/crawler.py:16-114]() inspects subclasses of Marker's base components: `BaseBuilder`, `BaseProcessor`, `BaseConverter`, `BaseProvider`, `BaseRenderer`, and `BaseService` [marker/config/crawler.py:18-26]().

It builds a `class_config_map` by gathering type annotations and default values from the class hierarchy [marker/config/crawler.py:32-60](). It uses `_gather_super_annotations` to ensure subclass attributes correctly overwrite superclass settings during the crawl [marker/config/crawler.py:62-76]().

### CustomClickPrinter

The `CustomClickPrinter` [marker/config/printer.py:8-112]() extends `click.Command` to inject these discovered settings into the CLI help and argument parsing. It performs two passes:
1.  **Shared Attributes**: Identifies attributes common to multiple classes (like `extract_images`) and creates a top-level flag [marker/config/printer.py:20-69]().
2.  **Class-Specific Attributes**: Creates flags prefixed with the class name (e.g., `--PdfConverter_extract_images`) for fine-grained control over specific components [marker/config/printer.py:72-107]().

**Sources:** [marker/config/crawler.py:16-114](), [marker/config/printer.py:8-112]()

## Utility Functions

Several utility functions in `marker/util.py` support the configuration system:

*   `assign_config(cls, config)`: Dynamically assigns configuration values to a class instance. It supports both direct attribute matching and class-prefixed keys (e.g., `MarkdownRenderer_remove_blocks`) [marker/util.py:47-69]().
*   `strings_to_classes(items)`: Converts full module paths into live Python class objects [marker/util.py:15-21]().
*   `verify_config_keys(obj)`: Uses `Annotated` metadata to verify that required configuration values are set on an object [marker/util.py:32-45]().

**Sources:** [marker/util.py:15-69]()

## Component Class Discovery

The system uses `ConfigCrawler` to bridge the gap between file-system classes and CLI configuration.

Title: Class Crawler and CLI Option Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        HELP["CLI Help Text"]
        FLAG["--PdfConverter_extract_images"]
    end

    subgraph "Code Entity Space"
        CRAWL["ConfigCrawler._crawl_config()"]
        SUB["ConfigCrawler._find_subclasses()"]
        MAP["ConfigCrawler.class_config_map"]
        PRINT["CustomClickPrinter.parse_args()"]
    end

    subgraph "Marker Components"
        BCONV["BaseConverter"]
        BPROC["BaseProcessor"]
        BREND["BaseRenderer"]
    end

    BCONV --> SUB
    BPROC --> SUB
    BREND --> SUB
    SUB --> CRAWL
    CRAWL --> MAP
    MAP --> PRINT
    PRINT --> HELP
    PRINT --> FLAG
```

**Sources:** [marker/config/crawler.py:16-114](), [marker/config/printer.py:8-112]()

## Provider Selection

The configuration system also includes logic for selecting the appropriate `BaseProvider` based on file type or extension.

*   `provider_from_ext(filepath)`: Selects a provider based on the file extension [marker/providers/registry.py:36-56]().
*   `provider_from_filepath(filepath)`: Uses `filetype` matching and `BeautifulSoup` content inspection (for HTML) to determine the correct provider [marker/providers/registry.py:59-83]().

**Sources:** [marker/providers/registry.py:36-83]()

---

# Page: Output Formats and Options

# Output Formats and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/structure.py](marker/builders/structure.py)
- [marker/output.py](marker/output.py)
- [marker/processors/equation.py](marker/processors/equation.py)
- [marker/processors/page_header.py](marker/processors/page_header.py)
- [marker/renderers/__init__.py](marker/renderers/__init__.py)
- [marker/renderers/html.py](marker/renderers/html.py)
- [marker/renderers/json.py](marker/renderers/json.py)
- [marker/renderers/markdown.py](marker/renderers/markdown.py)
- [marker/renderers/ocr_json.py](marker/renderers/ocr_json.py)
- [marker/schema/__init__.py](marker/schema/__init__.py)
- [marker/schema/blocks/equation.py](marker/schema/blocks/equation.py)
- [marker/schema/document.py](marker/schema/document.py)
- [marker/schema/registry.py](marker/schema/registry.py)
- [marker/schema/text/char.py](marker/schema/text/char.py)
- [tests/converters/test_ocr_converter.py](tests/converters/test_ocr_converter.py)

</details>



This document describes the output formats supported by Marker (Markdown, JSON, HTML, Chunks, and OCR JSON), their internal data structures, and the configuration options available for controlling output generation.

---

## Output Format Overview

Marker converts documents into five distinct output formats. All formats preserve document structure, images, tables, equations, and metadata, but differ in their final representation. The conversion is orchestrated by the `BaseConverter` which selects the appropriate `BaseRenderer` implementation based on user configuration.

### Output Rendering Pipeline

The diagram below shows the flow from a `Document` object to final files on disk. The `Document.render()` method is the primary entry point for generating the intermediate `DocumentOutput` tree, which is then consumed by specific renderers.

Title: Renderer Data Flow
```mermaid
graph TB
    Document["Document<br/>(marker.schema.document.Document)"]
    DocOut["DocumentOutput<br/>(marker.schema.document.DocumentOutput)"]
    
    subgraph "Renderer Selection"
        MDR["MarkdownRenderer"]
        JSONR["JSONRenderer"]
        HTMLR["HTMLRenderer"]
        ChunkR["ChunkRenderer"]
        OCRJSONR["OCRJSONRenderer"]
    end
    
    Document -- "calls render()" --> DocOut
    DocOut -- "passed to" --> MDR
    DocOut -- "passed to" --> JSONR
    DocOut -- "passed to" --> HTMLR
    DocOut -- "passed to" --> ChunkR
    DocOut -- "passed to" --> OCRJSONR
    
    subgraph "Output Objects"
        MDO["MarkdownOutput"]
        JSONO["JSONOutput"]
        HTMLO["HTMLOutput"]
        ChunkO["ChunkOutput"]
        OCRJSONO["OCRJSONOutput"]
    end
    
    MDR -- "returns" --> MDO
    JSONR -- "returns" --> JSONO
    HTMLR -- "returns" --> HTMLO
    ChunkR -- "returns" --> ChunkO
    OCRJSONR -- "returns" --> OCRJSONO
```

**Sources:** [marker/renderers/__init__.py:20-50](), [marker/schema/document.py:93-104](), [marker/renderers/markdown.py:220-238](), [marker/renderers/json.py:83-91](), [marker/renderers/html.py:152-161](), [marker/renderers/ocr_json.py:160-161]()

---

## Markdown Format

Markdown output produces human-readable text. It uses the `MarkdownRenderer` which internally utilizes a customized `Markdownify` class to convert the intermediate HTML representation into Markdown.

### Custom Markdownify Implementation
The `Markdownify` class (inheriting from `markdownify.MarkdownConverter`) handles specific document elements:
- **Pagination**: Inserts `{page_id} ---` separators if `paginate_output` is enabled [marker/renderers/markdown.py:75-84]().
- **Hyphenation**: Handles hyphenation across page breaks for `Text` and `TextInlineMath` blocks [marker/renderers/markdown.py:86-99]().
- **Chemical Structures**: Fences chemical block content in ` ```chem ` code blocks [marker/renderers/markdown.py:101-107]().
- **Math**: Wraps math content in configurable delimiters (e.g., `$` for inline, `$$` for block) [marker/renderers/markdown.py:109-126]().
- **Tables**: Reconstructs a Markdown grid from HTML table cells, accounting for `colspan` and `rowspan` via a grid-filling algorithm [marker/renderers/markdown.py:128-186]().

**Sources:** [marker/renderers/markdown.py:58-126](), [marker/renderers/markdown.py:128-211]()

---

## JSON Format

JSON output provides a hierarchical tree structure. Each node is a `JSONBlockOutput` representing a block with type, content, and spatial coordinates.

### JSON Data Structure

Title: JSON Output Schema
```mermaid
classDiagram
    class JSONOutput {
        +List~JSONBlockOutput~ children
        +str block_type
        +dict metadata
    }
    class JSONBlockOutput {
        +str id
        +str block_type
        +str html
        +List~List~float~~ polygon
        +List~float~ bbox
        +List~JSONBlockOutput~ children
        +Dict~int, str~ section_hierarchy
        +dict images
    }
    JSONOutput *-- JSONBlockOutput
    JSONBlockOutput *-- JSONBlockOutput : recursive
```

### Content Resolution
The `JSONRenderer` recursively builds the tree using `extract_json`. If a block is a leaf (inherits directly from `Block`), it extracts its HTML and associated images [marker/renderers/json.py:50-64](). Otherwise, it continues recursing into children [marker/renderers/json.py:66-81]().

**Sources:** [marker/renderers/json.py:12-26](), [marker/renderers/json.py:50-81]()

---

## HTML Format

`HTMLRenderer` generates a self-contained HTML document. It uses `BeautifulSoup` to assemble the final string and handle image references.

### Key Features
- **Pagination**: Pages are wrapped in `<div class='page' data-page-id='...'>` [marker/renderers/html.py:116-120]().
- **Block IDs**: If `add_block_ids` is `True`, it inserts `data-block-id` attributes into the outermost tag of each block [marker/renderers/html.py:51-80]().
- **Sanitization**: Merges consecutive bold (`<b>`), italic (`<i>`), and math tags to clean up extraction artifacts [marker/renderers/html.py:133-137](), [marker/renderers/__init__.py:71-101]().
- **Image Handling**: Extracts images from the document and maps them to `<img>` tags with names derived from the block ID [marker/renderers/html.py:107-113]().

**Sources:** [marker/renderers/html.py:30-161](), [marker/renderers/__init__.py:71-101]()

---

## OCR JSON Format

The `OCRJSONRenderer` provides a low-level layout representation, specifically designed for tasks requiring character-level or line-level coordinates. It is often used with `OCRConverter` for pure OCR workflows [tests/converters/test_ocr_converter.py:7-16]().

- **Hierarchy**: `OCRJSONOutput` -> `OCRJSONPageOutput` -> `OCRJSONLineOutput` -> `OCRJSONCharOutput` [marker/renderers/ocr_json.py:10-38]().
- **Equations**: Equations are treated as specialized lines. If recognized by `EquationProcessor`, they carry LaTeX HTML [marker/renderers/ocr_json.py:58-73](), [marker/processors/equation.py:152-164]().
- **Characters**: Lines contain a list of `OCRJSONCharOutput` with individual character polygons and text [marker/renderers/ocr_json.py:121-146]().

**Sources:** [marker/renderers/ocr_json.py:41-161](), [tests/converters/test_ocr_converter.py:19-31]()

---

## Shared Configuration Options

The `BaseRenderer` defines options shared across all output types. These are assigned during initialization via `assign_config` [marker/renderers/__init__.py:39-40]().

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `extract_images` | `bool` | `True` | Whether to extract images from the document [marker/renderers/__init__.py:24](). |
| `image_extraction_mode` | `str` | `"highres"` | `"lowres"` or `"highres"` extraction [marker/renderers/__init__.py:25-28](). |
| `keep_pageheader_in_output`| `bool` | `False` | Include page headers in final output [marker/renderers/__init__.py:29-31](). |
| `keep_pagefooter_in_output`| `bool` | `False` | Include page footers in final output [marker/renderers/__init__.py:32-34](). |
| `add_block_ids` | `bool` | `False` | Insert `data-block-id` into HTML tags [marker/renderers/__init__.py:35-37](). |

**Sources:** [marker/renderers/__init__.py:21-46]()

---

## Metadata Structure

Every renderer generates metadata via `generate_document_metadata` [marker/renderers/__init__.py:120-128]().

| Field | Description |
|-------|-------------|
| `table_of_contents` | List of `TocItem` containing titles, levels, and page IDs [marker/schema/document.py:18-23](). |
| `page_stats` | Statistics per page: `block_counts`, `text_extraction_method`, and `block_metadata` [marker/renderers/__init__.py:103-118](). |
| `debug_data_path` | Path to debug artifacts if generated [marker/renderers/__init__.py:125-126](). |

**Sources:** [marker/renderers/__init__.py:103-128](), [marker/schema/document.py:18-30]()

---

## Saving Output

The `save_output` function in `marker/output.py` handles the persistence of rendered objects to disk.

- **Text Content**: Serialized using the encoding defined in `settings.OUTPUT_ENCODING` [marker/output.py:81-92]().
- **Metadata**: Saved as a separate `_meta.json` file [marker/output.py:93-98]().
- **Images**: Images are converted to RGB (if necessary) and saved in the format specified by `settings.OUTPUT_IMAGE_FORMAT` [marker/output.py:100-103]().

**Sources:** [marker/output.py:81-103]()

---

# Page: Architecture Overview

# Architecture Overview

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
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/settings.py](marker/settings.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of the Marker system architecture, design principles, and component relationships. It covers the high-level system structure, core processing pipeline, and how the various components interact to convert documents into structured formats.

For detailed information about specific components, see **Core Components (Section 5)**. For usage patterns and configuration, see **User Guide (Section 3)**. For extending the system with custom components, see **Development Guide (Section 7)**.

## System Purpose and Design Principles

Marker converts PDF, image, PPTX, DOCX, XLSX, HTML, and EPUB files into Markdown, JSON, HTML, or chunk formats through a pipeline architecture [README.md:23-32]().

**Core Design Principles:**
- **Modular Pipeline**: Sequential processing stages via `Provider → Builder → Processor → Renderer` [marker/converters/pdf.py:176-191]().
- **Provider-Based Input**: `provider_from_filepath()` registry maps file extensions to provider classes [marker/converters/pdf.py:16-17](), [marker/converters/pdf.py:177]().
- **ML Model Integration**: Surya models (layout, OCR, detection) are managed via `create_model_dict()`. Marker 2.0 uses a thin-client architecture where workers hold no heavy models, instead communicating with shared inference servers [marker/models.py:8-42]().
- **Optional LLM Enhancement**: `BaseLLMProcessor` subclasses enhance output accuracy (e.g., table merging, form extraction) when `use_llm=True` [marker/processors/llm/__init__.py:37-69]().
- **Configuration via Injection**: `PdfConverter` injects config and models into components during initialization [marker/converters/pdf.py:122-168]().

**Sources:** [marker/converters/pdf.py:1-200](), [README.md:23-32](), [marker/models.py:8-42](), [marker/processors/llm/__init__.py:37-69]()

## High-Level System Architecture

### Entry Points to Core Converter

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_SINGLE["marker_single<br/>convert_single_cli()"]
        CLI_BATCH["marker<br/>convert_cli()"]
        GUI["marker_gui<br/>streamlit_app_cli()"]
        SERVER["marker_server<br/>server_cli()"]
        PYTHON["Python API<br/>converter = PdfConverter()"]
    end
    
    subgraph "Converter Initialization"
        CONVERTER["PdfConverter.__init__()<br/>artifact_dict, processor_list<br/>renderer, llm_service"]
        SETTINGS["marker.settings.Settings<br/>TORCH_DEVICE_MODEL"]
        MODEL_DICT["create_model_dict()<br/>Returns: layout_model,<br/>recognition_model,<br/>fast_layout_model,<br/>ocr_error_model"]
    end
    
    subgraph "Main Conversion Flow"
        CALL["PdfConverter.__call__(filepath)"]
        BUILD_DOC["build_document(filepath)<br/>Returns: Document"]
        RENDERER["renderer(document)<br/>Returns: rendered output"]
    end
    
    CLI_SINGLE --> CONVERTER
    CLI_BATCH --> CONVERTER
    GUI --> CONVERTER
    SERVER --> CONVERTER
    
    SETTINGS --> CONVERTER
    MODEL_DICT --> CONVERTER
    PYTHON --> CONVERTER
    
    CONVERTER --> CALL
    CALL --> BUILD_DOC
    BUILD_DOC --> RENDERER
```

**Sources:** [marker/converters/pdf.py:114-170](), [marker/settings.py:10-52](), [marker/models.py:8-61](), [pyproject.toml:48-52]()

## Core Processing Pipeline

### PdfConverter.build_document() Pipeline

The `build_document()` method orchestrates the document construction pipeline, transitioning from raw bytes to a structured `Document` object [marker/converters/pdf.py:176-191]().

```mermaid
graph TB
    subgraph "Input Stage"
        FILEPATH["filepath: str"]
        PROVIDER_REG["provider_from_filepath(filepath)<br/>Returns: Provider class"]
        PROVIDER["provider = PdfProvider(filepath, config)"]
    end
    
    subgraph "Builder Initialization"
        LAYOUT_BUILDER["layout_builder = LayoutBuilder<br/>(layout_model, fast_layout_model, config)"]
        LINE_BUILDER["line_builder = LineBuilder<br/>(ocr_error_model, config)"]
        OCR_BUILDER["ocr_builder = OcrBuilder<br/>(recognition_model, config)"]
        STRUCT_BUILDER["structure_builder = StructureBuilder<br/>(config)"]
    end
    
    subgraph "Document Construction"
        DOC_INIT["1. DocumentBuilder(provider)<br/>Creates Document()"]
        LAYOUT_CALL["2. LayoutBuilder(document, provider)<br/>Adds layout blocks via surya"]
        LINE_CALL["3. LineBuilder(document, provider)<br/>Adds Line, Span blocks"]
        OCR_CALL["4. OcrBuilder(document, provider)<br/>OCRs lines/blocks if needed"]
    end
    
    subgraph "Processor Loop"
        PROC_LOOP["for processor in self.processor_list:<br/>    processor(document)"]
        TABLE_P["TableProcessor"]
        LLM_TABLE_P["LLMTableProcessor"]
        TEXT_P["TextProcessor"]
    end
    
    FILEPATH --> PROVIDER_REG
    PROVIDER_REG --> PROVIDER
    
    PROVIDER --> DOC_INIT
    LAYOUT_BUILDER --> LAYOUT_CALL
    LINE_BUILDER --> LINE_CALL
    OCR_BUILDER --> OCR_CALL
    
    DOC_INIT --> LAYOUT_CALL
    LAYOUT_CALL --> LINE_CALL
    LINE_CALL --> OCR_CALL
    OCR_CALL --> PROC_LOOP
```

**Sources:** [marker/converters/pdf.py:17-44](), [marker/converters/pdf.py:176-191](), [marker/builders/layout.py:21-95](), [marker/models.py:43-61]()

## Component Relationships and Dependencies

### Dependency Injection via artifact_dict

The `PdfConverter` uses `resolve_dependencies()` to inject models and services into builders and processors [marker/converters/pdf.py:151-160]().

```mermaid
graph TB
    subgraph "artifact_dict (Code Entity Space)"
        CREATE_MODELS["create_model_dict()<br/>marker/models.py:8"]
        LAYOUT_MODEL["'layout_model': LayoutPredictor"]
        RECOGNITION_MODEL["'recognition_model': RecognitionPredictor"]
        FAST_LAYOUT["'fast_layout_model': FastLayoutPredictor"]
        OCR_ERROR_MODEL["'ocr_error_model': OCRErrorPredictor"]
        LLM_SERVICE_KEY["'llm_service': BaseService"]
    end
    
    subgraph "Builder/Processor Consumers"
        LAYOUT_BUILDER["LayoutBuilder(layout_model, fast_layout_model, config)"]
        LINE_BUILDER["LineBuilder(ocr_error_model, config)"]
        OCR_BUILDER["OcrBuilder(recognition_model, config)"]
        LLM_TABLE_PROC["LLMTableProcessor(llm_service, config)"]
    end
    
    CREATE_MODELS --> LAYOUT_MODEL
    CREATE_MODELS --> RECOGNITION_MODEL
    CREATE_MODELS --> FAST_LAYOUT
    CREATE_MODELS --> OCR_ERROR_MODEL
    
    LAYOUT_MODEL --> LAYOUT_BUILDER
    FAST_LAYOUT --> LAYOUT_BUILDER
    OCR_ERROR_MODEL --> LINE_BUILDER
    RECOGNITION_MODEL --> OCR_BUILDER
    LLM_SERVICE_KEY --> LLM_TABLE_PROC
```

**Sources:** [marker/converters/pdf.py:151-166](), [marker/models.py:43-61](), [marker/builders/layout.py:76-85](), [marker/processors/llm/__init__.py:60-68]()

## Processing Stages and Block Types

### Document Construction Stages

| Stage | Component | Primary Action | Block Types Modified |
|-------|-----------|----------------|---------------------|
| **Document Init** | `DocumentBuilder` | Initializes `Document` and `PageGroup` objects | Creates: `Document`, `PageGroup` [marker/schema/groups/page.py:20-33]() |
| **Layout Detection** | `LayoutBuilder` | Performs layout detection via Surya (VLM or Fast) | Creates: `Text`, `Table`, `Picture`, `SectionHeader`, etc. [marker/builders/layout.py:109-129]() |
| **Line Detection** | `LineBuilder` | Detects text lines within blocks using `pdftext` or detection models | Creates: `Line` blocks |
| **OCR Processing** | `OcrBuilder` | Extracts text from images or garbled blocks | Creates: `Span` blocks |

**Sources:** [marker/builders/layout.py:21-166](), [marker/schema/groups/page.py:20-41](), [marker/schema/blocks/base.py:83-106]()

### Processor Stage Block Type Handling

Default processors defined in `PdfConverter` [marker/converters/pdf.py:82-111]():

| Processor | block_types Target | Primary Action |
|-----------|---------------------|----------------|
| `BlockRelabelProcessor` | All | Corrects initial layout labels |
| `TableProcessor` | `Table` | Extracts table cells and grid structure from text layer |
| `LLMTableProcessor` | `Table`, `TOC` | Corrects table HTML using LLM prompts [marker/processors/llm/__init__.py:82-106]() |
| `SectionHeaderProcessor` | `SectionHeader` | Assigns heading levels and hierarchy |
| `TextProcessor` | `Text` | Cleans and merges text blocks |

**Sources:** [marker/converters/pdf.py:82-111](), [marker/processors/llm/__init__.py:37-58]()

## LLM Integration Architecture

### LLM Processor Class Hierarchy

```mermaid
graph TB
    subgraph "Base LLM Abstractions"
        BASE_LLM["BaseLLMProcessor<br/>marker/processors/llm/__init__.py:37<br/>use_llm, max_concurrency"]
        
        SIMPLE_BASE["BaseLLMSimpleBlockProcessor<br/>:177<br/>rewrite_block()"]
        
        COMPLEX_BASE["BaseLLMComplexBlockProcessor<br/>:132<br/>rewrite_blocks()"]
    end
    
    subgraph "Simple Block Processors"
        FORM_PROC["LLMFormProcessor"]
        IMAGE_PROC["LLMImageDescriptionProcessor"]
        HANDWRITING_PROC["LLMHandwritingProcessor"]
    end
    
    subgraph "Complex Block Processors"
        TABLE_PROC["LLMTableProcessor"]
        TABLE_MERGE_PROC["LLMTableMergeProcessor"]
        MATH_PROC["LLMMathBlockProcessor"]
    end
    
    BASE_LLM --> SIMPLE_BASE
    BASE_LLM --> COMPLEX_BASE
    
    SIMPLE_BASE --> FORM_PROC
    SIMPLE_BASE --> IMAGE_PROC
    SIMPLE_BASE --> HANDWRITING_PROC
    
    COMPLEX_BASE --> TABLE_PROC
    COMPLEX_BASE --> TABLE_MERGE_PROC
    COMPLEX_BASE --> MATH_PROC
```

**Sources:** [marker/processors/llm/__init__.py:37-207](), [marker/converters/pdf.py:97-107]()

### LLM Execution Flow

The `BaseLLMComplexBlockProcessor` manages parallel execution across document blocks using a `ThreadPoolExecutor` [marker/processors/llm/__init__.py:163-171]():

1.  **Extraction**: `extract_image()` crops the block image from the high-resolution page using `expansion` parameters [marker/processors/llm/__init__.py:69-80]().
2.  **Normalization**: `normalize_block_json()` creates a representation for the LLM including normalized (0-1000) bounding boxes and HTML [marker/processors/llm/__init__.py:82-106]().
3.  **Inference**: `llm_service` (e.g., `GoogleGeminiService`) sends the image and prompt to the configured LLM provider [marker/processors/llm/__init__.py:60-68]().
4.  **Update**: `handle_rewrites()` updates the document blocks based on the LLM response by parsing `BlockId` strings [marker/processors/llm/__init__.py:110-130]().

**Sources:** [marker/processors/llm/__init__.py:69-130](), [marker/processors/llm/__init__.py:163-171](), [marker/converters/pdf.py:159-161]()

## Data Flow and Document Model

The `Document` object serves as the central data structure flowing through the pipeline [marker/schema/document.py:3]().

```mermaid
graph TD
    subgraph "Document Model (Code Entity Space)"
        DOC["marker.schema.document.Document<br/>pages: List[PageGroup]"]
        PAGE["marker.schema.groups.page.PageGroup<br/>children: List[Block]<br/>structure: List[BlockId]"]
        BLOCK["marker.schema.blocks.base.Block<br/>polygon: PolygonBox<br/>block_type: BlockTypes"]
        BLOCK_ID["marker.schema.blocks.base.BlockId<br/>page_id, block_id, block_type"]
    end
    
    subgraph "Coordinate Handling"
        POLY["marker.schema.polygon.PolygonBox<br/>bbox: Tuple[float, float, float, float]"]
    end
    
    DOC --> PAGE
    PAGE --> BLOCK
    BLOCK --> BLOCK_ID
    BLOCK --> POLY
```

**Sources:** [marker/schema/document.py:3](), [marker/schema/groups/page.py:20-33](), [marker/schema/blocks/base.py:41-81](), [marker/schema/blocks/base.py:83-106]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/providers/__init__.py](marker/providers/__init__.py)
- [marker/providers/image.py](marker/providers/image.py)
- [marker/providers/pdf.py](marker/providers/pdf.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/schema/text/line.py](marker/schema/text/line.py)
- [marker/schema/text/span.py](marker/schema/text/span.py)

</details>



This page provides an overview of the main architectural components that form Marker's document processing pipeline. These components work together to transform input documents (PDFs, images, PPTX, DOCX, XLSX, HTML, EPUB) into structured output formats (Markdown, JSON, HTML, chunks). [marker/converters/pdf.py:59-62]()

For detailed information about specific component types, see:
- **Converters and pipeline orchestration**: [Converters](#5.1) — Deep dive into `BaseConverter`, `PdfConverter`, and the orchestration of the full pipeline.
- **Providers and Input Handling**: [Providers and Input Handling](#5.2) — Documentation of `PdfProvider`, `ImageProvider`, and format-specific extraction.
- **Builders and Document Construction**: [Builders and Document Construction](#5.3) — How `LayoutBuilder`, `LineBuilder`, and `OcrBuilder` construct the `Document` object.
- **Processors and Content Enhancement**: [Processors and Content Enhancement](#5.4) — Reference for standard processors like `TableProcessor` and LLM-enhanced processors.
- **Renderers and Output Generation**: [Renderers and Output Generation](#5.5) — How `MarkdownRenderer` and `JSONRenderer` transform `Document` objects to final outputs.
- **Data Schema and Block Types**: [Data Schema and Block Types](#5.6) — Reference for the `Document` data model and `BlockTypes`.
- **Model Management**: [Model Management](#5.7) — Documentation of ML model loading and the `create_model_dict` system.

## Component Overview

Marker is organized into six primary component types that form a processing pipeline:

| Component Type | Location | Purpose | Key Classes |
|---------------|----------|---------|-------------|
| **Converters** | `marker/converters/` | Orchestrate the entire conversion pipeline | `BaseConverter`, `PdfConverter` [marker/converters/pdf.py:59]() |
| **Providers** | `marker/providers/` | Read and extract raw data from input files | `BaseProvider`, `PdfProvider`, `ImageProvider` [marker/providers/__init__.py:51]() |
| **Builders** | `marker/builders/` | Construct initial document structure from raw data | `LayoutBuilder`, `LineBuilder`, `OcrBuilder` [marker/converters/pdf.py:18-21]() |
| **Processors** | `marker/processors/` | Refine and enhance document blocks (includes LLM) | `TableProcessor`, `LLMTableProcessor`, `SectionHeaderProcessor` [marker/converters/pdf.py:82-111]() |
| **Renderers** | `marker/renderers/` | Transform document structure into output formats | `BaseRenderer`, `MarkdownRenderer` [marker/converters/pdf.py:45]() |
| **Schema** | `marker/schema/` | Define data structures for document representation | `Document`, `PageGroup`, `Block`, `BlockTypes` [marker/schema/document.py:3]() |

Additionally, there is a **Model Management** system at `marker/models.py` that handles loading and sharing ML models across components via a thin-client architecture. [marker/models.py:8-42]()

**Sources:** [marker/converters/pdf.py:59-111](), [marker/models.py:8-42](), [marker/providers/__init__.py:51]()

## Pipeline Architecture

The following diagram shows how components interact in the conversion pipeline, associating system names with code entities:

```mermaid
graph TB
    subgraph "Input Layer"
        InputFile["Input File (PDF/Image)"]
    end
    
    subgraph "marker/providers/"
        provider_from_filepath["provider_from_filepath()"]
        PdfProvider["PdfProvider (pdftext extraction)"]
        ImageProvider["ImageProvider"]
    end
    
    subgraph "marker/builders/"
        LayoutBuilder["LayoutBuilder (surya.layout)"]
        LineBuilder["LineBuilder"]
        OcrBuilder["OcrBuilder (surya.recognition)"]
    end
    
    subgraph "marker/schema/"
        Document["Document (Root)"]
        PageGroup["PageGroup (Page Container)"]
        Block["Block (Base Entity)"]
        BlockTypes["BlockTypes (Enum)"]
    end
    
    subgraph "marker/processors/"
        TableProcessor["TableProcessor"]
        LLMTableProcessor["LLMTableProcessor"]
        EquationProcessor["EquationProcessor"]
    end
    
    subgraph "marker/renderers/"
        MarkdownRenderer["MarkdownRenderer"]
    end
    
    subgraph "marker/converters/"
        PdfConverter["PdfConverter (Main Orchestrator)"]
    end
    
    subgraph "marker/models.py"
        create_model_dict["create_model_dict() -> artifact_dict"]
    end
    
    InputFile --> provider_from_filepath
    provider_from_filepath --> PdfProvider
    PdfProvider --> LayoutBuilder
    create_model_dict --> LayoutBuilder
    create_model_dict --> OcrBuilder
    
    LayoutBuilder --> PageGroup
    PageGroup --> Block
    
    PdfConverter --> LayoutBuilder
    PdfConverter --> TableProcessor
    PdfConverter --> MarkdownRenderer
    
    TableProcessor --> Document
    MarkdownRenderer --> Output["Final Output"]
```

**Pipeline Flow Description:**
1. **Input → Provider**: Files are opened by a provider selected via `provider_from_filepath`. [marker/converters/pdf.py:16]()
2. **Provider → Builder**: Raw data is processed by builders like `LayoutBuilder` which uses Surya models to detect regions. [marker/builders/layout.py:21]()
3. **Builder → Schema**: Builders construct the `Document` object, populating `PageGroup` with `Block` instances like `Text`, `Table`, or `Equation`. [marker/schema/groups/page.py:20]()
4. **Schema → Processor**: `PdfConverter` executes a sequence of `default_processors` (e.g., `TableProcessor`, `EquationProcessor`) to refine the content. [marker/converters/pdf.py:82-111]()
5. **Schema → Renderer**: Renderers transform the finalized document structure into output formats. [marker/converters/pdf.py:45]()

**Sources:** [marker/converters/pdf.py:16-111](), [marker/builders/layout.py:21-31](), [marker/schema/groups/page.py:20-33](), [marker/models.py:8-42]()

## Component Interaction Flow

The following diagram shows the data flow through the pipeline with specific focus on how `artifact_dict` (models) and `llm_service` are injected into the conversion lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant PdfConverter
    participant artifact_dict
    participant LayoutBuilder
    participant Processor
    participant Renderer
    
    User->>PdfConverter: __init__(artifact_dict, llm_service)
    PdfConverter->>artifact_dict: Inject llm_service [marker/converters/pdf.py:160]
    User->>PdfConverter: __call__(filepath)
    PdfConverter->>LayoutBuilder: __call__(document, provider) [marker/builders/layout.py:95]
    Note over LayoutBuilder: Uses surya models from artifact_dict
    PdfConverter->>Processor: __call__(document) [marker/processors/llm/__init__.py:137]
    Note over Processor: Processors use llm_service for rewrites
    PdfConverter->>Renderer: __call__(document)
    Renderer-->>User: Rendered Output (MD/JSON/HTML)
```

**Sources:** [marker/converters/pdf.py:114-165](), [marker/builders/layout.py:95-109](), [marker/processors/llm/__init__.py:132-145](), [marker/models.py:8-42]()

## Component Responsibilities

### Converters (`marker/converters/`)
Converters orchestrate the entire pipeline and serve as the main API entry points. They manage the `artifact_dict` containing shared ML models and execute the conversion stages in sequence. `PdfConverter` defines a standard list of processors to handle everything from line merging to LLM-based table correction. [marker/converters/pdf.py:82-111]()

### Providers (`marker/providers/`)
Providers abstract input file handling. `PdfProvider` uses `pdftext` for high-speed text extraction [marker/providers/pdf.py:29-32](), while `ImageProvider` handles raw image files by treating them as single-page documents. [marker/providers/image.py:10-17]()

### Builders (`marker/builders/`)
Builders construct the document structure. `LayoutBuilder` performs layout detection using either 'balanced' (VLM) or 'fast' (rf-detr) modes [marker/builders/layout.py:26-31](). `OcrBuilder` handles text recognition for non-digital or garbled text. [marker/converters/pdf.py:20]()

### Processors (`marker/processors/`)
Processors refine document blocks. Marker includes a massive library of processors for:
- **Structural Cleanup**: `BlockRelabelProcessor`, `LineMergeProcessor`, `BlankPageProcessor`. [marker/converters/pdf.py:83-84, 109]()
- **Content Specifics**: `TableProcessor`, `EquationProcessor`, `CodeProcessor`, `FootnoteProcessor`. [marker/converters/pdf.py:86-96]()
- **LLM Enhancement**: `LLMTableProcessor`, `LLMFormProcessor`, `LLMMathBlockProcessor`. [marker/converters/pdf.py:97-105]()

### Renderers (`marker/renderers/`)
Renderers transform the `Document` object into final formats. The `MarkdownRenderer` is the default [marker/converters/pdf.py:148](), transforming the block hierarchy into a clean Markdown string.

### Schema (`marker/schema/`)
Defines the core data models:
- **Document**: The root container holding metadata and pages. [marker/schema/document.py:3]()
- **PageGroup**: Represents a single page and its contained blocks, managing image rendering and block assignment. [marker/schema/groups/page.py:20-33]()
- **Block**: The base class for all content elements, containing a `polygon`, `id`, and metadata. [marker/schema/blocks/base.py:83-102]()

### Models (`marker/models.py`)
The `create_model_dict` function initializes the Surya model suite. In Marker, models are managed via a thin-client architecture where worker processes hold no models directly, allowing multiple workers to share a single GPU efficiently. [marker/models.py:35-42]()

**Sources:** [marker/converters/pdf.py:82-111](), [marker/providers/pdf.py:29-32](), [marker/builders/layout.py:26-31](), [marker/schema/blocks/base.py:83-102](), [marker/models.py:8-42]()

---

# Page: Converters

# Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/__init__.py](marker/converters/__init__.py)
- [marker/converters/ocr.py](marker/converters/ocr.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/converters/table.py](marker/converters/table.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_meta.py](marker/processors/llm/llm_meta.py)
- [marker/scripts/convert_single.py](marker/scripts/convert_single.py)

</details>



## Overview

Converters are the high-level orchestration layer in Marker that coordinate the entire document conversion pipeline. They integrate providers, builders, processors, and renderers to transform input files into output formats. Each converter defines a specific conversion strategy optimized for different use cases, such as general PDF-to-Markdown conversion, specialized table extraction, or OCR-focused output.

This page covers the converter architecture and the concrete converter implementations. For information about the builder pipeline that constructs the document structure, see **Builders and Document Construction**. For processor details, see **Processors and Content Enhancement**. For rendering output, see **Renderers and Output Generation**.

**Sources:** [marker/converters/pdf.py:59-62](), [marker/converters/table.py:17-29](), [marker/converters/ocr.py:13-14]()

---

## Converter Class Hierarchy

The following diagram maps the Natural Language concepts of document conversion to the specific Code Entities that implement them.

### Converter Orchestration Map
```mermaid
graph TB
    subgraph "Natural Language Space"
        PDF["PDF Conversion Strategy"]
        Table["Table Extraction Strategy"]
        OCR["OCR-First Strategy"]
        Base["Common Interface"]
    end

    subgraph "Code Entity Space"
        BaseConverter["BaseConverter<br/>marker/converters/__init__.py"]
        PdfConverter["PdfConverter<br/>marker/converters/pdf.py"]
        TableConverter["TableConverter<br/>marker/converters/table.py"]
        OCRConverter["OCRConverter<br/>marker/converters/ocr.py"]
        
        BaseConverter --> PdfConverter
        PdfConverter --> TableConverter
        PdfConverter --> OCRConverter
    end

    PDF -.-> PdfConverter
    Table -.-> TableConverter
    OCR -.-> OCRConverter
    Base -.-> BaseConverter

    subgraph "Lifecycle Methods"
        init["__init__(artifact_dict, processor_list, renderer, llm_service, config)"]
        call["__call__(filepath) -> rendered output"]
        resolve["resolve_dependencies(cls)"]
        init_proc["initialize_processors(processor_cls_lst)"]
        build_doc["build_document(filepath) -> Document"]
    end
    
    BaseConverter -.- init
    BaseConverter -.- resolve
    BaseConverter -.- init_proc
    PdfConverter -.- build_doc
    PdfConverter -.- call
```

**Sources:** [marker/converters/__init__.py:12-63](), [marker/converters/pdf.py:59-191](), [marker/converters/table.py:17-61](), [marker/converters/ocr.py:13-45]()

---

## BaseConverter

`BaseConverter` is the abstract base class that defines the common interface and dependency injection mechanism for all converters.

### Key Responsibilities

1.  **Configuration Management**: Stores and provides access to the configuration dictionary via `self.config` [marker/converters/__init__.py:15]().
2.  **Dependency Injection**: Resolves dependencies for builders, processors, and renderers via `resolve_dependencies` [marker/converters/__init__.py:24-41]().
3.  **Processor Initialization**: Sets up the processor pipeline and groups simple LLM processors into a meta-processor [marker/converters/__init__.py:43-63]().

### Dependency Resolution Mechanism

The `resolve_dependencies` method uses Python's `inspect` module to examine the `__init__` signature of a class and automatically inject:
*   `config`: The converter's configuration dict [marker/converters/__init__.py:32-33]().
*   `artifact_dict` entries: ML models and services (e.g., `llm_service`) [marker/converters/__init__.py:34-35]().
*   Default values: For optional parameters [marker/converters/__init__.py:36-37]().

### Processor Initialization

The `initialize_processors` method performs special handling for LLM processors:

1.  **Resolve all processors**: Creates instances using `resolve_dependencies` [marker/converters/__init__.py:46]().
2.  **Separate processor types**: Identifies `BaseLLMSimpleBlockProcessor` instances (single-block processors) versus complex processors [marker/converters/__init__.py:48-49]().
3.  **Group simple LLM processors**: Wraps simple LLM processors in `LLMSimpleBlockMetaProcessor` for parallel execution [marker/converters/__init__.py:57-61]().
4.  **Insert meta processor**: Replaces the individual simple LLM processors in the list with the single meta-processor to optimize inference [marker/converters/__init__.py:62-63]().

**Sources:** [marker/converters/__init__.py:12-63]()

---

## PdfConverter

`PdfConverter` is the primary converter for processing PDF files into Markdown, JSON, HTML, and other formats.

### Class Definition

```python
class PdfConverter(BaseConverter):
    override_map: Dict[BlockTypes, Type[Block]] = defaultdict()
    use_llm: bool = False
    mode: str = None # 'balanced' or 'fast'
    default_processors: Tuple[BaseProcessor, ...] = (
        BlockRelabelProcessor, LineMergeProcessor, BlockquoteProcessor, 
        CodeProcessor, DocumentTOCProcessor, EquationProcessor, 
        FootnoteProcessor, IgnoreTextProcessor, LineNumbersProcessor, 
        ListProcessor, PageHeaderProcessor, MarginaliaProcessor, 
        SectionHeaderProcessor, TableProcessor, LLMTableProcessor, 
        LLMTableMergeProcessor, LLMFormProcessor, TextProcessor, 
        LLMComplexRegionProcessor, LLMImageDescriptionProcessor, 
        LLMEquationProcessor, LLMHandwritingProcessor, 
        LLMMathBlockProcessor, LLMSectionHeaderProcessor, 
        LLMPageCorrectionProcessor, ReferenceProcessor, 
        BlankPageProcessor, DebugProcessor
    )
    default_llm_service: BaseService = GoogleGeminiService
```

**Sources:** [marker/converters/pdf.py:64-112]()

### Initialization and Mode Selection

The `__init__` method resolves a device-appropriate default mode: `balanced` (VLM layout + full OCR) for CUDA devices, and `fast` (lightweight detectors) for CPU/MPS [marker/converters/pdf.py:127-133](). It also registers block class overrides and injects the `llm_service` into the `artifact_dict` so it can be accessed by processors [marker/converters/pdf.py:137-161]().

**Sources:** [marker/converters/pdf.py:114-170]()

### Conversion Pipeline Entity Map
```mermaid
graph LR
    subgraph "Input Processing"
        Provider["Provider<br/>(PdfProvider/ImageProvider)"]
    end

    subgraph "Builder Layer (Document Construction)"
        DB["DocumentBuilder"]
        LB["LayoutBuilder"]
        LineB["LineBuilder"]
        OB["OcrBuilder"]
        SB["StructureBuilder"]
    end

    subgraph "Processor Layer (Content Enhancement)"
        BRP["BlockRelabelProcessor"]
        LMP["LineMergeProcessor"]
        TP["TableProcessor"]
        LLMT["LLMTableProcessor"]
        LLMF["LLMFormProcessor"]
    end

    subgraph "Output Layer"
        Renderer["MarkdownRenderer / JSONRenderer"]
    end

    Provider --> DB
    DB --> LB
    LB --> LineB
    LineB --> OB
    OB --> SB
    SB --> BRP
    BRP --> LMP
    LMP --> TP
    TP --> LLMT
    LLMT --> LLMF
    LLMF --> Renderer
```

**Sources:** [marker/converters/pdf.py:82-111](), [marker/converters/pdf.py:182-191]()

### build_document Method

The `build_document` method orchestrates the document construction:

1.  **Select Provider**: Uses `provider_from_filepath` [marker/converters/pdf.py:183]().
2.  **Build Document Structure**:
    *   Instantiates `DocumentBuilder` with injected `LayoutBuilder`, `LineBuilder`, and `OcrBuilder` [marker/converters/pdf.py:184-187]().
    *   Calls `document_builder(...)` to create the initial `Document` object [marker/converters/pdf.py:189]().
3.  **Add Document Structure**: `StructureBuilder` groups blocks into logical structures [marker/converters/pdf.py:191-192]().
4.  **Process Document**: Iterates through `self.processor_list`, calling each processor on the `Document` [marker/converters/pdf.py:194-195]().

**Sources:** [marker/converters/pdf.py:182-197]()

---

## TableConverter

`TableConverter` is a specialized converter optimized for extracting tables and forms. It inherits from `PdfConverter` but overrides the processing pipeline.

### Key Characteristics

*   **Restricted Processors**: Uses a targeted subset: `TableProcessor`, `LLMTableProcessor`, `LLMTableMergeProcessor`, `LLMFormProcessor`, and `LLMComplexRegionProcessor` [marker/converters/table.py:18-24]().
*   **Block Filtering**: Explicitly filters page structure to only include `Table`, `Form`, and `TableOfContents` block types [marker/converters/table.py:45-49]().
*   **Disabled OCR**: It sets `document_builder.disable_ocr = True` and prevents layout from being skipped [marker/converters/table.py:36-40]().

**Sources:** [marker/converters/table.py:17-61]()

---

## OCRConverter

`OCRConverter` is designed for high-fidelity OCR output, rendering results as OCR JSON.

*   **Forced OCR**: Automatically sets `self.config["force_ocr"] = True` [marker/converters/ocr.py:22]().
*   **Default Processors**: Only uses `EquationProcessor` by default [marker/converters/ocr.py:14]().
*   **Renderer**: Defaults to `OCRJSONRenderer` [marker/converters/ocr.py:23]().

**Sources:** [marker/converters/ocr.py:13-45]()

---

## LLM Orchestration in Converters

Converters enable LLM features by injecting the `llm_service` into the `artifact_dict` [marker/converters/pdf.py:160]().

### LLM Processor Patterns

The system distinguishes between two LLM processing patterns:

1.  **Complex Processors**: Subclass `BaseLLMComplexBlockProcessor`. These handle their own orchestration and iterate over document blocks [marker/processors/llm/__init__.py:132-149]().
2.  **Simple Processors**: Subclass `BaseLLMSimpleBlockProcessor`. These focus on single-block transformations and are grouped into an `LLMSimpleBlockMetaProcessor` [marker/processors/llm/__init__.py:177-180](), [marker/processors/llm/llm_meta.py:14-17]().

### LLMSimpleBlockMetaProcessor

This wrapper allows multiple simple LLM processors to run in parallel. It collects all prompts, executes them via `ThreadPoolExecutor`, and then calls the original processors to finalize the results [marker/processors/llm/llm_meta.py:28-66]().

**Sources:** [marker/processors/llm/__init__.py:132-207](), [marker/processors/llm/llm_meta.py:14-74]()

---

## Extension Points

Converters are designed to be extensible through inheritance and configuration:

1.  **`override_map`**: Allows developers to replace default `Block` implementations with custom classes for specific `BlockTypes` [marker/converters/pdf.py:64-70]().
2.  **`processor_list`**: The `__init__` method allows users to inject custom processing steps by providing a list of class names or classes [marker/converters/pdf.py:140-143]().
3.  **CLI Integration**: CLI tools like `convert_single` use the `ConfigParser` to dynamically select the converter class and instantiate it with the appropriate models and configuration [marker/scripts/convert_single.py:30-37]().

**Sources:** [marker/converters/pdf.py:64-143](), [marker/scripts/convert_single.py:30-37]()

---

# Page: Providers and Input Handling

# Providers and Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [marker/providers/__init__.py](marker/providers/__init__.py)
- [marker/providers/document.py](marker/providers/document.py)
- [marker/providers/epub.py](marker/providers/epub.py)
- [marker/providers/html.py](marker/providers/html.py)
- [marker/providers/image.py](marker/providers/image.py)
- [marker/providers/pdf.py](marker/providers/pdf.py)
- [marker/providers/powerpoint.py](marker/providers/powerpoint.py)
- [marker/providers/registry.py](marker/providers/registry.py)
- [marker/providers/spreadsheet.py](marker/providers/spreadsheet.py)
- [marker/schema/text/line.py](marker/schema/text/line.py)
- [marker/schema/text/span.py](marker/schema/text/span.py)

</details>



This page documents the Provider abstraction layer in Marker. Providers are the entry point for all document types, responsible for opening files, extracting raw content (text, positions, metadata), and handling format-specific conversions. The system uses a "PDF-centric" internal pipeline; most non-PDF formats (DOCX, PPTX, etc.) are first converted to a standardized intermediate PDF before further processing.

## Provider Architecture

The provider system follows a consistent interface pattern where each input format implements the `BaseProvider` class. Providers are responsible for opening and parsing input documents, extracting text content with positioning information, and generating page images for OCR processing.

### Provider Registry and Selection

Marker automatically selects the appropriate provider based on file headers (using `filetype`) or file extensions. The `provider_from_filepath` function is the primary entry point for this detection logic.

```mermaid
graph TD
    subgraph "Selection Logic [marker/providers/registry.py]"
        Input["Input Filepath"] --> PFFP["provider_from_filepath()"]
        PFFP --> Magic["file_match() / filetype.image_match()"]
        Magic -- "Matches" --> TypedProvider["Specific Provider Class"]
        Magic -- "No Match" --> Soup["BeautifulSoup HTML Check"]
        Soup -- "Is HTML" --> HTMLProvider["HTMLProvider"]
        Soup -- "Not HTML" --> Ext["provider_from_ext()"]
        Ext --> FinalProvider["Final Provider Class"]
    end

    subgraph "Provider Hierarchy"
        BaseProvider["BaseProvider [marker/providers/__init__.py]"]
        BaseProvider --> PdfProvider["PdfProvider [marker/providers/pdf.py]"]
        BaseProvider --> ImageProvider["ImageProvider [marker/providers/image.py]"]
        
        PdfProvider --> DocumentProvider["DocumentProvider [marker/providers/document.py]"]
        PdfProvider --> PowerPointProvider["PowerPointProvider [marker/providers/powerpoint.py]"]
        PdfProvider --> EpubProvider["EpubProvider [marker/providers/epub.py]"]
        PdfProvider --> SpreadSheetProvider["SpreadSheetProvider [marker/providers/spreadsheet.py]"]
        PdfProvider --> HTMLProvider["HTMLProvider [marker/providers/html.py]"]
    end

    FinalProvider -.-> BaseProvider
```
Sources: [marker/providers/registry.py:59-84](), [marker/providers/__init__.py:51-54]()

### Base Provider Interface

The `BaseProvider` defines the core contract for all input handlers:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__len__` | Total number of pages in the document | `int` |
| `get_images(idxs, dpi)` | Extract page images at specified DPI | `List[Image.Image]` |
| `get_page_bbox(idx)` | Get page bounding box coordinates | `PolygonBox` |
| `get_page_lines(idx)` | Get extracted text lines and spans | `List[Line]` |
| `get_page_refs(idx)` | Get document internal/external references | `List[Reference]` |

Sources: [marker/providers/__init__.py:51-70]()

## Data Structures

### ProviderOutput and Text Hierarchy

The `ProviderOutput` class is the primary container for data extracted by a provider. It bridges the gap between raw file bytes and the `Document` model.

```mermaid
classDiagram
    class ProviderOutput {
        +Line line
        +List~Span~ spans
        +Optional~List~List~Char~~~ chars
        +raw_text() String
        +merge(other) ProviderOutput
    }
    class Line {
        +PolygonBox polygon
        +List~BlockId~ structure
        +formatted_text(document) String
        +assemble_html(document) String
    }
    class Span {
        +String text
        +String font
        +float font_size
        +List~String~ formats
        +assemble_html() String
    }
    ProviderOutput *-- Line
    ProviderOutput *-- Span
```
Sources: [marker/providers/__init__.py:20-46](), [marker/schema/text/span.py:16-44](), [marker/schema/text/line.py:39-44]()

## PDF Provider Implementation

The `PdfProvider` is the most complex provider, utilizing `pdftext` for high-performance text extraction and `pypdfium2` for rendering and low-level PDF manipulation. It initializes by calling `pdftext_extraction` to populate `page_lines` unless `force_ocr` is enabled [marker/providers/pdf.py:110-114]().

### OCR Quality Detection
A critical feature of `PdfProvider` is its ability to detect "bad" text (e.g., garbled encoding, missing spaces) and trigger OCR automatically. This is handled by evaluating alphanumeric ratios and character validity.

| Metric | Threshold Parameter | Default Value |
|--------|---------------------|---------------|
| Space Ratio | `ocr_space_threshold` | `0.7` |
| Newline Ratio | `ocr_newline_threshold` | `0.6` |
| Alphanum Ratio | `ocr_alphanum_threshold` | `0.3` |
| Invalid Chars | `ocr_invalid_chars` | `(0xFFFD, "")` |

Sources: [marker/providers/pdf.py:51-66](), [marker/providers/pdf.py:110-114]()

### Font and Format Extraction
The provider maps PDF font flags (bitmask) and font names to semantic styles:
- **Flags to Format**: Maps bits 1 (FixedPitch), 7 (Italic), 19 (ForceBold), etc., to "italic", "bold", or "plain" [marker/providers/pdf.py:134-183]().
- **Name to Format**: Checks for substrings like "bold" or "ital" in the font metadata string [marker/providers/pdf.py:185-194]().

## Non-PDF Document Providers

Non-PDF providers (DOCX, PPTX, XLSX, EPUB, HTML) share a common pattern: they convert the source format to HTML (using libraries like `mammoth`, `python-pptx`, or `openpyxl`), and then use `weasyprint` to render that HTML into a temporary PDF. This PDF is then loaded via a `PdfProvider` instance.

### PowerPoint Provider (`PowerPointProvider`)
- Uses `python-pptx` to iterate through slides and shapes [marker/providers/powerpoint.py:69-73]().
- Handles group shapes recursively via `_handle_group` [marker/providers/powerpoint.py:112-138]().
- Detects slide titles and subtitles using `PP_PLACEHOLDER` types to assign `<h3>` or `<h4>` tags [marker/providers/powerpoint.py:149-155]().
- Converts the resulting HTML to a landscape A4 PDF using `weasyprint` [marker/providers/powerpoint.py:108-110]().

### Document Provider (`DocumentProvider`)
- Uses `mammoth` to convert `.docx` to HTML [marker/providers/document.py:73-78]().
- Includes a specialized `_preprocess_base64_images` step to ensure embedded images are correctly formatted for `weasyprint` by re-encoding them via `PIL` [marker/providers/document.py:86-104]().

### Spreadsheet Provider (`SpreadSheetProvider`)
- Uses `openpyxl` to read workbooks and iterates through all sheets [marker/providers/spreadsheet.py:52-59]().
- Reconstructs Excel tables in HTML via `_excel_to_html_table`, explicitly handling merged cells via `rowspan` and `colspan` attributes to preserve layout during the PDF conversion [marker/providers/spreadsheet.py:85-118]().

### EPUB Provider (`EpubProvider`)
- Uses `ebooklib` to extract HTML content, styles, and images [marker/providers/epub.py:68-87]().
- Normalizes image paths and embeds them as base64 data URIs within the HTML using `BeautifulSoup` before rendering to PDF [marker/providers/epub.py:89-102]().

### HTML Provider (`HTMLProvider`)
- Directly converts an input HTML file to PDF using `weasyprint` [marker/providers/html.py:27-33]().
- Injects custom font CSS via `get_font_css` to ensure consistent rendering [marker/providers/html.py:29-32]().

## Image Provider Implementation

The `ImageProvider` handles standard image formats (PNG, JPG, etc.). Since images contain no native text layer, it:
1. Loads the image via `PIL.Image.open` [marker/providers/image.py:22]().
2. Sets the page bounding box to the image dimensions [marker/providers/image.py:32-35]().
3. Initializes an empty `page_lines` structure, which ensures the `OcrBuilder` will perform full-page OCR later in the pipeline [marker/providers/image.py:23]().

Sources: [marker/providers/image.py:10-67]()

---

# Page: Builders and Document Construction

# Builders and Document Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/document.py](marker/builders/document.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/builders/line.py](marker/builders/line.py)
- [marker/builders/ocr.py](marker/builders/ocr.py)
- [marker/builders/structure.py](marker/builders/structure.py)
- [marker/models.py](marker/models.py)
- [marker/processors/equation.py](marker/processors/equation.py)
- [marker/processors/llm/llm_equation.py](marker/processors/llm/llm_equation.py)
- [marker/processors/llm/llm_mathblock.py](marker/processors/llm/llm_mathblock.py)
- [marker/processors/marginalia.py](marker/processors/marginalia.py)
- [marker/processors/table.py](marker/processors/table.py)
- [marker/renderers/markdown.py](marker/renderers/markdown.py)
- [marker/schema/blocks/equation.py](marker/schema/blocks/equation.py)

</details>



This page documents the builder pipeline responsible for progressively constructing the `Document` object from raw input. Builders are sequential transformation stages that detect regions, extract text, perform OCR when needed, and organize blocks into logical structures.

For information about input handling and providers, see [Providers and Input Handling](5.2). For information about post-construction content enhancement, see [Processors and Content Enhancement](5.4). For details on the block hierarchy and data schema, see [Data Schema and Block Types](5.6).

## Overview of the Builder Pipeline

The builder pipeline consists of sequential stages that transform raw provider data into a structured `Document`. The `DocumentBuilder` orchestrates the primary flow, calling other builders in order.

```mermaid
graph TB
    INPUT["Provider Output<br/>(PdfProvider)"]
    
    subgraph "DocumentBuilder Flow [marker/builders/document.py]"
        DB["build_document()<br/>Creates Document + PageGroups"]
        LB["LayoutBuilder()<br/>Detects layout regions"]
        LINE["LineBuilder()<br/>Detects lines + checks OCR quality"]
        RH["render_highres()<br/>Selective high-res rendering"]
        OCR["OcrBuilder()<br/>Performs OCR where needed"]
    end
    
    OUTPUT["Document Object<br/>(hierarchical structure)"]
    
    INPUT --> DB
    DB --> LB
    LB --> LINE
    LINE --> RH
    RH --> OCR
    OCR --> OUTPUT
    
    MODELS["ML Models [marker/models.py]<br/>LayoutPredictor<br/>FastLayoutPredictor<br/>RecognitionPredictor<br/>OCRErrorPredictor"]
    
    MODELS -.-> LB
    MODELS -.-> LINE
    MODELS -.-> OCR
```

**Builder Pipeline Execution Flow**

Each builder adds specific information to the document:

| Builder | Input | Output | Key Operations |
|---------|-------|--------|----------------|
| `DocumentBuilder` | `PdfProvider` | `Document` with `PageGroup`s | Initializes page structure and high-res lazy loaders [marker/builders/document.py:87-109]() |
| `LayoutBuilder` | Page images | Layout blocks (Table, Text, etc.) | ML-based region detection (balanced vs fast mode) [marker/builders/layout.py:95-111]() |
| `LineBuilder` | `PdfProvider` lines | Merged lines and OCR flags | Quality check, reading order re-sorting [marker/builders/line.py:147-153]() |
| `OcrBuilder` | Flagged blocks/pages | Block HTML or new structure | Full-page VLM OCR or surgical block repair [marker/builders/ocr.py:72-116]() |
| `StructureBuilder` | `Document` blocks | Grouped structures | List grouping, caption merging, list splitting [marker/builders/structure.py:35-40]() |

Sources: [marker/builders/document.py:48-65](), [marker/builders/layout.py:21-24](), [marker/builders/line.py:18-23](), [marker/builders/ocr.py:28-36](), [marker/builders/structure.py:18-21]()

## Base Builder Architecture

All builders inherit from `BaseBuilder`, which provides a standard interface for document construction.

```mermaid
classDiagram
    class BaseBuilder {
        +config
        +__init__(config)
        +__call__(document, ...)
    }
    
    class DocumentBuilder {
        +render_highres(document, provider)
        +build_document(provider)
    }
    
    class LayoutBuilder {
        +layout_model: LayoutPredictor
        +fast_layout_model: FastLayoutPredictor
        +surya_layout(pages, provider)
    }
    
    class LineBuilder {
        +ocr_error_model: OCRErrorPredictor
        +order_blocks_by_reading_order(document)
        +flag_bad_blocks(document)
    }
    
    class OcrBuilder {
        +recognition_model: RecognitionPredictor
        +ocr_flagged_blocks(document)
        +replace_page_structure(document, pages, images, results)
    }
    
    BaseBuilder <|-- DocumentBuilder
    BaseBuilder <|-- LayoutBuilder
    BaseBuilder <|-- LineBuilder
    BaseBuilder <|-- OcrBuilder
```

Sources: [marker/builders/document.py:14](), [marker/builders/layout.py:21](), [marker/builders/line.py:18](), [marker/builders/ocr.py:28]()

## DocumentBuilder: Foundation Construction

The `DocumentBuilder` initializes the `Document` object and manages the resolution of page images.

**Key Responsibilities:**
- **Initialization:** Creates `PageGroup` objects using low-res images for layout detection [marker/builders/document.py:87-107]().
- **Lazy Loading:** Sets up `_highres_loader` to fetch high-res images only when needed (e.g., for OCR or specific processors) [marker/builders/document.py:91-106]().
- **Selective Rendering:** `render_highres` performs a batched render for pages containing complex blocks like `Table` or `Equation` before the OCR stage [marker/builders/document.py:73-85]().

Sources: [marker/builders/document.py:14-110]()

## LayoutBuilder: Region Detection

The `LayoutBuilder` detects regions (blocks) on the page. It supports two modes: `balanced` (using a VLM layout model) and `fast` (using a lightweight detector) [marker/builders/layout.py:26-31]().

### Detection Logic
- **Forced Layout:** Can force a specific block type for the entire page [marker/builders/layout.py:112-129]().
- **Reading Order:** In `fast` mode, it skips the learned reading-order head for pages with a text layer, relying on `LineBuilder` to reorder via the PDF character stream [marker/builders/layout.py:140-145]().
- **Expansion:** `expand_layout_blocks` expands bounds of `Picture`, `Figure`, and `Diagram` blocks to capture nearby content that layout detection might have missed [marker/builders/layout.py:167-185]().

Sources: [marker/builders/layout.py:21-185](), [marker/models.py:46-53]()

## LineBuilder: The OCR Decision Maker

The `LineBuilder` is the most complex logic gate in the pipeline. It determines if the embedded PDF text is "garbled" and flags blocks or entire pages for OCR.

### OCR Decision Heuristics
- **Garbled Check:** Uses `OCRErrorPredictor` (DistilBert) to score the quality of extracted text [marker/builders/line.py:145-152]().
- **Coverage Check:** Compares provider lines against layout boxes. If coverage is below `layout_coverage_threshold` (default 0.25), the page is flagged [marker/builders/line.py:35-39]().
- **Overlap Check:** Detects duplicated OCR layers in PDFs by checking if lines overlap significantly [marker/builders/line.py:45-51]().
- **Mode-based Promotion:** In `balanced` mode, any flagged block promotes the *entire page* to full-page OCR. In `fast` mode, only individual blocks are flagged for repair [marker/builders/line.py:86-90]().

### Reading Order
`order_blocks_by_reading_order` re-sorts blocks based on the PDF's internal character stream (`span.minimum_position`), which is generally more reliable than ML-predicted order for multi-column digital PDFs [marker/builders/line.py:154-170]().

Sources: [marker/builders/line.py:18-170](), [marker/models.py:55-60]()

## OcrBuilder: Text Recognition

The `OcrBuilder` handles pages or blocks flagged by `LineBuilder`.

### OCR Strategies
1. **Full-Page OCR:** Used for "surya" extraction method pages. A single VLM call processes the whole page, and `replace_page_structure` rebuilds the block hierarchy from the model's HTML output [marker/builders/ocr.py:79-104]().
2. **Surgical Block Repair:** Used in `fast` mode to OCR only the specific blocks that were garbled or empty, keeping the `pdftext` for the rest of the page [marker/builders/ocr.py:116-118]().

### Implementation Detail
The VLM (Surya Recognition) emits HTML directly. The builder cleans this HTML by stripping debugging attributes like `data-bbox` [marker/builders/ocr.py:25-26]() and ensuring the structure matches the `Document` schema.

Sources: [marker/builders/ocr.py:28-174]()

## StructureBuilder: Logical Grouping

The `StructureBuilder` transforms the flat list of blocks into a hierarchy.

- **Caption Merging:** `group_caption_blocks` merges `Table` or `Figure` blocks with their adjacent `Caption` or `Footnote` blocks into a single `Group` [marker/builders/structure.py:95-149]().
- **List Construction:** `split_list_groups` identifies bullet patterns in text lines and creates `ListItem` blocks [marker/builders/structure.py:42-93](). `group_lists` then clusters consecutive `ListItem`s into a `ListGroup` (rendering as `<ul>` or `<ol>`) [marker/builders/structure.py:150-185]().

Sources: [marker/builders/structure.py:18-185]()

## Bridge: System Names to Code Entities

This diagram maps the natural language pipeline stages to the specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Stage"
        INIT["1. Initialize Doc"]
        DET["2. Detect Regions"]
        QUAL["3. Quality Check"]
        REC["4. Text Recognition"]
        GRP["5. Logical Grouping"]
    end

    subgraph "Code Entity Space"
        DB_CLS["DocumentBuilder<br/>(marker/builders/document.py)"]
        LB_CLS["LayoutBuilder<br/>(marker/builders/layout.py)"]
        LINE_CLS["LineBuilder<br/>(marker/builders/line.py)"]
        OCR_CLS["OcrBuilder<br/>(marker/builders/ocr.py)"]
        STRUCT_CLS["StructureBuilder<br/>(marker/builders/structure.py)"]
        
        SURYA_L["LayoutPredictor"]
        SURYA_R["RecognitionPredictor"]
        SURYA_E["OCRErrorPredictor"]
    end

    INIT --> DB_CLS
    DET --> LB_CLS
    LB_CLS --> SURYA_L
    QUAL --> LINE_CLS
    LINE_CLS --> SURYA_E
    REC --> OCR_CLS
    OCR_CLS --> SURYA_R
    GRP --> STRUCT_CLS
```

Sources: [marker/builders/document.py:14](), [marker/builders/layout.py:21](), [marker/builders/line.py:18](), [marker/builders/ocr.py:28](), [marker/builders/structure.py:18](), [marker/models.py:8-62]()

---

# Page: Processors and Content Enhancement

# Processors and Content Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/line.py](marker/builders/line.py)
- [marker/builders/ocr.py](marker/builders/ocr.py)
- [marker/processors/blank_page.py](marker/processors/blank_page.py)
- [marker/processors/block_relabel.py](marker/processors/block_relabel.py)
- [marker/processors/blockquote.py](marker/processors/blockquote.py)
- [marker/processors/code.py](marker/processors/code.py)
- [marker/processors/debug.py](marker/processors/debug.py)
- [marker/processors/document_toc.py](marker/processors/document_toc.py)
- [marker/processors/footnote.py](marker/processors/footnote.py)
- [marker/processors/ignoretext.py](marker/processors/ignoretext.py)
- [marker/processors/line_merge.py](marker/processors/line_merge.py)
- [marker/processors/line_numbers.py](marker/processors/line_numbers.py)
- [marker/processors/list.py](marker/processors/list.py)
- [marker/processors/reference.py](marker/processors/reference.py)
- [marker/processors/sectionheader.py](marker/processors/sectionheader.py)
- [marker/processors/table.py](marker/processors/table.py)
- [marker/processors/text.py](marker/processors/text.py)
- [marker/schema/blocks/caption.py](marker/schema/blocks/caption.py)
- [marker/schema/blocks/footnote.py](marker/schema/blocks/footnote.py)
- [marker/schema/blocks/handwriting.py](marker/schema/blocks/handwriting.py)
- [marker/schema/blocks/reference.py](marker/schema/blocks/reference.py)
- [tests/processors/test_footnote_processor.py](tests/processors/test_footnote_processor.py)

</details>



This document describes the processor subsystem in Marker, which enhances and refines the structured document after initial construction. Processors operate on the `Document` object created by the builder pipeline, adding advanced features like table reconstruction, equation extraction, list formatting, and structural improvements.

For information about the initial document construction, see [Builders and Document Construction](5.3). For LLM-enhanced processing capabilities, see [LLM Integration and Hybrid Mode](6.1) and [LLM Processors](6.2).

## Overview

Processors are modular components that transform and enhance the `Document` object after the builder pipeline has completed. Each processor focuses on a specific aspect of document understanding or formatting, operating on particular block types and applying specialized algorithms or ML models.

**Key Characteristics:**
- **Post-Builder Execution:** Operate after `LineBuilder` and `OcrBuilder` have populated the initial block structure [marker/builders/line.py:147-152]().
- **In-place Modification:** Directly modify block attributes like `html`, `ignore_for_output`, or `has_continuation` [marker/processors/text.py:100-101](), [marker/processors/ignoretext.py:95-96]().
- **Configurable:** Use Pydantic-style `Annotated` types for configuration, such as `column_gap_ratio` or `min_x_indent` [marker/processors/text.py:19-22](), [marker/processors/list.py:18-21]().
- **Pipeline Order:** Execute sequentially to progressively refine the document structure.

**Sources:** [marker/builders/line.py:147-152](), [marker/processors/text.py:12-22](), [marker/processors/list.py:9-21]()

## Processor Architecture

### Base Processor Class
All processors inherit from `BaseProcessor`. They typically define `block_types` to specify which parts of the document they handle [marker/processors/table.py:35](). Initialization involves passing a configuration object and any required ML models, such as `RecognitionPredictor` for table OCR [marker/processors/table.py:58-65]().

### Processor Pipeline Integration
The following diagram illustrates the flow of a `Document` through the standard processor pipeline, bridging the logical document state to the specific code entities that handle them.

**Standard Processor Pipeline**
```mermaid
graph TB
    subgraph "Document Entity Space"
        DOC["Document Instance<br/>(marker.schema.document)"]
        PAGE["PageGroup<br/>(marker.schema.groups.page)"]
        BLOCK["Block Instance<br/>(marker.schema.blocks)"]
    end
    
    subgraph "Standard Processors (marker/processors/)"
        IGNORE["IgnoreTextProcessor<br/>Identify repetitive headers/footers"]
        BLANK["BlankPageProcessor<br/>Filter empty pages"]
        TABLE["TableProcessor<br/>Table reconstruction & OCR"]
        LIST["ListProcessor<br/>List formatting & hierarchy"]
        BQ["BlockquoteProcessor<br/>Quote detection"]
        FOOT["FootnoteProcessor<br/>Reorder footnotes"]
        TEXT["TextProcessor<br/>Merge text across breaks"]
        SEC["SectionHeaderProcessor<br/>KMeans header leveling"]
    end
    
    DOC --> IGNORE
    IGNORE --> BLANK
    BLANK --> TABLE
    TABLE --> LIST
    LIST --> BQ
    BQ --> FOOT
    FOOT --> TEXT
    TEXT --> SEC
    SEC --> ENHANCED["Enhanced Document"]
```
**Sources:** [marker/processors/ignoretext.py:14-44](), [marker/processors/blank_page.py:17-28](), [marker/processors/table.py:22-33](), [marker/processors/footnote.py:9-15](), [marker/processors/text.py:12-27](), [marker/processors/sectionheader.py:19-41]()

## Table Processing

### TableProcessor
The `TableProcessor` handles table recognition and cell text extraction. It supports `BlockTypes.Table`, `BlockTypes.TableOfContents`, and `BlockTypes.Form` [marker/processors/table.py:35]().

**Hybrid Extraction Logic:**
1.  **Digital (pdftext) Path:** If the page has a text layer, it uses `table_lines_from_pdftext` and `reconstruct_table_html` (CPU heuristics) to build the grid [marker/processors/table.py:109-117]().
2.  **Quality Check:** If the reconstruction score is below `min_recon_score` (default 0.75 in balanced mode), it falls back to OCR [marker/processors/table.py:121-125]().
3.  **OCR Fallback:** Uses `RecognitionPredictor` to perform a single full-crop OCR of the table to generate HTML [marker/processors/table.py:128-157]().
4.  **Form Handling:** Forms are cleaned via `clean_form_html` to handle non-table structured outputs [marker/processors/table.py:161-164]().

**Sources:** [marker/processors/table.py:22-175]()

### Table Processing Workflow
```mermaid
graph LR
    subgraph "Code Entity Space"
        B["Block (Table)"]
        PDF["pdftext_page<br/>(marker.providers.pdf)"]
        RECON["reconstruct_table_html<br/>(marker.processors.table_recon)"]
        RP["RecognitionPredictor<br/>(surya.recognition)"]
    end
    
    B -- "if digital" --> PDF
    PDF -- "heuristics" --> RECON
    RECON -- "score < threshold" --> RP
    B -- "if scanned" --> RP
    RP -- "VLM Inference" --> HTML["block.html"]
```
**Sources:** [marker/processors/table.py:109-175]()

## List and Blockquote Processing

### ListProcessor
The `ListProcessor` manages `BlockTypes.ListGroup` blocks [marker/processors/list.py:13]().
- **Continuation:** `list_group_continuation` checks if a list continues across a column or page break by comparing the coordinates of the current block and the `next_block` [marker/processors/list.py:30-55]().
- **Indentation & Hierarchy:** `list_group_indentation` uses a stack-based algorithm. It compares the `x_start` of `ListItem` blocks against `min_x_indent` (default 1% of page width) to determine nesting and sets `list_indent_level` [marker/processors/list.py:57-86]().

**Sources:** [marker/processors/list.py:9-101]()

### BlockquoteProcessor
The `BlockquoteProcessor` tags blocks as blockquotes based on indentation and alignment relative to the preceding block [marker/processors/blockquote.py:8-11](). It uses `x_start_tolerance` and `x_end_tolerance` (default 1% of block width) to determine if consecutive blocks are aligned or represent a new indentation level [marker/processors/blockquote.py:21-30], [marker/processors/blockquote.py:54-66]().

**Sources:** [marker/processors/blockquote.py:8-66]()

## Content Filtering and Cleanup

### IgnoreTextProcessor
Identifies repetitive elements like headers, footers, or page numbers.
- **Cleaning:** Removes leading/trailing numbers via regex [marker/processors/ignoretext.py:66-70]().
- **Fuzzy Matching:** Uses `fuzz.ratio` from `rapidfuzz` (threshold 90) to compare blocks across pages. If a block appears on >20% of pages or in a streak >3, it is marked `ignore_for_output = True` [marker/processors/ignoretext.py:23-42], [marker/processors/ignoretext.py:83-96]().

**Sources:** [marker/processors/ignoretext.py:14-96]()

### BlankPageProcessor
Filters pages that contain a single large `Picture`, `Figure`, or `Diagram` block that is visually blank [marker/processors/blank_page.py:60-70](). It uses OpenCV's `adaptiveThreshold` and `connectedComponentsWithStats` to detect if the image crop contains any meaningful pixels [marker/processors/blank_page.py:35-53]().

**Sources:** [marker/processors/blank_page.py:17-77]()

### FootnoteProcessor
Pushes `BlockTypes.Footnote` blocks to the end of the `page.structure` list [marker/processors/footnote.py:20-29](). It also identifies numerical markers at the start of footnote spans and sets `has_superscript = True` [marker/processors/footnote.py:31-39]().

**Sources:** [marker/processors/footnote.py:9-39]()

### LineNumbersProcessor
Identifies and ignores line numbers in the margins.
- **Span Check:** If >60% of lines have a numeric leftmost span, those spans are ignored [marker/processors/line_numbers.py:40-59]().
- **Block Check:** If a block is taller than it is wide and contains mostly numeric tokens, the entire block is ignored [marker/processors/line_numbers.py:61-75]().

**Sources:** [marker/processors/line_numbers.py:8-120]()

## Structural Refinement

### TextProcessor
Merges text across page and column breaks.
- **Column Detection:** A column break is detected if the `next_block` is horizontally offset by more than `column_gap_ratio` (default 0.02) but starts at a similar vertical position [marker/processors/text.py:54-60]().
- **Continuation Logic:** Sets `block.has_continuation = True` if the last line is full-width or hyphenated and the next block is not indented [marker/processors/text.py:87-101]().

**Sources:** [marker/processors/text.py:12-101]()

### SectionHeaderProcessor
Assigns hierarchy levels (H1-H6) to `BlockTypes.SectionHeader`.
- **OCR Headers:** Uses the heading level provided by the VLM (e.g., `<h1...`) [marker/processors/sectionheader.py:49-55]().
- **Digital Headers:** Uses `KMeans` clustering on line heights to bucket headers into `level_count` (default 4) groups [marker/processors/sectionheader.py:64-66], [marker/processors/sectionheader.py:84-124]().

**Sources:** [marker/processors/sectionheader.py:19-125]()

## Debugging and Diagnostics

### DebugProcessor
Dumps internal state for troubleshooting.
- **Layout Images:** Renders bounding boxes and block types onto page images [marker/processors/debug.py:130-148]().
- **JSON Dump:** Exports the full `Document` model (excluding heavy image data) to `blocks.json` [marker/processors/debug.py:162-178]().
- **Reading Order:** Overlays green labels showing the sequence index of each block [marker/processors/debug.py:150-159]().

**Sources:** [marker/processors/debug.py:16-178]()

---

# Page: Renderers and Output Generation

# Renderers and Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/structure.py](marker/builders/structure.py)
- [marker/output.py](marker/output.py)
- [marker/processors/equation.py](marker/processors/equation.py)
- [marker/processors/table_recon.py](marker/processors/table_recon.py)
- [marker/renderers/__init__.py](marker/renderers/__init__.py)
- [marker/renderers/chunk.py](marker/renderers/chunk.py)
- [marker/renderers/html.py](marker/renderers/html.py)
- [marker/renderers/markdown.py](marker/renderers/markdown.py)
- [marker/renderers/ocr_json.py](marker/renderers/ocr_json.py)
- [marker/schema/blocks/equation.py](marker/schema/blocks/equation.py)
- [marker/schema/polygon.py](marker/schema/polygon.py)
- [marker/schema/text/char.py](marker/schema/text/char.py)
- [marker/utils/image.py](marker/utils/image.py)
- [tests/converters/test_ocr_converter.py](tests/converters/test_ocr_converter.py)
- [tests/renderers/test_chunk_renderer.py](tests/renderers/test_chunk_renderer.py)

</details>



This page covers the renderer system in marker, which converts processed `Document` objects into various output formats including Markdown, HTML, and JSON. Renderers are the final stage of the document processing pipeline, taking structured document data and producing formatted text with extracted images and metadata.

For information about document processing that happens before rendering, see [Processors and Content Enhancement](5.4). For details about the document structure that renderers consume, see [Data Schema and Block Types](5.6).

## Architecture Overview

The renderer system follows a hierarchical design with `BaseRenderer` [marker/renderers/__init__.py:20-161]() providing common functionality and specialized renderers extending it for specific output formats. All renderers consume `Document` objects and their internal `BlockOutput` structures to generate final outputs.

### Renderer Class Hierarchy

```mermaid
classDiagram
    class BaseRenderer {
        "marker/renderers/__init__.py"
        +image_blocks: Tuple[BlockTypes]
        +extract_images: bool
        +image_extraction_mode: Literal["lowres","highres"]
        +keep_pageheader_in_output: bool
        +keep_pagefooter_in_output: bool
        +add_block_ids: bool
        +__init__(config)
        +__call__(document)
        +extract_image(document, image_id, to_base64)
        +generate_document_metadata(document, document_output)
        +generate_page_stats(document, document_output)
        +merge_consecutive_tags(html, tag)
        +merge_consecutive_math(html, tag)
        +extract_block_html(document, block_output)
    }
    
    class HTMLRenderer {
        "marker/renderers/html.py"
        +page_blocks: Tuple[BlockTypes]
        +paginate_output: bool
        +extract_html(document, document_output, level)
        +extract_image(document, image_id)
        +insert_block_id(soup, block_id)
        +__call__(document) HTMLOutput
    }
    
    class MarkdownRenderer {
        "marker/renderers/markdown.py"
        +page_separator: str
        +inline_math_delimiters: Tuple[str, str]
        +block_math_delimiters: Tuple[str, str]
        +html_tables_in_markdown: bool
        +md_cls: Markdownify
        +__call__(document) MarkdownOutput
    }
    
    class Markdownify {
        "marker/renderers/markdown.py"
        +paginate_output: bool
        +page_separator: str
        +inline_math_delimiters: tuple
        +block_math_delimiters: tuple
        +html_tables_in_markdown: bool
        +convert_div(el, text, parent_tags)
        +convert_p(el, text, parent_tags)
        +convert_math(el, text, parent_tags)
        +convert_table(el, text, parent_tags)
        +convert_chem(el, text, parent_tags)
    }
    
    class JSONRenderer {
        "marker/renderers/json.py"
        +image_blocks: Tuple[BlockTypes]
        +page_blocks: Tuple[BlockTypes]
        +extract_json(document, block_output)
        +__call__(document) JSONOutput
    }

    class OCRJSONRenderer {
        "marker/renderers/ocr_json.py"
        +image_blocks: Tuple[BlockTypes]
        +page_blocks: Tuple[BlockTypes]
        +extract_json(document) List[OCRJSONPageOutput]
        +__call__(document) OCRJSONOutput
    }
    
    BaseRenderer <|-- HTMLRenderer
    BaseRenderer <|-- JSONRenderer
    BaseRenderer <|-- OCRJSONRenderer
    HTMLRenderer <|-- MarkdownRenderer
    MarkdownRenderer --> Markdownify : "uses"
```

**Key Components:**

- **BaseRenderer** [marker/renderers/__init__.py:20-161](): Abstract base providing image extraction, metadata generation, and HTML processing utilities.
- **HTMLRenderer** [marker/renderers/html.py:30-161](): Converts `Document` to structured HTML with image extraction and pagination.
- **MarkdownRenderer** [marker/renderers/markdown.py:266-316](): Extends `HTMLRenderer`, converts HTML to Markdown with specialized math, chemical, and table handling.
- **JSONRenderer** [marker/renderers/json.py:36-92](): Transforms the document structure into a nested JSON format, including polygon coordinates and section hierarchies.
- **OCRJSONRenderer** [marker/renderers/ocr_json.py:41-162](): Produces OCR-specific JSON output with character-level coordinates.
- **Markdownify** [marker/renderers/markdown.py:58-258](): Custom HTML-to-Markdown converter with marker-specific formatting rules.

Sources: [marker/renderers/__init__.py:20-161](), [marker/renderers/html.py:30-161](), [marker/renderers/markdown.py:58-316](), [marker/renderers/ocr_json.py:41-162](), [marker/renderers/json.py:36-92]()

### Output Generation Flow

The rendering process utilizes string substitution for performance when resolving block references, avoiding repeated BeautifulSoup parses on deep document trees.

```mermaid
flowchart TB
    Document["marker.schema.document.Document"] --> RenderCall["Document.render(block_config)"]
    RenderCall --> DocOutput["marker.schema.document.DocumentOutput"]
    
    subgraph "HTML Rendering Path"
        DocOutput --> HTMLCall["HTMLRenderer.__call__(document)"]
        HTMLCall --> ExtractHTML["HTMLRenderer.extract_html(document, document_output, level=0)"]
        ExtractHTML --> SpliceRefs["HTMLRenderer.splice_content_refs(document, document_output, images)"]
        SpliceRefs --> CheckBlockType{"Check referenced\nblock type"}
        CheckBlockType -->|"BlockTypes.Picture/Figure"| ExtractImg["HTMLRenderer.extract_image(document, image_id)\nAdd to images dict"]
        CheckBlockType -->|"BlockTypes.Page"| WrapPage["Wrap in div.page\nif paginate_output=True"]
        CheckBlockType -->|"Other types"| RecurseSplice["Recursive splice_content_refs()\nfor child blocks"]
        ExtractImg --> ReplaceRef["Replace content-ref\nvia regex substitution"]
        WrapPage --> ReplaceRef
        RecurseSplice --> ReplaceRef
        ReplaceRef --> MergeTags["BaseRenderer.merge_consecutive_tags('b', 'i')\nBaseRenderer.merge_consecutive_math()"]
        MergeTags --> HTMLOut["HTMLOutput\n{html: str, images: dict, metadata: dict}"]
    end
    
    subgraph "Markdown Rendering Path"
        HTMLOut --> MDCall["MarkdownRenderer.__call__(document)"]
        MDCall --> GetHTML["Get HTML from\nHTMLRenderer logic"]
        GetHTML --> MDConvert["Markdownify.convert(html)"]
        MDConvert --> ConvertDiv["Markdownify.convert_div()\nPage separators"]
        MDConvert --> ConvertP["Markdownify.convert_p()\nHyphen continuation"]
        MDConvert --> ConvertMath["Markdownify.convert_math()\nInline/block delimiters"]
        MDConvert --> ConvertChem["Markdownify.convert_chem()\nFence chem blocks"]
        MDConvert --> ConvertTable["Markdownify.convert_table()\nMarkdown table grid"]
        ConvertDiv --> CleanupMD["cleanup_text()\nRemove excess newlines"]
        CleanupMD --> MDOut["MarkdownOutput\n{markdown: str, images: dict, metadata: dict}"]
    end
```

Sources: [marker/renderers/html.py:90-150](), [marker/renderers/markdown.py:298-316](), [marker/renderers/__init__.py:130-161](), [marker/schema/document.py:95-106]()

## Renderer Types and Output Formats

### HTML Renderer

The `HTMLRenderer` [marker/renderers/html.py:30-161]() is the foundation renderer that converts `Document` objects to structured HTML. It resolves `<content-ref>` tags [marker/renderers/__init__.py:17]() to resolve block references and extract images.

**Configuration Options:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `image_blocks` | `Tuple[BlockTypes]` | `(Picture, Figure, Diagram)` | Block types treated as images [marker/renderers/__init__.py:21-23]() |
| `extract_images` | `bool` | `True` | Whether to extract images from blocks [marker/renderers/__init__.py:24]() |
| `image_extraction_mode` | `Literal["lowres", "highres"]` | `"highres"` | Quality of extracted images [marker/renderers/__init__.py:25-28]() |
| `paginate_output` | `bool` | `False` | Wrap pages in `<div class='page'>` [marker/renderers/html.py:39-42]() |
| `add_block_ids` | `bool` | `False` | Add `data-block-id` attributes [marker/renderers/__init__.py:35-37]() |

**Output Structure:**

The `HTMLOutput` [marker/renderers/html.py:24-27]() model contains:
- `html: str`: Complete HTML document with DOCTYPE and structure [marker/renderers/html.py:138-148]().
- `images: dict`: Dictionary mapping image filenames to PIL Image objects [marker/renderers/html.py:112-113]().
- `metadata: dict`: Document statistics and processing information [marker/renderers/__init__.py:120-128]().

Sources: [marker/renderers/html.py:24-161](), [marker/renderers/__init__.py:20-161]()

### Markdown Renderer

The `MarkdownRenderer` [marker/renderers/markdown.py:266-316]() uses the custom `Markdownify` class to convert HTML to Markdown.

**Markdown Conversion Process:**

Key specialized conversions in `Markdownify` [marker/renderers/markdown.py:58-258]():

| HTML Element | Markdown Output | Method | Special Handling |
|--------------|-----------------|--------|------------------|
| `<table>` | Grid markdown table | `convert_table()` | Handles rowspan/colspan and grid reconstruction [marker/renderers/markdown.py:128-218]() |
| `<math>` | `$$...$$` or `$...$` | `convert_math()` | Uses configurable delimiters [marker/renderers/markdown.py:109-126]() |
| `<chem>` | ` ```chem ` fence | `convert_chem()` | Preserves chemical representations [marker/renderers/markdown.py:101-107]() |
| `<p>` | Joined text | `convert_p()` | Handles hyphenation across page boundaries [marker/renderers/markdown.py:86-99]() |
| `<div class='page'>` | Page separator | `convert_div()` | Inserts `{page_id}` marker if `paginate_output` is enabled [marker/renderers/markdown.py:75-84]() |

Sources: [marker/renderers/markdown.py:58-316]()

### JSON Renderer

The `JSONRenderer` [marker/renderers/json.py:36-92]() produces a hierarchical JSON representation. It preserves geometric information (`polygon`, `bbox`) and structural metadata for every block.

**JSON Extraction Logic:**
- It recursively traverses the `BlockOutput` tree using `extract_json` [marker/renderers/json.py:50-81]().
- For leaf blocks, it calls `extract_block_html` to resolve internal content and extract base64-encoded images [marker/renderers/__init__.py:163-169]().

### OCR JSON Renderer

The `OCRJSONRenderer` [marker/renderers/ocr_json.py:41-162]() produces a specialized JSON output format focused on OCR applications, with character-level coordinates.

**Output Structure:**
- `OCRJSONOutput` [marker/renderers/ocr_json.py:35-39](): Root document output.
- `OCRJSONPageOutput` [marker/renderers/ocr_json.py:27-33](): Page-level data.
- `OCRJSONLineOutput` [marker/renderers/ocr_json.py:18-25](): Line-level data with HTML or formatted text [marker/renderers/ocr_json.py:117-120]().
- `OCRJSONCharOutput` [marker/renderers/ocr_json.py:10-16](): Character-level text and coordinates [marker/renderers/ocr_json.py:136-143]().

Sources: [marker/renderers/ocr_json.py:10-162]()

## Content Reference Resolution

Renderers process `<content-ref>` tags inserted during `Block.assemble_html()` [marker/schema/blocks/base.py](). The `CONTENT_REF_RE` regex [marker/renderers/__init__.py:17]() is used to find and replace these placeholders.

### Performance Optimization

Marker uses a string-based splicing method `splice_content_refs` [marker/renderers/html.py:90-127]() to avoid the high cost of per-node BeautifulSoup re-parsing. BeautifulSoup is only used for the final normalization of top-level blocks [marker/renderers/html.py:155]().

Sources: [marker/renderers/html.py:90-127](), [marker/renderers/__init__.py:130-161]()

## Specialized Rendering Logic

### Math Equation Rendering

- **Equation blocks** [marker/schema/blocks/equation.py:11-40]() wrap content in `<p block-type='Equation'>` tags.
- **Markdownify** [marker/renderers/markdown.py:109-126]() transforms these using `inline_math_delimiters` or `block_math_delimiters`.
- **Merging**: `BaseRenderer.merge_consecutive_math` [marker/renderers/__init__.py:71-79]() merges adjacent inline math blocks.

### Table Grid Reconstruction

The `convert_table()` method [marker/renderers/markdown.py:128-218]() reconstructs a 2D grid from HTML `<table>` elements:

1. **Span Analysis**: Calculates `total_rows` and `total_cols` by analyzing `colspan` and `rowspan` [marker/renderers/markdown.py:132-145]().
2. **Grid Population**: Iterates through cells, placing them in a 2D `grid` while respecting span offsets [marker/renderers/markdown.py:147-186]().
3. **Content Formatting**: Uses `get_formatted_table_text()` [marker/renderers/markdown.py:29-55]() to clean cell text and handle `<br>` or `<math>`.
4. **Markdown Generation**: Joins cells with `|` and adds the alignment header [marker/renderers/markdown.py:188-218]().

Sources: [marker/renderers/markdown.py:29-218](), [marker/schema/blocks/equation.py:11-40](), [marker/renderers/__init__.py:71-79]()

---

# Page: Data Schema and Block Types

# Data Schema and Block Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/processors/page_header.py](marker/processors/page_header.py)
- [marker/processors/table_recon.py](marker/processors/table_recon.py)
- [marker/renderers/chunk.py](marker/renderers/chunk.py)
- [marker/renderers/json.py](marker/renderers/json.py)
- [marker/schema/__init__.py](marker/schema/__init__.py)
- [marker/schema/blocks/__init__.py](marker/schema/blocks/__init__.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/blocks/basetable.py](marker/schema/blocks/basetable.py)
- [marker/schema/blocks/bibliography.py](marker/schema/blocks/bibliography.py)
- [marker/schema/blocks/chemicalblock.py](marker/schema/blocks/chemicalblock.py)
- [marker/schema/blocks/code.py](marker/schema/blocks/code.py)
- [marker/schema/blocks/complexregion.py](marker/schema/blocks/complexregion.py)
- [marker/schema/blocks/diagram.py](marker/schema/blocks/diagram.py)
- [marker/schema/blocks/figure.py](marker/schema/blocks/figure.py)
- [marker/schema/blocks/form.py](marker/schema/blocks/form.py)
- [marker/schema/blocks/inlinemath.py](marker/schema/blocks/inlinemath.py)
- [marker/schema/blocks/listitem.py](marker/schema/blocks/listitem.py)
- [marker/schema/blocks/pagefooter.py](marker/schema/blocks/pagefooter.py)
- [marker/schema/blocks/pageheader.py](marker/schema/blocks/pageheader.py)
- [marker/schema/blocks/picture.py](marker/schema/blocks/picture.py)
- [marker/schema/blocks/sectionheader.py](marker/schema/blocks/sectionheader.py)
- [marker/schema/blocks/table.py](marker/schema/blocks/table.py)
- [marker/schema/blocks/tablecell.py](marker/schema/blocks/tablecell.py)
- [marker/schema/blocks/text.py](marker/schema/blocks/text.py)
- [marker/schema/blocks/toc.py](marker/schema/blocks/toc.py)
- [marker/schema/document.py](marker/schema/document.py)
- [marker/schema/groups/figure.py](marker/schema/groups/figure.py)
- [marker/schema/groups/list.py](marker/schema/groups/list.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/schema/groups/picture.py](marker/schema/groups/picture.py)
- [marker/schema/groups/table.py](marker/schema/groups/table.py)
- [marker/schema/labels.py](marker/schema/labels.py)
- [marker/schema/polygon.py](marker/schema/polygon.py)
- [marker/schema/registry.py](marker/schema/registry.py)
- [marker/utils/image.py](marker/utils/image.py)
- [tests/renderers/test_chunk_renderer.py](tests/renderers/test_chunk_renderer.py)
- [tests/renderers/test_html_renderer.py](tests/renderers/test_html_renderer.py)

</details>



This page documents the core data structures, schema definitions, and object models that form the foundation of Marker's document processing pipeline. The schema defines how documents are represented internally from initial extraction through final output generation.

## Document Object Model Hierarchy

Marker uses a hierarchical block-based document model where content is organized into nested structures with spatial positioning information.

### Core Document Structure

```mermaid
graph TD
    Document["Document"] --> PageGroup["PageGroup"]
    PageGroup --> Block["Block"]
    Block --> Line["Line"]  
    Line --> Span["Span"]
    
    Block --> TextBlock["Text"]
    Block --> TableBlock["Table"]
    Block --> PictureBlock["Picture"]
    Block --> EquationBlock["Equation"]
    Block --> SectionHeaderBlock["SectionHeader"]
    Block --> ListItemBlock["ListItem"]
    Block --> CodeBlock["Code"]
    Block --> FormBlock["Form"]
    
    Document -.-> BlockId["BlockId"]
    Block -.-> PolygonBox["PolygonBox"]
    Block -.-> BlockMetadata["BlockMetadata"]
```

**Document Hierarchy Relationships**
- `Document` is the root container, holding a list of `PageGroup` objects and global metadata like the `table_of_contents` [marker/schema/document.py:25-30]().
- Each `PageGroup` represents a single page, containing raw images (`lowres_image` and `highres_image`) and a list of `children` blocks [marker/schema/groups/page.py:20-25]().
- The `Block` class is the base for all structural elements. It maintains a `structure` list of `BlockId` references to its children, allowing for deep nesting [marker/schema/blocks/base.py:83-92]().
- `PageGroup` manages block lifecycle methods such as `add_block`, `replace_block`, and `get_block` [marker/schema/groups/page.py:120-139]().

Sources: [marker/schema/document.py:25-30](), [marker/schema/groups/page.py:20-38](), [marker/schema/blocks/base.py:83-105]()

### Block Identification System

```mermaid
graph LR
    BlockId["BlockId"] --> PageId["page_id: int"]
    BlockId --> BlockIdNum["block_id: int"] 
    BlockId --> BlockType["block_type: BlockTypes"]
    
    BlockIdExample["Example: /page/0/Text/5"] 
    BlockIdExample -.-> PageId
    BlockIdExample -.-> BlockIdNum
    BlockIdExample -.-> BlockType
```

**Block ID Structure**
- Unique identification is achieved using `page_id`, `block_id` (integer index within page), and `block_type` [marker/schema/blocks/base.py:41-45]().
- The string representation follows the pattern `/page/{page_id}/{block_type.name}/{block_id}` [marker/schema/blocks/base.py:46-49]().
- `BlockId` instances are hashable, enabling their use as keys in mapping structures during processing [marker/schema/blocks/base.py:51-52]().

Sources: [marker/schema/blocks/base.py:41-82]()

## Block Types and Classification

### Block Type Enumeration

The system defines various block types via the `BlockTypes` enum. Key types include:

| Block Type | Purpose | Key Attributes |
|------------|---------|----------------|
| `Page` | Page container | `lowres_image`, `highres_image`, `ocr_errors_detected` [marker/schema/groups/page.py:21-33]() |
| `Text` | Paragraph content | `blockquote`, `blockquote_level`, `has_continuation` [marker/schema/blocks/text.py:5-11]() |
| `TextInlineMath` | Math in text | Used for text blocks containing math formulas [marker/schema/blocks/inlinemath.py:5-11]() |
| `Table` | Tabular data | Inherits from `BaseTable`, contains `TableCell` children [marker/schema/blocks/table.py:6]() |
| `ListItem` | List elements | `list_indent_level`, handles bullet character replacement [marker/schema/blocks/listitem.py:19-23]() |
| `PageHeader` | Headers | Often ignored in final output via `ignore_for_output` [marker/schema/blocks/pageheader.py:5-11]() |
| `Code` | Source code | Represents pre-formatted code blocks [marker/schema/blocks/code.py:5]() |
| `Bibliography` | Citations | Specialized block for bibliographic entries [marker/schema/blocks/bibliography.py:5]() |

### Block Logic and Processing

- **Table Reconstruction**: The `table_recon.py` utility provides a deterministic CPU-based grid reconstruction logic for tables using `pdftext` spans [marker/processors/table_recon.py:1-12](). It sweeps different grid candidates (span-based and projection-based) and scores them [marker/processors/table_recon.py:158-188]().
- **List Items**: `ListItem` blocks handle bullet replacement (e.g., replacing `•` with `-`) and indentation levels during HTML assembly [marker/schema/blocks/listitem.py:7-48]().
- **Text Continuation**: The `Text` block uses `has_continuation` to track paragraphs that span across multiple blocks or pages [marker/schema/blocks/text.py:7]().

Sources: [marker/processors/table_recon.py:1-188](), [marker/schema/blocks/listitem.py:7-49](), [marker/schema/blocks/text.py:5-11]()

## Spatial Positioning System

### PolygonBox Coordinate System

```mermaid
graph TB
    PolygonBox["PolygonBox"] --> BBox["bbox: [x1, y1, x2, y2]"]
    PolygonBox --> Polygon["polygon: List[List[float]]"]
    PolygonBox --> Operations["Spatial Operations"]
    
    Operations --> Merge["merge()"]
    Operations --> Intersection["intersection_pct()"] 
    Operations --> CenterDist["center_distance()"]
    Operations --> Rescale["rescale()"]
    
    BBox --> TopLeft["(x1, y1)"]
    BBox --> BottomRight["(x2, y2)"]
```

**Coordinate System Properties**
- `PolygonBox` validates that the input polygon has exactly 4 corners and that they are ordered correctly [marker/schema/polygon.py:9-43]().
- **Rescaling**: Critical for mapping layout detection (often done on low-res images) back to the original document coordinate space [marker/schema/polygon.py:160-172]().
- **Intersection**: The `matrix_intersection_area` utility is used to efficiently calculate overlaps between multiple lines and blocks on a page [marker/schema/groups/page.py:149-171]().
- **Blank Image Detection**: The utility `is_blank_image` uses OpenCV adaptive thresholding to determine if a specific polygon area contains visual content [marker/utils/image.py:7-38]().

Sources: [marker/schema/polygon.py:9-201](), [marker/schema/groups/page.py:149-171](), [marker/utils/image.py:7-38]()

## Metadata and Processing State

### BlockMetadata Class

Every block contains a `BlockMetadata` object to track processing history and LLM usage:

- **LLM Usage**: Fields like `llm_request_count`, `llm_error_count`, and `llm_tokens_used` provide audit trails for blocks processed via external models [marker/schema/blocks/base.py:16-19]().
- **Transformation History**: Stores `previous_text`, `previous_type`, and `previous_order` to allow processors to understand how a block has evolved [marker/schema/blocks/base.py:20-22]().

### Internal State Flags

- **Source**: Indicates if a block was created by `layout` models, `heuristics`, or a specific `processor` [marker/schema/blocks/base.py:97]().
- **Removed**: A boolean flag used during block replacement. Instead of immediate deletion, blocks are marked as `removed` to maintain reference integrity during complex transformations [marker/schema/blocks/base.py:105]().
- **Structure Index**: A self-healing O(1) cache (`_structure_index`) for looking up block positions within a parent's structure [marker/schema/blocks/base.py:110-127]().

Sources: [marker/schema/blocks/base.py:16-31](), [marker/schema/blocks/base.py:83-133]()

## Document Assembly and Rendering

### The Rendering Pipeline

The `Document.render()` method orchestrates the conversion of the internal block tree into a flat `DocumentOutput` [marker/schema/document.py:93-104]().

1.  **Block Traversal**: Iterates through `PageGroup` objects and their `structure` lists.
2.  **HTML Assembly**: Each block calls `assemble_html`, which generates a template string. Child blocks are represented as `<content-ref src='block_id'>` tags [marker/schema/document.py:85-91]().
3.  **Ref Resolution**: The renderer (e.g., `JSONRenderer`) resolves these references into the final output format [marker/renderers/json.py:50-81]().

### Specialized Renderers

- **JSONRenderer**: Produces a `JSONOutput` containing `JSONBlockOutput` items with full spatial data and images [marker/renderers/json.py:36-91]().
- **ChunkRenderer**: Flattens the document into `FlatBlockOutput` chunks, often used for RAG (Retrieval-Augmented Generation) applications. It resolves images and assembles HTML for each top-level block [marker/renderers/chunk.py:88-112]().

Sources: [marker/schema/document.py:85-110](), [marker/renderers/json.py:36-91](), [marker/renderers/chunk.py:88-113]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/document.py](marker/builders/document.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/models.py](marker/models.py)
- [marker/processors/llm/llm_equation.py](marker/processors/llm/llm_equation.py)
- [marker/processors/llm/llm_mathblock.py](marker/processors/llm/llm_mathblock.py)
- [marker/processors/marginalia.py](marker/processors/marginalia.py)

</details>



This document describes how Marker loads, initializes, and manages machine learning models for document conversion. Model management in Marker centers around the creation and lifecycle of the Surya model suite used for layout detection, OCR, and document analysis tasks.

Marker has transitioned to a thin-client architecture where worker processes hold no model weights, instead communicating with shared inference servers to allow multiple workers to share a single GPU efficiently [marker/models.py:23-28]().

---

## Overview

Marker relies on specialized Surya models that work together to analyze and extract content from documents. These models are now organized as clients to an `inference_manager` or dedicated shared servers [marker/models.py:23-34]().

| Model Type | Primary Function | Key Usage |
|------------|------------------|-----------|
| `LayoutPredictor` | Detects page regions and layout structure (VLM) | Used by `LayoutBuilder` in `balanced` mode [marker/builders/layout.py:26-31](). |
| `FastLayoutPredictor` | Lightweight rf-detr/onnx layout detector | Used by `LayoutBuilder` in `fast` mode or on CPU/MPS [marker/builders/layout.py:26-31](). |
| `RecognitionPredictor` | Performs full-page OCR text recognition | Used for text extraction in `balanced` mode [marker/models.py:18-19](). |
| `OCRErrorPredictor` | Identifies low-quality or garbled OCR text | Used to determine when re-OCR is needed [marker/models.py:20-22](). |

### Model Architecture and Thin Clients

In the current architecture, every predictor in the `model_dict` is a thin client. Marker worker processes stay light because heavy models run in shared surya servers [marker/models.py:23-26]().

*   **`layout_model` / `recognition_model`**: Clients of the VLM `SuryaInferenceManager`. These are lazy and only spawn a server when OCR is actually needed [marker/models.py:26-28]().
*   **`fast_layout_model`**: Client of a shared fast-layout server that owns a single rf-detr instance and performs continuous batching across all clients [marker/models.py:29-31]().
*   **`ocr_error_model`**: Client of a shared ocr-error server running a DistilBert model. Workers POST text to this server [marker/models.py:32-33]().

**Sources:** [marker/models.py:1-42](), [marker/builders/layout.py:26-36]()

---

## Model Dictionary Creation

### The create_model_dict Function

The `create_model_dict` function in `marker/models.py` is the central entry point for model initialization. It returns a dictionary containing the thin-client predictor instances.

Title: Model Initialization Data Flow
```mermaid
graph TB
    subgraph "marker/models.py:create_model_dict"
        ENTRY["create_model_dict(inference_backend)"]
        
        INF_MAN["SuryaInferenceManager<br/>(Shared Server Manager)"]
        
        LAYOUT["LayoutPredictor<br/>(VLM Client)"]
        RECOG["RecognitionPredictor<br/>(OCR Client)"]
        FAST_LAYOUT["FastLayoutPredictor<br/>(rf-detr Client)"]
        OCR_ERR["OCRErrorPredictor<br/>(DistilBert Client)"]
        
        DICT["Return model_dict<br/>{inference_manager, layout_model,<br/>fast_layout_model, recognition_model,<br/>ocr_error_model}"]
    end
    
    ENTRY --> INF_MAN
    INF_MAN --> LAYOUT
    INF_MAN --> RECOG
    ENTRY --> FAST_LAYOUT
    ENTRY --> OCR_ERR
    
    LAYOUT --> DICT
    RECOG --> DICT
    FAST_LAYOUT --> DICT
    OCR_ERR --> DICT
```

**Function Parameters:**
- `inference_manager` (Optional): An existing `SuryaInferenceManager` instance.
- `inference_backend` (Optional[str]): The backend method for the inference manager.
- `device`/`dtype`/`attention_implementation`: Accepted for compatibility but are now **no-ops**, as model devices are set server-side [marker/models.py:39-41]().

**Sources:** [marker/models.py:8-42]()

---

## Model Selection and Modes

Marker supports two primary conversion modes that utilize different models for layout detection:

| Mode | Layout Model Used | Device Preference |
|------|-------------------|-------------------|
| `balanced` | `LayoutPredictor` (VLM) | GPU [marker/builders/layout.py:26-31]() |
| `fast` | `FastLayoutPredictor` (rf-detr) | CPU/MPS [marker/builders/layout.py:26-31]() |

### Layout Selection Logic in LayoutBuilder

The `LayoutBuilder` determines which model to use based on the `mode` and `disable_ocr` settings [marker/builders/layout.py:87-90]().

Title: Layout Model Selection Logic
```mermaid
graph TD
    START["LayoutBuilder.get_layout_model()"]
    
    IS_FAST{"mode == 'fast' OR<br/>disable_ocr == True?"}
    
    USE_FAST["Return fast_layout_model<br/>(rf-detr/onnx)"]
    USE_VLM["Return layout_model<br/>(VLM)"]
    
    START --> IS_FAST
    IS_FAST -->|Yes| USE_FAST
    IS_FAST -->|No| USE_VLM
```

**Sources:** [marker/builders/layout.py:26-36](), [marker/builders/layout.py:87-93]()

---

## Model Lifecycle and Shutdown

Because the `inference_manager` may spawn background server processes, it is important to shut them down cleanly when the converter is no longer needed.

### The shutdown_models Function

The `shutdown_models` function takes the `model_dict` and stops the `inference_manager` if it exists in the dictionary [marker/models.py:64-69]().

```python
def shutdown_models(model_dict: dict) -> None:
    """Stop the shared inference server if this process spawned it."""
    manager = model_dict.get("inference_manager")
    if manager is not None:
        manager.stop()
```

**Sources:** [marker/models.py:64-69]()

---

## LLM-Based Processing

Marker also manages "models" via external LLM services (e.g., Gemini, OpenAI, Claude). These are used in specialized processors to refine complex blocks like equations and tables.

### LLM Processor Integration

Processors like `LLMEquationProcessor` and `LLMMathBlockProcessor` do not load local weights but instead use a `BaseLLMSimpleBlockProcessor` or `BaseLLMComplexBlockProcessor` to interface with configured LLM services [marker/processors/llm/llm_equation.py:10](), [marker/processors/llm/llm_mathblock.py:16]().

*   **Equation Processing**: `LLMEquationProcessor` uses a LaTeX-specific prompt to convert images of equations into KaTeX-compatible HTML [marker/processors/llm/llm_equation.py:26-71]().
*   **Math Block Correction**: `LLMMathBlockProcessor` handles blocks containing mixed text and inline math, ensuring proper `<math>` tag formatting [marker/processors/llm/llm_mathblock.py:37-77]().

**Sources:** [marker/processors/llm/llm_equation.py:10-144](), [marker/processors/llm/llm_mathblock.py:16-156]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/services/__init__.py](marker/services/__init__.py)
- [marker/services/claude.py](marker/services/claude.py)
- [marker/services/gemini.py](marker/services/gemini.py)
- [marker/services/ollama.py](marker/services/ollama.py)
- [marker/services/openai.py](marker/services/openai.py)

</details>



This page provides an overview of Marker's advanced capabilities that extend beyond basic document processing. The primary advanced feature is LLM integration for enhanced accuracy, along with specialized extraction modes, debugging tools, and benchmarking utilities.

**Related Pages:**
- [LLM Integration and Hybrid Mode](#6.1) — Overview of LLM integration architecture, the `--use_llm` flag, and the `BaseLLMProcessor` hierarchy.
- [LLM Processors](#6.2) — Detailed documentation of all LLM-enhanced processors for tables, forms, equations, and images.
- [LLM Service Providers](#6.3) — Documentation of the LLM service abstraction for Gemini, OpenAI, Claude, Ollama, and Azure.
- [Structured Data Extraction](#6.4) — Guide to using `ExtractionConverter` for schema-based data extraction and `TableConverter`.
- [Debugging and Diagnostics](#6.5) — Documentation of debugging features, the `--debug` flag, and `DebugProcessor`.
- [Benchmarking and Evaluation](#6.6) — Guide to the benchmarking system, TEDS scoring, and the `benchmarks/` directory.

## Overview of Advanced Features

Marker provides several advanced features that enhance document processing beyond the core pipeline:

| Feature Category | Description | Key Components |
|------------------|-------------|----------------|
| **LLM Integration** | AI-powered content enhancement and correction | `BaseLLMProcessor`, `BaseService`, specialized LLM processors |
| **Structured Extraction** | Schema-based data extraction from documents | `ExtractionConverter`, `TableConverter` |
| **Debugging Tools** | Visual diagnostics and troubleshooting | `DebugProcessor`, `--debug` flag |
| **Benchmarking** | Performance evaluation and quality metrics | `benchmarks/` scripts, TEDS scoring |

### Advanced Features Architecture

```mermaid
graph TB
    subgraph "Core Pipeline"
        CorePipeline["PdfConverter<br/>Default Processing"]
    end
    
    subgraph "LLM Enhancement"
        LLMFlag["use_llm: true"]
        LLMService["BaseService<br/>Gemini/OpenAI/Claude/Ollama"]
        LLMProcessors["LLM Processors<br/>LLMTableProcessor/LLMFormProcessor"]
    end
    
    subgraph "Specialized Modes"
        TableOnly["TableConverter<br/>Table-focused extraction"]
    end
    
    subgraph "Diagnostics"
        Debug["DebugProcessor<br/>--debug flag"]
        Benchmark["Benchmarking<br/>benchmarks/ directory"]
    end
    
    CorePipeline --> LLMFlag
    LLMFlag --> LLMService
    LLMService --> LLMProcessors
    
    CorePipeline --> TableOnly
    CorePipeline --> Debug
    CorePipeline --> Benchmark
```

**Sources:** [marker/converters/pdf.py:59-111](), [marker/processors/llm/__init__.py:37-207]()

## LLM Integration

Marker's LLM integration provides AI-powered enhancement of document processing through multiple service providers and specialized processors. The LLM system operates as an optional layer enabled with the `use_llm` configuration flag [marker/converters/pdf.py:71-74]().

### LLM System Components

**LLM Services and Processor Hierarchy**

```mermaid
graph TB
    subgraph "Service Layer"
        BaseService["BaseService<br/>retry_wait_time, max_retries"]
        GoogleGemini["GoogleGeminiService<br/>default_llm_service"]
        OpenAI["OpenAIService<br/>chat.completions.parse"]
        Claude["ClaudeService<br/>messages.parse"]
        Ollama["OllamaService<br/>/api/generate"]
    end
    
    subgraph "Processor Base Classes"
        BaseLLMProcessor["BaseLLMProcessor<br/>max_concurrency: 3"]
        BaseLLMSimple["BaseLLMSimpleBlockProcessor<br/>single block processing"]
        BaseLLMComplex["BaseLLMComplexBlockProcessor<br/>complex logic, ThreadPoolExecutor"]
    end
    
    subgraph "Specialized Processors"
        LLMTable["LLMTableProcessor<br/>table HTML correction"]
        LLMTableMerge["LLMTableMergeProcessor<br/>cross-page merging"]
        LLMForm["LLMFormProcessor<br/>form restructuring"]
        LLMImage["LLMImageDescriptionProcessor<br/>image captions"]
        LLMComplex["LLMComplexRegionProcessor<br/>markdown conversion"]
    end
    
    BaseService --> GoogleGemini
    BaseService --> OpenAI
    BaseService --> Claude
    BaseService --> Ollama
    
    BaseLLMProcessor --> BaseLLMSimple
    BaseLLMProcessor --> BaseLLMComplex
    
    BaseLLMComplex --> LLMTable
    BaseLLMComplex --> LLMTableMerge
    BaseLLMSimple --> LLMForm
    BaseLLMSimple --> LLMImage
    BaseLLMSimple --> LLMComplex
```

**Sources:** [marker/processors/llm/__init__.py:37-180](), [marker/converters/pdf.py:82-112](), [marker/services/__init__.py:12-20](), [marker/services/gemini.py:134-142](), [marker/services/openai.py:18-24](), [marker/services/claude.py:17-21](), [marker/services/ollama.py:15-20]()

### Enabling LLM Processing

LLM processing is enabled through the `PdfConverter` configuration. By default, it uses `GoogleGeminiService` [marker/converters/pdf.py:112]().

| Configuration | Type | Default | Description |
|---------------|------|---------|-------------|
| `use_llm` | `bool` | `False` | Enable LLM enhancement processors [marker/converters/pdf.py:71-74]() |
| `llm_service` | `str` | `None` | Override default LLM service class name [marker/converters/pdf.py:119]() |
| `default_llm_service` | `BaseService` | `GoogleGeminiService` | Default service class used if `use_llm` is true [marker/converters/pdf.py:112]() |

**LLM Integration in PdfConverter**

```mermaid
graph TD
    Init["PdfConverter.__init__()"] --> CheckLLM{"use_llm or<br/>llm_service param?"}
    CheckLLM -->|No| NoLLM["llm_service = None"]
    CheckLLM -->|Yes| SelectService{"llm_service<br/>param provided?"}
    
    SelectService -->|Yes| CustomService["strings_to_classes()<br/>resolve_dependencies()"]
    SelectService -->|No| DefaultService["default_llm_service<br/>= GoogleGeminiService"]
    
    CustomService --> InjectService["artifact_dict['llm_service']<br/>= llm_service"]
    DefaultService --> InjectService
    
    InjectService --> InitProcessors["initialize_processors()<br/>Pass llm_service to processors"]
    NoLLM --> InitProcessors
    
    InitProcessors --> ProcessorCheck["BaseLLMProcessor checks<br/>self.use_llm flag"]
```

**Sources:** [marker/converters/pdf.py:153-161](), [marker/processors/llm/__init__.py:60-67]()

### Available LLM Processors

Marker includes a suite of processors designed to fix specific structural issues using LLM vision capabilities:

- **Tables**: `LLMTableProcessor` uses HTML-based prompts to correct values and headers [marker/processors/llm/llm_table.py:43-88](). `LLMTableMergeProcessor` handles tables spanning multiple pages [marker/processors/llm/llm_table_merge.py:51-117]().
- **Forms**: `LLMFormProcessor` converts complex forms into standardized label-value tables [marker/processors/llm/llm_form.py:14-63]().
- **Handwriting**: `LLMHandwritingProcessor` performs OCR on handwritten regions [marker/processors/llm/llm_handwriting.py:13-34]().
- **Visuals**: `LLMImageDescriptionProcessor` generates textual captions for figures and pictures [marker/processors/llm/llm_image_description.py:18-41]().
- **Complex Regions**: `LLMComplexRegionProcessor` uses Markdown-based prompts to parse non-standard layouts [marker/processors/llm/llm_complex.py:14-52]().
- **Math**: `LLMEquationProcessor` and `LLMMathBlockProcessor` handle specialized mathematical content [marker/converters/pdf.py:103-105]().

For details, see [LLM Processors](#6.2).

## Structured Data Extraction

Marker provides specialized converters for extracting structured data:

| Component | Purpose |
|-----------|---------|
| `TableConverter` | A specialized version of `PdfConverter` that focuses exclusively on extracting `Table`, `Form`, and `TableOfContents` blocks. |
| `ExtractionConverter` | Orchestrates schema-based data extraction using LLMs and Pydantic models. |

For details, see [Structured Data Extraction](#6.4).

## Debugging and Diagnostics

Marker includes robust debugging tools to visualize the document layout and internal block structure.

- **`DebugProcessor`**: This processor is part of the default pipeline [marker/converters/pdf.py:110]() and handles the generation of debug artifacts when the `--debug` flag is active.
- **Output Formats**: Debug mode produces high-resolution layout images and JSON representations of the internal `Document` state, including normalized bounding boxes (0-1000 range) for LLM context [marker/processors/llm/__init__.py:82-105]().

For details, see [Debugging and Diagnostics](#6.5).

## Benchmarking and Evaluation

The system includes comprehensive benchmarking utilities to measure both performance and quality.

- **TEDS Scoring**: Used specifically for table extraction accuracy evaluation.
- **Throughput**: Measures pages-per-second (PPS) across different hardware configurations (CUDA vs. CPU/MPS).
- **LLM-based Scoring**: Uses models to compare generated markdown against ground truth for semantic similarity.

For details, see [Benchmarking and Evaluation](#6.6).

**Sources:** [marker/converters/pdf.py:82-111](), [marker/processors/llm/__init__.py:37-207](), [marker/services/__init__.py:12-55]()

---

# Page: LLM Integration and Hybrid Mode

# LLM Integration and Hybrid Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/__init__.py](marker/converters/__init__.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_meta.py](marker/processors/llm/llm_meta.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/scripts/convert_single.py](marker/scripts/convert_single.py)

</details>



## Purpose and Scope

This page documents Marker's optional LLM integration system, which enhances conversion accuracy by using Large Language Models alongside the core machine learning pipeline. The hybrid mode combines fast local ML models (Surya) with cloud-based or local LLMs to achieve higher accuracy on complex document elements.

For information about the base conversion pipeline without LLMs, see **Architecture Overview (Section 4)**. For details on individual LLM service providers, see **LLM Service Providers (Section 6.3)**. For comprehensive documentation of each specialized processor, see **LLM Processors (Section 6.2)**.

## Overview

Hybrid mode is activated via the `use_llm` configuration flag (exposed as `--use_llm` in the CLI) and augments standard processing with LLM-based corrections and enhancements. The system processes documents in two stages:

1.  **Base Processing**: Standard Surya ML models extract layout, text, and structure via builders like `LayoutBuilder`, `LineBuilder`, and `OcrBuilder`. [marker/converters/pdf.py:168-170]()
2.  **LLM Enhancement**: Selected blocks are sent to an LLM for correction and refinement. The `PdfConverter` includes a suite of LLM-enabled processors in its `default_processors` list. [marker/converters/pdf.py:97-107]()

The LLM pipeline achieves significantly higher accuracy on complex elements like tables, forms, handwriting, and mathematical expressions by leveraging the reasoning capabilities of multimodal LLMs.

**When to Use Hybrid Mode:**
*   Complex tables spanning multiple pages.
*   Forms with structured data extraction requirements.
*   Documents with handwritten content.
*   Scientific papers with inline mathematical expressions.
*   Documents where highest accuracy is required and processing speed is less critical.

**Trade-offs:**
*   Slower processing time depending on concurrency.
*   Requires API keys or local LLM setup.
*   Additional cost for cloud-based LLM services.
*   Network dependency for cloud services.

Sources: [marker/converters/pdf.py:71-74](), [marker/processors/llm/__init__.py:50-53]()

## Architecture Integration

### High-Level Pipeline Position

The diagram below shows how the LLM processors sit at the end of the document processing lifecycle, but before final rendering.

Title: Marker LLM Integration Pipeline
```mermaid
graph TB
    subgraph "Standard Pipeline"
        INPUT["Document Input"]
        PROVIDER["provider_from_filepath"]
        BUILDER["DocumentBuilder<br/>(LayoutBuilder, LineBuilder, etc.)"]
        DOC["Document Object<br/>(Structured Blocks)"]
    end
    
    subgraph "Processor Stage"
        STD_PROC["Standard Processors<br/>(BlockquoteProcessor, TextProcessor, etc.)"]
        LLM_PROC["LLM Processors<br/>(if use_llm=true)"]
    end
    
    subgraph "LLM Service Layer"
        LLM_SVC["BaseService Implementation<br/>(GoogleGeminiService, OpenAIService, etc.)"]
    end
    
    RENDERER["Renderer<br/>(MarkdownRenderer, JSONRenderer)"]
    OUTPUT["Output Files"]
    
    INPUT --> PROVIDER
    PROVIDER --> BUILDER
    BUILDER --> DOC
    DOC --> STD_PROC
    STD_PROC --> LLM_PROC
    LLM_PROC -.->|API calls| LLM_SVC
    LLM_PROC --> RENDERER
    RENDERER --> OUTPUT
```
Sources: [marker/converters/pdf.py:82-111](), [marker/processors/llm/__init__.py:37-40](), [marker/converters/pdf.py:16-21]()

### LLM Service Initialization and Injection

The LLM service is initialized once during `PdfConverter` setup and injected into all processors via the `artifact_dict` pattern.

Title: LLM Service Dependency Injection
```mermaid
graph LR
    subgraph "PdfConverter.__init__"
        INIT["__init__"]
        CONFIG["use_llm config check"]
        SVC_INIT["resolve_dependencies(llm_service)"]
        INJECT["artifact_dict['llm_service'] = llm_service"]
    end
    
    subgraph "Processor Execution"
        PROC_INIT["BaseLLMProcessor.__init__"]
        CHECK{"use_llm<br/>enabled?"}
        SKIP["Skip processing"]
        EXEC["Execute LLM calls"]
    end
    
    INIT --> CONFIG
    CONFIG --> SVC_INIT
    SVC_INIT --> INJECT
    INJECT --> PROC_INIT
    PROC_INIT --> CHECK
    CHECK -->|false| SKIP
    CHECK -->|true| EXEC
```

In `PdfConverter.__init__`, if `use_llm` is true, the converter resolves the `llm_service` dependency and stores it in `self.artifact_dict["llm_service"]`. [marker/converters/pdf.py:156-161](). When processors are initialized via `initialize_processors`, they receive this `artifact_dict` via the `resolve_dependencies` helper. [marker/converters/__init__.py:24-41]().

Sources: [marker/converters/pdf.py:153-161](), [marker/processors/llm/__init__.py:60-68](), [marker/converters/__init__.py:43-63]()

## LLM Processor Hierarchy

The LLM integration uses a specialized hierarchy of processor classes to handle different types of LLM interactions.

### BaseLLMProcessor
The root base class at [marker/processors/llm/__init__.py:37-130]() provides shared utilities for all LLM-based processors.

**Key Parameters:**
*   `max_concurrency`: Maximum number of concurrent requests (default: 3). [marker/processors/llm/__init__.py:42-45]()
*   `image_expansion_ratio`: Ratio to expand the image crop by (default: 0.01). [marker/processors/llm/__init__.py:46-49]()
*   `use_llm`: Master toggle for the processor. [marker/processors/llm/__init__.py:50-53]()

**Key Methods:**
*   `extract_image()`: Uses `Block.get_image` to crop the high-resolution region of the document for the LLM. [marker/processors/llm/__init__.py:69-80]()
*   `normalize_block_json()`: Converts a block to a normalized JSON/HTML representation for inclusion in LLM prompts. [marker/processors/llm/__init__.py:82-105]()
*   `handle_rewrites()`: Updates block content (like `block.html`) based on LLM responses. [marker/processors/llm/__init__.py:110-129]()

### BaseLLMComplexBlockProcessor
Used for processors that require custom orchestration logic, such as multi-step rewriting or cross-page analysis. It implements its own `__call__` and `rewrite_blocks` logic using a `ThreadPoolExecutor`. [marker/processors/llm/__init__.py:132-176]()

**Examples:**
*   `LLMTableProcessor`: Corrects table structure using batching and rotation handling. [marker/processors/llm/llm_table.py:18-88]()
*   `LLMTableMergeProcessor`: Analyzes tables on successive pages to decide if they should be joined vertically or horizontally. [marker/processors/llm/llm_table_merge.py:19-50]()
*   `LLMMathBlockProcessor`: Handles complex inline and block mathematical expressions. [marker/converters/pdf.py:105]()

### BaseLLMSimpleBlockProcessor
Designed for straightforward block-to-prompt transformations. It defines a contract where the processor specifies `block_prompts()` and `rewrite_block()`. [marker/processors/llm/__init__.py:177-207]()

**Examples:**
*   `LLMFormProcessor`: Form formatting, converting labels/values into HTML tables. [marker/processors/llm/llm_form.py:12-63]()
*   `LLMImageDescriptionProcessor`: Alt-text generation for pictures and diagrams. [marker/processors/llm/llm_image_description.py:11-41]()
*   `LLMComplexRegionProcessor`: Markdown conversion for regions containing mixed content types. [marker/processors/llm/llm_complex.py:12-52]()
*   `LLMHandwritingProcessor`: OCR and markdown generation for handwritten text blocks. [marker/processors/llm/llm_handwriting.py:11-34]()

Sources: [marker/processors/llm/__init__.py:132-207]()

## Parallel Execution and LLMSimpleBlockMetaProcessor

To optimize performance and reduce total latency, Marker uses a `LLMSimpleBlockMetaProcessor` to batch and parallelize requests from multiple simple processors.

### Initialization Pattern
In `BaseConverter.initialize_processors`, the system identifies all `BaseLLMSimpleBlockProcessor` instances and wraps them into a single `LLMSimpleBlockMetaProcessor`. [marker/converters/__init__.py:48-62](). This ensures that prompts for equations, forms, and handwriting are all gathered and sent to the LLM service in parallel rather than sequentially.

### Meta-Processor Logic
1.  **Gathering**: It iterates through its list of simple processors and calls `block_prompts(document)` on each to collect all pending LLM tasks. [marker/processors/llm/llm_meta.py:39-41]()
2.  **Dispatch**: It submits all prompts to a `ThreadPoolExecutor` using `self.get_response`. [marker/processors/llm/llm_meta.py:44-50]()
3.  **Finalization**: As results return, it maps them back to the original processor which then executes its specific `rewrite_block` logic to update the `Document`. [marker/processors/llm/llm_meta.py:51-63]()

Sources: [marker/converters/__init__.py:43-63](), [marker/processors/llm/llm_meta.py:14-74]()

## Data Flow and Artifact Injection

The `artifact_dict` is the central mechanism for passing model weights and the `llm_service` to processors.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Converter** | Initializes Service | `PdfConverter.__init__` [marker/converters/pdf.py:156-161]() |
| **Artifact Dict** | Transport Layer | `self.artifact_dict["llm_service"]` [marker/converters/pdf.py:160]() |
| **Processor** | Consumes Service | `BaseLLMProcessor.__init__` [marker/processors/llm/__init__.py:60-68]() |

### Parallel Execution Pattern
Both `BaseLLMComplexBlockProcessor` and the meta-processors for simple blocks use `ThreadPoolExecutor` to handle the high latency of LLM API calls.

```python
# From BaseLLMComplexBlockProcessor.rewrite_blocks
with ThreadPoolExecutor(max_workers=self.max_concurrency) as executor:
    for future in as_completed(
        [
            executor.submit(self.process_rewriting, document, page, block)
            for page in document.pages
            for block in page.contained_blocks(document, self.block_types)
        ]
    ):
        future.result() # Raise exceptions if any occurred
```
Sources: [marker/processors/llm/__init__.py:163-171]()

## CLI Integration

Hybrid mode is accessible via the CLI tools by passing the `--use_llm` flag. This flag is parsed by `ConfigParser` and passed into the converter constructor. [marker/scripts/convert_single.py:31-37]()

Sources: [marker/scripts/convert_single.py:22-44]()

---
Sources:
- [marker/converters/pdf.py:59-170]()
- [marker/processors/llm/__init__.py:1-207]()
- [marker/converters/__init__.py:12-63]()
- [marker/processors/llm/llm_meta.py:14-74]()
- [marker/processors/llm/llm_table.py:18-163]()
- [marker/processors/llm/llm_table_merge.py:19-181]()
- [marker/processors/llm/llm_form.py:12-123]()
- [marker/scripts/convert_single.py:22-44]()

---

# Page: LLM Processors

# LLM Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/document.py](marker/builders/document.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_equation.py](marker/processors/llm/llm_equation.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_mathblock.py](marker/processors/llm/llm_mathblock.py)
- [marker/processors/llm/llm_page_correction.py](marker/processors/llm/llm_page_correction.py)
- [marker/processors/llm/llm_sectionheader.py](marker/processors/llm/llm_sectionheader.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/processors/marginalia.py](marker/processors/marginalia.py)
- [tests/converters/test_modes.py](tests/converters/test_modes.py)
- [tests/processors/test_llm_processors.py](tests/processors/test_llm_processors.py)
- [tests/processors/test_table_merge.py](tests/processors/test_table_merge.py)
- [tests/processors/test_table_processor.py](tests/processors/test_table_processor.py)

</details>



This page documents the specialized processors that leverage Large Language Models (LLMs) to enhance document conversion quality. These processors use vision-capable LLMs to correct OCR errors, reformat tables, extract form data, generate image descriptions, and handle complex layouts that traditional rule-based processors cannot reliably handle.

For an overview of the LLM integration architecture and execution strategy, see [LLM Integration and Hybrid Mode](6.1). For information about configuring LLM service providers (Google Gemini, OpenAI, Claude, etc.), see [LLM Service Providers](6.3).

## Overview

LLM processors are optional enhancement processors that operate on specific block types after standard processing is complete. They are enabled via the `use_llm` configuration flag and execute in parallel using a `ThreadPoolExecutor` for concurrent API calls.

**Key Characteristics:**
- **Vision-capable**: Process both text and images from document blocks using high-resolution crops.
- **Selective**: Only process specific block types where LLMs add value (e.g., Tables, Equations, Forms).
- **Parallel execution**: Multiple concurrent requests via threading, managed by `max_concurrency`.
- **Error-tracked**: Failures recorded in block metadata (`llm_error_count`) to prevent total pipeline failure.
- **Prompt-driven**: Each processor uses specialized prompts tailored for its specific task.

Sources: [marker/processors/llm/__init__.py:37-53](), [marker/converters/pdf.py:70-103]()

## Base Class Hierarchy

The LLM processor system is built on a hierarchical structure that separates simple prompt-response patterns from complex stateful logic.

### Processor Inheritance Map
```mermaid
graph TB
    BP["BaseProcessor"]
    BLLM["BaseLLMProcessor"]
    BLLMC["BaseLLMComplexBlockProcessor"]
    BLLMS["BaseLLMSimpleBlockProcessor"]
    
    BP --> BLLM
    BLLM --> BLLMC
    BLLM --> BLLMS
    
    BLLMC --> PT["LLMTableProcessor"]
    BLLMC --> PM["LLMTableMergeProcessor"]
    BLLMC --> PMB["LLMMathBlockProcessor"]
    BLLMC --> PPC["LLMPageCorrectionProcessor"]
    BLLMC --> PSH["LLMSectionHeaderProcessor"]
    
    BLLMS --> PF["LLMFormProcessor"]
    BLLMS --> PE["LLMEquationProcessor"]
    BLLMS --> PI["LLMImageDescriptionProcessor"]
    BLLMS --> PC["LLMComplexRegionProcessor"]
    BLLMS --> PH["LLMHandwritingProcessor"]
```

Sources: [marker/processors/llm/__init__.py:37-207](), [marker/processors/llm/llm_table.py:18-18](), [marker/processors/llm/llm_equation.py:10-10](), [marker/processors/llm/llm_mathblock.py:16-16]()

### Base Classes
- **BaseLLMProcessor**: The root class providing utility methods like `extract_image` (crops high-res images of blocks [marker/processors/llm/__init__.py:69-80]()) and `normalize_block_json` (standardizes block data for prompts [marker/processors/llm/__init__.py:82-105]()).
- **BaseLLMComplexBlockProcessor**: For processors requiring custom orchestration or multi-block logic. They override `rewrite_blocks` and manage their own threading [marker/processors/llm/__init__.py:132-174]().
- **BaseLLMSimpleBlockProcessor**: For "one block, one prompt" patterns. These are typically managed by `LLMSimpleBlockMetaProcessor` for batching [marker/processors/llm/__init__.py:177-207]().

---

## Individual LLM Processors

### LLMTableProcessor
Corrects table HTML using LLM vision to fix OCR errors and align columns.
- **Block Types**: `BlockTypes.Table`, `BlockTypes.TableOfContents` [marker/processors/llm/llm_table.py:19-22]().
- **Chunking**: Splits tables into batches (default `max_rows_per_batch=60`) to maintain accuracy [marker/processors/llm/llm_table.py:23-26]().
- **Rotation**: Detects rotated cells and automatically rotates the image crop (90/270 degrees) before inference [marker/processors/llm/llm_table.py:90-116]().
- **Prompt**: Focuses on faithful reproduction, handling inline math with `<math>` tags, and describing images within cells [marker/processors/llm/llm_table.py:43-88]().

### LLMTableMergeProcessor
Determines if tables on successive pages or adjacent regions should be merged.
- **Logic**: Analyzes "table runs" and uses the LLM to decide on `bottom` or `right` merges [marker/processors/llm/llm_table_merge.py:51-70]().
- **Thresholds**: Uses `table_height_threshold` (0.6) and distance thresholds to filter candidates before calling the LLM [marker/processors/llm/llm_table_merge.py:24-42]().

### LLMFormProcessor
Converts layout-based text into structured HTML tables with label-value pairs.
- **Strategy**: Specifically requests labels on the left and values on the right [marker/processors/llm/llm_form.py:14-24]().
- **Constraint**: Skips processing if the block has no `TableCell` children or existing HTML [marker/processors/llm/llm_form.py:70-73]().

### LLMEquationProcessor
Converts equation images into KaTeX-compatible LaTeX.
- **Threshold**: Skips blocks smaller than `min_equation_height` (0.06) unless `redo_inline_math` is True [marker/processors/llm/llm_equation.py:12-25]().
- **Output**: Enforces `<math display="block">` for block equations [marker/processors/llm/llm_equation.py:30-41]().

### LLMMathBlockProcessor
A complex processor that scans text blocks (Captions, Footnotes, SectionHeaders) for embedded math.
- **Heuristic**: If >40% of blocks on a page are math-related, it processes all text blocks on that page [marker/processors/llm/llm_mathblock.py:24-27]().
- **Reference Protection**: Explicitly instructed to preserve `<a href='#...'>` tags for document integrity [marker/processors/llm/llm_mathblock.py:56]().

### LLMImageDescriptionProcessor
Generates text descriptions for `Picture`, `Figure`, and `Diagram` blocks.
- **Trigger**: Only runs if `extract_images` is `False` [marker/processors/llm/llm_image_description.py:45-47]().
- **Context**: Includes raw OCR text from the image area in the prompt [marker/processors/llm/llm_image_description.py:53-55]().

### LLMComplexRegionProcessor
Handles mixed-content regions that failed standard segmentation.
- **Strategy**: Requests a full Markdown representation and renders it to HTML using `markdown2` [marker/processors/llm/llm_complex.py:14-16, 90]().

### LLMSectionHeaderProcessor
Global document processor that levels section header hierarchies (h1-h6).
- **Global Analysis**: Gathers all `SectionHeader` blocks across the document to ensure consistent leveling [marker/processors/llm/llm_sectionheader.py:147-152]().

---

## Data Flow and Code Entity Mapping

The following diagram maps the data flow from the `Document` structure through the LLM processing logic.

### Block to LLM Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        PR["System Prompt<br/>(e.g. form_rewriting_prompt)"]
        IMG["High-Res Image Crop"]
    end

    subgraph "Code Entity Space"
        DOC["Document [marker/schema/document.py]"]
        B["Block [marker/schema/blocks.py]"]
        SRV["BaseService [marker/services/base.py]"]
        SCHEMA["Pydantic Schema [marker/processors/llm/llm_form.py]"]
    end

    DOC --> B
    B -->|"extract_image()"| IMG
    B -->|"normalize_block_json()"| PR
    PR --> SRV
    IMG --> SRV
    SRV -->|"JSON Response"| SCHEMA
    SCHEMA -->|"Update block.html"| B
```

Sources: [marker/processors/llm/__init__.py:69-105](), [marker/processors/llm/llm_form.py:78-93](), [marker/processors/llm/llm_equation.py:92-110]()

## Rewrite Strategies and Validation

Processors implement specific validation logic to ensure LLM output quality before updating the `Document`.

| Processor | Validation / Rewrite Strategy | Code Reference |
|-----------|-------------------------------|----------------|
| **LLMTableProcessor** | Iterative rewriting (up to 2 times) based on LLM `score`. | [marker/processors/llm/llm_table.py:35-38, 230-239]() |
| **LLMEquationProcessor**| Validates balanced `<math>` tags and minimum length ratio (0.3). | [marker/processors/llm/llm_equation.py:127-133]() |
| **LLMFormProcessor** | Ensures `corrected_html` is at least 33% of original length. | [marker/processors/llm/llm_form.py:112-114]() |
| **LLMComplexRegionProcessor** | Converts Markdown to HTML using `markdown2.markdown`. | [marker/processors/llm/llm_complex.py:88-90]() |
| **LLMPageCorrectionProcessor** | Supports `reorder_first` signal for multi-step layout correction. | [marker/processors/llm/llm_page_correction.py:169-175]() |

Sources: [marker/processors/llm/llm_table.py:230-239](), [marker/processors/llm/llm_equation.py:127-133](), [marker/processors/llm/llm_form.py:112-114](), [marker/processors/llm/llm_complex.py:88-90]()

---

# Page: LLM Service Providers

# LLM Service Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/services/__init__.py](marker/services/__init__.py)
- [marker/services/azure_openai.py](marker/services/azure_openai.py)
- [marker/services/claude.py](marker/services/claude.py)
- [marker/services/gemini.py](marker/services/gemini.py)
- [marker/services/ollama.py](marker/services/ollama.py)
- [marker/services/openai.py](marker/services/openai.py)
- [marker/services/openrouter.py](marker/services/openrouter.py)
- [marker/services/vertex.py](marker/services/vertex.py)
- [tests/services/test_service_init.py](tests/services/test_service_init.py)

</details>



## Purpose and Scope

This document describes the LLM service abstraction layer that provides a unified interface for interacting with multiple Large Language Model (LLM) providers. The service layer handles API communication, retry logic, error handling, image processing, and token tracking for different LLM backends.

For information about how these services are used by processors in the document pipeline, see [LLM Processors](6.2). For the overall LLM integration architecture, see [LLM Integration and Hybrid Mode](6.1).

---

## Service Architecture Overview

Marker implements a plugin-style architecture for LLM providers, with all services inheriting from a common `BaseService` class that defines the interface and shared functionality.

### Service Class Hierarchy

```mermaid
graph TB
    BaseService["BaseService<br/>(marker/services/__init__.py)"]
    
    BaseGeminiService["BaseGeminiService<br/>(marker/services/gemini.py)"]
    GoogleGeminiService["GoogleGeminiService<br/>(marker/services/gemini.py)"]
    GoogleVertexService["GoogleVertexService<br/>(marker/services/vertex.py)"]
    
    OpenAIService["OpenAIService<br/>(marker/services/openai.py)"]
    AzureOpenAIService["AzureOpenAIService<br/>(marker/services/azure_openai.py)"]
    OpenRouterService["OpenRouterService<br/>(marker/services/openrouter.py)"]
    
    ClaudeService["ClaudeService<br/>(marker/services/claude.py)"]
    OllamaService["OllamaService<br/>(marker/services/ollama.py)"]
    
    BaseService --> BaseGeminiService
    BaseGeminiService --> GoogleGeminiService
    BaseGeminiService --> GoogleVertexService
    
    BaseService --> OpenAIService
    OpenAIService --> AzureOpenAIService
    BaseService --> OpenRouterService
    
    BaseService --> ClaudeService
    BaseService --> OllamaService
```

**Sources:** [marker/services/__init__.py:12-56](), [marker/services/gemini.py:20-142](), [marker/services/openai.py:18-132](), [marker/services/claude.py:17-117](), [marker/services/ollama.py:15-72](), [marker/services/vertex.py:8-34](), [marker/services/azure_openai.py:17-118](), [marker/services/openrouter.py:19-145]()

### Common Service Interface

All services implement the following interface defined by `BaseService`:

| Method | Purpose |
|--------|---------|
| `__call__(prompt, image, block, response_schema, max_retries, timeout)` | Execute LLM inference with structured output |
| `process_images(images)` | Convert PIL images to service-specific format |
| `format_image_for_llm(image)` | Normalize single/multiple images for processing |
| `img_to_base64(img, format)` | Encode PIL image to base64 string |

**Sources:** [marker/services/__init__.py:12-56]()

---

## Base Service Implementation

### Configuration Parameters

The `BaseService` class defines common configuration parameters that all services inherit via the `assign_config` and `verify_config_keys` utilities called in `__init__`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `timeout` | int | 30 | Request timeout in seconds |
| `max_retries` | int | 2 | Maximum number of retry attempts |
| `retry_wait_time` | int | 3 | Base wait time between retries (seconds) |
| `max_output_tokens` | int | None | Maximum tokens to generate |

**Sources:** [marker/services/__init__.py:13-20](), [marker/services/__init__.py:40-44]()

### Call Signature

All services implement the `__call__` method with this signature:

```python
def __call__(
    self,
    prompt: str,                              # Text instruction for the LLM
    image: PIL.Image.Image | List[PIL.Image.Image] | None,  # Optional image(s)
    block: Block | None,                       # Block to track token usage
    response_schema: type[BaseModel],          # Pydantic schema for structured output
    max_retries: int | None = None,           # Override default retries
    timeout: int | None = None,               # Override default timeout
)
```

The method returns a dictionary parsed from the LLM's JSON response, conforming to the provided `response_schema`.

**Sources:** [marker/services/__init__.py:46-55]()

### Image Processing Flow

```mermaid
graph LR
    Input["PIL.Image or<br/>List[PIL.Image]"]
    Normalize["format_image_for_llm()<br/>(marker/services/__init__.py)"]
    Process["process_images()<br/>Service-specific<br/>encoding"]
    Output["Service-specific<br/>format"]
    
    Input --> Normalize
    Normalize --> Process
    Process --> Output
```

**Sources:** [marker/services/__init__.py:30-38]()

---

## Google Gemini and Vertex Services

### Architecture

The Gemini implementation uses a shared base for core logic:

- `BaseGeminiService`: Common logic for image conversion (WEBP), retries, and `__call__` orchestration [marker/services/gemini.py:20-131]().
- `GoogleGeminiService`: Implementation for Google AI Studio using API keys [marker/services/gemini.py:134-142]().
- `GoogleVertexService`: Implementation for Google Cloud Vertex AI using project IDs and locations [marker/services/vertex.py:8-34]().

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gemini_api_key` | str | None | Google API key for AI Studio |
| `vertex_project_id` | str | None | Google Cloud Project ID for Vertex |
| `vertex_location` | str | "us-central1" | GCP region for Vertex |
| `gemini_model_name` | str | "gemini-3.5-flash" | Model identifier |
| `thinking_budget` | int | None | Optional reasoning token budget |
| `vertex_dedicated` | bool | False | Use dedicated Vertex AI instance |

**Sources:** [marker/services/gemini.py:20-26](), [marker/services/gemini.py:134-135](), [marker/services/vertex.py:8-22]()

### Image Processing

Gemini uses WEBP format for images. `BaseGeminiService` implements `img_to_bytes` [marker/services/gemini.py:28-31]() to prepare data for the SDK:

```python
def process_images(self, images):
    image_parts = [
        types.Part.from_bytes(data=self.img_to_bytes(img), mime_type="image/webp")
        for img in images
    ]
    return image_parts
```

**Sources:** [marker/services/gemini.py:36-41]()

### Error Handling and Retries

`BaseGeminiService` implements a retry loop that handles specific `APIError` codes (429, 443, 503) and `JSONDecodeError` [marker/services/gemini.py:94-125](). On JSON errors, it attempts to increase the `temperature` to 0.2 to encourage a valid response [marker/services/gemini.py:113]().

**Sources:** [marker/services/gemini.py:63-131]()

---

## OpenAI, Azure OpenAI, and OpenRouter Services

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `openai_api_key` | str | None | OpenAI API key |
| `openai_base_url` | str | "https://api.openai.com/v1" | API endpoint |
| `openai_model` | str | "gpt-5-mini" | Model identifier |
| `azure_endpoint` | str | None | Azure OpenAI endpoint URL |
| `azure_api_key` | str | None | Azure OpenAI API key |
| `azure_api_version` | str | None | Azure API version string |
| `deployment_name` | str | None | Azure model deployment name |
| `openrouter_api_key` | str | None | OpenRouter API key |
| `openrouter_model` | str | "google/gemini-3.5-flash" | OpenRouter model ID |

**Sources:** [marker/services/openai.py:18-31](), [marker/services/azure_openai.py:17-27](), [marker/services/openrouter.py:27-43]()

### Implementation Details

`OpenAIService` uses the OpenAI SDK's `chat.completions.parse` method to ensure structured outputs match the `response_schema` [marker/services/openai.py:93-102](). `AzureOpenAIService` follows an identical implementation pattern, using the `AzureOpenAI` client [marker/services/azure_openai.py:75-84]().

`OpenRouterService` mirrors the OpenAI service but defaults to `google/gemini-3.5-flash` and routes through `openrouter.ai` [marker/services/openrouter.py:19-25](). It allows non-zero-data-retention (ZDR) providers via `openrouter_allow_data_collection` [marker/services/openrouter.py:39-43]().

**Sources:** [marker/services/openai.py:130-132](), [marker/services/azure_openai.py:112-118](), [marker/services/openrouter.py:86-114]()

---

## Claude Service

### Structured Output

`ClaudeService` utilizes the Anthropic SDK's `messages.parse` method to enforce the `response_schema` [marker/services/claude.py:77-83](). This removes the need for manual JSON repair or instruction injection.

```python
# marker/services/claude.py:77-83
response = client.messages.parse(
    model=self.claude_model_name,
    max_tokens=self.max_claude_tokens,
    messages=messages,
    output_format=response_schema,
    timeout=timeout,
)
```

**Sources:** [marker/services/claude.py:77-83]()

### Image Processing

Claude encodes images as base64 in a specific message structure using the `media_type` "image/webp" [marker/services/claude.py:26-37]().

---

## Ollama Service

`OllamaService` provides local inference via a `requests`-based implementation targeting the `/api/generate` endpoint [marker/services/ollama.py:34-57]().

### Structured Output

Ollama uses the `format` parameter in the request payload, derived from the Pydantic `response_schema`, to enforce JSON structure [marker/services/ollama.py:37-52]():

```python
# marker/services/ollama.py:46-52
payload = {
    "model": self.ollama_model,
    "prompt": prompt,
    "stream": False,
    "format": format_schema,
    "images": image_bytes,
}
```

**Sources:** [marker/services/ollama.py:46-55]()

---

## Summary Comparison

### Service Selection and Initialization

The system validates that required keys are present during instantiation via `verify_config_keys` [marker/services/__init__.py:44](). For example, trying to use an LLM without keys raises an `AssertionError` [tests/services/test_service_init.py:18-20]().

```mermaid
graph TD
    Config["Config Dictionary"]
    Converter["PdfConverter<br/>(marker/converters/pdf.py)"]
    ServiceInit["Service Instance Created"]
    Verify["verify_config_keys()<br/>(marker/util.py)"]
    
    Config --> Converter
    Converter --> ServiceInit
    ServiceInit --> Verify
    Verify -->|Missing Key| Fail["AssertionError"]
    Verify -->|Valid| Success["Service Ready"]
```

**Sources:** [tests/services/test_service_init.py:18-20](), [marker/services/__init__.py:40-44]()

### Image Encoding Strategies

| Service | Format | Encoding Method | Notes |
|---------|--------|-----------------|-------|
| Google Gemini | WEBP | `types.Part.from_bytes()` | Uses Google GenAI SDK's Part abstraction |
| OpenAI | WEBP/PNG | Base64 data URL | Configurable via `openai_image_format` |
| Azure OpenAI | WEBP | Base64 data URL | Fixed to WEBP in implementation |
| Claude | WEBP | Base64 in message | Anthropic message format |
| Ollama | Default | Base64 list | Simple array of base64 strings |
| OpenRouter | WEBP/PNG | Base64 data URL | Configurable via `openrouter_image_format` |

**Sources:** [marker/services/gemini.py:36-41](), [marker/services/openai.py:33-59](), [marker/services/azure_openai.py:29-41](), [marker/services/claude.py:26-37](), [marker/services/ollama.py:21-23](), [marker/services/openrouter.py:56-69]()

### Token Usage Tracking

| Service | Token Count Source | Metadata Update |
|---------|-------------------|-----------------|
| Google Gemini | `responses.usage_metadata.total_token_count` | `block.update_metadata` |
| OpenAI | `response.usage.total_tokens` | `block.update_metadata` |
| Azure OpenAI | `response.usage.total_tokens` | `block.update_metadata` |
| Ollama | `prompt_eval_count + eval_count` | `block.update_metadata` |
| Claude | `input_tokens + output_tokens` | `block.update_metadata` |
| OpenRouter | `response.usage.total_tokens` | `block.update_metadata` |

**Sources:** [marker/services/gemini.py:88-92](), [marker/services/openai.py:104-108](), [marker/services/azure_openai.py:86-90](), [marker/services/ollama.py:59-64](), [marker/services/claude.py:84-89](), [marker/services/openrouter.py:116-122]()

---

# Page: Structured Data Extraction

# Structured Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/table.py](marker/converters/table.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)

</details>



Structured Data Extraction is Marker's advanced capability for converting documents into structured data formats based on user-defined schemas. This system leverages Large Language Models (LLMs) to analyze document content and extract information according to JSON schemas or Pydantic models, enabling precise data extraction from complex documents.

For information about general document processing without schema-based extraction, see [Converters](5.1). For LLM integration details, see [LLM Integration and Hybrid Mode](6.1).

## Overview

The structured data extraction system operates as a specialized processing pipeline that extends Marker's core document processing capabilities. Unlike standard conversion that produces markdown or HTML, structured extraction uses schema-guided analysis to produce precisely formatted JSON data.

The extraction process consists of two phases: page-level analysis where individual pages are examined for schema-relevant content, and document-level synthesis where page analyses are combined into final structured output.

**Extraction Pipeline Flow**
```mermaid
graph TD
    Input["Document Input"] --> EC["ExtractionConverter"]
    EC --> MD["Markdown Generation"]
    MD --> PS["Page Splitting"]
    PS --> PE["PageExtractor"]
    PE --> LLM1["LLM Service<br/>Page Analysis"]
    LLM1 --> DE["DocumentExtractor"]
    DE --> LLM2["LLM Service<br/>Document Synthesis"]
    LLM2 --> ER["ExtractionRenderer"]
    ER --> Output["ExtractionOutput"]

    Schema["JSON Schema"] --> PE
    Schema --> DE
    
    subgraph "Page Processing"
        PE["PageExtractor"]
        LLM1["llm_service"]
    end
    
    subgraph "Document Synthesis"
        DE["DocumentExtractor"]
        LLM2["llm_service"]
    end
```

Sources: [marker/converters/extraction.py:21-76](), [marker/extractors/page.py:20-164](), [marker/extractors/document.py:18-147]()

## Core Components

### ExtractionConverter

The `ExtractionConverter` orchestrates the entire extraction pipeline, extending the standard `PdfConverter` [marker/converters/extraction.py:21]() with schema-based processing capabilities.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ExtractionConverter` | Main orchestrator | `build_document()`, `__call__()` |
| `PageExtractor` | Page-level analysis | `chunk_page_markdown()`, `inference_single_chunk()` |
| `DocumentExtractor` | Document synthesis | `assemble_document_notes()` |
| `ExtractionRenderer` | Output formatting | `__call__()` |

The converter handles document processing, page splitting using a regex pattern [marker/converters/extraction.py:22](), and coordination between page-level and document-level extractors. It ensures `paginate_output` is enabled and markdown format is used as the intermediate representation [marker/converters/extraction.py:45-48]().

Sources: [marker/converters/extraction.py:21-76]()

### TableConverter

For data specifically locked in tables and forms, `TableConverter` provides a focused extraction path. It inherits from `PdfConverter` [marker/converters/table.py:17]() but overrides the `build_document` method to filter for specific block types: `Table`, `Form`, and `TableOfContents` [marker/converters/table.py:25-29](). It utilizes a specialized processor list including `LLMTableProcessor`, `LLMTableMergeProcessor`, and `LLMFormProcessor` [marker/converters/table.py:18-24]().

Unlike the standard pipeline, `TableConverter` disables OCR in the `DocumentBuilder` [marker/converters/table.py:40]() and forces the `LayoutBuilder` to provide table blocks from the layout pass [marker/converters/table.py:36]().

Sources: [marker/converters/table.py:17-61]()

### Specialized LLM Processors

Structured extraction often relies on these block-specific LLM processors to clean and structure data before final extraction:

*   **LLMTableProcessor**: Rewrites tables into faithful HTML representations. It handles large tables by chunking them based on `max_rows_per_batch` [marker/processors/llm/llm_table.py:23-26]() and can detect/correct image rotation [marker/processors/llm/llm_table.py:90-115]().
*   **LLMTableMergeProcessor**: Decides if tables spanning successive pages should be merged vertically or horizontally [marker/processors/llm/llm_table_merge.py:55-62]().
*   **LLMFormProcessor**: Formats form data into HTML tables with labels on the left and values on the right [marker/processors/llm/llm_form.py:14-17]().
*   **LLMImageDescriptionProcessor**: Generates text descriptions for `Picture`, `Figure`, and `Diagram` blocks [marker/processors/llm/llm_image_description.py:11-16]().
*   **LLMComplexRegionProcessor**: Converts complex regions (like mixed text/table areas) into structured Markdown [marker/processors/llm/llm_complex.py:12-16]().

Sources: [marker/processors/llm/llm_table.py:18-38](), [marker/processors/llm/llm_table_merge.py:19-50](), [marker/processors/llm/llm_form.py:12-13](), [marker/processors/llm/llm_image_description.py:11-17](), [marker/processors/llm/llm_complex.py:12-13]()

### BaseExtractor Architecture

All extraction components inherit from `BaseExtractor`, which provides common functionality for LLM-based extraction, including concurrency management [marker/extractors/__init__.py:17]() and image extraction utilities [marker/extractors/__init__.py:30-41]().

**Extractor Class Hierarchy**
```mermaid
graph TD
    BaseExtractor["BaseExtractor<br/>llm_service: BaseService<br/>max_concurrency: int<br/>disable_tqdm: bool"]
    
    PageExtractor["PageExtractor<br/>page_schema: str<br/>extraction_page_chunk_size: int<br/>page_extraction_prompt: str"]
    
    DocumentExtractor["DocumentExtractor<br/>page_schema: str<br/>page_extraction_prompt: str"]
    
    BaseExtractor --> PageExtractor
    BaseExtractor --> DocumentExtractor
    
    PageExtractor --> PE_Methods["chunk_page_markdown()<br/>inference_single_chunk()<br/>__call__()"]
    DocumentExtractor --> DE_Methods["assemble_document_notes()<br/>__call__()"]
```

Sources: [marker/extractors/__init__.py:12-45](), [marker/extractors/page.py:20-27](), [marker/extractors/document.py:18-26]()

## Page-Level Extraction Process

### PageExtractor Implementation

The `PageExtractor` processes document pages in configurable chunks (defaulting to 3 pages [marker/extractors/page.py:27]()), analyzing each chunk against the provided schema using LLM inference via a `ThreadPoolExecutor` [marker/extractors/page.py:156]().

**Page Processing Workflow**
```mermaid
graph TD
    Pages["List[str] page_markdown"] --> CPM["chunk_page_markdown()"]
    CPM --> Chunks["List[str] chunks"]
    Chunks --> TPE["ThreadPoolExecutor"]
    
    TPE --> ISC1["inference_single_chunk()"]
    TPE --> ISC2["inference_single_chunk()"]
    TPE --> ISC3["inference_single_chunk()"]
    
    ISC1 --> LLM1["llm_service"]
    ISC2 --> LLM2["llm_service"]
    ISC3 --> LLM3["llm_service"]
    
    LLM1 --> PES1["PageExtractionSchema"]
    LLM2 --> PES2["PageExtractionSchema"]
    LLM3 --> PES3["PageExtractionSchema"]
    
    PES1 --> Results["List[PageExtractionSchema]"]
    PES2 --> Results
    PES3 --> Results
```

The page extraction prompt [marker/extractors/page.py:34-99]() instructs the LLM to analyze markdown content and write detailed notes that can be used for schema population. 

Sources: [marker/extractors/page.py:101-164](), [marker/extractors/page.py:34-99]()

### PageExtractionSchema

Each page analysis produces a `PageExtractionSchema` [marker/extractors/page.py:15-18]() containing:

- `description`: Brief summary of schema-relevant content found.
- `detailed_notes`: Comprehensive notes including JSON snippets and confidence indicators.

## Document-Level Synthesis

### DocumentExtractor Implementation

The `DocumentExtractor` combines page-level analyses into final structured output, handling cross-page entity linking and conflict resolution. It assembles notes from all pages into a single context [marker/extractors/document.py:106-115]() for the final LLM synthesis.

**Document Assembly Process**
```mermaid
graph TD
    PageNotes["List[PageExtractionSchema]"] --> ADN["assemble_document_notes()"]
    ADN --> CombinedNotes["Combined Notes String"]
    CombinedNotes --> Prompt["Document Extraction Prompt"]
    Schema["JSON Schema"] --> Prompt
    
    Prompt --> LLM["llm_service"]
    LLM --> Response["LLM Response"]
    Response --> Parse["JSON Parsing"]
    Parse --> DES["DocumentExtractionSchema"]
    
    DES --> Analysis["analysis: str"]
    DES --> JSON["document_json: str"]
```

Sources: [marker/extractors/document.py:106-147](), [marker/extractors/document.py:28-104]()

### DocumentExtractionSchema

The final document extraction produces a `DocumentExtractionSchema` [marker/extractors/document.py:13-16]() containing:

- `analysis`: Detailed analysis of how information was combined across pages.
- `document_json`: Clean JSON string matching the provided schema [marker/extractors/document.py:142-146]().

## Configuration and Discovery

### ConfigCrawler Integration

The extraction system integrates with Marker's component discovery system through `ConfigCrawler`, which automatically discovers and configures extractor classes by scanning for `BaseExtractor` subclasses [marker/config/crawler.py:9, 26, 99-114]().

### ExtractionRenderer Output

The `ExtractionRenderer` formats the final output into an `ExtractionOutput` structure [marker/renderers/extraction.py:13-22]():

```python
class ExtractionOutput(BaseModel):
    analysis: str
    document_json: str
    original_markdown: str
```

Sources: [marker/renderers/extraction.py:7-23]()

## Execution Interfaces

The extraction logic can be invoked via CLI or the Streamlit application. The `extraction_app.py` serves as the entry point for the Streamlit GUI specifically designed for schema-based extraction [extraction_app.py:1-4]().

**Component Association Map**
```mermaid
graph LR
    subgraph "Natural Language / User Space"
        UserSchema["JSON/Pydantic Schema"]
        DocInput["PDF Document"]
    end

    subgraph "Code Entity Space"
        Conv["ExtractionConverter"]
        PE["PageExtractor"]
        DE["DocumentExtractor"]
        Serv["BaseService (LLM)"]
        Rend["ExtractionRenderer"]
        TConv["TableConverter"]
        TProc["LLMTableProcessor"]
    end

    UserSchema -.-> PE
    UserSchema -.-> DE
    DocInput --> Conv
    DocInput --> TConv
    Conv --> PE
    TConv --> TProc
    PE --> Serv
    DE --> Serv
    Serv --> Rend
```

Sources: [marker/converters/extraction.py:21-76](), [marker/extractors/page.py:20-27](), [marker/converters/table.py:17-30](), [extraction_app.py:1-4]()

---

# Page: Debugging and Diagnostics

# Debugging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/line.py](marker/builders/line.py)
- [marker/builders/ocr.py](marker/builders/ocr.py)
- [marker/logger.py](marker/logger.py)
- [marker/processors/code.py](marker/processors/code.py)
- [marker/processors/debug.py](marker/processors/debug.py)
- [marker/processors/document_toc.py](marker/processors/document_toc.py)
- [marker/processors/sectionheader.py](marker/processors/sectionheader.py)
- [marker/processors/table.py](marker/processors/table.py)

</details>



This document covers Marker's debugging and diagnostic capabilities, which help developers and users inspect document processing results, identify conversion issues, and understand how the processing pipeline interprets documents. The primary debugging tool is the `DebugProcessor` class, which generates visual representations of layout detection, text extraction, and block structure.

For information about configuring Marker's behavior, see section 3.4. For details about output formats and metadata, see section 3.5.

## Overview

Marker provides three types of debug output:

| Debug Mode | Output Type | Purpose |
|------------|-------------|---------|
| **Layout Images** | PNG images with text rendering | Shows detected text lines on white background with layout blocks overlaid |
| **PDF Images** | PNG images with PDF overlay | Shows original PDF page with detected line and layout bounding boxes |
| **JSON Data** | Structured JSON files | Contains complete block hierarchy with polygons and metadata |

All debug outputs are saved to a designated folder (default: `debug_data/<document_name>/`) and can be enabled independently or together.

---

## Debug Mode Activation

### Command Line Interface

Enable debug mode by passing the `--debug` flag via the CLI. Individual debug output types can be controlled with specific flags:

```bash
# Enable all debug outputs
marker_single document.pdf --debug_layout_images --debug_pdf_images --debug_json

# Enable only layout visualization
marker_single document.pdf --debug_layout_images

# Custom debug output folder
marker_single document.pdf --debug --debug_data_folder ./my_debug_output
```

### Python API

Configure debug options through the `DebugProcessor`. The processor is typically added to the `processor_list` of a converter.

```python
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.processors.debug import DebugProcessor

converter = PdfConverter(
    artifact_dict=create_model_dict(),
    processor_list=[
        DebugProcessor(
            debug_layout_images=True,
            debug_pdf_images=True,
            debug_json=True,
            debug_data_folder="./debug_output"
        )
    ]
)
rendered = converter("document.pdf")
```

**Sources:** [marker/processors/debug.py:16-40](), [marker/processors/debug.py:41-61]()

---

## Debug Processing Pipeline

The following diagram illustrates how the `DebugProcessor` integrates into the document conversion flow and associates code entities with the diagnostic data flow.

**Pipeline Flow to Debug Output**
```mermaid
graph TB
    subgraph "Conversion Pipeline"
        Input["Document Input"]
        Providers["PdfProvider<br/>marker.providers.pdf"]
        Builders["LineBuilder & OcrBuilder<br/>marker.builders"]
        StandardProcs["TableProcessor & SectionHeaderProcessor<br/>marker.processors"]
        DebugProc["DebugProcessor<br/>marker.processors.debug"]
    end
    
    subgraph "Debug Output Generation"
        CheckMode{"Debug Mode<br/>Enabled?"}
        CreateFolder["Create Debug Folder<br/>debug_data/<doc_base>/"]
        
        LayoutDebug{"debug_layout_images?"}
        PDFDebug{"debug_pdf_images?"}
        JSONDebug{"debug_json?"}
        
        GenLayout["draw_layout_debug_images()<br/>layout_page_N.png"]
        GenPDF["draw_pdf_debug_images()<br/>pdf_page_N.png"]
        GenJSON["dump_block_debug_data()<br/>blocks.json"]
    end
    
    Input --> Providers
    Providers --> Builders
    Builders --> StandardProcs
    StandardProcs --> DebugProc
    DebugProc --> CheckMode
    
    CheckMode -->|Yes| CreateFolder
    
    CreateFolder --> LayoutDebug
    CreateFolder --> PDFDebug
    CreateFolder --> JSONDebug
    
    LayoutDebug -->|True| GenLayout
    PDFDebug -->|True| GenPDF
    JSONDebug -->|True| GenJSON
```

**Sources:** [marker/processors/debug.py:41-61](), [marker/builders/line.py:18-23](), [marker/processors/table.py:22-33]()

---

## Debug Output Types

### Layout Debug Images

Layout images show how Marker interprets document structure on a white background. These are useful for understanding reading order and layout detection without the visual complexity of the original document.

#### Generation Process

1. Creates blank white image with same dimensions as high-resolution page image [marker/processors/debug.py:98-99]().
2. Renders detected text lines in black at their detected positions [marker/processors/debug.py:114-121]().
3. Overlays layout block bounding boxes in red with block type labels via `render_layout_boxes` [marker/processors/debug.py:123-148]().
4. Adds reading order numbers in green based on the `page.structure` sequence [marker/processors/debug.py:150-159]().

#### Visual Elements

| Element | Color | Purpose |
|---------|-------|---------|
| Text content | Black | Shows detected and OCR'd text at actual positions |
| Layout boxes | Red outlines | Boundaries of structure blocks (Table, Text, Figure, etc.) |
| Block type labels | Red text | Block type name (e.g., "Table", "SectionHeader") |
| Reading order | Green text | Sequential numbers indicating processing order |

**Sources:** [marker/processors/debug.py:96-128](), [marker/processors/debug.py:130-160]()

---

### PDF Debug Images

PDF images overlay detection results on the original PDF rendering. These are useful for verifying that bounding box detection aligns with actual document content.

#### Generation Process

1. Extracts high-resolution rendering of PDF page via `page.get_image(highres=True)` [marker/processors/debug.py:64]().
2. Iterates through page children, filtering for `BlockTypes.Line` and `BlockTypes.Span` [marker/processors/debug.py:69-80]().
3. Draws line bounding boxes in blue [marker/processors/debug.py:82-89]().
4. Overlays layout block boxes (red) with type labels via `render_layout_boxes` [marker/processors/debug.py:91]().

**Sources:** [marker/processors/debug.py:62-95]()

---

### JSON Block Data

The JSON output contains complete document structure with all blocks, polygons, and metadata.

#### Generation Details

The `dump_block_debug_data` method uses `page.model_dump()` but explicitly excludes `lowres_image` and `highres_image` to keep file sizes manageable [marker/processors/debug.py:166-173]().

**Sources:** [marker/processors/debug.py:162-179]()

---

## Debug Image Rendering Architecture

The following diagram bridges the high-level debug concepts to the specific methods and data access patterns in `DebugProcessor`.

**Debug Visualization Logic**
```mermaid
graph TB
    subgraph "DebugProcessor Entry"
        Call["DebugProcessor.__call__(document)"]
    end
    
    subgraph "Rendering Logic"
        DrawLayout["draw_layout_debug_images()"]
        DrawPDF["draw_pdf_debug_images()"]
        RenderLayout["render_layout_boxes()"]
        RenderOnImage["render_on_image()"]
    end
    
    subgraph "Data Access"
        GetBlocks["Page.get_block(block_id)"]
        GetImg["Page.get_image(highres=True)"]
        Rescale["PolygonBox.rescale()"]
    end
    
    Call --> DrawLayout
    Call --> DrawPDF
    
    DrawLayout --> GetImg
    DrawPDF --> GetImg
    
    DrawLayout --> RenderLayout
    DrawPDF --> RenderLayout
    
    RenderLayout --> GetBlocks
    RenderLayout --> Rescale
    RenderLayout --> RenderOnImage
    
    DrawPDF --> RenderOnImage
    
    RenderOnImage --> PIL["PIL.ImageDraw.Draw"]
```

**Sources:** [marker/processors/debug.py:41-160]()

---

## Troubleshooting Common Issues

### Garbled PDF Detection and OCR Failures

Marker uses a tiered approach to determine if embedded PDF text is valid or if OCR is required. This is orchestrated by `LineBuilder` and `OcrBuilder`.

- **Coverage Check**: `LineBuilder` checks if the PDF text lines cover the areas detected by the layout model [marker/builders/line.py:30-39]().
- **Garbled Detection**: The `ocr_error_model` predicts if a page's text is garbled [marker/builders/line.py:115-120]().
- **OCR Promotion**: In `balanced` mode, any page with flagged blocks is promoted to full-page OCR [marker/builders/line.py:87-90]().
- **Full Page OCR**: `OcrBuilder` performs full-page recognition if the `text_extraction_method` is set to `"surya"` [marker/builders/ocr.py:75-78]().

**Sources:** [marker/builders/line.py:18-90](), [marker/builders/ocr.py:28-48]()

### Table and Form Failures

Table processing involves complex heuristics and VLM fallbacks in `TableProcessor`.

- **Reconstruction Score**: Digital tables are reconstructed from PDF text. If the `reconstruct_table_html` score falls below `min_recon_score`, Marker falls back to OCR [marker/processors/table.py:109-126]().
- **OCR Fallback**: The `run_ocr_fallback` method crops the table region and sends it to the recognition model [marker/processors/table.py:128-157]().
- **Form Handling**: Forms are treated similarly to tables but use `clean_form_html` for final processing [marker/processors/table.py:161-164]().

**Sources:** [marker/processors/table.py:22-175]()

---

## Configuration Reference

### DebugProcessor Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `debug_data_folder` | str | `"debug_data"` | Folder to dump debug data [marker/processors/debug.py:24-27](). |
| `debug_layout_images` | bool | `False` | Dump layout debug images [marker/processors/debug.py:28-31](). |
| `debug_pdf_images` | bool | `False` | Dump PDF debug images [marker/processors/debug.py:32-35](). |
| `debug_json` | bool | `False` | Dump block debug data to JSON [marker/processors/debug.py:36-39](). |

### Logging and Environment

| Setting | Purpose |
|---------|---------|
| `settings.FONT_PATH` | Path to the font used for rendering labels on debug images [marker/processors/debug.py:197](). |
| `settings.LOGLEVEL` | Global logging level for the `marker` logger [marker/logger.py:19](). |
| `configure_logging` | Function to initialize Marker's logging handlers and levels [marker/logger.py:7-19](). |

**Sources:** [marker/processors/debug.py:16-40](), [marker/logger.py:7-33]()

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/competitors/docling_infer.py](benchmarks/competitors/docling_infer.py)
- [benchmarks/competitors/liteparse_infer.py](benchmarks/competitors/liteparse_infer.py)
- [benchmarks/competitors/mineru_infer.sh](benchmarks/competitors/mineru_infer.sh)
- [benchmarks/inference.py](benchmarks/inference.py)
- [benchmarks/postprocess.py](benchmarks/postprocess.py)
- [benchmarks/summarize.py](benchmarks/summarize.py)
- [data/images/olmocr_scores_bar.png](data/images/olmocr_scores_bar.png)
- [data/images/olmocr_throughput_bar.png](data/images/olmocr_throughput_bar.png)
- [tests/converters/test_olmocr_bench.py](tests/converters/test_olmocr_bench.py)
- [tests/data/olmocr_bench/README.md](tests/data/olmocr_bench/README.md)
- [tests/data/olmocr_bench/pdfs/headers_footers_page1.pdf](tests/data/olmocr_bench/pdfs/headers_footers_page1.pdf)
- [tests/data/olmocr_bench/pdfs/long_tiny_text_pg36.pdf](tests/data/olmocr_bench/pdfs/long_tiny_text_pg36.pdf)
- [tests/data/olmocr_bench/pdfs/multi_column_page1.pdf](tests/data/olmocr_bench/pdfs/multi_column_page1.pdf)
- [tests/data/olmocr_bench/tests.jsonl](tests/data/olmocr_bench/tests.jsonl)

</details>



This page documents Marker's benchmarking and evaluation infrastructure for measuring document processing quality and performance. The system provides automated benchmarking for table extraction, overall PDF-to-markdown conversion, throughput measurements, and comparative evaluation against other document processing methods.

## Benchmarking Framework Overview

Marker's benchmarking system provides comprehensive evaluation capabilities across multiple dimensions. The framework supports specialized benchmarks for specific features (like tables), holistic evaluation of complete document conversion pipelines, and high-load throughput testing.

## Benchmarking Architecture

The benchmarking system follows a modular architecture that separates data sources, evaluation methods, scoring functions, and result analysis.

### System Data Flow and Entities

The following diagram maps the benchmarking logic to specific code entities, showing how the system drives various converters and competitors.

```mermaid
graph TB
    subgraph "Data Sources"
        TableDS["fintabnet_bench_marker<br/>Dataset"]
        OlmOCRBench["olmOCR-bench<br/>(1,403 PDFs)"]
        ThroughputDS["datalab-to/pdfs<br/>Dataset"]
    end
    
    subgraph "Benchmark Runners"
        TableBench["benchmarks/table/table.py"]
        OlmOCRRunner["benchmarks/inference.py"]
        ThroughputBench["benchmarks/throughput/main.py"]
    end
    
    subgraph "Inference Implementation"
        PdfConverter["marker.converters.pdf.PdfConverter"]
        TableConverter["marker.converters.table.TableConverter"]
        Docling["benchmarks/competitors/docling_infer.py"]
        MinerU["benchmarks/competitors/mineru_infer.sh"]
        LiteParse["benchmarks/competitors/liteparse_infer.py"]
    end
    
    subgraph "Scoring & Analysis"
        PostProcess["benchmarks/postprocess.py"]
        Summarize["benchmarks/summarize.py"]
        TEDSCalc["benchmarks/table/scoring.py"]
        OlmOCRChecker["olmocr.bench.benchmark"]
    end
    
    TableDS --> TableBench
    OlmOCRBench --> OlmOCRRunner
    ThroughputDS --> ThroughputBench
    
    TableBench --> TableConverter
    OlmOCRRunner --> PdfConverter
    OlmOCRRunner --> PostProcess
    
    PostProcess --> OlmOCRChecker
    OlmOCRChecker --> Summarize
    TableConverter --> TEDSCalc
```

Sources: [benchmarks/README.md:1-31](), [benchmarks/inference.py:7-26](), [benchmarks/table/table.py:29-97](), [benchmarks/overall/registry.py:1-24]()

## Quality Benchmarking (olmOCR-bench)

Marker uses the [olmOCR-bench](https://github.com/allenai/olmocr) dataset for quality evaluation. This includes 1,403 single-page PDFs and approximately 8,400 unit tests across 8 categories (e.g., `arxiv_math`, `tables`, `multi_column`).

### Inference Harness

The `benchmarks/inference.py` script serves as the reproducible harness for quality metrics. It performs two primary tasks:
1.  **Output Generation**: Writes markdown files in the specific layout expected by the olmOCR-bench checker: `<out>/<category>/<pdf-stem>_pg<N>_repeat1.md` [benchmarks/inference.py:7-9]().
2.  **Normalization**: Applies `postprocess.py` to the output to normalize HTML tags (e.g., `<sub>` to Unicode), unescape math, and strip image alt-text to ensure fair comparison with ground truth [benchmarks/inference.py:134-135](), [benchmarks/README.md:82-86]().

### Integration Tests

A subset of olmOCR-bench is vendored within the repository for regression testing.
-   **Data Location**: `tests/data/olmocr_bench/` contains PDFs and a `tests.jsonl` file [tests/data/olmocr_bench/README.md:1-22]().
-   **Test Logic**: `tests/converters/test_olmocr_bench.py` implements the `present`, `absent`, `order`, and `baseline` rule types using fuzzy matching via `rapidfuzz` [tests/converters/test_olmocr_bench.py:65-104]().

Sources: [benchmarks/inference.py:1-40](), [tests/converters/test_olmocr_bench.py:1-145](), [benchmarks/README.md:6-19]()

## Table Benchmarking System

The table benchmarking system evaluates table extraction quality using Tree Edit Distance-based Similarity (TEDS) scoring.

### Table Benchmark Workflow

The runner uses `inference_tables` to generate predictions and `update_teds_score` to calculate metrics in parallel.

```mermaid
graph TD
    subgraph "Input Processing"
        FinTabNet["datasets.load_dataset('datalab-to/fintabnet_bench_marker')"]
        Shuffle["Dataset Shuffle<br/>seed=0"]
    end
    
    subgraph "Table Inference"
        InfTables["inference_tables()"]
        TableConv["TableConverter"]
        MarkerInf["Marker Table<br/>Extraction"]
    end
    
    subgraph "Scoring Pipeline" 
        TEDSCalc["similarity_eval_html()"]
        ProcessPool["ProcessPoolExecutor<br/>Parallel Scoring"]
        UpdateScore["update_teds_score()"]
    end
    
    FinTabNet --> Shuffle
    Shuffle --> InfTables
    InfTables --> TableConv
    TableConv --> MarkerInf
    MarkerInf --> TEDSCalc
    TEDSCalc --> ProcessPool
    ProcessPool --> UpdateScore
```

Sources: [benchmarks/table/table.py:21-26](), [benchmarks/table/table.py:49-62](), [benchmarks/table/scoring.py:14-108]()

### TEDS Scoring Implementation

The TEDS scorer compares table structure and content by converting HTML tables to trees via `TableTree` and computing edit distances using the `APTED` algorithm.
-   **Text Similarity**: Uses Levenshtein distance for content within cells [benchmarks/table/scoring.py:35-50]().
-   **Structure**: Handles `colspan` and `rowspan` attributes during tree construction [benchmarks/table/scoring.py:66-91]().

## Throughput Benchmarking

Throughput is measured as sustained pages per second at real worker concurrency on a single GPU.

### Implementation Details

-   **Concurrency**: Marker uses `ProcessPoolExecutor` to scale workers. Because `balanced` and `fast` modes use a shared Surya inference server, the workers themselves are thin CPU processes that drive HTTP requests to the server [benchmarks/inference.py:14-18]().
-   **Server Configuration**: The `SURYA_INFERENCE_URL` environment variable points workers to the inference backend [benchmarks/inference.py:67-70]().
-   **Metrics**: The system reports `pages/s` and `ms/page effective` [benchmarks/inference.py:230-234]().

### Competitor Benchmarking

The system includes scripts to run competitors in isolated virtual environments to compare throughput and quality fairly:
-   **LiteParse**: Uses `ProcessPoolExecutor` to parallelize the stateless CPU parser [benchmarks/competitors/liteparse_infer.py:4-7]().
-   **Docling**: Utilizes native `convert_all()` with configurable `doc_batch_concurrency` and `page_batch_concurrency` [benchmarks/competitors/docling_infer.py:4-8]().
-   **MinerU**: Uses a pipeline batch mode via a shell script harness [benchmarks/competitors/mineru_infer.sh:4-8]().

Sources: [benchmarks/inference.py:176-235](), [benchmarks/competitors/docling_infer.py:1-119](), [benchmarks/competitors/liteparse_infer.py:1-99](), [benchmarks/competitors/mineru_infer.sh:1-54]()

## Running Benchmarks

### Quality (olmOCR-bench)
1.  Start a Surya inference server (for `balanced`/`fast` modes).
2.  Run inference:
    ```bash
    python benchmarks/inference.py --bench-dir $BENCH_DIR --out /tmp/marker_out --mode balanced --workers 48 --surya-url $SURYA_URL
    ```
3.  Score with the official checker:
    ```bash
    python -m olmocr.bench.benchmark --dir /tmp/marker_out
    ```
4.  Summarize results:
    ```bash
    python benchmarks/summarize.py arxiv_math=82.0 tables=72.8 ...
    ```

### Interpretation of Results
-   **Overall Score**: Macro-average over all 8 olmOCR-bench categories [benchmarks/README.md:16]().
-   **Digital-only Score**: Macro-average over the 6 non-scanned categories (excludes `old_scans` and `old_scans_math`) [benchmarks/README.md:17-19]().
-   **Throughput**: Best sustained pages/sec on a single GPU [benchmarks/README.md:132-134]().

Sources: [benchmarks/README.md:55-108](), [benchmarks/summarize.py:1-20]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/scripts.yml](.github/workflows/scripts.yml)
- [data/images/olmocr_bench.png](data/images/olmocr_bench.png)
- [signatures/version1/cla.json](signatures/version1/cla.json)
- [tests/builders/test_garbled_pdf.py](tests/builders/test_garbled_pdf.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/processors/test_document_toc_processor.py](tests/processors/test_document_toc_processor.py)
- [tests/utils.py](tests/utils.py)

</details>



This guide is intended for developers who want to contribute to or extend the Marker codebase. It covers the development environment setup, architectural patterns, testing framework, and extension mechanisms.

For information about using Marker as an end user, see [User Guide](#3). For architectural details from a user perspective, see [Architecture Overview](#4). For extending Marker with custom components, see [Extending Marker](#7.2).

## Development Environment Setup

### Prerequisites

Before contributing to Marker, ensure you have:

- **Python 3.11**: Recommended for CI compatibility [ .github/workflows/ci.yml:20]().
- **uv**: Used for high-speed dependency management and virtual environments [ .github/workflows/ci.yml:14-15]().
- **GPU Access**: CI runs on `t4_gpu` runners [ .github/workflows/ci.yml:7]().
- **System Dependencies**: Required libraries include `libpango`, `libharfbuzz`, `libcairo2`, and `shared-mime-info` [ .github/workflows/ci.yml:13]().

### Installation for Development

Clone the repository and set up the development environment using `uv`:

```bash
# Clone the repository
git clone https://github.com/datalab-to/marker.git
cd marker

# Install dependencies with dev group and full extras
uv sync --frozen --group dev --extra full
```

Key development tools integrated into the environment:

| Tool | Purpose | Source |
|---------|---------|-------|
| `pytest` | Core testing framework | [tests/conftest.py:7]() |
| `datasets` | Loading test PDFs from HuggingFace (`datalab-to/pdfs`) | [tests/conftest.py:68]() |
| `PIL/Pillow` | Synthetic image generation for unit tests | [tests/conftest.py:153-157]() |
| `uv` | Modern dependency and virtualenv management | [ .github/workflows/ci.yml:14-15]() |

Sources: [ .github/workflows/ci.yml:1-28](), [tests/conftest.py:1-25]()

## Core Architecture for Developers

Marker uses a registry-based architecture where components are discovered and instantiated dynamically based on configuration.

### Component Lifecycle and Test Integration

The following diagram bridges the "Natural Language Space" of a test run to the "Code Entity Space" of the system.

**Test-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Execution Context (tests/conftest.py)"
        direction TB
        FixtureModel["model_dict fixture"]
        FixtureDoc["pdf_document fixture"]
        FixtureConv["pdf_converter fixture"]
        FixtureProv["doc_provider fixture"]
    end

    subgraph "Code Entity Space"
        direction TB
        CreateModelDict["marker.models.create_model_dict"]
        DocBuilder["marker.builders.document.DocumentBuilder"]
        LayoutBuild["marker.builders.layout.LayoutBuilder"]
        LineBuild["marker.builders.line.LineBuilder"]
        PdfConvClass["marker.converters.pdf.PdfConverter"]
        ProviderReg["marker.providers.registry.provider_from_filepath"]
    end

    FixtureModel -- "calls" --> CreateModelDict
    FixtureDoc -- "uses" --> DocBuilder
    FixtureDoc -- "uses" --> LayoutBuild
    FixtureDoc -- "uses" --> LineBuild
    FixtureProv -- "calls" --> ProviderReg
    FixtureConv -- "instantiates" --> PdfConvClass
```
Sources: [tests/conftest.py:27-31](), [tests/conftest.py:86-89](), [tests/conftest.py:92-109](), [tests/conftest.py:111-122]()

### Processor and Block Interaction

Developers working on content enhancement interact primarily with the `Document` object and its block hierarchy.

**Processor Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        DOC["marker.schema.Document"]
    end

    subgraph "Processor Entities"
        TableProc["marker.processors.table.TableProcessor"]
        TOCProc["marker.processors.document_toc.DocumentTOCProcessor"]
    end

    subgraph "Block Entities"
        BT_Table["BlockTypes.Table"]
    end

    DOC -- "passed to" --> TableProc
    DOC -- "passed to" --> TOCProc
    TableProc -- "processes" --> BT_Table
    TOCProc -- "populates" --> DOC
```
Sources: [tests/builders/test_garbled_pdf.py:15-16](), [tests/processors/test_document_toc_processor.py:8-9](), [tests/conftest.py:19-20]()

## Testing Framework

Marker uses `pytest` with a sophisticated fixture system in `tests/conftest.py` to manage expensive ML models and document state. For a deep dive, see [Testing Framework](#7.1).

### Key Fixtures
- **`model_dict`**: Session-scoped fixture that calls `create_model_dict()` to load all models once [tests/conftest.py:27-31]().
- **`pdf_document`**: Function-scoped fixture that builds a `Document` object using the full builder pipeline (Layout, Line, OCR, and Structure builders) [tests/conftest.py:92-109]().
- **`pdf_converter`**: Function-scoped fixture to test the high-level `PdfConverter` API [tests/conftest.py:111-122]().
- **`temp_doc`**: Provides a temporary file path for a PDF retrieved from the `datalab-to/pdfs` dataset [tests/conftest.py:72-83]().

### Testing Patterns
Tests often use markers to pass specific configuration to fixtures:
- `@pytest.mark.config({"disable_ocr": True})`: Overrides default settings for the fixture [tests/builders/test_garbled_pdf.py:24]().
- `@pytest.mark.filename("water_damage.pdf")`: Selects a specific PDF from the `pdf_dataset` [tests/builders/test_garbled_pdf.py:9]().
- `@pytest.mark.output_format("json")`: Switches the renderer used in tests [tests/conftest.py:126-131]().

## Extending Marker

Developers can extend Marker by implementing new subclasses of base components. For detailed instructions and examples, see [Extending Marker](#7.2).

### Extension Mechanisms
- **Custom Blocks**: Register new block types using `register_block_class` [tests/conftest.py:23](), [tests/conftest.py:61]().
- **Custom Processors**: Add logic to the conversion pipeline by inheriting from base processor classes and passing them to the converter [tests/conftest.py:117]().
- **LLM Services**: Implement LLM service abstractions which are resolved via `strings_to_classes` in the test suite [tests/conftest.py:143-149]().

## Contributing Guidelines

Marker welcomes contributions. For details on PR requirements, coding standards, and CI workflows, see [Contributing Guidelines](#7.3).

### Continuous Integration (CI)
The project maintains several GitHub Action workflows to ensure quality:
- **CI Tests**: Runs the full `pytest` suite on T4 GPUs and a subset on CPU runners [ .github/workflows/ci.yml:1-54]().
- **CLI Script Tests**: Verifies `marker_single` and `marker` commands with various flags like `--use_llm` and `--page_range` [ .github/workflows/scripts.yml:27-42]().
- **CLA Verification**: Ensures all contributors have signed the Contributor License Agreement [signatures/version1/cla.json:1-280]().

Sources: [ .github/workflows/ci.yml](), [ .github/workflows/scripts.yml](), [signatures/version1/cla.json]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/renderers/ocr_json.py](marker/renderers/ocr_json.py)
- [marker/schema/text/char.py](marker/schema/text/char.py)
- [pytest.ini](pytest.ini)
- [tests/builders/test_blank_page.py](tests/builders/test_blank_page.py)
- [tests/builders/test_document_builder.py](tests/builders/test_document_builder.py)
- [tests/builders/test_garbled_pdf.py](tests/builders/test_garbled_pdf.py)
- [tests/builders/test_layout_replace.py](tests/builders/test_layout_replace.py)
- [tests/builders/test_ocr_builder.py](tests/builders/test_ocr_builder.py)
- [tests/builders/test_ocr_pipeline.py](tests/builders/test_ocr_pipeline.py)
- [tests/builders/test_overriding.py](tests/builders/test_overriding.py)
- [tests/builders/test_pdf_links.py](tests/builders/test_pdf_links.py)
- [tests/builders/test_rotated_bboxes.py](tests/builders/test_rotated_bboxes.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/converters/test_modes.py](tests/converters/test_modes.py)
- [tests/converters/test_ocr_converter.py](tests/converters/test_ocr_converter.py)
- [tests/converters/test_olmocr_bench.py](tests/converters/test_olmocr_bench.py)
- [tests/converters/test_pdf_converter.py](tests/converters/test_pdf_converter.py)
- [tests/converters/test_table_converter.py](tests/converters/test_table_converter.py)
- [tests/data/olmocr_bench/README.md](tests/data/olmocr_bench/README.md)
- [tests/data/olmocr_bench/pdfs/headers_footers_page1.pdf](tests/data/olmocr_bench/pdfs/headers_footers_page1.pdf)
- [tests/data/olmocr_bench/pdfs/long_tiny_text_pg36.pdf](tests/data/olmocr_bench/pdfs/long_tiny_text_pg36.pdf)
- [tests/data/olmocr_bench/pdfs/multi_column_page1.pdf](tests/data/olmocr_bench/pdfs/multi_column_page1.pdf)
- [tests/data/olmocr_bench/tests.jsonl](tests/data/olmocr_bench/tests.jsonl)
- [tests/processors/test_document_toc_processor.py](tests/processors/test_document_toc_processor.py)
- [tests/processors/test_equation_processor.py](tests/processors/test_equation_processor.py)
- [tests/processors/test_llm_processors.py](tests/processors/test_llm_processors.py)
- [tests/processors/test_table_merge.py](tests/processors/test_table_merge.py)
- [tests/processors/test_table_processor.py](tests/processors/test_table_processor.py)
- [tests/providers/test_document_providers.py](tests/providers/test_document_providers.py)
- [tests/providers/test_image_provider.py](tests/providers/test_image_provider.py)
- [tests/providers/test_pdf_provider.py](tests/providers/test_pdf_provider.py)
- [tests/renderers/test_json_renderer.py](tests/renderers/test_json_renderer.py)
- [tests/renderers/test_markdown_renderer.py](tests/renderers/test_markdown_renderer.py)
- [tests/utils.py](tests/utils.py)

</details>



This document covers Marker's comprehensive testing infrastructure, including test organization, fixtures, data management, and testing patterns. The testing framework provides utilities for component testing, integration testing, and end-to-end validation of the document processing pipeline.

For information about benchmarking and performance evaluation, see **6.6 Benchmarking and Evaluation**. For debugging and diagnostic tools, see **6.5 Debugging and Diagnostics**.

## Test Structure and Organization

Marker's testing framework is organized around `pytest` with a modular fixture system that mirrors the application's component architecture. The framework supports both unit testing of individual components and integration testing of the complete processing pipeline.

### Test Framework Architecture

The following diagram illustrates how test configurations, data, and models flow into the various test categories.

**Test Infrastructure Data Flow**
```mermaid
graph TB
    subgraph "Test_Configuration"
        CONFTEST["conftest.py<br/>Fixture definitions"]
        MARKERS["pytest.mark<br/>Test markers"]
        CONFIG["config fixture<br/>Test configuration"]
    end
    
    subgraph "Test_Data_Management"
        DATASET["pdf_dataset<br/>HuggingFace dataset"]
        TEMP_DOC["temp_doc<br/>Temporary files"]
        TEMP_IMAGE["temp_image<br/>Generated images"]
    end
    
    subgraph "Model_Fixtures"
        MODEL_DICT["model_dict<br/>Session-scoped models"]
        LAYOUT_MODEL["layout_model"]
        RECOGNITION_MODEL["recognition_model"]
        OCR_ERROR_MODEL["ocr_error_model"]
        FAST_LAYOUT["fast_layout_model"]
    end
    
    subgraph "Component_Fixtures"
        DOC_PROVIDER["doc_provider<br/>Document provider"]
        PDF_DOCUMENT["pdf_document<br/>Processed document"]
        PDF_CONVERTER["pdf_converter<br/>Full converter"]
        RENDERER["renderer<br/>Output renderer"]
        LLM_SERVICE["llm_service<br/>LLM mock service"]
    end
    
    subgraph "Test_Categories"
        BUILDER_TESTS["Builder Tests<br/>OCR, Layout, Structure"]
        PROCESSOR_TESTS["Processor Tests<br/>Table, LLM, Text"]
        RENDERER_TESTS["Renderer Tests<br/>Markdown, JSON, HTML"]
        PROVIDER_TESTS["Provider Tests<br/>PDF, Image providers"]
        INTEGRATION_TESTS["Integration Tests<br/>End-to-end workflows"]
    end
    
    CONFTEST --> CONFIG
    CONFTEST --> MODEL_DICT
    CONFTEST --> DOC_PROVIDER
    CONFTEST --> PDF_DOCUMENT
    
    DATASET --> TEMP_DOC
    TEMP_DOC --> DOC_PROVIDER
    MODEL_DICT --> LAYOUT_MODEL
    MODEL_DICT --> RECOGNITION_MODEL
    MODEL_DICT --> FAST_LAYOUT
    
    DOC_PROVIDER --> PDF_DOCUMENT
    PDF_DOCUMENT --> BUILDER_TESTS
    PDF_DOCUMENT --> PROCESSOR_TESTS
    PDF_DOCUMENT --> RENDERER_TESTS
    
    CONFIG --> MARKERS
    MARKERS --> BUILDER_TESTS
    MARKERS --> PROCESSOR_TESTS
```
Sources: [tests/conftest.py:1-160](), [tests/processors/test_llm_processors.py:1-200]()

### Test File Organization

The test suite is organized by component type, with each major system having dedicated test modules:

| Test Module | Component Tested | Key Test Files |
|-------------|------------------|----------------|
| `tests/builders/` | Document construction | `test_document_builder.py`, `test_garbled_pdf.py`, `test_ocr_pipeline.py`, `test_rotated_bboxes.py`, `test_blank_page.py` |
| `tests/processors/` | Content enhancement | `test_llm_processors.py`, `test_table_processor.py`, `test_document_toc_processor.py`, `test_table_merge.py` |
| `tests/renderers/` | Output generation | `test_markdown_renderer.py`, `test_json_renderer.py` |
| `tests/providers/` | Input handling | `test_pdf_provider.py`, `test_document_providers.py`, `test_image_provider.py` |
| `tests/converters/` | Orchestration layer | `test_pdf_converter.py`, `test_table_converter.py`, `test_ocr_converter.py` |
| `tests/config/` | Configuration system | `test_config.py` |

## Pytest Fixtures System

The fixture system in `tests/conftest.py` provides reusable test components with appropriate scoping to optimize test performance and resource usage.

### Fixture Dependency Flow

**Dependency Graph of Fixtures**
```mermaid
graph TD
    subgraph "Session-Scoped_Fixtures"
        PDF_DATASET["pdf_dataset<br/>HuggingFace dataset"]
        MODEL_DICT["model_dict<br/>ML model loading"]
        LAYOUT_MODEL["layout_model"]
        FAST_LAYOUT["fast_layout_model"]
        RECOGNITION_MODEL["recognition_model"]
        OCR_ERROR_MODEL["ocr_error_model"]
    end
    
    subgraph "Function-Scoped_Fixtures"
        CONFIG["config<br/>Test configuration"]
        TEMP_DOC["temp_doc<br/>Temporary document"]
        DOC_PROVIDER["doc_provider<br/>Document provider"]
        PDF_DOCUMENT["pdf_document<br/>Built document"]
        PDF_CONVERTER["pdf_converter<br/>Full converter"]
        RENDERER["renderer<br/>Output renderer"]
        LLM_SERVICE["llm_service<br/>LLM service"]
    end
    
    MODEL_DICT --> LAYOUT_MODEL
    MODEL_DICT --> FAST_LAYOUT
    MODEL_DICT --> RECOGNITION_MODEL
    MODEL_DICT --> OCR_ERROR_MODEL
    
    PDF_DATASET --> TEMP_DOC
    CONFIG --> DOC_PROVIDER
    TEMP_DOC --> DOC_PROVIDER
    
    DOC_PROVIDER --> PDF_DOCUMENT
    LAYOUT_MODEL --> PDF_DOCUMENT
    FAST_LAYOUT --> PDF_DOCUMENT
    RECOGNITION_MODEL --> PDF_DOCUMENT
    OCR_ERROR_MODEL --> PDF_DOCUMENT
    
    CONFIG --> PDF_CONVERTER
    MODEL_DICT --> PDF_CONVERTER
    RENDERER --> PDF_CONVERTER
    LLM_SERVICE --> PDF_CONVERTER
    
    CONFIG --> RENDERER
    CONFIG --> LLM_SERVICE
```
Sources: [tests/conftest.py:27-151]()

### Key Fixtures

**Model Fixtures (Session-Scoped)**
- `model_dict`: Loads and caches all ML models using `create_model_dict()` [tests/conftest.py:27-31]().
- `layout_model`: Provides the primary Surya layout detection model [tests/conftest.py:34-37]().
- `fast_layout_model`: Provides the lightweight layout detection model [tests/conftest.py:39-42]().
- `recognition_model`: Provides the OCR text recognition model [tests/conftest.py:44-47]().
- `ocr_error_model`: Provides the model used to detect garbled text/OCR errors [tests/conftest.py:49-52]().

**Document Fixtures (Function-Scoped)**
- `temp_doc`: Downloads a PDF from the HuggingFace dataset `datalab-to/pdfs` and writes it to a temporary file [tests/conftest.py:71-83]().
- `doc_provider`: Instantiates the appropriate provider (e.g., `PdfProvider`) for the `temp_doc` using `provider_from_filepath` [tests/conftest.py:86-89]().
- `pdf_document`: Orchestrates the full `LayoutBuilder`, `LineBuilder`, `OcrBuilder`, `DocumentBuilder`, and `StructureBuilder` pipeline to return a `Document` object [tests/conftest.py:91-109]().

**Configuration Fixtures**
- `config`: Extracts configuration overrides from the `@pytest.mark.config` decorator and handles block class registration via `register_block_class` [tests/conftest.py:54-64]().
- `renderer`: Selects the renderer class (e.g., `MarkdownRenderer`, `JSONRenderer`, `HTMLRenderer`, `ChunkRenderer`) based on the `@pytest.mark.output_format` decorator [tests/conftest.py:124-140]().
- `llm_service`: Configures the LLM service class based on the `llm_service` key in the config [tests/conftest.py:142-149]().

## Test Data Management

The testing framework uses a combination of real documents from a HuggingFace dataset and generated test data.

### Dataset Integration

The `pdf_dataset` fixture loads the `datalab-to/pdfs` dataset [tests/conftest.py:66-69](). Tests specify target documents using the `@pytest.mark.filename` decorator. If no filename is provided, it defaults to `adversarial.pdf` [tests/conftest.py:73-74]().

**Supported Formats in Tests:**
The framework includes tests for various formats via the `PdfConverter` integration:
- **PDF**: Default format [tests/converters/test_pdf_converter.py:10-26]().
- **EPUB**: `manual.epub` [tests/converters/test_pdf_converter.py:28-36]().
- **XLSX**: `single_sheet.xlsx` [tests/converters/test_pdf_converter.py:38-46]().
- **HTML**: `china.html` [tests/converters/test_pdf_converter.py:52-60]().
- **DOCX**: `gatsby.docx` [tests/converters/test_pdf_converter.py:62-70]().
- **PPTX**: `lambda.pptx` [tests/converters/test_pdf_converter.py:72-80]().

### Mock Data Generation
The `temp_image` fixture generates a 512x512 PNG with text using PIL to test image-based providers or OCR components [tests/conftest.py:151-160]().

## Testing Patterns and Markers

### Configuration Markers
Tests use `pytest.mark` to inject configuration into fixtures:

```python
@pytest.mark.filename("form_1040.pdf") # Select specific test file
@pytest.mark.config({"page_range": [0]}) # Restrict processing to page 0
@pytest.mark.output_format("markdown") # Select renderer for integration tests
```

### Override System
The `config` fixture supports `override_map`, allowing tests to swap standard `Block` types for custom implementations during the test run using `register_block_class` [tests/conftest.py:59-61]().

## Component Testing Strategies

### Builder Testing
Builder tests focus on document structure creation, layout detection, and OCR handling.

**Key Validations:**
- **Garbled PDF Detection**: Using `LineBuilder.ocr_error_detection` to identify pages requiring full-page OCR [tests/builders/test_garbled_pdf.py:25-49]().
- **OCR Pipeline**: Validating that `force_ocr` correctly triggers the "surya" text extraction method and populates `block.html` [tests/builders/test_ocr_pipeline.py:6-33]().
- **Rotated Bounding Boxes**: Ensuring that text lines stay within layout blocks or page bounds even on rotated pages [tests/builders/test_rotated_bboxes.py:8-31]().
- **Blank Pages**: Verifying that pages with no detected blocks are handled without errors [tests/builders/test_blank_page.py:8-30]().

### Processor Testing
Processor tests validate content enhancement and LLM integration.

**LLM Mocking Pattern:**
To avoid expensive API calls, LLM processors are tested using `unittest.mock.Mock`. The mock replaces the LLM service and returns a dictionary containing expected fields like `corrected_html`, `image_description`, or `corrected_markdown` [tests/processors/test_llm_processors.py:46-59]().
- `LLMFormProcessor`: Validates form reconstruction from corrected HTML [tests/processors/test_llm_processors.py:46-63]().
- `LLMTableProcessor`: Ensures table cell text matches LLM output [tests/processors/test_llm_processors.py:67-111]().
- `LLMImageDescriptionProcessor`: Validates that image descriptions are injected into block metadata [tests/processors/test_llm_processors.py:130-149]().
- `LLMComplexRegionProcessor`: Tests rewriting of complex layout regions [tests/processors/test_llm_processors.py:154-178]().

**Table Processing:**
`TableProcessor` is tested for its ability to generate HTML representations of tables and handle split rows [tests/processors/test_table_processor.py:10-24, 69-77](). It also includes tests to avoid redundant OCR when `force_ocr` is already enabled [tests/processors/test_table_processor.py:28-39]().

### Renderer Testing
Renderer tests validate output generation.
- **Markdown**: Checks for header formatting, pagination markers (`{0}-`), and image extraction logic [tests/renderers/test_markdown_renderer.py:9-65]().
- **Table Rendering**: Validates that complex cell content (HTML tags, math) is correctly preserved in markdown output [tests/renderers/test_markdown_renderer.py:68-89]().

## Integration Testing

The `pdf_converter` fixture enables end-to-end testing of the `PdfConverter` layer, including byte-stream inputs via `io.BytesIO` [tests/converters/test_pdf_converter.py:84-104]().

### Integration Test Data Flow

**Converter Pipeline Integration**
```mermaid
graph LR
    subgraph "Input_Space"
        FILE["File Path"]
        BYTES["io.BytesIO"]
    end

    subgraph "Marker_Entity_Space"
        CONV["PdfConverter"]
        PROC["Processors<br/>(TableProcessor, LLMSimpleBlockMetaProcessor, etc.)"]
        REND["Renderer<br/>(MarkdownRenderer, JSONRenderer)"]
    end

    subgraph "Output_Space"
        MD["MarkdownOutput"]
        META["Metadata JSON"]
    end

    FILE --> CONV
    BYTES --> CONV
    CONV --> PROC
    PROC --> REND
    REND --> MD
    REND --> META
```
Sources: [tests/converters/test_pdf_converter.py:10-104](), [tests/conftest.py:112-121]()

Sources: [tests/conftest.py:1-160](), [tests/processors/test_llm_processors.py:1-200](), [tests/builders/test_garbled_pdf.py:1-49](), [tests/builders/test_ocr_pipeline.py:1-43](), [tests/builders/test_rotated_bboxes.py:1-32](), [tests/processors/test_table_processor.py:1-77](), [tests/converters/test_pdf_converter.py:1-104](), [tests/renderers/test_markdown_renderer.py:1-89](), [tests/config/test_config.py:1-79](), [tests/builders/test_blank_page.py:1-30]()

---

# Page: Extending Marker

# Extending Marker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/marker_modal_deployment.py](examples/marker_modal_deployment.py)
- [marker/config/crawler.py](marker/config/crawler.py)
- [marker/config/parser.py](marker/config/parser.py)
- [marker/config/printer.py](marker/config/printer.py)
- [marker/providers/registry.py](marker/providers/registry.py)
- [marker/util.py](marker/util.py)
- [tests/builders/test_overriding.py](tests/builders/test_overriding.py)

</details>



This document provides a comprehensive guide for developers who want to create custom components to extend Marker's functionality. It covers the extensible architecture, component types, implementation patterns, and registration mechanisms.

For information about the core processing pipeline and existing components, see [Core Components](). For testing your custom components, see [Testing Framework]().

## Component Extension Architecture

Marker is built on a modular architecture where each processing stage can be extended through well-defined base classes. The system automatically discovers and registers custom components through reflection and configuration crawling.

### Base Component Types

The system defines primary extension points, each with a corresponding base class:

| Base Class | Purpose | Extension Point |
|------------|---------|-----------------|
| `BaseProvider` | Input document handling | New document formats [marker/providers/registry.py:6-12]() |
| `BaseBuilder` | Document structure creation | Custom layout/OCR processing [marker/config/crawler.py:7]() |
| `BaseProcessor` | Content enhancement | Specialized content processing [marker/config/crawler.py:9]() |
| `BaseRenderer` | Output generation | New output formats [marker/config/crawler.py:11]() |
| `BaseService` | External integrations | LLM services, APIs [marker/config/crawler.py:12]() |
| `BaseConverter` | Process orchestration | Custom conversion workflows [marker/config/crawler.py:8]() |

**Component Discovery Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        CONFIG_CRAWLER["ConfigCrawler"]
        BASE_BUILDER["BaseBuilder"]
        BASE_PROCESSOR["BaseProcessor"]
        BASE_CONVERTER["BaseConverter"]
        BASE_PROVIDER["BaseProvider"]
        BASE_RENDERER["BaseRenderer"]
        BASE_SERVICE["BaseService"]
        CLASS_CONFIG_MAP["class_config_map"]
    end

    subgraph "Discovery Logic"
        FIND_SUB["_find_subclasses()"]
        GATHER_ANN["_gather_super_annotations()"]
        CRAWL["_crawl_config()"]
    end

    CONFIG_CRAWLER --> CRAWL
    CRAWL --> FIND_SUB
    CRAWL --> GATHER_ANN
    
    FIND_SUB --> BASE_BUILDER
    FIND_SUB --> BASE_PROCESSOR
    FIND_SUB --> BASE_CONVERTER
    FIND_SUB --> BASE_PROVIDER
    FIND_SUB --> BASE_RENDERER
    FIND_SUB --> BASE_SERVICE

    GATHER_ANN --> CLASS_CONFIG_MAP
```

Sources: [marker/config/crawler.py:15-114]()

## Extending Processors

Processors handle specialized content enhancement tasks. They inherit from `BaseProcessor` and operate on document blocks.

### Basic Processor Structure

All processors follow this pattern, typically iterating through pages and blocks. The `ConfigCrawler` automatically picks up class attributes for the CLI [marker/config/crawler.py:43-59]().

```python
class CustomProcessor(BaseProcessor):
    # Configuration attributes with type annotations
    custom_param: Annotated[int, "Description of parameter"] = 42
    
    def __call__(self, document: Document):
        # Process document blocks
        for page in document.pages:
            # Implementation logic here
            pass
```

### Block Type Registration

If your extension introduces a new structural element, it must be added to the `BlockTypes` enum. New block classes should be registered via the `register_block_class` mechanism to ensure they can be retrieved by type during rendering or processing [marker/schema/registry.py:9-12]().

Tests demonstrate overriding standard blocks (e.g., `SectionHeader` or `Line`) with custom subclasses via the `override_map` in the configuration [tests/builders/test_overriding.py:14-29]().

Sources: [marker/schema/registry.py:9-12](), [tests/builders/test_overriding.py:14-36]()

## Extending Renderers

Renderers convert processed documents into final output formats. They inherit from `BaseRenderer` and define the output structure.

### Custom Renderer Implementation

The `ConfigParser` maps the `--output_format` CLI flag to specific renderer classes [marker/config/parser.py:144-157](). To add a new renderer, implement the `__call__` method which takes a `Document` object and returns the formatted output.

**Renderer Data Flow**

```mermaid
graph TD
    subgraph "Input Entities"
        DOC["Document"]
        CONFIG["ConfigDict"]
    end

    subgraph "Logic"
        PARSER["ConfigParser.get_renderer"]
        RENDER_CALL["Renderer.__call__"]
        STR_TO_CLS["strings_to_classes"]
    end

    subgraph "Output Formats"
        MD["MarkdownRenderer"]
        JSON["JSONRenderer"]
        HTML["HTMLRenderer"]
        CHUNKS["ChunkRenderer"]
    end

    DOC --> RENDER_CALL
    CONFIG --> PARSER
    PARSER --> STR_TO_CLS
    STR_TO_CLS --> MD
    STR_TO_CLS --> JSON
    STR_TO_CLS --> HTML
    STR_TO_CLS --> CHUNKS
```

Sources: [marker/config/parser.py:144-157](), [marker/util.py:15-21]()

## Dynamic Configuration System

Marker uses a dynamic configuration system that bridges Python classes to the CLI and JSON configs.

### The Config Crawler

The `ConfigCrawler` gathers all annotated attributes from subclasses and their superclasses via the MRO (Method Resolution Order) [marker/config/crawler.py:62-77]().

- **Attribute Discovery**: Uses `__annotations__` to find configurable settings [marker/config/crawler.py:74]().
- **Metadata Extraction**: Supports `Annotated` types to extract descriptions and default values for CLI generation [marker/config/crawler.py:49-59]().

### CustomClickPrinter

The `CustomClickPrinter` uses the `crawler.class_config_map` to dynamically append options to the Click command [marker/config/printer.py:20-39]().

1. **Shared Attributes**: Attributes common to multiple classes (e.g., `debug`) are added as global flags [marker/config/printer.py:55-69]().
2. **Class-Specific Attributes**: Attributes unique to a class are prefixed with the class name (e.g., `--PdfConverter_extract_images`) [marker/config/printer.py:84-106]().

### Configuration Assignment

The `assign_config` utility handles the actual injection of values into class instances. It supports class-specific overrides by checking for the `ClassName_attribute` pattern [marker/util.py:61-69]().

Sources: [marker/config/crawler.py:62-86](), [marker/config/printer.py:8-111](), [marker/util.py:47-70]()

## Overriding Components

Marker allows for fine-grained control over component selection via the `override_map`. This is particularly useful for replacing default logic in multiprocess environments.

The `register_block_class` function updates the global registry, ensuring that even when running in worker processes (e.g., via `mp.Pool`), the correct custom block classes are used [tests/builders/test_overriding.py:31-49]().

### Custom LLM Services

To extend Marker with a new LLM provider:
1. Inherit from `BaseService` [marker/config/crawler.py:12]().
2. Pass the full module path to the `--llm_service` flag [marker/config/parser.py:79-83]().
3. The `ConfigParser` will load the class using `strings_to_classes` [marker/config/parser.py:134-142]().

Sources: [marker/config/parser.py:79-83](), [marker/util.py:15-21](), [tests/builders/test_overriding.py:39-50]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/breaking-bug-report.md](.github/ISSUE_TEMPLATE/breaking-bug-report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/output-bug-report.md](.github/ISSUE_TEMPLATE/output-bug-report.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scripts.yml](.github/workflows/scripts.yml)
- [CLA.md](CLA.md)
- [MODEL_LICENSE](MODEL_LICENSE)
- [data/images/olmocr_bench.png](data/images/olmocr_bench.png)
- [signatures/version1/cla.json](signatures/version1/cla.json)

</details>



## Purpose and Scope

This page documents the process for contributing to the Marker project, including the Contributor License Agreement (CLA) requirement, code style guidelines, pull request workflow, and development practices. Marker is a high-speed document conversion tool, and contributions should respect its architectural boundaries (Provider → Builder → Processor → Renderer) to maintain system integrity.

---

## Contributor License Agreement (CLA)

### CLA Requirement

All contributors must sign the "Marker Contributor Agreement" (MCA) before their contributions can be merged [CLA.md:1-5](). This agreement grants Endless Labs, Inc. joint ownership of the intellectual property while ensuring the code remains available under open-source licenses [CLA.md:9-18]().

### CLA Signing Process

The project uses an automated bot (`Marker CLA Assistant`) to handle signatures via GitHub Actions [.github/workflows/cla.yml:1-16]().

```mermaid
graph TB
    PR["Create Pull Request"] --> BOT["CLA Bot Comment<br/>Posted on PR"]
    BOT --> SIGNED{"CLA Already<br/>Signed?"}
    SIGNED -->|No| COMMENT["Contributor comments:<br/>'I have read the CLA Document and I hereby sign the CLA'"]
    SIGNED -->|Yes| VERIFY["CLA Bot Verifies<br/>Signature"]
    COMMENT --> VERIFY
    VERIFY --> RECORD["Record Added to<br/>signatures/version1/cla.json"]
    RECORD --> CHECK["CLA Check Passes<br/>PR Can Be Reviewed"]
```

**Sources:** [CLA.md:1-24](), [.github/workflows/cla.yml:1-32](), [signatures/version1/cla.json:1-280]()

### CLA Signature Storage

The CLA system maintains a record of all signed contributors in `signatures/version1/cla.json`. Each entry contains metadata identifying the contributor and the specific pull request where the signature occurred.

| Field | Description |
|-------|-------------|
| `name` | GitHub username of the contributor [signatures/version1/cla.json:4]() |
| `id` | GitHub user ID [signatures/version1/cla.json:5]() |
| `comment_id` | ID of the comment where CLA was signed [signatures/version1/cla.json:6]() |
| `created_at` | Timestamp of signature [signatures/version1/cla.json:7]() |
| `repoId` | Repository ID (always 712111618 for Marker) [signatures/version1/cla.json:8]() |
| `pullRequestNo` | PR number where CLA was signed [signatures/version1/cla.json:9]() |

**Sources:** [signatures/version1/cla.json:1-280]()

---

## Code Style and Development Workflow

Marker enforces code quality through `uv` for environment management and `ruff` for linting/formatting.

### Local Environment Setup
The project has transitioned to using `uv` for dependency management and task execution [.github/workflows/ci.yml:14-22]().

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies including dev group
uv sync --frozen --group dev --extra full
```

### Pre-commit Hooks
Contributors should install pre-commit hooks to ensure `ruff` checks pass before pushing code.
- **Linter**: `ruff` with auto-fix.
- **Formatter**: `ruff-format`.

**Sources:** [.github/workflows/ci.yml:14-22](), [.github/workflows/scripts.yml:14-22]()

---

## GitHub Actions Workflows

Marker utilizes several workflows to automate testing and quality assurance.

### CI and Integration Tests
- **GPU CI Tests**: Runs the standard `pytest` suite on a `t4_gpu` runner [.github/workflows/ci.yml:6-7](). It sets `VLLM_DTYPE=float16` to accommodate T4 hardware limitations [.github/workflows/ci.yml:27]().
- **CPU CI Tests**: A subset of tests marked `@pytest.mark.cpu` runs on standard Ubuntu runners to catch breakage in non-GPU paths (e.g., `weasyprint` native libs, `pdftext`) [.github/workflows/ci.yml:33-53]().
- **CLI Script Tests**: Verifies entry point scripts including `marker_single` and `marker` (batch mode) [.github/workflows/scripts.yml:27-32](). It also validates the `--use_llm` flag by checking for unexpected `UserWarning` outputs [.github/workflows/scripts.yml:33-42]().

### Release and Publication
When a new tag matching `v*.*.*` is pushed, the `publish.yml` workflow triggers [.github/workflows/publish.yml:2-5]():
1. **Build**: Packages the project using `uv build` [.github/workflows/publish.yml:19]().
2. **Publish**: Uploads to PyPI using `uv publish` and the `PYPI_TOKEN` secret [.github/workflows/publish.yml:23]().

**Sources:** [.github/workflows/ci.yml:1-54](), [.github/workflows/scripts.yml:1-43](), [.github/workflows/publish.yml:1-24]()

---

## Issue Reporting

When contributing bug reports, please use the provided templates to ensure maintainers have sufficient context.

| Template Type | Purpose | Key Requirements |
|---------------|---------|------------------|
| **Output Bug** | Poor conversion quality | Input PDF, Generated MD/HTML, Expected Output [.github/ISSUE_TEMPLATE/output-bug-report.md:1-58]() |
| **Breaking Bug** | Crashes, OOM, Exceptions | Stack trace, Environment details (Marker/Surya/PyTorch versions) [.github/ISSUE_TEMPLATE/breaking-bug-report.md:1-63]() |
| **Feature Request** | Suggesting enhancements | Problem description, Proposed solution, Alternatives considered [.github/ISSUE_TEMPLATE/feature_request.md:1-25]() |

---

## Pull Request Guidelines

1. **Tests**: All PRs must pass both `tests` (GPU) and `tests-cpu` (CPU) workflows [.github/workflows/ci.yml:6-53]().
2. **Benchmarking**: If a PR modifies the conversion pipeline, contributors should run local benchmarks to ensure no regression in TEDS or edit distance scores.
3. **CLI Consistency**: Any new configuration options must be added via the `pydantic-settings` based config system to ensure they are automatically exposed to the CLI.
4. **Licensing**: Ensure your GitHub username is recorded in `signatures/version1/cla.json` by interacting with the CLA bot [.github/workflows/cla.yml:28]().

**Sources:** [.github/workflows/ci.yml:1-54](), [.github/workflows/cla.yml:1-32](), [signatures/version1/cla.json:1-280]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/builders/line.py](marker/builders/line.py)
- [marker/builders/ocr.py](marker/builders/ocr.py)
- [marker/builders/structure.py](marker/builders/structure.py)
- [marker/config/parser.py](marker/config/parser.py)
- [marker/config/printer.py](marker/config/printer.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/equation.py](marker/processors/equation.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/processors/page_header.py](marker/processors/page_header.py)
- [marker/processors/table.py](marker/processors/table.py)
- [marker/processors/table_recon.py](marker/processors/table_recon.py)
- [marker/providers/__init__.py](marker/providers/__init__.py)
- [marker/providers/image.py](marker/providers/image.py)
- [marker/providers/pdf.py](marker/providers/pdf.py)
- [marker/renderers/chunk.py](marker/renderers/chunk.py)
- [marker/renderers/json.py](marker/renderers/json.py)
- [marker/renderers/markdown.py](marker/renderers/markdown.py)
- [marker/schema/__init__.py](marker/schema/__init__.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/blocks/equation.py](marker/schema/blocks/equation.py)
- [marker/schema/document.py](marker/schema/document.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/schema/polygon.py](marker/schema/polygon.py)
- [marker/schema/registry.py](marker/schema/registry.py)
- [marker/schema/text/line.py](marker/schema/text/line.py)
- [marker/schema/text/span.py](marker/schema/text/span.py)
- [marker/services/__init__.py](marker/services/__init__.py)
- [marker/services/claude.py](marker/services/claude.py)
- [marker/services/gemini.py](marker/services/gemini.py)
- [marker/services/ollama.py](marker/services/ollama.py)
- [marker/services/openai.py](marker/services/openai.py)
- [marker/settings.py](marker/settings.py)
- [marker/utils/image.py](marker/utils/image.py)
- [pyproject.toml](pyproject.toml)
- [tests/renderers/test_chunk_renderer.py](tests/renderers/test_chunk_renderer.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Marker codebase. It serves as a reference for onboarding engineers to bridge the gap between document processing theory and the specific implementation in the code.

## Core Architectural Terms

### Provider
An abstraction layer responsible for the initial ingestion of raw document formats. It extracts basic text, coordinates, and images before any structural analysis occurs.
*   **Implementation**: `BaseProvider` [marker/providers/__init__.py:12-14]().
*   **Key Classes**: `PdfProvider` [marker/providers/pdf.py:29-31](), which uses `pdftext` and `pypdfium2` to extract raw characters and lines [marker/providers/pdf.py:209-215]().
*   **Data Flow**: Providers output `ProviderPageLines` [marker/providers/__init__.py:17-17](), which are consumed by `LineBuilder` to establish the initial text layer [marker/builders/line.py:148-149]().

### Builder
Components that progressively construct the `Document` object by adding structural layers. Unlike Processors, Builders typically interact with external ML models or raw Provider data to populate the initial `Document` structure.
*   **Implementation**: `BaseBuilder` [marker/builders/__init__.py:1-5]().
*   **Key Classes**: 
    *   `LayoutBuilder`: Performs layout detection using Surya models (`LayoutPredictor` or `FastLayoutPredictor`) [marker/builders/layout.py:76-83]().
    *   `LineBuilder`: Decides per page whether embedded text is valid or needs OCR, and merges provider lines into the document [marker/builders/line.py:18-23]().
    *   `OcrBuilder`: OCRs pages or individual blocks where embedded text is unusable, rebuilding structure from VLM results [marker/builders/ocr.py:28-36]().

### Processor
A modular component that modifies or enhances an existing `Document` object. Processors handle specific logic like table reconstruction, equation conversion, or structural cleanup.
*   **Implementation**: `BaseProcessor` [marker/processors/__init__.py:11-13]().
*   **Key Classes**: `TableProcessor` [marker/processors/table.py:22-33](), `EquationProcessor` [marker/processors/equation.py:18-23](), `CodeProcessor` [marker/converters/pdf.py:86-86]().

### Renderer
The final stage of the pipeline that transforms the internal `Document` representation into a user-facing format.
*   **Implementation**: `BaseRenderer` [marker/renderers/__init__.py:10-12]().
*   **Key Classes**: `MarkdownRenderer` [marker/renderers/markdown.py:44-44](), which utilizes the `Markdownify` engine [marker/renderers/markdown.py:58-73]() to convert HTML representations into clean Markdown.

---

## Technical Concepts & Jargon

### Artifact Dict
A central dictionary passed through the converter lifecycle. It stores and shares heavy dependencies like ML models (Surya) and service instances (LLM clients) across different processors and builders to avoid redundant loading.
*   **Usage**: Initialized and populated in `PdfConverter` [marker/converters/pdf.py:151-161]().

### Block / BlockType
The fundamental unit of the Marker data model. Every piece of content (Text, Table, Equation) is a `Block`. `BlockTypes` is an Enum defining these categories.
*   **Implementation**: `Block` [marker/schema/blocks/base.py:15-17](), `BlockTypes` [marker/schema/blocks/base.py:20-45]().

### Hybrid Mode / Use LLM
A configuration where Marker supplements its standard pipeline with Large Language Models (LLMs) to handle complex structural tasks like table merging, form extraction, or handwriting recognition.
*   **Trigger**: The `--use_llm` flag [README.md:53-53]().
*   **Logic**: Enabled via the `use_llm` attribute in `PdfConverter` [marker/converters/pdf.py:71-74]().

### PolygonBox
A geometry utility used to represent and manipulate coordinates. It supports rescaling between different coordinate spaces (e.g., rescaled from PDF points to high-res image pixels for OCR).
*   **Implementation**: `PolygonBox` [marker/schema/polygon.py:15-17]().
*   **Usage**: Rescaling for table OCR crops [marker/processors/table.py:137-138]() and layout block expansion [marker/builders/layout.py:182-182]().

### Surya
The suite of specialized ML models used by Marker for layout detection, text detection, and OCR.
*   **Integration**: Used via classes like `RecognitionPredictor` [marker/builders/ocr.py:70-71]() and `LayoutPredictor` [marker/builders/layout.py:82-83]().

---

## Natural Language to Code Entity Mapping

### Pipeline Construction Diagram
This diagram bridges the conceptual "Pipeline" to the specific code entities in `PdfConverter` that execute it.

```mermaid
graph TD
    subgraph "Input Processing"
        [DocumentPath] --> [provider_from_filepath]
        [provider_from_filepath] --> [PdfProvider]
    end

    subgraph "Document Construction (Builders)"
        [PdfProvider] --> [LayoutBuilder]
        [LayoutBuilder] --> [LineBuilder]
        [LineBuilder] --> [OcrBuilder]
        [OcrBuilder] --> [StructureBuilder]
    end

    subgraph "Enhancement (Processors)"
        [StructureBuilder] --> [TableProcessor]
        [TableProcessor] --> [EquationProcessor]
        [EquationProcessor] --> [LLMTableProcessor_Optional]
    end

    subgraph "Output Generation (Renderers)"
        [LLMTableProcessor_Optional] --> [MarkdownRenderer]
        [MarkdownRenderer] --> [Markdownify]
    end
```
**Sources**: [marker/converters/pdf.py:82-111](), [marker/converters/pdf.py:17-21](), [marker/renderers/markdown.py:58-73]()

### Data Model Hierarchy
Mapping the logical structure of a document to the Pydantic classes in the schema.

```mermaid
classDiagram
    class Document {
        +List~PageGroup~ pages
        +get_block(block_id)
    }
    class PageGroup {
        +int page_id
        +List~BlockId~ structure
        +add_full_block(block)
        +get_image(highres)
    }
    class Block {
        +BlockId id
        +PolygonBox polygon
        +BlockTypes block_type
        +str html
    }
    class Text {
        +str text
    }
    class PageGroup {
        +dict pdftext_page
    }

    Document "1" *-- "many" PageGroup : contains
    PageGroup "1" *-- "many" Block : references via structure
    Block <|-- Text
```
**Sources**: [marker/schema/document.py:15-20](), [marker/schema/groups/page.py:20-36](), [marker/schema/blocks/base.py:15-17]()

---

## Abbreviations

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **OCR** | Optical Character Recognition | Triggered by `OcrBuilder` or `EquationProcessor` when text-layer data is insufficient [marker/builders/ocr.py:30-36](), [marker/processors/equation.py:41-46](). |
| **VLM** | Vision Language Model | Refers to the Surya recognition model used for full-page or block-level OCR [marker/builders/ocr.py:30-31](). |
| **MPS** | Metal Performance Shaders | Apple Silicon GPU acceleration support checked in settings [marker/settings.py:42-43](). |
| **Bbox** | Bounding Box | Rectangular coordinates `[x1, y1, x2, y2]` derived from `PolygonBox` [marker/schema/polygon.py:15-17](). |
| **TOC** | Table of Contents | Structural block type handled by `DocumentTOCProcessor` [marker/processors/document_toc.py:1-5](). |

**Sources**:
*   `PdfProvider` and `OcrBuilder`: [marker/providers/pdf.py](), [marker/builders/ocr.py]()
*   `LineBuilder`: [marker/builders/line.py]()
*   `TableProcessor`: [marker/processors/table.py]()
*   `MarkdownRenderer`: [marker/renderers/markdown.py]()
*   `Settings`: [marker/settings.py]()
*   `Document` and `PageGroup`: [marker/schema/document.py](), [marker/schema/groups/page.py]()
*   `PdfConverter`: [marker/converters/pdf.py]()