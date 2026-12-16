<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 3 User Guide · fetched 2026-11-19 -->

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

