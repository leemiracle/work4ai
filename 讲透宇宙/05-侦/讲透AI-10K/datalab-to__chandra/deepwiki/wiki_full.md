# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a high-level introduction to the Chandra OCR system, including its purpose, architecture, and core components. It serves as an entry point for understanding how the system processes documents into structured output formats.

For installation and setup instructions, see [Installation](). For detailed architectural documentation, see [Architecture](). For information on using specific tools and interfaces, see [User Guide]().

## Purpose and Scope

Chandra is a state-of-the-art OCR (Optical Character Recognition) system designed to convert complex documents—including handwriting, tables, mathematical equations, and forms—into structured digital formats. The system outputs Markdown, HTML, and JSON representations while preserving layout information through bounding box coordinates for all text elements.

The codebase is implemented as a Python package (`chandra-ocr`) with multiple interfaces: command-line tools, a web application, a visual debugging tool, and server deployment scripts.

**Sources:** [README.md:16-19](), [pyproject.toml:1-5]()

## Core Capabilities

Chandra 2 introduces significant improvements to math, tables, layout, and multilingual OCR. It processes the following document types:

| Document Type | Features Handled |
|--------------|------------------|
| **Handwriting** | Cursive and print handwriting, handwritten notes, filled forms |
| **Tables** | Structure preservation for complex and financial tables |
| **Mathematical Content** | LaTeX/KaTeX rendering for textbook content and handwritten math |
| **Forms** | Registration forms, lease agreements, and checkboxes |
| **Complex Layouts** | Multi-column documents, charts, and chemistry diagrams |

The system supports 90+ languages and maintains spatial layout information through bounding boxes.

**Sources:** [README.md:20-35](), [README.md:77-95](), [FULL_BENCHMARKS.md:1-106]()

## System Architecture

The following diagram shows the overall system architecture with entry points, core processing pipeline, and external services:

Title: Chandra System Architecture
```mermaid
graph TB
    subgraph EntryPoints["Entry Points (chandra.scripts)"]
        CLI["chandra CLI<br/>(cli.py)"]
        WebApp["chandra_app<br/>(run_app.py)"]
        Screenshot["chandra_screenshot<br/>(screenshot_app.py)"]
        VLLMScript["chandra_vllm<br/>(vllm.py)"]
    end
    
    subgraph CorePipeline["Core Processing Pipeline"]
        InputMod["chandra.input<br/>load_file()<br/>load_pdf_images()"]
        Manager["InferenceManager<br/>(chandra.model.manager)"]
        OutputMod["chandra.output<br/>parse_layout()<br/>parse_markdown()<br/>parse_html()"]
    end
    
    subgraph Backends["Inference Backends"]
        HFBackend["HF Backend<br/>(chandra.model.hf)<br/>load_model()<br/>generate_hf()"]
        VLLMBackend["vLLM Backend<br/>(chandra.model.vllm)<br/>generate_vllm()"]
    end
    
    subgraph Config["Configuration & Data"]
        Settings["Settings<br/>(chandra.settings)<br/>Pydantic BaseSettings"]
        Prompts["chandra.prompts<br/>PROMPT_MAPPING"]
        Schemas["chandra.model.schema<br/>BatchInputItem<br/>BatchOutputItem<br/>GenerationResult"]
    end
    
    subgraph External["External Services"]
        HFHub["HuggingFace Hub<br/>datalab-to/chandra"]
        VLLMServer["vLLM Server<br/>localhost:8000"]
    end
    
    CLI --> InputMod
    WebApp --> InputMod
    Screenshot --> InputMod
    
    InputMod --> Manager
    Manager --> HFBackend
    Manager --> VLLMBackend
    
    HFBackend --> OutputMod
    VLLMBackend --> OutputMod
    
    HFBackend --> HFHub
    VLLMBackend --> VLLMServer
    VLLMScript -.launches.-> VLLMServer
    
    Settings -.configures.-> Manager
    Settings -.configures.-> InputMod
    Prompts -.provides.-> Manager
    Schemas -.defines.-> Manager
    
    OutputMod --> CLI
    OutputMod --> WebApp
    OutputMod --> Screenshot
```

**System Architecture Diagram:** This diagram maps entry points to their module paths and shows how data flows through the core pipeline (input → inference → output) with two alternative inference backends.

The `InferenceManager` serves as the orchestration layer that abstracts the choice between local HuggingFace inference and remote vLLM API calls. All configuration flows from the `chandra.settings` module, which uses Pydantic for validation and environment variable management.

**Sources:** [pyproject.toml:44-48](), [README.md:123-145]()

## Entry Points

Chandra provides four command-line entry points defined in `pyproject.toml`:

### Command-Line Tools

| Command | Module Path | Purpose |
|---------|-------------|---------|
| `chandra` | `chandra.scripts.cli:main` | Batch document processing CLI |
| `chandra_app` | `chandra.scripts.run_app:main` | Streamlit web interface for interactive OCR |
| `chandra_screenshot` | `chandra.scripts.screenshot_app:main` | Visual debugging tool for layout visualization |
| `chandra_vllm` | `chandra.scripts.vllm:main` | Docker-based vLLM server launcher |

**Sources:** [pyproject.toml:44-48](), [README.md:43-61]()

### Python API

Programmatic access is available through the `InferenceManager` class:

```python
from chandra.model import InferenceManager
from chandra.input import load_pdf_images

manager = InferenceManager(method="hf")
images = load_pdf_images("document.pdf")
results = manager.generate(images)
```

**Sources:** [README.md:130-135]()

## Dual Inference Backend Architecture

Chandra implements two inference backends to balance local development needs with production performance:

Title: Inference Backend Routing
```mermaid
graph LR
    subgraph Application["Application Layer"]
        Client["Client Code<br/>(CLI, Web, API)"]
    end
    
    subgraph Orchestration["Orchestration"]
        IM["InferenceManager<br/>(chandra.model.manager)<br/>generate()"]
    end
    
    subgraph HFPath["HuggingFace Path (method='hf')"]
        LoadModel["load_model()<br/>(chandra.model.hf)"]
        HFModel["Qwen3VL Model<br/>Cached in memory"]
        GenerateHF["generate_hf()<br/>Local GPU inference"]
    end
    
    subgraph VLLMPath["vLLM Path (method='vllm')"]
        GenerateVLLM["generate_vllm()<br/>(chandra.model.vllm)"]
        OpenAIClient["OpenAI API Client<br/>HTTP requests"]
        RetryLogic["detect_repeat_token()<br/>Retry mechanism"]
    end
    
    subgraph ExternalServices["External Services"]
        HFHub["HuggingFace Hub<br/>Model weights"]
        VLLMServer["vLLM Server<br/>localhost:8000/v1"]
    end
    
    Client --> IM
    IM -->|"method='hf'"| LoadModel
    IM -->|"method='vllm'"| GenerateVLLM
    
    LoadModel --> HFModel
    LoadModel --> HFHub
    HFModel --> GenerateHF
    
    GenerateVLLM --> OpenAIClient
    GenerateVLLM --> RetryLogic
    OpenAIClient --> VLLMServer
```

### HuggingFace Backend (`method='hf'`)

- **Module:** `chandra.model.hf`
- **Characteristics:**
  - Loads model into memory at initialization using `torch` and `transformers`.
  - Direct local inference using `Qwen3VL` architecture.
  - Requires `chandra-ocr[hf]` extra.
  - Recommended for single-page or development tasks.

### vLLM Backend (`method='vllm'`)

- **Module:** `chandra.model.vllm`
- **Characteristics:**
  - Stateless HTTP API calls to an external vLLM server.
  - Uses OpenAI-compatible API via the `openai` Python client.
  - Features specialized retry logic with `detect_repeat_token()` to handle hallucination.
  - Highly recommended for batch processing and production.

**Sources:** [README.md:130-145](), [README.md:162-168](), [pyproject.toml:26-32]()

## Processing Pipeline

The following diagram traces data transformation from input files to structured output:

Title: Chandra Data Flow Pipeline
```mermaid
flowchart LR
    subgraph Input["Input Stage"]
        Files["PDF/Image Files"]
        LoadFile["load_file()<br/>(chandra.input)"]
        Images["PIL.Image objects"]
    end
    
    subgraph Preparation["Batch Preparation"]
        BatchInput["BatchInputItem<br/>(chandra.model.schema)"]
    end
    
    subgraph Inference["Inference"]
        Manager["InferenceManager.generate()"]
        Backend["Backend<br/>(HF or vLLM)"]
        Result["GenerationResult<br/>(chandra.model.schema)"]
    end
    
    subgraph PostProcessing["Post-Processing"]
        ParseLayout["parse_layout()<br/>(chandra.output)"]
        ParseMD["parse_markdown()"]
        ParseHTML["parse_html()"]
        ExtractImages["extract_images()"]
    end
    
    subgraph Output["Output"]
        BatchOutput["BatchOutputItem<br/>(chandra.model.schema)"]
        FileSystem["File System<br/>.md / .html / _metadata.json"]
    end
    
    Files --> LoadFile
    LoadFile --> Images
    Images --> BatchInput
    BatchInput --> Manager
    Manager --> Backend
    Backend --> Result
    Result --> ParseLayout
    Result --> ParseMD
    Result --> ParseHTML
    Result --> ExtractImages
    ParseLayout --> BatchOutput
    ParseMD --> BatchOutput
    ParseHTML --> BatchOutput
    ExtractImages --> BatchOutput
    BatchOutput --> FileSystem
```

### Pipeline Stages

1. **Input Stage:** Files are ingested via `load_file()` or `load_pdf_images()`, which handles PDF flattening and DPI scaling.
2. **Batch Preparation:** Images are encapsulated in `BatchInputItem` objects.
3. **Inference:** The `InferenceManager` dispatches batches to the selected backend, returning `GenerationResult` objects containing raw text and token counts.
4. **Post-Processing:** Raw model output is parsed into structured formats:
   - `parse_layout()`: Extracts `LayoutBlock` objects with normalized bounding boxes.
   - `parse_markdown()`: Converts the model's internal representation to standard Markdown.
   - `parse_html()`: Generates semantic HTML.
5. **Output:** Results are aggregated into `BatchOutputItem` and written to the filesystem as Markdown, HTML, and Metadata JSON.

**Sources:** [README.md:146-153](), [pyproject.toml:12-24]()

## Data Schemas

The system uses Pydantic schemas defined in `chandra.model.schema` to enforce type safety:

| Schema | Purpose | Key Fields |
|--------|---------|------------|
| `BatchInputItem` | Input to inference | `image`, `prompt_type` |
| `GenerationResult` | Raw inference output | `raw`, `token_count` |
| `LayoutBlock` | Structural element | `bbox`, `label`, `content` |
| `BatchOutputItem` | Final output container | `markdown`, `html`, `chunks`, `images` |

**Sources:** Referenced from architecture diagrams and data flow logic.

## Output Formats

Each processed document results in a subdirectory containing:
- **`<filename>.md`**: Markdown output with KaTeX support.
- **`<filename>.html`**: HTML output preserving layout via semantic tags.
- **`<filename>_metadata.json`**: Detailed metadata including page info and token counts.
- **`images/`**: A directory containing extracted figures and diagrams.

**Sources:** [README.md:146-153]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page guides you through installing Chandra, running your first OCR task, and understanding the basic workflow. The goal is to get you processing documents within minutes.

**Child Pages:**
- [Installation](#2.1) — Detailed installation instructions for different environments and use cases, including optional extras (hf, app, all) and uv package manager usage.
- [Quick Start Guide](#2.2) — Walk through basic OCR processing examples using CLI and Python API, covering both vLLM and HuggingFace backends.
- [Configuration](#2.3) — Overview of configuration options and basic setup, linking to the detailed Settings System and Environment Variables pages.

---

## Prerequisites

Before installing Chandra, ensure you have:

| Requirement | Specification | Notes |
|-------------|--------------|-------|
| **Python** | 3.10 or higher | Defined in `requires-python` [pyproject.toml:6-6]() |
| **GPU** | CUDA-compatible (recommended) | Required for `--method hf`, optional for `--method vllm` [README.md:112-113]() |
| **Disk Space** | ~10GB | Model weights downloaded to HuggingFace cache |
| **RAM** | 16GB+ | For local HuggingFace inference |

Sources: [pyproject.toml:6-6](), [README.md:106-113]()

---

## Quick Installation

Install Chandra using pip:

```bash
pip install chandra-ocr
```

This installs the `chandra-ocr` package and registers four command-line entry points:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `chandra` | Main OCR CLI | [chandra/scripts/cli.py:main()]() |
| `chandra_vllm` | Launch vLLM server | [chandra/scripts/vllm.py:main()]() |
| `chandra_app` | Web interface | [chandra/scripts/run_app.py:main()]() |
| `chandra_screenshot` | Visual debugger | [chandra/scripts/screenshot_app.py:main()]() |

**Alternative: Install from Source**

```bash
git clone https://github.com/datalab-to/chandra.git
cd chandra
uv sync
source .venv/bin/activate
```

For detailed installation including optional dependencies like `hf` (HuggingFace) or `app` (Streamlit), see [Installation](#2.1).

Sources: [README.md:101-121](), [pyproject.toml:44-48]()

---

## Your First OCR Task

The fastest way to start is using the HuggingFace backend, which requires no server setup (but requires `pip install chandra-ocr[hf]`):

```bash
# Process a PDF or image file
chandra input.pdf ./output --method hf

# The command executes this flow:
# 1. chandra/scripts/cli.py:main() - Entry point
# 2. chandra/input.py:load_file() - Load PDF/image
# 3. chandra/model/__init__.py:InferenceManager.generate() - Orchestrate inference
# 4. chandra/model/hf.py:generate_hf() - Run local model
# 5. chandra/output.py:save_merged_output() - Write results
```

**Workflow Overview:**

```mermaid
graph LR
    CLI["chandra CLI<br/>cli.py:main()"]
    Input["load_file()<br/>input.py"]
    Manager["InferenceManager<br/>chandra/model/__init__.py"]
    HF["generate_hf()<br/>chandra/model/hf.py<br/>Qwen3VLForConditionalGeneration"]
    Output["save_merged_output()<br/>chandra/output.py"]
    Files["output/input/<br/>*.md, *.html, *.json"]
    
    CLI --> Input
    Input --> Manager
    Manager -->|"method='hf'"| HF
    HF --> Output
    Output --> Files
```

**First Run Notes:**
- Model weights download automatically from `datalab-to/chandra` on HuggingFace.
- Download location and device are controlled by `Settings` (e.g., `MODEL_CHECKPOINT`, `TORCH_DEVICE`).

Sources: [README.md:129-135](), [chandra/scripts/cli.py:45-45](), [chandra/model/hf.py:1-5]()

---

## Understanding Output

Each processed document generates a subdirectory with multiple output formats:

```
output/
└── input/                          # Created by save_merged_output()
    ├── input.md                    # parse_markdown() - Plain text
    ├── input.html                  # parse_html() - Structured HTML
    ├── input_metadata.json         # BatchOutputItem serialized
    └── images/                     # extract_images()
        ├── image_0.webp
        └── image_1.webp
```

**Output Format Overview:**

| File | Content | Use Case |
|------|---------|----------|
| `*.md` | Markdown with KaTeX math | Text editors, documentation |
| `*.html` | HTML with `data-bbox` attributes | Web rendering, layout analysis |
| `*_metadata.json` | Layout blocks, token counts | Data pipelines, analytics |
| `images/*.webp` | Cropped image regions | Extracted diagrams, photos |

The HTML output includes spatial metadata (bounding boxes) extracted by the model, allowing for precise reconstruction of document layout. For detailed format specifications, see [Output Formats](#3.5).

Sources: [README.md:146-153](), [chandra/output.py:1-10]()

---

## Choosing Your Inference Method

Chandra supports two inference backends, controlled by the `--method` parameter:

**Method Comparison:**

```mermaid
graph TB
    CLI["chandra input.pdf output/"]
    
    subgraph "HuggingFace Method (--method hf)"
        HF_Entry["generate_hf()<br/>chandra/model/hf.py"]
        HF_Model["Qwen3VLForConditionalGeneration<br/>transformers"]
        HF_Device["Local GPU/CPU<br/>SETTINGS.TORCH_DEVICE"]
    end
    
    subgraph "vLLM Method (--method vllm)"
        VLLM_Entry["generate_vllm()<br/>chandra/model/vllm.py"]
        VLLM_Client["openai.OpenAI<br/>HTTP client"]
        VLLM_Server["vLLM Server<br/>chandra_vllm"]
        VLLM_Retry["detect_repeat_token()<br/>chandra/model/util.py"]
    end
    
    CLI -->|"method='hf'"| HF_Entry
    CLI -->|"method='vllm'"| VLLM_Entry
    
    HF_Entry --> HF_Model
    HF_Model --> HF_Device
    
    VLLM_Entry --> VLLM_Client
    VLLM_Client --> VLLM_Server
    VLLM_Entry --> VLLM_Retry
```

| Feature | `--method hf` | `--method vllm` |
|---------|--------------|-----------------|
| **Setup** | Zero config (local) | Requires `chandra_vllm` server |
| **Batch Size** | 1 (default) | 28 (default) [README.md:144-144]() |
| **Best For** | Quick testing, development | Production, batch processing |

For production workloads, launch the vLLM server first via `chandra_vllm`. This method includes quality checks via `detect_repeat_token()` to handle degenerate outputs. See [vLLM Backend](#5.3) for details.

Sources: [README.md:130-144](), [chandra/model/hf.py:1-5](), [chandra/model/vllm.py:1-5](), [chandra/model/util.py:1-5]()

---

## Basic Configuration

Chandra uses environment variables managed by the `Settings` class in `chandra/settings.py`.

**Essential Settings:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `MODEL_CHECKPOINT` | `datalab-to/chandra` | HuggingFace model path |
| `VLLM_API_BASE` | `http://localhost:8000/v1` | vLLM server URL |
| `MAX_OUTPUT_TOKENS` | `12384` | Token limit per page |

Create a `local.env` file in your project directory to override these values. For complete configuration reference, see [Configuration](#2.3).

Sources: [pyproject.toml:20-20](), [README.md:139-140]()

---

## Additional Interfaces

Beyond the CLI, Chandra provides two interactive interfaces:

**Web Application:**
```bash
chandra_app
```
Launch the interactive Streamlit demo for single-page processing and visualization. [README.md:154-160]().

**Screenshot Tool:**
```bash
chandra_screenshot
```
Launch the Flask-based visual debugging tool for analyzing layout overlays. [pyproject.toml:47-47]().

For detailed guides, see [Web Application](#3.2) and [Screenshot Tool](#3.3).

Sources: [pyproject.toml:44-48](), [README.md:58-61]()

---

## Python API

Use Chandra programmatically:

```python
from chandra.model import InferenceManager
from chandra.input import load_pdf_images

# Initialize manager
manager = InferenceManager(method="hf")

# Load document pages
images = load_pdf_images("document.pdf")

# Run OCR inference
results = manager.generate(images)

# results[0].markdown contains the OCR text
```

For architecture details, see [Inference Manager](#5.1) and [Data Schemas](#4.3).

Sources: [chandra/model/__init__.py:1-10](), [chandra/input.py:1-10]()

---

## Alternative: Hosted API

If you prefer not to manage infrastructure, use the hosted Datalab API at [datalab.to](https://www.datalab.to/), which is more accurate and faster. A free playground is available for testing without installation.

Sources: [README.md:38-41]()

---

## Next Steps

1. **Installation Details**: See [Installation](#2.1) for dependency management and system requirements.
2. **Comprehensive Examples**: See [Quick Start Guide](#2.2) for more usage patterns.
3. **Configuration Reference**: See [Configuration](#2.3) for all environment variables.
4. **Architecture Deep Dive**: See [Architecture](#4) to understand the system design.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides detailed installation instructions for Chandra OCR. It covers package installation, dependency management, and environment setup for both production usage and development workflows, including the use of the `uv` package manager and optional dependency groups.

## Prerequisites

### Python Version

Chandra requires Python 3.10 or higher. The project is configured to support modern Python features and type hinting.

| Requirement | Version | Source |
|------------|---------|--------|
| Python | ≥3.10 | [pyproject.toml:6-6]() |

### System Dependencies

For PDF processing and image manipulation, certain system-level libraries are required by underlying dependencies like `pypdfium2` and `Pillow`.

On Ubuntu/Debian systems, ensure the following are installed:
```bash
apt-get update
apt-get install -y \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    shared-mime-info
```

These libraries support the rendering pipeline defined in `chandra/input.py` [chandra/input.py:1-1]().

## Installation Methods

### Method 1: Using uv (Recommended)

The project uses `uv` for high-performance dependency management and reproducible builds via the `uv.lock` file [uv.lock:1-1]().

**For Development:**
```bash
git clone https://github.com/datalab-to/chandra.git
cd chandra
uv sync --all-extras
source .venv/bin/activate
```

The `uv sync` command:
1. Resolves dependencies from [pyproject.toml:12-24]().
2. Respects the exact versions in `uv.lock` [uv.lock:15-32]().
3. Installs optional extras like `hf` and `app` [pyproject.toml:26-38]().
4. Creates a virtual environment in `.venv/`.

### Method 2: Standard pip Installation

You can install the core package or specific extras using `pip`:

```bash
# Core installation (CLI only)
pip install .

# Full installation (HuggingFace + Web App)
pip install ".[all]"
```

## Dependency Groups & Extras

Chandra categorizes dependencies into optional groups to minimize the installation footprint based on your use case.

| Group | Dependencies | Purpose | Source |
|-------|--------------|---------|--------|
| **Core** | `beautifulsoup4`, `click`, `markdownify`, `openai`, `pypdfium2`, `pydantic-settings` | CLI and basic processing | [pyproject.toml:12-24]() |
| **hf** | `torch`, `torchvision`, `transformers`, `accelerate` | Local model inference (HuggingFace) | [pyproject.toml:27-32]() |
| **app** | `streamlit` | Running the interactive web UI | [pyproject.toml:33-35]() |
| **all** | Includes `hf` and `app` | Full feature set | [pyproject.toml:36-38]() |
| **dev** | Includes `all`, `flask`, `pytest`, `pre-commit` | Development and testing | [pyproject.toml:54-59]() |

## CLI Entry Points

Upon installation, several executable commands are registered via `project.scripts` [pyproject.toml:44-48]().

```mermaid
graph TD
    subgraph "CLI Entry Points"
        CH["chandra"]
        APP["chandra_app"]
        SCR["chandra_screenshot"]
        VLLM["chandra_vllm"]
    end

    subgraph "Code Implementation"
        CLI_M["chandra.scripts.cli:main"]
        APP_M["chandra.scripts.run_app:main"]
        SCR_M["chandra.scripts.screenshot_app:main"]
        VLLM_M["chandra.scripts.vllm:main"]
    end

    CH --> CLI_M
    APP --> APP_M
    SCR --> SCR_M
    VLLM --> VLLM_M
```

**Sources:** [pyproject.toml:44-48]()

## Backend-Specific Setup

Chandra supports two primary inference paths. Your installation choices depend on which backend you intend to use.

### HuggingFace (Local GPU)
Requires the `hf` extra [pyproject.toml:27-32](). This backend uses `HuggingFaceBackend` to load models locally via `transformers` [chandra/model/hf.py:1-1]().

- **Flash Attention**: While not in `pyproject.toml`, installing `flash-attn` is highly recommended for performance.
- **VRAM**: A minimum of 16GB-24GB VRAM is recommended for the default Qwen3-VL models.

### vLLM (Remote/Containerized)
Does not require local `torch` or `transformers` if you are only running the client. It communicates with a vLLM server via the `VLLMBackend` [chandra/model/vllm.py:1-1]() using the `openai` Python client [pyproject.toml:17-17]().

## System Architecture Overview

The following diagram maps the installation components to the internal code structure.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Input Processing"
        "Inference Engine"
        "Output Formatting"
        "Configuration"
    end

    subgraph "Code Entity Space"
        "chandra.input"["chandra/input.py"]
        "chandra.model"["chandra/model/manager.py"]
        "chandra.output"["chandra/output.py"]
        "chandra.settings"["chandra/settings.py"]
    end

    "Input Processing" -.-> "chandra.input"
    "Inference Engine" -.-> "chandra.model"
    "Output Formatting" -.-> "chandra.output"
    "Configuration" -.-> "chandra.settings"
```

**Sources:** [chandra/input.py:1-1](), [chandra/model/manager.py:1-1](), [chandra/output.py:1-1](), [chandra/settings.py:1-1]()

## Verification

To verify the installation, run the help command for the main CLI:

```bash
chandra --help
```

You can also verify the settings initialization and environment loading:

```python
from chandra.settings import settings
print(settings.IMAGE_DPI)
```

This confirms that `pydantic-settings` and `python-dotenv` are correctly parsing the environment [chandra/settings.py:1-1]().

**Sources:** [pyproject.toml:19-22](), [chandra/settings.py:1-1]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/scripts/cli.py](chandra/scripts/cli.py)

</details>



This guide walks through the basic steps to process your first document with Chandra, understand the output structure, and learn the essential CLI options. For detailed installation instructions, see [Installation](#2.1). For advanced configuration options, see [Configuration](#2.3). For comprehensive CLI documentation, see [Command-Line Interface](#3.1).

## Overview

Chandra provides a command-line tool called `chandra` that processes images and PDFs into structured formats (Markdown, HTML, JSON). The system supports two inference methods:

| Method | Backend | Use Case | Default Batch Size |
|--------|---------|----------|-------------------|
| `vllm` | Remote vLLM server | Production, batch processing | 28 pages |
| `hf` | Local HuggingFace | Single-machine, development | 1 page |

The `vllm` method is the default and recommended for most users due to superior throughput and parallel processing capabilities [chandra/scripts/cli.py:128-132](), [chandra/scripts/cli.py:203-205]().

## Basic Usage with vLLM

The simplest workflow requires two steps: starting the vLLM server and processing documents.

### Step 1: Start the vLLM Server

```bash
chandra_vllm
```

This launches the vLLM inference server. The server remains running until you stop it [README.md:162-168]().

Sources: [README.md:50-51](), [README.md:162-168]()

### Step 2: Process a Document

```bash
chandra input.pdf ./output
```

This command processes `input.pdf` and saves results to the `./output` directory [README.md:52](). The system automatically uses the `vllm` method by default [chandra/scripts/cli.py:130]().

**Processing Flow Diagram**

```mermaid
graph TD
    User["User executes:<br/>chandra input.pdf ./output"]
    CLI["CLI Entry Point<br/>chandra/scripts/cli.py:main()"]
    GetFiles["get_supported_files()<br/>Validate input path"]
    LoadFile["load_file()<br/>chandra/input.py"]
    Manager["InferenceManager<br/>method='vllm'"]
    BatchItems["Create BatchInputItem[]<br/>chandra/model/schema.py"]
    Generate["InferenceManager.generate()<br/>vLLM backend"]
    SaveOutput["save_merged_output()<br/>Write files to disk"]
    OutputDir["./output/input/<br/>- input.md<br/>- input.html<br/>- input_metadata.json<br/>- images/"]
    
    User --> CLI
    CLI --> GetFiles
    GetFiles --> LoadFile
    LoadFile --> BatchItems
    CLI --> Manager
    BatchItems --> Generate
    Manager --> Generate
    Generate --> SaveOutput
    SaveOutput --> OutputDir
```

Sources: [chandra/scripts/cli.py:183-295](), [README.md:130-131](), [chandra/scripts/cli.py:8-9]()

### Step 3: View Results

The command creates a subdirectory named after your input file [chandra/scripts/cli.py:51-54]():

```
./output/
└── input/
    ├── input.md              # Markdown output
    ├── input.html            # HTML output
    ├── input_metadata.json   # Processing metadata
    └── image_0.png           # Extracted images (if any)
```

Sources: [chandra/scripts/cli.py:42-122](), [README.md:146-152]()

## Basic Usage with HuggingFace

For local inference without a server, use the `hf` method:

```bash
chandra input.pdf ./output --method hf
```

This runs inference locally using HuggingFace Transformers. Note that the default batch size is 1 for the `hf` method to avoid memory issues [chandra/scripts/cli.py:197-202]().

**Key Differences:**

| Aspect | vLLM Method | HuggingFace Method |
|--------|-------------|-------------------|
| Server Required | Yes | No |
| GPU Memory | Efficient (shared) | Higher per-process |
| Throughput | High (parallel) | Lower (sequential) |
| Startup Time | Slower (server launch) | Faster (direct) |
| Default Batch | 28 pages | 1 page |

Sources: [chandra/scripts/cli.py:197-206](), [README.md:34](), [README.md:134-135]()

## Understanding the Output

Each processed document generates a subdirectory containing multiple files. The structure created by `save_merged_output` includes:

### Output File Structure

```mermaid
graph TB
    subgraph "Output Directory Structure"
        Root["./output/<filename>/"]
        MD["<filename>.md<br/>Markdown text with formatting"]
        HTML["<filename>.html<br/>HTML with layout blocks"]
        Meta["<filename>_metadata.json<br/>Processing statistics"]
        ImgDir["Images folder"]
        Img1["image_0.png"]
        Img2["image_1.png"]
    end
    
    Root --> MD
    Root --> HTML
    Root --> Meta
    Root --> ImgDir
    ImgDir --> Img1
    ImgDir --> Img2
```

Sources: [chandra/scripts/cli.py:42-122](), [README.md:146-152]()

### Metadata JSON Structure

The `_metadata.json` file contains processing information [chandra/scripts/cli.py:109-119]():

```json
{
  "file_name": "input.pdf",
  "num_pages": 5,
  "total_token_count": 12450,
  "total_chunks": 87,
  "total_images": 3,
  "pages": [
    {
      "page_num": 0,
      "page_box": [0, 0, 2550, 3300],
      "token_count": 2490,
      "num_chunks": 18,
      "num_images": 1
    }
  ]
}
```

The `page_box` field contains bounding box coordinates representing the page dimensions in pixels [chandra/scripts/cli.py:81]().

Sources: [chandra/scripts/cli.py:109-119]()

## Processing Multiple Files

To process all supported files in a directory:

```bash
chandra ./documents ./output --method vllm
```

**Supported File Types:**

The `get_supported_files` function recognizes these extensions [chandra/scripts/cli.py:12-40]():
- PDF: `.pdf`
- Images: `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.tiff`, `.bmp`

All files are processed sequentially, with each file's results saved to a separate subdirectory [chandra/scripts/cli.py:229-232]().

Sources: [chandra/scripts/cli.py:12-40](), [chandra/scripts/cli.py:229-232]()

## Common CLI Options

### Page Range Selection

Process specific pages from a PDF:

```bash
chandra document.pdf ./output --page-range "1-5,7,9-12"
```

This processes pages 1-5, page 7, and pages 9-12. The `page-range` option is passed to `load_file` via the config dictionary [chandra/scripts/cli.py:134-138](), [chandra/scripts/cli.py:236-237]().

Sources: [chandra/scripts/cli.py:134-138](), [chandra/scripts/cli.py:236-237]()

### Control Image Extraction

By default, Chandra extracts images from documents. To disable:

```bash
chandra input.pdf ./output --no-images
```

Images are extracted and saved by `save_merged_output` when `save_images=True` [chandra/scripts/cli.py:89-95]().

Sources: [chandra/scripts/cli.py:158-161](), [chandra/scripts/cli.py:89-95]()

### Adjust Output Token Limit

Control the maximum tokens generated per page:

```bash
chandra input.pdf ./output --max-output-tokens 4096
```

This parameter is passed to the inference backend's generation logic [chandra/scripts/cli.py:140-144]().

Sources: [chandra/scripts/cli.py:140-144]()

### Batch Size Configuration

For vLLM, process multiple pages in parallel:

```bash
chandra large_document.pdf ./output --batch-size 50
```

The CLI processes pages in batches. Default batch sizes are 28 for vLLM and 1 for HuggingFace [chandra/scripts/cli.py:173-177](), [chandra/scripts/cli.py:197-205]().

Sources: [chandra/scripts/cli.py:173-177](), [chandra/scripts/cli.py:197-205]()

## Complete CLI Workflow Diagram

```mermaid
flowchart TD
    Start["User Command:<br/>chandra input.pdf ./output"]
    Parse["Parse CLI arguments<br/>chandra/scripts/cli.py:main()"]
    Validate["Validate input path<br/>get_supported_files()"]
    CreateOut["Create output directory<br/>output_path.mkdir()"]
    LoadModel["Initialize InferenceManager<br/>method='vllm' or 'hf'"]
    
    IterFiles["For each file"]
    LoadImages["load_file()<br/>chandra/input.py"]
    
    BatchLoop["For each batch of pages"]
    CreateBatch["Create BatchInputItem[]<br/>chandra/model/schema.py"]
    RunInference["InferenceManager.generate(batch)<br/>Returns List[BatchOutputItem]"]
    AccumResults["Accumulate results"]
    
    SaveFiles["save_merged_output()<br/>Write .md, .html, .json"]
    SaveImages["Save extracted images<br/>to images/ folder"]
    
    Done["Processing complete"]
    
    Start --> Parse
    Parse --> Validate
    Validate --> CreateOut
    CreateOut --> LoadModel
    LoadModel --> IterFiles
    
    IterFiles --> LoadImages
    LoadImages --> BatchLoop
    BatchLoop --> CreateBatch
    CreateBatch --> RunInference
    RunInference --> AccumResults
    AccumResults --> BatchLoop
    
    BatchLoop -->|All batches done| SaveFiles
    SaveFiles --> SaveImages
    SaveImages --> IterFiles
    
    IterFiles -->|All files done| Done
```

Sources: [chandra/scripts/cli.py:183-295](), [chandra/scripts/cli.py:42-122]()

## Key CLI Options Reference

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--method` | Choice[hf, vllm] | vllm | Inference backend selection |
| `--page-range` | String | None | Page selection (e.g., "1-5,7") |
| `--max-output-tokens` | Integer | None | Token limit per page |
| `--max-workers` | Integer | None | Parallel workers (vLLM only) |
| `--max-retries` | Integer | None | Retry attempts (vLLM only) |
| `--include-images` | Flag | True | Extract document images |
| `--include-headers-footers` | Flag | False | Include page headers/footers |
| `--save-html` | Flag | True | Generate HTML output |
| `--batch-size` | Integer | 28 (vllm), 1 (hf) | Pages per batch |

Sources: [chandra/scripts/cli.py:127-182]()

## Next Steps

After successfully processing your first document:

- **Interactive Interface**: Launch the web application with `chandra_app` for visual document processing [README.md:159-160]().
- **Configuration**: Customize model settings, API endpoints, and processing options (see [Configuration](#2.3)).
- **Advanced CLI Usage**: Learn about all CLI options and batch processing strategies (see [Command-Line Interface](#3.1)).
- **Output Formats**: Understand HTML/Markdown/JSON structure and layout information (see [Output Formats](#3.5)).

Sources: [README.md:123-161]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/settings.py](chandra/settings.py)

</details>



Chandra uses a centralized configuration system powered by `pydantic-settings`. This allows for a flexible hierarchy where settings can be defined via environment variables, a `local.env` file, or fallback to sensible defaults defined in the source code.

The core of this system is the `Settings` class in [chandra/settings.py:6-28](), which is instantiated as a singleton `settings` object in [chandra/settings.py:30]().

---

## Configuration Architecture

The configuration follows a specific priority order. When a setting is requested, the system checks sources in this order:
1. **Environment Variables**: Direct shell exports (highest priority).
2. **Dotenv File**: Values defined in a `local.env` file.
3. **Class Defaults**: Hardcoded values in the `Settings` class (lowest priority).

### Data Flow Diagram

The following diagram illustrates how configuration flows from various sources into the core system components.

```mermaid
graph TD
    subgraph Sources ["Configuration Sources"]
        ENV["Environment Variables<br/>(export MODEL_CHECKPOINT=...)"]
        DOTENV["local.env File<br/>(find_dotenv)"]
        DEFAULTS["Settings Class Defaults<br/>(chandra/settings.py)"]
    end

    subgraph Core ["Configuration Entity"]
        SETTINGS["settings: Settings<br/>(Singleton)"]
    end

    subgraph Consumers ["System Consumers"]
        CLI["chandra CLI<br/>(click options)"]
        INF_MAN["InferenceManager<br/>(dispatch logic)"]
        HF_BACKEND["HuggingFaceBackend<br/>(model loading)"]
        VLLM_BACKEND["vLLMBackend<br/>(API client)"]
    end

    ENV -->|"1. Override"| SETTINGS
    DOTENV -->|"2. Load"| SETTINGS
    DEFAULTS -->|"3. Fallback"| SETTINGS

    SETTINGS -->|"IMAGE_DPI / BBOX_SCALE"| CLI
    SETTINGS -->|"MODEL_CHECKPOINT"| INF_MAN
    SETTINGS -->|"TORCH_DEVICE / TORCH_ATTN"| HF_BACKEND
    SETTINGS -->|"VLLM_API_BASE / VLLM_API_KEY"| VLLM_BACKEND
```
Sources: [chandra/settings.py:1-30](), [README.md:137-145]()

---

## Key Configuration Groups

### Model & Hardware
These settings control how the underlying LLM is loaded and executed, specifically for the HuggingFace (`hf`) backend.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `MODEL_CHECKPOINT` | `str` | `"datalab-to/chandra-ocr-2"` | The HuggingFace repository ID or local path. |
| `TORCH_DEVICE` | `str \| None` | `None` | Target device (e.g., `"cuda"`, `"cpu"`, `"mps"`). |
| `TORCH_ATTN` | `str \| None` | `None` | Attention implementation (e.g., `"flash_attention_2"`). |
| `MAX_OUTPUT_TOKENS` | `int` | `12384` | Limit for generated tokens per page. |

Sources: [chandra/settings.py:12-15]()

### Image Processing
Chandra converts document pages into images before inference. These settings control the quality and scale of those images.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `IMAGE_DPI` | `int` | `192` | Dots per inch for PDF-to-image conversion. |
| `MIN_PDF_IMAGE_DIM` | `int` | `1024` | Minimum pixel dimension for PDF pages. |
| `MIN_IMAGE_DIM` | `1536` | `1536` | Minimum pixel dimension for standalone images. |
| `BBOX_SCALE` | `int` | `1000` | Normalization scale for layout bounding boxes. |

Sources: [chandra/settings.py:9-11](), [chandra/settings.py:16]()

### vLLM Server
Settings used when `--method vllm` is selected, or when launching the server via `chandra_vllm`.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `VLLM_API_BASE` | `str` | `"http://localhost:8000/v1"` | URL of the vLLM OpenAI-compatible server. |
| `VLLM_API_KEY` | `str` | `"EMPTY"` | API key for the vLLM server. |
| `VLLM_MODEL_NAME` | `str` | `"chandra"` | Model identifier used in the API request. |
| `VLLM_GPUS` | `str` | `"0"` | Comma-separated GPU indices for the server launcher. |
| `MAX_VLLM_RETRIES` | `int` | `6` | Number of retry attempts for failed API calls. |

Sources: [chandra/settings.py:19-23]()

---

## Configuration Methods in Detail

### The `local.env` File
Chandra uses `python-dotenv` to locate and load configuration files. The `Settings` class is configured to look for a file named `local.env` using `find_dotenv()` [chandra/settings.py:26](). This function searches the current directory and parent directories until the file is found.

**Example `local.env`:**
```env
MODEL_CHECKPOINT=datalab-to/chandra-ocr-2
TORCH_DEVICE=cuda
IMAGE_DPI=200
VLLM_API_BASE=http://192.168.1.50:8000/v1
```

### CLI Overrides
While the `Settings` class provides global defaults, the `chandra` CLI often allows these to be overridden for a single execution run via command-line flags.

**Natural Language to Code Entity Mapping (CLI Overrides):**

```mermaid
graph LR
    subgraph UserInput ["User Command Line"]
        FLAG_TOKENS["--max-output-tokens 4096"]
        FLAG_METHOD["--method hf"]
    end

    subgraph CodeMapping ["Code Entity Mapping"]
        CLI_LOGIC["chandra/cli.py"]
        SET_OBJ["settings: Settings"]
    end

    subgraph Execution ["Inference Execution"]
        GEN_FUNC["generate_hf() / generate_vllm()"]
    end

    FLAG_TOKENS -->|"Overrides"| SET_OBJ
    SET_OBJ -->|"Passed to"| GEN_FUNC
    FLAG_METHOD -->|"Selects Backend"| CLI_LOGIC
```
Sources: [README.md:137-145](), [chandra/settings.py:30]()

---

## Implementation Details

The implementation leverages `pydantic_settings.BaseSettings` to provide automatic type validation and environment variable parsing.

```python
class Settings(BaseSettings):
    # ... fields defined here ...

    class Config:
        env_file = find_dotenv("local.env")
        extra = "ignore" # Ignores unknown env vars
```
Sources: [chandra/settings.py:6-28]()

### Initialization Sequence
1.  **Module Load**: When `chandra.settings` is imported, the `Settings` class is defined.
2.  **Instantiation**: `settings = Settings()` is called [chandra/settings.py:30]().
3.  **Dotenv Discovery**: `find_dotenv("local.env")` runs to locate the configuration file [chandra/settings.py:26]().
4.  **Environment Merging**: Pydantic reads the system environment, then the `.env` file, and merges them over the class defaults.
5.  **Singleton Access**: Other modules (like `chandra.model.hf` or `chandra.model.vllm`) import the `settings` object to access validated configuration values.

---

## Related Pages
- [Settings System](#7.1) - Detailed internal mechanics of the Pydantic implementation.
- [Environment Variables](#7.2) - Exhaustive list of every supported variable.
- [Command-Line Interface](#3.1) - How to use CLI flags to override these settings.

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/scripts/__init__.py](chandra/scripts/__init__.py)
- [chandra/scripts/app.py](chandra/scripts/app.py)
- [chandra/scripts/cli.py](chandra/scripts/cli.py)
- [chandra/scripts/run_app.py](chandra/scripts/run_app.py)

</details>



## Purpose and Scope

This guide covers all user-facing interfaces and features of the Chandra OCR system. It provides comprehensive documentation for users who want to process documents into structured formats (Markdown, HTML, JSON) while preserving layout information.

This page provides an overview of the available interfaces and their relationships. For detailed documentation of specific interfaces, see:
- Command-line usage: [Command-Line Interface](#3.1)
- Web applications: [Web Application](#3.2)
- Screenshot visualization: [Screenshot Tool](#3.3)
- vLLM server setup: [vLLM Server Launcher](#3.4)
- Working with outputs: [Output Formats](#3.5)

For initial setup and configuration, see [Getting Started](#2). For technical architecture details, see [Architecture](#4).

**Sources:** [README.md:1-187]()

---

## User Interface Overview

Chandra provides several primary entry points for document processing, defined as console scripts in the package configuration.

```mermaid
graph TB
    subgraph "Console Scripts"
        chandra["chandra<br/>(CLI tool)"]
        chandra_app["chandra_app<br/>(Streamlit interface)"]
        chandra_vllm["chandra_vllm<br/>(Server launcher)"]
    end
    
    subgraph "Script Implementations"
        cli_py["chandra/scripts/cli.py<br/>main() function"]
        app_py["chandra/scripts/run_app.py<br/>main() function"]
        vllm_py["chandra/scripts/vllm.py<br/>main() function"]
    end
    
    subgraph "Use Cases"
        batch["Batch Processing<br/>Multiple files/directories"]
        interactive["Interactive UI<br/>Single page testing"]
        server["Production Server<br/>High throughput"]
    end
    
    chandra --> cli_py
    chandra_app --> app_py
    chandra_vllm --> vllm_py
    
    cli_py --> batch
    app_py --> interactive
    vllm_py --> server
    
    batch --> |"Uses"| server
    interactive --> |"Can use"| server
```

**Sources:** [README.md:43-61](), [chandra/scripts/cli.py:183-196](), [chandra/scripts/run_app.py:6-21]()

---

## Inference Method Selection

Users can choose between two inference backends when processing documents via the `chandra` CLI or the `chandra_app` web interface. The `InferenceManager` class in `chandra/model/__init__.py` orchestrates this selection.

| Method | CLI Flag | Default Batch Size | Use Case |
|--------|---------|------------|----------|
| `vllm` (default) | `--method vllm` | 28 pages | Production, high-throughput batch processing. Requires a running vLLM server. |
| `hf` | `--method hf` | 1 page | Local development, single files, or when no server is available. |

### Method Workflow Comparison

```mermaid
flowchart LR
    subgraph "HuggingFace Method (hf)"
        input_hf["BatchInputItem"]
        load_model["InferenceManager(method='hf')"]
        gen_hf["generate_hf()<br/>chandra/model/hf.py"]
        output_hf["BatchOutputItem"]
        
        input_hf --> load_model
        load_model --> gen_hf
        gen_hf --> output_hf
    end
    
    subgraph "vLLM Method (vllm)"
        input_vllm["BatchInputItem"]
        client["InferenceManager(method='vllm')"]
        gen_vllm["generate_vllm()<br/>chandra/model/vllm.py"]
        output_vllm["BatchOutputItem"]
        
        input_vllm --> client
        client --> gen_vllm
        gen_vllm --> output_vllm
    end
    
    vllm_server["vLLM Docker Server<br/>(Launched via chandra_vllm)"]
    vllm_server -.->|"REST API"| gen_vllm
```

**Sources:** [chandra/scripts/cli.py:127-132](), [chandra/scripts/cli.py:197-205](), [chandra/model/__init__.py:8-17](), [README.md:130-144]()

---

## Document Processing Flow

The following diagram shows the complete user workflow from input to output, mapping user actions to specific code entities.

```mermaid
flowchart TD
    subgraph "User Input"
        user_file["Document File<br/>(PDF, PNG, JPG, etc.)"]
        user_config["CLI Options<br/>(page-range, max-tokens)"]
    end
    
    subgraph "Input Processing"
        load_file["load_file()<br/>chandra/input.py"]
        supported_files["get_supported_files()<br/>chandra/scripts/cli.py"]
        batch_input["BatchInputItem<br/>chandra/model/schema.py"]
    end
    
    subgraph "Inference Layer"
        inf_manager["InferenceManager<br/>chandra/model/__init__.py"]
        hf_backend["HFBackend<br/>chandra/model/hf.py"]
        vllm_backend["VLLMBackend<br/>chandra/model/vllm.py"]
    end
    
    subgraph "Output Processing"
        save_merged["save_merged_output()<br/>chandra/scripts/cli.py"]
        parse_layout["parse_layout()<br/>chandra/output.py"]
        batch_output["BatchOutputItem<br/>chandra/model/schema.py"]
    end
    
    subgraph "User Output"
        md_file[".md file"]
        html_file[".html file"]
        json_file["_metadata.json"]
        extracted_imgs["Extracted Images"]
    end
    
    user_file --> supported_files
    supported_files --> load_file
    load_file --> batch_input
    user_config --> inf_manager
    
    batch_input --> inf_manager
    inf_manager --> hf_backend
    inf_manager --> vllm_backend
    
    hf_backend --> batch_output
    vllm_backend --> batch_output
    
    batch_output --> save_merged
    save_merged --> md_file
    save_merged --> html_file
    save_merged --> json_file
    save_merged --> extracted_imgs
```

**Sources:** [chandra/scripts/cli.py:12-40](), [chandra/scripts/cli.py:42-122](), [chandra/input.py:7-20](), [chandra/model/schema.py:9-12]()

---

## Common Usage Patterns

### Basic Document Processing

The most common workflow is processing a single document or directory using the CLI:

```bash
# Single file, with vllm server (default)
chandra input.pdf ./output

# Process all files in a directory with local model
chandra ./documents ./output --method hf

# Specific page range for PDF
chandra report.pdf ./output --page-range "1-5,10"
```

The CLI handles file discovery via `get_supported_files` [chandra/scripts/cli.py:12-40]() and manages the per-page results loop to save final artifacts using `save_merged_output` [chandra/scripts/cli.py:42-122]().

**Sources:** [README.md:129-135](), [chandra/scripts/cli.py:221-255]()

### Interactive Web Interface

For interactive exploration, the `chandra_app` command launches a Streamlit interface:

```bash
chandra_app
```

The app logic in `chandra/scripts/app.py` allows users to:
- Upload files and select specific PDF pages [chandra/scripts/app.py:91-110]().
- Choose between `hf` and `vllm` model modes [chandra/scripts/app.py:77-82]().
- Visualize detected layouts with bounding boxes using `draw_layout` [chandra/scripts/app.py:63]().
- View rendered HTML and raw text results side-by-side [chandra/scripts/app.py:128-151]().

**Sources:** [chandra/scripts/app.py:1-154](), [README.md:154-160]()

### Server Deployment

For high-throughput environments, the `chandra_vllm` command launches a vLLM inference server. This is typically done via Docker to ensure a consistent environment for the underlying vision-language model.

For details, see [vLLM Server Launcher](#3.4).

**Sources:** [README.md:162-168]()

---

## Output Directory Structure

Each file processed by the CLI creates a subdirectory in the target output path containing several files:

| File Type | Path Pattern | Description |
|-----------|--------------|-------------|
| **Markdown** | `<filename>/<filename>.md` | The final OCR text formatted as Markdown [chandra/scripts/cli.py:98-100](). |
| **HTML** | `<filename>/<filename>.html` | The structured OCR output in HTML format [chandra/scripts/cli.py:103-106](). |
| **Metadata** | `<filename>/<filename>_metadata.json` | JSON containing page info, token counts, and bounding boxes [chandra/scripts/cli.py:109-119](). |
| **Images** | `<filename>/<image_name>.png` | Cropped images and diagrams extracted from the document [chandra/scripts/cli.py:89-95](). |

For details on the specific data contained in these files, see [Output Formats](#3.5).

**Sources:** [chandra/scripts/cli.py:51-122](), [README.md:146-152]()

---

## Performance and Parallelism

Chandra is designed for batch efficiency, especially when using the `vllm` method.

- **Batch Size**: The CLI defaults to a batch size of 28 for `vllm` to saturate GPU compute, whereas `hf` defaults to 1 to avoid OOM (Out of Memory) errors on standard consumer hardware [chandra/scripts/cli.py:197-205]().
- **Max Workers**: The `--max-workers` flag controls parallel request handling when communicating with a remote vLLM server [chandra/scripts/cli.py:146-150]().
- **Page Selection**: Use `--page-range` to limit processing to relevant sections of large PDFs, saving time and compute [chandra/scripts/cli.py:134-138]().

**Sources:** [chandra/scripts/cli.py:124-182](), [README.md:137-144]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/scripts/cli.py](chandra/scripts/cli.py)

</details>



## Purpose and Scope

This document describes the command-line interface (CLI) for Chandra OCR, implemented as the `chandra` console script. The CLI provides batch processing capabilities for converting documents (PDFs and images) into structured formats (Markdown, HTML, JSON). It supports both local HuggingFace inference and remote vLLM server inference.

For information about the web-based interfaces, see [Web Application](3.2). For details about the vLLM server launcher, see [vLLM Server Launcher](3.4). For configuration options, see [Configuration](2.3).

**Sources:** [README.md:16-35](), [chandra/scripts/cli.py:1-296]()

---

## Overview

The `chandra` CLI is defined as a console script entry point in the project configuration and implemented in [chandra/scripts/cli.py](). It provides a file/directory-based workflow where users specify an input path (file or directory) and an output directory. The CLI automatically:

1.  Discovers all supported image and PDF files [chandra/scripts/cli.py:12-40]().
2.  Loads and preprocesses pages from each file using `load_file` [chandra/scripts/cli.py:237]().
3.  Processes pages in configurable batches through the `InferenceManager` [chandra/scripts/cli.py:217](), [chandra/scripts/cli.py:244-273]().
4.  Saves structured output (Markdown, HTML, metadata, images) to organized subdirectories via `save_merged_output` [chandra/scripts/cli.py:42-122]().

**Sources:** [chandra/scripts/cli.py:124-295]()

---

## Command Syntax

```bash
chandra INPUT_PATH OUTPUT_PATH [OPTIONS]
```

**Arguments:**

| Argument | Type | Description |
| :--- | :--- | :--- |
| `INPUT_PATH` | Path | Path to a single file or directory containing files to process |
| `OUTPUT_PATH` | Path | Directory where output will be saved (created if doesn't exist) |

**Sources:** [chandra/scripts/cli.py:125-126]()

---

## Command-Line Options

The CLI accepts the following options, implemented using the `click` library [chandra/scripts/cli.py:5]():

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--method` | Choice[hf, vllm] | `vllm` | Inference backend: `hf` for local model, `vllm` for vLLM server [chandra/scripts/cli.py:128-132]() |
| `--page-range` | String | None | Page selection for PDFs (e.g., `1-5,7,9-12`) [chandra/scripts/cli.py:134-138]() |
| `--max-output-tokens` | Integer | None | Maximum tokens per page [chandra/scripts/cli.py:140-144]() |
| `--max-workers` | Integer | None | Parallel workers for vLLM inference [chandra/scripts/cli.py:146-150]() |
| `--max-retries` | Integer | None | Retry attempts for vLLM inference [chandra/scripts/cli.py:152-156]() |
| `--include-images/--no-images` | Boolean | True | Extract and save images from documents [chandra/scripts/cli.py:158-161]() |
| `--include-headers-footers/--no-headers-footers` | Boolean | False | Include page headers and footers in output [chandra/scripts/cli.py:163-166]() |
| `--save-html/--no-html` | Boolean | True | Save HTML output files [chandra/scripts/cli.py:168-171]() |
| `--batch-size` | Integer | Auto | Pages per batch. Defaults: 1 for `hf`, 28 for `vllm` [chandra/scripts/cli.py:173-177]() |
| `--paginate_output` | Flag | False | Insert page separators in merged output files [chandra/scripts/cli.py:179-182]() |

**Sources:** [chandra/scripts/cli.py:127-182](), [chandra/scripts/cli.py:197-206]()

---

## Supported File Types

The `get_supported_files()` function [chandra/scripts/cli.py:12-40]() identifies processable files based on their extensions:

**Supported Extensions:**

| Category | Extensions |
| :--- | :--- |
| PDF | `.pdf` |
| Images | `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.tiff`, `.bmp` |

The function operates in two modes:
*   **Single file mode**: Validates extension and returns a single-item list [chandra/scripts/cli.py:25-30]().
*   **Directory mode**: Recursively globs for all supported extensions (case-insensitive) and returns a sorted list [chandra/scripts/cli.py:31-36]().

**Sources:** [chandra/scripts/cli.py:12-40]()

---

## Processing Workflow

The following diagram illustrates how the CLI orchestrates document processing from input to output:

### CLI Processing Pipeline

```mermaid
flowchart TD
    Start["main() entry point<br/>cli.py:183"] --> ValidatePaths["Validate INPUT_PATH<br/>and OUTPUT_PATH"]
    
    ValidatePaths --> SetBatchSize["Set batch_size:<br/>hf=1, vllm=28<br/>cli.py:197-205"]
    
    SetBatchSize --> CreateOutput["output_path.mkdir()<br/>cli.py:213"]
    
    CreateOutput --> LoadModel["InferenceManager(method)<br/>cli.py:217"]
    
    LoadModel --> GetFiles["get_supported_files()<br/>cli.py:221"]
    
    GetFiles --> FileLoop{"For each file"}
    
    FileLoop -->|file_path| LoadFile["load_file(file_path, config)<br/>input.py<br/>cli.py:237"]
    
    LoadFile --> BatchLoop{"For each batch<br/>range(0, len(images), batch_size)<br/>cli.py:244"}
    
    BatchLoop --> CreateBatch["Create BatchInputItem list<br/>prompt_type='ocr_layout'<br/>cli.py:249-252"]
    
    CreateBatch --> BuildKwargs["Build generate_kwargs:<br/>include_images,<br/>include_headers_footers,<br/>max_output_tokens, etc.<br/>cli.py:258-270"]
    
    BuildKwargs --> Generate["InferenceManager.generate(batch, **kwargs)<br/>cli.py:272"]
    
    Generate --> Accumulate["Extend all_results<br/>cli.py:273"]
    
    Accumulate --> BatchLoop
    
    BatchLoop -->|Done| SaveOutput["save_merged_output()<br/>cli.py:276-283"]
    
    SaveOutput --> FileLoop
    
    FileLoop -->|Done| Complete["Processing complete<br/>cli.py:291"]
    
    style Start fill:#e1f5ff
    style LoadModel fill:#fff4e1
    style Generate fill:#ffe1e1
    style SaveOutput fill:#e1ffe1
```

**Sources:** [chandra/scripts/cli.py:183-295](), [chandra/scripts/cli.py:12-40](), [chandra/scripts/cli.py:42-122]()

---

## Batch Processing Logic

The CLI processes pages in configurable batches to optimize throughput. The batch size defaults differ based on inference method [chandra/scripts/cli.py:197-206]():

### Batch Size Selection

```mermaid
flowchart LR
    Input["Batch size parameter"] --> Check{"Method?"}
    
    Check -->|"method='hf'"| HF["batch_size = 1<br/>(user override or default)<br/>cli.py:202"]
    Check -->|"method='vllm'"| VLLM["batch_size = 28<br/>(user override or default)<br/>cli.py:205"]
    
    HF --> Process["Process pages sequentially"]
    VLLM --> Process2["Process pages in parallel"]
    
    style HF fill:#e1f5ff
    style VLLM fill:#ffe1e1
```

### Batch Creation Process

For each batch window [chandra/scripts/cli.py:244-252]():

1.  Calculate `batch_start` and `batch_end` indices.
2.  Extract `batch_images = images[batch_start:batch_end]`.
3.  Create `BatchInputItem` objects with `prompt_type="ocr_layout"`.
4.  Pass batch list to `InferenceManager.generate()`.

The `BatchInputItem` schema is defined in [chandra/model/schema.py:9]() and includes the image and prompt type.

**Sources:** [chandra/scripts/cli.py:197-205](), [chandra/scripts/cli.py:244-273](), [chandra/model/schema.py:9-13]()

---

## Output Structure

The `save_merged_output()` function [chandra/scripts/cli.py:42-122]() creates a structured output directory for each processed file:

### Output Directory Layout

```
output_path/
└── filename_stem/
    ├── filename_stem.md           # Merged Markdown for all pages
    ├── filename_stem.html         # Merged HTML for all pages (if --save-html)
    ├── filename_stem_metadata.json # Document metadata
    ├── image_001.png              # Extracted images (if --include-images)
    ├── image_002.png
    └── ...
```

### Output Files

| File | Description | Controlled By |
| :--- | :--- | :--- |
| `{filename}.md` | Concatenated Markdown from all pages | Always created [chandra/scripts/cli.py:98-100]() |
| `{filename}.html` | Concatenated HTML from all pages | `--save-html` flag [chandra/scripts/cli.py:103-106]() |
| `{filename}_metadata.json` | Document-level and per-page metadata | Always created [chandra/scripts/cli.py:117-119]() |
| `image_*.png` | Extracted images from document | `--include-images` flag [chandra/scripts/cli.py:89-95]() |

**Sources:** [chandra/scripts/cli.py:42-122]()

---

## Metadata Structure

The `{filename}_metadata.json` file contains document-level and per-page information [chandra/scripts/cli.py:109-116]():

### Metadata Schema Example

```json
{
  "file_name": "original_filename.pdf",
  "num_pages": 5,
  "total_token_count": 12847,
  "total_chunks": 145,
  "total_images": 8,
  "pages": [
    {
      "page_num": 0,
      "page_box": [0, 0, 612, 792],
      "token_count": 2569,
      "num_chunks": 29,
      "num_images": 2
    }
  ]
}
```

**Field Descriptions:**

| Field | Type | Description |
| :--- | :--- | :--- |
| `file_name` | String | Original filename [chandra/scripts/cli.py:110]() |
| `num_pages` | Integer | Total pages processed [chandra/scripts/cli.py:111]() |
| `total_token_count` | Integer | Sum of output tokens [chandra/scripts/cli.py:112]() |
| `total_chunks` | Integer | Total layout blocks extracted [chandra/scripts/cli.py:113]() |
| `total_images` | Integer | Total images extracted [chandra/scripts/cli.py:114]() |
| `pages` | Array | Per-page metadata objects [chandra/scripts/cli.py:115]() |

**Sources:** [chandra/scripts/cli.py:79-119]()

---

## CLI to Core Components Integration

The following diagram shows how the CLI integrates with core system components:

### Component Integration

```mermaid
flowchart TD
    CLI["chandra CLI<br/>main() function<br/>cli.py:183"]
    
    subgraph "Input Layer"
        GetFiles["get_supported_files()<br/>cli.py:12"]
        LoadFile["load_file()<br/>input.py"]
    end
    
    subgraph "Processing Layer"
        Manager["InferenceManager<br/>chandra/model/__init__.py"]
        BatchInput["BatchInputItem<br/>chandra/model/schema.py"]
        
        HF["HuggingFaceBackend.generate_hf()<br/>chandra/model/hf.py"]
        VLLM["VLLMBackend.generate_vllm()<br/>chandra/model/vllm.py"]
    end
    
    subgraph "Output Layer"
        Output["BatchOutputItem<br/>chandra/model/schema.py"]
        SaveMerged["save_merged_output()<br/>cli.py:42"]
    end
    
    CLI --> GetFiles
    GetFiles --> LoadFile
    
    CLI --> Manager
    LoadFile --> BatchInput
    BatchInput --> Manager
    
    Manager -->|"method='hf'"| HF
    Manager -->|"method='vllm'"| VLLM
    
    HF --> Output
    VLLM --> Output
    
    Output --> SaveMerged
    
    SaveMerged --> Files["Markdown, HTML,<br/>JSON, Images"]
    
    style CLI fill:#e1f5ff
    style Manager fill:#fff4e1
    style VLLM fill:#ffe1e1
    style SaveMerged fill:#e1ffe1
```

**Sources:** [chandra/scripts/cli.py:1-296](), [chandra/model/__init__.py:1-40](), [chandra/model/schema.py:1-50]()

---

## Usage Examples

### Example 1: Single PDF with vLLM (Default)

```bash
chandra document.pdf ./output
```
- Processes all pages of `document.pdf` using vLLM server [chandra/scripts/cli.py:130-131]().
- Uses default batch size of 28 [chandra/scripts/cli.py:205]().

### Example 2: Directory Processing with Local Model

```bash
chandra ./documents ./output --method hf --batch-size 1
```
- Processes all supported files in `./documents` [chandra/scripts/cli.py:31-36]().
- Uses local HuggingFace model [chandra/scripts/cli.py:131]().

### Example 3: Page Range Selection

```bash
chandra report.pdf ./output --page-range "1-5,7,9-12"
```
- Processes only specified pages from PDF [chandra/scripts/cli.py:137]().
- Passed to `load_file` via config dictionary [chandra/scripts/cli.py:236-237]().

### Example 4: Custom Batch Processing

```bash
chandra document.pdf ./output --method vllm --batch-size 10 --max-workers 4
```
- Processes in batches of 10 pages [chandra/scripts/cli.py:173-177]().
- Uses 4 parallel workers for vLLM inference [chandra/scripts/cli.py:146-150]().

### Example 5: Minimal Output

```bash
chandra document.pdf ./output --no-images --no-html
```
- Excludes image extraction [chandra/scripts/cli.py:158-161]().
- Excludes HTML output [chandra/scripts/cli.py:168-171]().

**Sources:** [chandra/scripts/cli.py:124-295](), [README.md:129-145]()

---

## Error Handling

The CLI implements error handling at multiple levels:

### File-Level Error Handling
[chandra/scripts/cli.py:287-289]() wraps each file's processing in a try-except block:
- Errors for individual files do not halt processing of remaining files.
- Error messages are written to stdout/stderr via `click.echo`.

### Path Validation
[chandra/scripts/cli.py:25-40]() validates input paths:
- Raises `click.BadParameter` for unsupported file types [chandra/scripts/cli.py:29]().
- Raises `click.BadParameter` for non-existent paths [chandra/scripts/cli.py:39]().

**Sources:** [chandra/scripts/cli.py:25-40](), [chandra/scripts/cli.py:287-289]()

---

## Performance Considerations

### Batch Size Impact
| Method | Default Batch Size | Rationale |
| :--- | :--- | :--- |
| `hf` (Local) | 1 | Sequential processing, optimized for single GPU memory [chandra/scripts/cli.py:202]() |
| `vllm` (Server) | 28 | Parallel processing, optimized for server throughput [chandra/scripts/cli.py:205]() |

### vLLM-Specific Options
When using `--method vllm`, these options control parallelism and reliability:
- `--max-workers`: Controls parallel request concurrency [chandra/scripts/cli.py:149]().
- `--max-retries`: Controls retry attempts for failed requests [chandra/scripts/cli.py:155]().

**Sources:** [chandra/scripts/cli.py:197-206](), [chandra/scripts/cli.py:266-270]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/scripts/__init__.py](chandra/scripts/__init__.py)
- [chandra/scripts/app.py](chandra/scripts/app.py)
- [chandra/scripts/run_app.py](chandra/scripts/run_app.py)

</details>



## Purpose and Scope

The Chandra web application is a Streamlit-based interactive interface designed for layout-aware OCR tasks. It allows users to upload documents (PDFs or images), select an inference backend (local HuggingFace or remote vLLM), and visualize the results across multiple tabs including rendered HTML, raw text, and layout bounding box overlays.

This interface is primarily intended for interactive experimentation, model evaluation, and single-page processing rather than high-throughput batch operations.

**Sources:** [chandra/scripts/app.py:2-12](), [chandra/scripts/app.py:67-74]()

## System Architecture and Data Flow

The application orchestrates data between the Streamlit UI components and the core `InferenceManager`. It utilizes caching mechanisms to ensure performant PDF rendering and model loading.

### Code Entity Relationship Diagram

This diagram illustrates how the UI script `app.py` interacts with the core library classes and functions.

```mermaid
graph TD
    subgraph "Streamlit UI (chandra/scripts/app.py)"
        UI["Main Page Config"]
        LoadModel["load_model()"]
        GetPage["get_page_image()"]
        OCR["ocr_layout()"]
    end

    subgraph "Core Library Entities"
        IM["InferenceManager class<br/>chandra.model.InferenceManager"]
        BII["BatchInputItem class<br/>chandra.model.schema.BatchInputItem"]
        PL["parse_layout() function<br/>chandra.output.parse_layout"]
        DL["draw_layout() function<br/>chandra.util.draw_layout"]
        LPI["load_pdf_images() function<br/>chandra.input.load_pdf_images"]
    end

    UI --> LoadModel
    LoadModel --> IM
    UI --> GetPage
    GetPage --> LPI
    UI --> OCR
    OCR --> BII
    OCR --> IM
    OCR --> PL
    OCR --> DL
```

**Sources:** [chandra/scripts/app.py:8-17](), [chandra/scripts/app.py:20-22](), [chandra/scripts/app.py:53-64]()

### Processing Pipeline

The data flow follows a specific sequence from file upload to result visualization:

1.  **Ingestion**: Files are uploaded via `st.sidebar.file_uploader`. PDFs are processed using `pypdfium2` to count pages and extract specific page images [chandra/scripts/app.py:91-106]().
2.  **Inference Setup**: The `InferenceManager` is initialized based on the "Model Mode" (either `hf` or `vllm`) and cached using `st.cache_resource` to prevent reloading on every interaction [chandra/scripts/app.py:15-17](), [chandra/scripts/app.py:77-89]().
3.  **Execution**: The `ocr_layout` function wraps the image in a `BatchInputItem` with the `ocr_layout` prompt type and dispatches it to the model [chandra/scripts/app.py:53-61]().
4.  **Post-Processing**: 
    *   The raw model output is parsed into layout blocks [chandra/scripts/app.py:62]().
    *   A visualization image is generated by drawing detected bounding boxes over the original image [chandra/scripts/app.py:63]().
    *   Markdown content is updated to replace local image references with base64 data URLs for browser rendering [chandra/scripts/app.py:41-50](), [chandra/scripts/app.py:126]().

**Sources:** [chandra/scripts/app.py:15-64](), [chandra/scripts/app.py:77-126]()

## Launching the Application

The application is launched via a wrapper script that invokes the Streamlit CLI.

```python
# chandra/scripts/run_app.py
def main():
    # ... logic to locate app.py ...
    cmd = [
        "streamlit",
        "run",
        app_path,
        "--server.fileWatcherType",
        "none",
        "--server.headless",
        "true",
    ]
    subprocess.run(cmd)
```

**Sources:** [chandra/scripts/run_app.py:6-21]()

## User Interface Components

The interface is divided into a sidebar for configuration and a main area for results.

### Configuration Sidebar
*   **Model Mode**: Selects the inference backend. `hf` loads the model into local memory using Transformers, while `vllm` connects to an external server [chandra/scripts/app.py:77-82]().
*   **File Uploader**: Supports PDF, PNG, JPG, JPEG, GIF, and WebP [chandra/scripts/app.py:91-93]().
*   **Page Selector**: For PDF files, a numeric input allows selecting the specific page to process [chandra/scripts/app.py:102-104]().

### Result Visualization Tabs
Once the "Run OCR" button is clicked, the results are displayed in three tabs:

| Tab | Content Description | Implementation |
| :--- | :--- | :--- |
| **HTML** | Rendered Markdown/HTML preview with embedded images. | `st.markdown(unsafe_allow_html=True)` [chandra/scripts/app.py:133]() |
| **HTML as text** | The raw HTML string produced by the model. | `st.text(result.html)` [chandra/scripts/app.py:141]() |
| **Layout Image** | The original image with detected layout blocks drawn as overlays. | `st.image(layout_image)` [chandra/scripts/app.py:145-149]() |

**Sources:** [chandra/scripts/app.py:111-151]()

## Key Functions

### `ocr_layout(img, model)`
This function acts as the primary bridge between the UI and the inference engine. It constructs the `BatchInputItem`, calls `model.generate()`, and triggers the parsing of layout coordinates [chandra/scripts/app.py:53-64]().

### `embed_images_in_markdown(markdown, images)`
To display images within the Streamlit Markdown component, this function iterates through detected images, converts them to base64 data URLs using `pil_image_to_base64`, and performs a regex replacement on Markdown image tags [chandra/scripts/app.py:41-50]().

### `load_model(method)`
A cached resource function that instantiates the `InferenceManager`. Caching is critical here to ensure the heavy model weights (in `hf` mode) are only loaded once into GPU/CPU memory [chandra/scripts/app.py:15-17]().

**Sources:** [chandra/scripts/app.py:15-17](), [chandra/scripts/app.py:41-64]()

---

# Page: Screenshot Tool

# Screenshot Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/scripts/screenshot_app.py](chandra/scripts/screenshot_app.py)
- [chandra/scripts/templates/screenshot.html](chandra/scripts/templates/screenshot.html)

</details>



## Purpose and Scope

The Screenshot Tool is a visual debugging application that provides an interactive web interface for OCR processing and result visualization. It displays the original document image with color-coded layout bounding boxes overlaid on the left panel, and the extracted content rendered as HTML/Markdown on the right panel. This tool is primarily used for debugging OCR results, verifying layout detection accuracy, and demonstrating Chandra's capabilities.

For batch processing of documents via command line, see [Command-Line Interface](). For a feature-rich interactive web application with file uploads, see [Web Application](). For details on output format specifications, see [Output Formats]().

**Sources:** [chandra/scripts/screenshot_app.py:1-4](), [chandra/scripts/screenshot_app.py:16-159]()

---

## Architecture Overview

The Screenshot Tool is implemented as a Flask web application with a single-page JavaScript frontend. The system loads the inference model once at startup and maintains it in memory for low-latency processing.

```mermaid
graph TB
    subgraph "Frontend Layer"
        HTML["screenshot.html<br/>Single-page UI"]
        JS["JavaScript Client<br/>Fetch API"]
        Canvas["HTML5 Canvas<br/>layoutCanvas"]
        MarkdownDiv["Markdown Display<br/>markdownContent div"]
    end
    
    subgraph "Flask Backend"
        IndexRoute["GET /<br/>index()"]
        ProcessRoute["POST /process<br/>process()"]
        GetModel["get_model()<br/>Singleton pattern"]
        PilToB64["pil_image_to_base64()"]
        ColorPalette["get_color_palette()"]
    end
    
    subgraph "Chandra Core"
        LoadFile["load_file()<br/>chandra.input"]
        InferenceManager["InferenceManager<br/>method='vllm'"]
        BatchInputItem["BatchInputItem<br/>prompt_type='ocr_layout'"]
        ParseLayout["parse_layout()<br/>chandra.output"]
    end
    
    subgraph "External Libraries"
        KaTeX["KaTeX<br/>Math rendering"]
        BeautifulSoup["BeautifulSoup<br/>HTML parsing"]
    end
    
    HTML --> JS
    JS -->|"POST /process"| ProcessRoute
    IndexRoute -->|"render_template"| HTML
    
    ProcessRoute --> GetModel
    ProcessRoute --> LoadFile
    ProcessRoute --> PilToB64
    ProcessRoute --> ColorPalette
    
    GetModel --> InferenceManager
    LoadFile --> BatchInputItem
    InferenceManager -->|"generate()"| ProcessRoute
    ProcessRoute --> ParseLayout
    ProcessRoute --> BeautifulSoup
    
    ProcessRoute -->|"JSON response"| JS
    JS --> Canvas
    JS --> MarkdownDiv
    MarkdownDiv --> KaTeX
```

**Sources:** [chandra/scripts/screenshot_app.py:16-151](), [chandra/scripts/templates/screenshot.html:1-461]()

---

## Request Processing Flow

The diagram below shows the complete data flow from user input to rendered visualization, mapping HTTP requests to Python functions and return values.

```mermaid
sequenceDiagram
    participant User
    participant JS as "JavaScript<br/>(screenshot.html)"
    participant Flask as "Flask App<br/>screenshot_app.py"
    participant Model as "InferenceManager"
    participant Input as "load_file()"
    participant Output as "parse_layout()"
    
    User->>JS: Enter file path + page number
    User->>JS: Click "Process" button
    
    JS->>JS: processFile()
    JS->>Flask: POST /process<br/>{file_path, page_number}
    
    Flask->>Flask: get_model()<br/>Returns cached InferenceManager
    Flask->>Input: load_file(file_path, page_range)
    Input-->>Flask: List[PIL.Image]
    
    Flask->>Flask: Create BatchInputItem<br/>(image, prompt_type="ocr_layout")
    Flask->>Model: generate([batch])
    Model-->>Flask: List[GenerationResult]<br/>(raw, html, markdown, images)
    
    Flask->>Output: parse_layout(result.raw, img)
    Output-->>Flask: List[LayoutBlock]<br/>(bbox, label, content)
    
    Flask->>Flask: pil_image_to_base64(img)
    Flask->>Flask: get_color_palette()
    Flask->>Flask: BeautifulSoup: embed images as base64
    
    Flask-->>JS: JSON response<br/>{image_base64, blocks, html, markdown}
    
    JS->>JS: renderResults(data)
    JS->>JS: Draw canvas with bounding boxes
    JS->>JS: Render HTML content
    JS->>JS: KaTeX math rendering
    
    JS-->>User: Display visualization
```

**Sources:** [chandra/scripts/screenshot_app.py:61-151](), [chandra/scripts/templates/screenshot.html:286-371]()

---

## Application Entry Point

The Screenshot Tool is launched via the `chandra_screenshot` CLI command, which executes the `main()` function in `screenshot_app.py`.

```mermaid
graph LR
    CLI["chandra_screenshot<br/>command"]
    Main["screenshot_app.py<br/>main()"]
    FlaskRun["app.run()<br/>host=0.0.0.0<br/>port=8503"]
    Browser["Browser<br/>http://localhost:8503"]
    
    CLI -->|"executes"| Main
    Main --> FlaskRun
    FlaskRun -->|"serves"| Browser
```

The application binds to port 8503 on all network interfaces and serves the single-page HTML interface at the root route.

**Sources:** [chandra/scripts/screenshot_app.py:154-159]()

---

## Backend Components

### Model Initialization

The Flask application uses a singleton pattern via `get_model()` to load the `InferenceManager` once at startup, avoiding repeated model loading overhead.

| Component | Implementation | Details |
|-----------|---------------|---------|
| Global variable | `model = None` | Module-level variable stores cached model [chandra/scripts/screenshot_app.py:19]() |
| Accessor function | `get_model()` | Returns existing model or initializes new one [chandra/scripts/screenshot_app.py:22-26]() |
| Backend selection | `method="vllm"` | Uses vLLM API client for inference [chandra/scripts/screenshot_app.py:25]() |
| Initialization timing | First request | Lazy loading on first `/process` call [chandra/scripts/screenshot_app.py:79]() |

### Image Encoding

The `pil_image_to_base64()` function converts PIL Image objects to base64-encoded data URIs for embedding in JSON responses and HTML.

```mermaid
graph LR
    PILImage["PIL.Image"]
    BytesIO["BytesIO buffer"]
    B64["base64.b64encode()"]
    DataURI["data:image/png;base64,..."]
    
    PILImage -->|"save(format='PNG')"| BytesIO
    BytesIO -->|"getvalue()"| B64
    B64 -->|"decode() + prefix"| DataURI
```

**Sources:** [chandra/scripts/screenshot_app.py:29-34]()

### Layout Color Palette

The `get_color_palette()` function returns a dictionary mapping layout block labels to hex color codes for visual differentiation on the frontend canvas.

| Label | Color | Hex Code |
|-------|-------|----------|
| Section-Header | Teal | #4ECDC4 |
| Text | Blue | #45B7D1 |
| List-Group | Green | #96CEB4 |
| Table | Yellow | #FFEAA7 |
| Figure | Orange | #DDA15E |
| Image | Brown | #BC6C25 |
| Caption | Purple | #C77DFF |
| Equation | Violet | #9D4EDD |
| Page-Header | Beige | #E0AFA0 |
| Page-Footer | Rose | #D4A5A5 |
| Footnote | Cyan | #A8DADC |
| Form | Peach | #F4A261 |
| Default | Magenta | #FF00FF |

**Sources:** [chandra/scripts/screenshot_app.py:37-53]()

---

## Frontend Components

### User Interface Layout

The HTML interface consists of a fixed control bar at the top and a two-panel layout below for displaying results.

```mermaid
graph TB
    Body["body<br/>Dark background"]
    Controls["div.controls<br/>Fixed top bar"]
    Container["div.screenshot-container<br/>Split panel layout"]
    
    Body --> Controls
    Body --> Container
    
    subgraph "Controls Bar"
        FileInput["input#filePath<br/>text"]
        PageInput["input#pageNumber<br/>number, default=0"]
        ProcessBtn["button#processBtn<br/>onclick=processFile()"]
        ShowBoxes["input#showLayoutBoxes<br/>checkbox, checked"]
        CopyBtn["button#copyMarkdownBtn<br/>onclick=copyMarkdown()"]
    end
    
    subgraph "Left Panel (40%)"
        LeftContent["canvas#layoutCanvas<br/>Bounding box overlay"]
    end
    
    subgraph "Right Panel (60%)"
        RightContent["div#markdownContent<br/>HTML rendering"]
    end
```

**Sources:** [chandra/scripts/templates/screenshot.html:244-273]()

### Canvas Drawing Logic

The `drawCanvas()` function renders the source image and overlays colored bounding boxes with labels for each detected layout block returned by `parse_layout()`.

```mermaid
graph TB
    DrawCanvas["drawCanvas(img, data, ctx)"]
    SetDims["canvas.width = data.image_width<br/>canvas.height = data.image_height"]
    DrawImage["ctx.drawImage(img, 0, 0, w, h)"]
    CheckBoxes["Check showLayoutBoxes.checked"]
    
    DrawCanvas --> SetDims
    SetDims --> DrawImage
    DrawImage --> CheckBoxes
    
    CheckBoxes -->|"false"| Return["return"]
    CheckBoxes -->|"true"| LoopBlocks["for each block in data.blocks"]
    
    LoopBlocks --> ExtractBBox["[x1, y1, x2, y2] = block.bbox"]
    ExtractBBox --> DrawRect["ctx.strokeRect() + ctx.fillRect()"]
    DrawRect --> DrawLabel["ctx.fillText(label #count)"]
    DrawLabel --> LoopBlocks
```

**Sources:** [chandra/scripts/templates/screenshot.html:373-421]()

### Math Rendering

After HTML content is inserted into the `markdownContent` div, the frontend searches for `<math>` tags and renders them using KaTeX.

```mermaid
graph LR
    SetHTML["markdownContent.innerHTML = data.html"]
    QueryMath["querySelectorAll('math')"]
    ForEach["forEach mathEl"]
    KaTeXRender["katex.renderToString(latex)"]
    ReplaceEl["mathEl.replaceWith(span)"]
    
    SetHTML --> QueryMath
    QueryMath --> ForEach
    ForEach --> KaTeXRender
    KaTeXRender --> ReplaceEl
```

**Sources:** [chandra/scripts/templates/screenshot.html:351-370]()

---

## Image Embedding Logic

The tool extracts images detected during OCR and embeds them directly into the HTML response as base64 data URIs using `BeautifulSoup`. It also adds a visual wrapper for alt text.

1. **Extraction**: `result.images` contains PIL images indexed by name [chandra/scripts/screenshot_app.py:94]().
2. **Encoding**: Each image is converted to base64 [chandra/scripts/screenshot_app.py:95]().
3. **HTML Modification**: `BeautifulSoup` finds all `<img>` tags matching the source name and replaces the `src` attribute with the base64 string [chandra/scripts/screenshot_app.py:97-102]().
4. **Alt-Text Display**: If an `alt` attribute exists, a wrapper div (`image-wrapper`) and an alt-text header (`image-alt-text`) are created to display the description above the image [chandra/scripts/screenshot_app.py:105-120]().

**Sources:** [chandra/scripts/screenshot_app.py:89-123]()

---

## Integration with Chandra Core

The Screenshot Tool serves as a thin wrapper around the core Chandra processing pipeline:

| Subsystem | Integration Point | Purpose |
|-----------|-------------------|---------|
| **Input** | `load_file()` | Loads PDF or image files and extracts the specific page requested [chandra/scripts/screenshot_app.py:72](). |
| **Model** | `InferenceManager` | Executes the OCR generation using the `vllm` backend [chandra/scripts/screenshot_app.py:25, 81](). |
| **Schema**| `BatchInputItem` | Encapsulates the image and `ocr_layout` prompt type for inference [chandra/scripts/screenshot_app.py:80](). |
| **Output**| `parse_layout()` | Parses the raw model output into structured `LayoutBlock` objects for canvas drawing [chandra/scripts/screenshot_app.py:84](). |

**Sources:** [chandra/scripts/screenshot_app.py:6-14]()

---

## Usage

### Starting the Server

The server can be started using the CLI entry point:

```bash
chandra_screenshot
```

By default, it runs on `http://0.0.0.0:8503` [chandra/scripts/screenshot_app.py:155]().

### Processing a Document

1. **Enter File Path**: Provide the full path to a PDF or image file [chandra/scripts/templates/screenshot.html:245]().
2. **Page Number**: Specify which page to process (0-indexed) [chandra/scripts/templates/screenshot.html:246]().
3. **Toggle Layout**: Use the "Show Layout Boxes" checkbox to enable/disable the color-coded bounding box overlays [chandra/scripts/templates/screenshot.html:249-251]().
4. **Copy Results**: Use the "Copy Markdown" button to copy the raw markdown output to the clipboard [chandra/scripts/templates/screenshot.html:252]().

**Sources:** [chandra/scripts/templates/screenshot.html:244-256](), [chandra/scripts/templates/screenshot.html:435-450]()

---

# Page: vLLM Server Launcher

# vLLM Server Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



This document covers the `chandra_vllm` command-line tool that launches a vLLM inference server in a Docker container. This server provides high-throughput inference for production OCR workloads and batch processing by leveraging the vLLM engine's optimizations.

The launcher automates the configuration of the `vllm/vllm-openai` Docker image, specifically tuning GPU parameters, memory utilization, and speculative decoding options for the Chandra model.

## Overview

The vLLM server launcher is a specialized script located in `chandra/scripts/vllm.py` [chandra/scripts/vllm.py:1-120](). It serves as the primary entry point for setting up a remote inference backend. Unlike the HuggingFace backend which runs in-process, the vLLM server runs as a standalone service that the `InferenceManager` communicates with via HTTP [chandra/scripts/vllm.py:75]().

### Key Features
*   **Automatic GPU Scaling**: Adjusts `max_num_batched_tokens` and `max_num_seqs` based on the detected or specified GPU VRAM [chandra/scripts/vllm.py:29-43]().
*   **Speculative Decoding**: Supports Multi-Token Prediction (MTP) speculative decoding for faster generation [chandra/scripts/vllm.py:98-100]().
*   **Optimized Vision Processing**: Configures image pixel constraints (`min_pixels` and `max_pixels`) for the vision-language model [chandra/scripts/vllm.py:92-93]().
*   **Prefix Caching**: Enables KV cache sharing for common prefixes (like the OCR prompt) to reduce redundant computation [chandra/scripts/vllm.py:91]().

**Sources:** [chandra/scripts/vllm.py:1-120](), [chandra/prompts.py:99-108]()

## Basic Usage

The launcher is typically invoked via the `chandra_vllm` command (aliased to the `main` function in `chandra/scripts/vllm.py`) [chandra/scripts/vllm.py:46-60]().

```bash
# Launch for a specific GPU type (e.g., A100 80GB)
chandra_vllm --gpu a100-80

# Launch with speculative decoding enabled
chandra_vllm --gpu h100 --mtp
```

### Command-Line Arguments
| Argument | Default | Choices | Description |
| :--- | :--- | :--- | :--- |
| `--gpu` | `h100` | `h100`, `a100-80`, `a100`, `l40s`, `a10`, `l4`, `4090`, `3090`, `t4` | Selects the GPU profile for parameter scaling [chandra/scripts/vllm.py:48-53](). |
| `--mtp` | `False` | N/A | Enables Multi-Token Prediction (MTP) speculative decoding [chandra/scripts/vllm.py:54-59](). |

**Sources:** [chandra/scripts/vllm.py:15-26](), [chandra/scripts/vllm.py:48-60]()

## Implementation Details

### GPU Parameter Scaling Logic
The launcher uses a baseline (H100 80GB) to scale throughput parameters. It calculates a ratio based on the target GPU's VRAM compared to the `BASELINE_VRAM_GB` (80GB) [chandra/scripts/vllm.py:10-13]().

The function `get_gpu_settings(gpu)` performs the following:
1.  **VRAM Lookup**: Retrieves VRAM from the `GPU_VRAM_GB` mapping [chandra/scripts/vllm.py:30]().
2.  **Token Scaling**: Scales `BASELINE_MAX_BATCHED_TOKENS` (8192) by the VRAM ratio and rounds down to the nearest power of 2 (minimum 1024) [chandra/scripts/vllm.py:38-39]().
3.  **Sequence Scaling**: Scales `BASELINE_MAX_NUM_SEQS` (64) by the VRAM ratio and rounds down to the nearest multiple of 8 (minimum 8) [chandra/scripts/vllm.py:41]().

**Sources:** [chandra/scripts/vllm.py:10-43]()

### Data Flow: Launcher to Docker

The following diagram illustrates how the `main()` function in `vllm.py` transforms user input and system settings into a Docker execution command.

```mermaid
flowchart TD
    subgraph InputSpace["Input Space"]
        CLI_Args["CLI Arguments<br/>--gpu, --mtp"]
        Settings["chandra.settings.Settings<br/>VLLM_GPUS, MODEL_CHECKPOINT"]
    end

    subgraph Logic["vllm.py Logic"]
        ScaleFunc["get_gpu_settings()<br/>Calculates max_batched_tokens<br/>and max_num_seqs"]
        CmdBuilder["cmd list construction<br/>lines 64-100"]
    end

    subgraph System["External System"]
        DockerRun["subprocess.run(cmd)<br/>line 109"]
        VLLM_Cont["vllm/vllm-openai:v0.17.0"]
    end

    CLI_Args --> ScaleFunc
    ScaleFunc --> CmdBuilder
    Settings --> CmdBuilder
    CLI_Args --> CmdBuilder
    CmdBuilder --> DockerRun
    DockerRun --> VLLM_Cont
```

**Sources:** [chandra/scripts/vllm.py:46-115](), [chandra/settings.py:1-30]()

## Configuration and Environment

The launcher integrates with the central `Settings` object to determine which hardware and models to use.

| Setting | Code Reference | Description |
| :--- | :--- | :--- |
| `VLLM_GPUS` | `settings.VLLM_GPUS` [chandra/scripts/vllm.py:71]() | Comma-separated list of GPU indices (e.g., `"0,1"`). |
| `MODEL_CHECKPOINT` | `settings.MODEL_CHECKPOINT` [chandra/scripts/vllm.py:79]() | The HuggingFace model ID to load. |
| `VLLM_MODEL_NAME` | `settings.VLLM_MODEL_NAME` [chandra/scripts/vllm.py:95]() | The model name string served via the API. |

### Hardcoded Optimizations
The launcher applies several non-configurable optimizations for the Chandra OCR task:
*   **Memory Utilization**: Set to `.85` (85% of GPU VRAM) to leave headroom for the system and vision processing [chandra/scripts/vllm.py:89-90]().
*   **Max Model Length**: Set to `18000` tokens [chandra/scripts/vllm.py:85-86]().
*   **Vision Pixels**: Constraints set to `min_pixels: 3136` and `max_pixels: 6291456` via `--mm-processor-kwargs` to ensure high-resolution OCR capability [chandra/scripts/vllm.py:92-93]().
*   **Data Type**: Forced to `bfloat16` for optimal performance on Ampere/Hopper GPUs [chandra/scripts/vllm.py:83-84]().

**Sources:** [chandra/scripts/vllm.py:64-96](), [chandra/settings.py:1-30]()

## Code Entity Relationships

The launcher bridges the Python configuration space with the containerized execution environment.

```mermaid
classDiagram
    class Settings {
        +VLLM_GPUS: str
        +MODEL_CHECKPOINT: str
        +VLLM_MODEL_NAME: str
    }
    class VLLM_Launcher {
        +get_gpu_settings(gpu: str)
        +main()
    }
    class Docker_Container {
        +vllm/vllm-openai:v0.17.0
        +port: 8000
    }

    VLLM_Launcher ..> Settings : reads
    VLLM_Launcher ..> Docker_Container : spawns via subprocess
    
    note for VLLM_Launcher "Defined in chandra/scripts/vllm.py"
    note for Settings "Defined in chandra/settings.py"
```

**Sources:** [chandra/scripts/vllm.py:1-120](), [chandra/settings.py:1-30]()

## Error Handling

The launcher includes specific exception handling for the server lifecycle:
1.  **KeyboardInterrupt**: Catches `Ctrl+C` to shut down the server gracefully [chandra/scripts/vllm.py:110-112]().
2.  **CalledProcessError**: Catches Docker execution failures and exits with the corresponding error code [chandra/scripts/vllm.py:113-115]().
3.  **Validation**: Validates the `--gpu` choice against the `GPU_VRAM_GB` dictionary before attempting to launch [chandra/scripts/vllm.py:31-34]().

**Sources:** [chandra/scripts/vllm.py:108-115](), [chandra/scripts/vllm.py:29-34]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/output.py](chandra/output.py)

</details>



## Purpose and Scope

This page documents the output formats generated by Chandra's OCR processing pipeline. Chandra produces multiple output representations from a single inference pass: Markdown, HTML, JSON metadata, and extracted images. Each format serves different use cases while preserving layout information through bounding box coordinates.

The system is designed to take raw HTML generated by the model and transform it into structured formats without requiring re-inference.

---

## Output Directory Structure

When processing documents through the CLI, Chandra creates an organized directory structure containing all output formats:

```
output/
└── <filename>/
    ├── <filename>.md              # Markdown text
    ├── <filename>.html            # HTML with embedded images
    ├── <filename>_metadata.json   # Layout chunks and metadata
    └── <filename>_img/            # Extracted images as WebP files
        ├── {hash}_1_img.webp
        ├── {hash}_2_img.webp
        └── ...
```

The system generates image filenames deterministically using MD5 hashing of the HTML content [chandra/output.py:15-22]().

**Sources:** [README.md:146-153](), [chandra/output.py:1-229]()

---

## Format Generation Pipeline

The following diagram illustrates how the `chandra/output.py` module transforms raw model output into various formats.

### Data Flow: From Model Output to Formats
```mermaid
graph TB
    RawHTML["Raw HTML Output<br/>(from inference model)"]
    SourceImage["Source PIL Image"]
    
    ParseLayout["parse_layout()<br/>chandra/output.py:199"]
    ParseHTML["parse_html()<br/>chandra/output.py:44"]
    ParseMD["parse_markdown()<br/>chandra/output.py:167"]
    ParseChunks["parse_chunks()<br/>chandra/output.py:233"]
    ExtractImg["extract_images()<br/>chandra/output.py:24"]
    
    LayoutBlocks["LayoutBlock objects<br/>bbox + label + content"]
    CleanHTML["Filtered HTML<br/>with embedded images"]
    MarkdownText["Markdown text<br/>KaTeX math"]
    ChunkList["List of chunk dicts<br/>for JSON serialization"]
    ImageDict["Dict of PIL Images<br/>filename -> image"]
    
    BatchOutput["BatchOutputItem<br/>chandra.model.schema"]
    
    RawHTML --> ParseLayout
    SourceImage --> ParseLayout
    ParseLayout --> LayoutBlocks
    
    RawHTML --> ParseHTML
    ParseHTML --> CleanHTML
    
    RawHTML --> ParseMD
    ParseMD --> MarkdownText
    
    RawHTML --> ParseChunks
    SourceImage --> ParseChunks
    ParseChunks --> ChunkList
    
    RawHTML --> ExtractImg
    LayoutBlocks --> ExtractImg
    SourceImage --> ExtractImg
    ExtractImg --> ImageDict
    
    ImageDict -.embed.-> CleanHTML
    
    LayoutBlocks --> BatchOutput
    CleanHTML --> BatchOutput
    MarkdownText --> BatchOutput
    ChunkList --> BatchOutput
    ImageDict --> BatchOutput
```

**Sources:** [chandra/output.py:24-236]()

---

## Markdown Format

### Overview
Markdown output provides clean, readable text suitable for documentation and LLM ingestion. The conversion process [chandra/output.py:167-189]() uses a custom `Markdownify` class [chandra/output.py:100-166]() that inherits from `markdownify.MarkdownConverter`.

### Mathematical Notation
Math equations are converted to KaTeX-compatible LaTeX with proper delimiters:

| Type | Delimiters | Implementation |
|------|-----------|---------|
| Inline math | `$ ... $` | `convert_math` [chandra/output.py:122-128]() |
| Block math | `$$ ... $$` | `convert_math` [chandra/output.py:113-121]() |

The `convert_math` method detects the `display="block"` attribute on `<math>` elements to decide on delimiters [chandra/output.py:112-113]().

### Table and Link Handling
- **Tables**: Tables are preserved as raw HTML within the Markdown to ensure complex formatting (merged cells, etc.) is not lost [chandra/output.py:130-131]().
- **Links**: Brackets and parentheses in link text are escaped to prevent breaking Markdown link syntax [chandra/output.py:133-137]().
- **Dollars**: Dollar signs are escaped as `\$` to prevent accidental math mode triggers [chandra/output.py:139-143]().

**Sources:** [chandra/output.py:100-189]()

---

## HTML Format

### Structure and Normalization
The `parse_html` function [chandra/output.py:44-97]() processes the model's raw HTML, which consists of top-level `<div>` elements annotated with `data-label` and `data-bbox`.

1. **Filtering**: Blocks labeled `Blank-Page` are removed [chandra/output.py:56-57]().
2. **Header/Footer**: Page headers and footers are stripped unless `include_headers_footers` is True [chandra/output.py:60-62]().
3. **Hallucination Cleanup**: `<img>` tags found inside non-image blocks (like `Text` blocks) are decomposed [chandra/output.py:80-83]().
4. **Paragraph Wrapping**: Text blocks that lack inner HTML tags are wrapped in `<p>` tags for semantic correctness [chandra/output.py:86-93]().

### Image Handling
For `Image` or `Figure` blocks, the system:
- Identifies the `<img>` tag or creates one if missing [chandra/output.py:72-77]().
- Sets the `src` attribute to a deterministic filename [chandra/output.py:69-74]().

**Sources:** [chandra/output.py:44-97]()

---

## JSON Metadata and Layout

### LayoutBlock Structure
The system uses a `LayoutBlock` dataclass [chandra/output.py:193-196]() to store extracted page segments.

```python
@dataclass
class LayoutBlock:
    bbox: list[int]   # [x1, y1, x2, y2]
    label: str        # e.g., "Text", "Table", "Image"
    content: str      # HTML content
```

### Coordinate Normalization
Coordinates are scaled from the model's internal grid (defined by `settings.BBOX_SCALE`, default 999) to the actual pixel dimensions of the input image [chandra/output.py:199-204]().

```mermaid
graph LR
    ModelGrid["Model Grid<br/>(0-999)"]
    ScaleFactor["width_scaler = image_width / 999<br/>height_scaler = image_height / 999"]
    PixelCoords["Pixel Coordinates<br/>(0-Width, 0-Height)"]
    
    ModelGrid --> ScaleFactor
    ScaleFactor --> PixelCoords
```

The `parse_layout` function handles normalization and clamps coordinates to ensure they remain within image boundaries [chandra/output.py:199-231]().

**Sources:** [chandra/output.py:193-231](), [chandra/settings.py:11-11]()

---

## Image Extraction

### The Extraction Logic
The `extract_images` function [chandra/output.py:24-41]() crops regions from the original high-resolution image based on the detected layout blocks.

1. **Detection**: It iterates through layout chunks looking for `Image` or `Figure` labels [chandra/output.py:29]().
2. **Cropping**: It uses `PIL.Image.crop(bbox)` to extract the specific region [chandra/output.py:35]().
3. **Naming**: Filenames are generated via `get_image_name(html, div_idx)` which uses an MD5 hash of the page content to ensure that identical pages produce identical filenames, facilitating caching [chandra/output.py:19-21]().

### Filename Generation Code
[chandra/output.py:14-22]()
```python
@lru_cache
def _hash_html(html: str):
    return hashlib.md5(html.encode("utf-8")).hexdigest()

def get_image_name(html: str, div_idx: int):
    html_hash = _hash_html(html)
    return f"{html_hash}_{div_idx}_img.webp"
```

**Sources:** [chandra/output.py:14-41]()

---

## Summary of Output Fields

When serialized to JSON (via `parse_chunks`), each block contains:

| Field | Description |
| :--- | :--- |
| `bbox` | List of 4 integers `[x1, y1, x2, y2]` in pixel units. |
| `label` | The semantic type of the block (e.g., `Table`, `Equation`, `List`). |
| `content` | The inner HTML content of the block. |

**Sources:** [chandra/output.py:233-236]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/model/__init__.py](chandra/model/__init__.py)

</details>



Chandra is a document OCR system built on a three-layer architecture: user interfaces, core processing pipeline, and pluggable inference backends. The system uses the Strategy pattern to abstract between local (HuggingFace) and remote (vLLM) inference, with a unified output processing layer that transforms raw model output into multiple structured formats (HTML, Markdown, JSON, images).

**Key Architectural Components:**

| Component | Module | Role |
|-----------|--------|------|
| vLLM Backend | `chandra/model/vllm.py` | High-performance remote inference with retry logic |
| Output Processing | `chandra/output.py` | Transforms raw HTML into multiple structured formats |
| Settings | `chandra/settings.py` | Centralized configuration management |
| HuggingFace Backend | `chandra/model/hf.py` | Local PyTorch inference |
| InferenceManager | `chandra/model/__init__.py` | Central orchestrator and backend abstraction |

This page covers the high-level architecture and design patterns. For details on specific subsystems, see:
- [System Overview](#4.1) — Overall system architecture, component relationships, and design patterns.
- [Processing Pipeline](#4.2) — Detailed data flow from input files through inference to output generation.
- [Data Schemas](#4.3) — Documentation of `BatchInputItem`, `BatchOutputItem`, and `GenerationResult` schemas.

## Three-Layer Architecture

Chandra follows a three-layer architecture that separates user interfaces, processing logic, and inference backends:

**Layer 1: User Interfaces**

```mermaid
graph TB
    CLI["chandra CLI<br/>chandra/scripts/cli.py<br/>main()"]
    WebApp["chandra_app<br/>chandra/scripts/run_app.py<br/>Streamlit interface"]
    Screenshot["chandra_screenshot<br/>chandra/scripts/screenshot_app.py<br/>Visualization tool"]
    VLLM["chandra_vllm<br/>chandra/scripts/vllm.py<br/>Server launcher"]
    
    CLI --> CorePipeline["Core Processing Layer"]
    WebApp --> CorePipeline
    Screenshot --> CorePipeline
    VLLM -.-> VLLMServer["Launches vLLM<br/>Docker container"]
```

All entry points are defined as console scripts and share the same core pipeline.

**Layer 2: Core Processing Pipeline**

```mermaid
graph LR
    Input["input.py<br/>load_file()"]
    Manager["InferenceManager<br/>model/__init__.py<br/>generate()"]
    Output["output.py<br/>parse_markdown()<br/>parse_html()<br/>parse_chunks()<br/>extract_images()"]
    
    Input --> Manager
    Manager --> Output
```

The core pipeline consists of three stages: input loading (`chandra/input.py`), inference orchestration (`chandra/model/__init__.py`), and output transformation (`chandra/output.py`).

**Layer 3: Inference Backends**

```mermaid
graph TB
    Manager["InferenceManager"]
    
    HF["HuggingFace Backend<br/>chandra/model/hf.py<br/>load_model()<br/>generate_hf()"]
    VLLM["vLLM Backend<br/>chandra/model/vllm.py<br/>generate_vllm()"]
    
    Manager -->|"method='hf'"| HF
    Manager -->|"method='vllm'<br/>(default)"| VLLM
    
    HF --> LocalModel["Qwen2-VL Model<br/>Local PyTorch"]
    VLLM --> RemoteAPI["OpenAI Client<br/>HTTP API"]
```

The `InferenceManager` implements the Strategy pattern to abstract between two inference backends. The vLLM backend is the default due to higher throughput (batch_size=28 vs 1) and optimized resource usage.

**Sources:** [chandra/model/__init__.py:10-18](), [README.md:130-145]()

## Core Design Patterns

### Strategy Pattern for Inference Backend Selection

The `InferenceManager` class [chandra/model/__init__.py:10-18]() implements the Strategy pattern to enable runtime selection between local and remote inference without changing client code:

```python
# From chandra/model/__init__.py:10-18
class InferenceManager:
    def __init__(self, method: str = "vllm"):
        assert method in ("vllm", "hf"), "method must be 'vllm' or 'hf'"
        self.method = method

        if method == "hf":
            self.model = load_model()
        else:
            self.model = None
```

This design avoids loading heavy PyTorch models when using the vLLM backend, reducing memory overhead in production deployments. For more details on backend orchestration, see [Inference Manager](#5.1).

### Pipeline Pattern with Independent Stages

The system follows a three-stage pipeline where each stage operates independently:

| Stage | Module | Input | Output | Responsibility |
|-------|--------|-------|--------|----------------|
| **Input** | `chandra.input` | File paths | `List[BatchInputItem]` | Load PDFs/images, convert to PIL Images |
| **Inference** | `chandra.model` | `List[BatchInputItem]` | `List[GenerationResult]` | Generate raw HTML from images |
| **Output** | `chandra.output` | `GenerationResult` | `BatchOutputItem` | Parse HTML, extract layout blocks and Markdown |

For a step-by-step walkthrough of the data flow, see [Processing Pipeline](#4.2).

**Sources:** [chandra/model/__init__.py:20-65]()

## Data Flow Through the System

The following diagram shows the complete data transformation pipeline with actual code entities used at each stage:

**Data Flow Diagram**

```mermaid
flowchart TB
    subgraph "Input Stage"
        Files["File Paths<br/>str or Path"]
        LoadFile["load_file()<br/>chandra/input.py"]
        BatchItems["List[BatchInputItem]<br/>chandra/model/schema.py"]
    end
    
    subgraph "Inference Stage"
        Manager["InferenceManager.generate()<br/>chandra/model/__init__.py"]
        Decision{"method<br/>attribute"}
        
        HFPath["generate_hf()<br/>chandra/model/hf.py"]
        VLLMPath["generate_vllm()<br/>chandra/model/vllm.py"]
        
        Results["List[GenerationResult]<br/>chandra/model/schema.py"]
    end
    
    subgraph "Output Stage"
        ParseHTML["parse_html()<br/>chandra/output.py"]
        ParseMD["parse_markdown()<br/>chandra/output.py"]
        
        OutputItems["List[BatchOutputItem]<br/>chandra/model/schema.py"]
    end
    
    Files --> LoadFile
    LoadFile --> BatchItems
    
    BatchItems --> Manager
    Manager --> Decision
    
    Decision -->|"'hf'"| HFPath
    Decision -->|"'vllm'"| VLLMPath
    
    HFPath --> Results
    VLLMPath --> Results
    
    Results --> ParseHTML
    Results --> ParseMD
    
    ParseHTML --> OutputItems
    ParseMD --> OutputItems
```

**Sources:** [chandra/model/__init__.py:20-65](), [chandra/model/schema.py:1-48]()

## Configuration and Deployment

Chandra uses a centralized configuration system based on Pydantic's `BaseSettings` for type-safe environment variable loading. This allows the system to scale from local development to production vLLM clusters without code changes.

**Deployment Modes:**
1. **Local Development**: Uses the HuggingFace backend (`method='hf'`) for local PyTorch inference.
2. **Production vLLM**: Uses a remote vLLM server (`method='vllm'`) for high-throughput batch processing.
3. **Hosted API**: Connects to the [Datalab Hosted API](https://www.datalab.to/) for managed infrastructure.

For detailed configuration options, see [Settings System](#7.1).

**Sources:** [chandra/settings.py:1-45](), [README.md:38-42]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/__init__.py](chandra/model/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Chandra OCR system, including its component structure, design patterns, and operational modes. It focuses on how major subsystems interact and the architectural decisions that enable both local development and production deployment.

For detailed information about specific subsystems, see:
- Data flow and transformation steps: [Processing Pipeline](#4.2)
- Schema definitions and types: [Data Schemas](#4.3)
- Backend implementations: [Inference System](#5)
- Individual components: [Core Components](#6)

---

## Architectural Overview

Chandra is structured as a modular Python application with four entry points, a three-stage processing pipeline, and a dual-backend inference system. The architecture supports both standalone local execution and distributed server-based inference.

### High-Level Component Map

```mermaid
graph TB
    subgraph EntryPoints["Entry Points (pyproject.toml:45-48)"]
        CLI["chandra<br/>chandra.scripts.cli:main"]
        WebApp["chandra_app<br/>chandra.scripts.run_app:main"]
        Screenshot["chandra_screenshot<br/>chandra.scripts.screenshot_app:main"]
        VLLMLauncher["chandra_vllm<br/>chandra.scripts.vllm:main"]
    end
    
    subgraph CorePipeline["Core Processing Pipeline"]
        Input["chandra.input<br/>load_pdf_images()<br/>load_file()"]
        Manager["InferenceManager<br/>chandra.model.__init__:10-65<br/>generate()"]
        Output["chandra.output<br/>parse_markdown()<br/>parse_html()<br/>parse_chunks()"]
    end
    
    subgraph Backends["Inference Backends"]
        HF["chandra.model.hf<br/>load_model()<br/>generate_hf()"]
        VLLM["chandra.model.vllm<br/>generate_vllm()"]
    end
    
    subgraph Config["Configuration Layer"]
        Settings["Settings<br/>chandra.settings:6-30<br/>pydantic BaseSettings"]
    end
    
    subgraph Schemas["Data Schemas"]
        BatchInput["BatchInputItem<br/>chandra.model.schema"]
        BatchOutput["BatchOutputItem<br/>chandra.model.schema"]
        GenResult["GenerationResult<br/>chandra.model.schema"]
    end
    
    CLI --> Input
    WebApp --> Input
    Screenshot --> Input
    
    Input --> BatchInput
    BatchInput --> Manager
    Manager --> HF
    Manager --> VLLM
    HF --> GenResult
    VLLM --> GenResult
    GenResult --> Output
    Output --> BatchOutput
    
    Settings -.configures.-> Manager
    Settings -.configures.-> HF
    Settings -.configures.-> VLLM
    
    BatchOutput --> CLI
    BatchOutput --> WebApp
    BatchOutput --> Screenshot
    
    VLLMLauncher -.launches.-> VLLM
```

Sources: [chandra/model/__init__.py:1-66](), [pyproject.toml:45-48]()

---

## Package Structure

The codebase is organized as a single Python package `chandra` with specialized submodules for different concerns.

### Module Hierarchy

| Module | Primary Components | Responsibility |
|--------|-------------------|----------------|
| `chandra.model` | `InferenceManager`, `generate_hf()`, `generate_vllm()` | Inference orchestration and backend implementations |
| `chandra.input` | `load_file()`, `load_pdf_images()` | PDF and image loading, page extraction |
| `chandra.output` | `parse_markdown()`, `parse_html()`, `parse_chunks()`, `extract_images()` | Format conversion and layout parsing |
| `chandra.prompts` | `PROMPT_MAPPING`, `PROMPT_LAYOUT`, `ALLOWED_TAGS` | OCR instruction templates |
| `chandra.settings` | `Settings`, `settings` singleton | Configuration management via pydantic |
| `chandra.scripts` | `cli.main()`, `run_app.main()`, etc. | Entry point implementations |
| `chandra.model.schema` | `BatchInputItem`, `BatchOutputItem`, `GenerationResult`, `LayoutBlock` | Type definitions for pipeline data |

### Component Dependency Graph

```mermaid
graph LR
    Scripts["chandra.scripts<br/>cli, run_app,<br/>screenshot_app, vllm"]
    Model["chandra.model<br/>InferenceManager"]
    HF["chandra.model.hf<br/>HuggingFace backend"]
    VLLM["chandra.model.vllm<br/>vLLM backend"]
    Input["chandra.input<br/>File loaders"]
    Output["chandra.output<br/>Format parsers"]
    Prompts["chandra.prompts<br/>Templates"]
    Settings["chandra.settings<br/>Configuration"]
    Schema["chandra.model.schema<br/>Data types"]
    Utils["chandra.model.util<br/>scale_to_fit<br/>detect_repeat_token"]
    
    Scripts --> Model
    Scripts --> Input
    Model --> HF
    Model --> VLLM
    Model --> Output
    Model --> Schema
    HF --> Utils
    VLLM --> Utils
    Output --> Schema
    Input --> Schema
    Model --> Prompts
    
    Settings --> Scripts
    Settings --> Model
    Settings --> HF
    Settings --> VLLM
```

Sources: [chandra/model/__init__.py:1-8](), [pyproject.toml:50-51]()

---

## Core Design Patterns

### 1. Dual-Backend Pattern

The system implements a strategy pattern for inference, allowing runtime selection between two backends with different operational characteristics. This is managed by the `InferenceManager` class.

```mermaid
graph TB
    Client["Client Code<br/>CLI or Python API"]
    IM["InferenceManager<br/>__init__(method='vllm'|'hf')"]
    
    subgraph HFPath["HuggingFace Path (method='hf')"]
        LoadModel["load_model()<br/>chandra.model.hf:load_model<br/>Eager initialization"]
        HFModel["Qwen3VLForConditionalGeneration<br/>Cached in memory"]
        GenHF["generate_hf()<br/>chandra.model.hf:generate_hf<br/>Direct inference"]
    end
    
    subgraph VLLMPath["vLLM Path (method='vllm')"]
        GenVLLM["generate_vllm()<br/>chandra.model.vllm:generate_vllm<br/>HTTP client"]
        OpenAIClient["OpenAI API Client<br/>openai.chat.completions"]
    end
    
    Client --> IM
    IM -->|method='hf'| LoadModel
    IM -->|method='vllm'| GenVLLM
    LoadModel --> HFModel
    HFModel --> GenHF
    GenVLLM --> OpenAIClient
    
    GenHF --> Result["GenerationResult"]
    OpenAIClient --> Result
```

**Key characteristics:**

| Aspect | HuggingFace Backend | vLLM Backend |
|--------|-------------------|--------------|
| **Initialization** | Eager - `load_model()` at startup | Lazy - no local state |
| **State** | Stateful - model cached in memory | Stateless - HTTP per request |
| **Location** | `chandra/model/hf.py` | `chandra/model/vllm.py` |
| **Dependencies** | `transformers`, `torch`, `qwen-vl-utils` | `openai` client library |
| **Use Case** | Local development, single-process | Production, distributed, horizontal scaling |
| **Latency** | Low after warmup | Network RTT + inference |
| **Resource Management** | Manual memory management | Server-side via Docker |

Sources: [chandra/model/__init__.py:10-18](), [chandra/model/__init__.py:33-48]()

### 2. Configuration Injection

The `Settings` class uses pydantic's `BaseSettings` to create a centralized configuration singleton that all components access.

```mermaid
graph TB
    EnvFile["local.env file"]
    SystemEnv["System environment<br/>variables"]
    
    Settings["Settings class<br/>chandra.settings:Settings<br/>pydantic BaseSettings"]
    Singleton["settings instance<br/>chandra.settings:settings"]
    
    Manager["InferenceManager<br/>chandra.model.__init__:30-31"]
    HFBackend["generate_hf()<br/>chandra.model.hf"]
    VLLMBackend["generate_vllm()<br/>chandra.model.vllm"]
    
    EnvFile -.env_file.-> Settings
    SystemEnv -.environ.-> Settings
    Settings --> Singleton
    
    Singleton -.BBOX_SCALE.-> Manager
    Singleton -.VLLM_API_BASE.-> Manager
```

**Configuration precedence:**
1. System environment variables (highest)
2. `local.env` file via `find_dotenv()`
3. Defaults in `Settings` class definition

Sources: [chandra/model/__init__.py:30-31](), [chandra/model/__init__.py:7]()

### 3. Batch Processing Pipeline

All processing operates on batches of `BatchInputItem` objects, enabling parallelization and consistent data flow through the `InferenceManager.generate` method.

```mermaid
graph LR
    BatchInput["List[BatchInputItem]<br/>chandra.model.schema"]
    Generate["InferenceManager.generate()<br/>chandra.model.__init__:20-65"]
    BatchOutput["List[BatchOutputItem]<br/>chandra.model.schema"]
    
    BatchInput --> Generate
    Generate --> BatchOutput
    
    BatchOutput --> MD["markdown field"]
    BatchOutput --> HTML["html field"]
    BatchOutput --> Chunks["chunks field"]
    BatchOutput --> ImgDict["images dict"]
```

Sources: [chandra/model/__init__.py:20-65](), [chandra/model/schema.py]()

---

## Data Flow Architecture

The system transforms data through well-defined stages with explicit schema boundaries.

### Schema-Driven Pipeline

```mermaid
graph TB
    subgraph InputStage["Input Stage"]
        BatchIn["BatchInputItem<br/>image: Image.Image<br/>prompt_type: str<br/>bbox_scale: int"]
    end
    
    subgraph InferenceStage["Inference Stage"]
        Generate["InferenceManager.generate()"]
        Backend["HF or vLLM backend"]
        GenRes["GenerationResult<br/>raw: str<br/>token_count: int<br/>error: str|None"]
    end
    
    subgraph OutputStage["Output Stage"]
        ParseMD["parse_markdown()<br/>chandra.output:parse_markdown"]
        ParseHTML["parse_html()<br/>chandra.output:parse_html"]
        ParseChunks["parse_chunks()<br/>chandra.output:parse_chunks"]
        ExtractImg["extract_images()<br/>chandra.output:extract_images"]
        
        BatchOut["BatchOutputItem<br/>markdown: str<br/>html: str<br/>chunks: List[dict]<br/>images: Dict[str, Image]<br/>page_box: List[int]<br/>token_count: int<br/>error: str|None"]
    end
    
    BatchIn --> Generate
    Generate --> Backend
    Backend --> GenRes
    
    GenRes --> ParseMD
    GenRes --> ParseHTML
    GenRes --> ParseChunks
    GenRes --> ExtractImg
    
    ParseMD --> BatchOut
    ParseHTML --> BatchOut
    ParseChunks --> BatchOut
    ExtractImg --> BatchOut
```

**Schema responsibilities:**

| Schema Class | File Location | Purpose |
|--------------|---------------|---------|
| `BatchInputItem` | `chandra/model/schema.py` | Wraps input image with processing parameters |
| `GenerationResult` | `chandra/model/schema.py` | Raw model output with metadata |
| `BatchOutputItem` | `chandra/model/schema.py` | Final multi-format output container |
| `LayoutBlock` | `chandra/model/schema.py` | Individual content block with bounding box |

Sources: [chandra/model/__init__.py:20-65](), [chandra/model/schema.py]()

---

## Deployment Topologies

The architecture supports multiple deployment configurations.

### Local Development Mode

```mermaid
graph TB
    Dev["Developer machine"]
    
    subgraph LocalProc["Single Python Process"]
        CLI["chandra CLI"]
        IM["InferenceManager<br/>method='hf'"]
        HFBackend["HuggingFace Backend<br/>chandra.model.hf"]
    end
    
    Dev --> CLI
    CLI --> IM
    IM --> HFBackend
```

**Characteristics:**
- Single process execution
- Model loaded via `load_model()` at startup [chandra/model/__init__.py:15-16]()
- Dependencies: Requires `torch` and `transformers` [pyproject.toml:27-32]()

### Production Mode

```mermaid
graph TB
    subgraph Clients["Client Processes"]
        CLI["chandra CLI"]
        WebApp["chandra_app"]
    end
    
    subgraph Server["Inference Server"]
        VLLMServer["vLLM server<br/>OpenAI-compatible API"]
    end
    
    CLI -->|HTTP POST| VLLMServer
    WebApp -->|HTTP POST| VLLMServer
```

**Characteristics:**
- Client-server architecture
- Server launched via `chandra_vllm` script [pyproject.toml:48]()
- Clients use `method='vllm'` and connect via `VLLM_API_BASE` [chandra/model/__init__.py:31-40]()

Sources: [chandra/model/__init__.py:11-18](), [pyproject.toml:45-48]()

---

## Operational Modes

The system operates in two primary modes determined by the `method` parameter:

### Method Selection

```python
# Local execution
manager = InferenceManager(method="hf")

# Remote execution
manager = InferenceManager(method="vllm")
```

Source: [chandra/model/__init__.py:11-18]()

| Mode | Initialization Cost | Request Latency | Memory Usage | Concurrency Model |
|------|-------------------|-----------------|--------------|-------------------|
| `hf` | High (model load) | Low (direct) | High (local) | Single-threaded |
| `vllm` | None (lazy) | Network RTT | Server-side | Multi-client |

Sources: [chandra/model/__init__.py:11-18](), [chandra/model/__init__.py:33-48]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/input.py](chandra/input.py)
- [chandra/model/__init__.py](chandra/model/__init__.py)
- [chandra/output.py](chandra/output.py)

</details>



This page provides a detailed technical breakdown of the data flow in Chandra, from raw document input through inference to structured output generation. The pipeline is designed to be modular, supporting multiple input formats and two primary inference backends.

## Pipeline Overview

The Chandra processing pipeline is orchestrated by the `InferenceManager` class [chandra/model/__init__.py:10-65](). It transforms input documents into high-fidelity structured data through five distinct stages: ingestion, preprocessing, dispatch, generation, and post-processing.

The following diagram maps the high-level data flow to specific code entities:

```mermaid
graph TB
    subgraph "Ingestion & Preprocessing"
        Input["File Path / URL"] --> Load["load_file()<br/>(input.py)"]
        Load --> PDF["load_pdf_images()"]
        Load --> IMG["load_image()"]
        PDF --> Scale["DPI Scaling & Flattening"]
        IMG --> Scale
    end

    subgraph "Dispatch & Generation"
        Scale --> IM["InferenceManager.generate()<br/>(model/__init__.py)"]
        IM --> Batch["BatchInputItem<br/>(model/schema.py)"]
        Batch --> VLLM["generate_vllm()<br/>(model/vllm.py)"]
        Batch --> HF["generate_hf()<br/>(model/hf.py)"]
        VLLM --> Res["GenerationResult"]
        HF --> Res
    end

    subgraph "Post-Processing & Asset Management"
        Res --> PChunks["parse_chunks()<br/>(output.py)"]
        Res --> PMD["parse_markdown()<br/>(output.py)"]
        Res --> PHTML["parse_html()<br/>(output.py)"]
        PChunks --> EImg["extract_images()<br/>(output.py)"]
        EImg --> Final["BatchOutputItem"]
    end
```

**Sources:** [chandra/model/__init__.py:10-65](), [chandra/input.py:1-77](), [chandra/output.py:1-97]()

---

## Stage 1: Input Processing

The input stage handles the conversion of various document formats into a standardized sequence of PIL Images.

### File Ingestion
The `load_file` function [chandra/input.py:66-76]() acts as the entry point. It uses the `filetype` library to determine the file format and routes the request accordingly:
- **PDFs**: Handled by `load_pdf_images` [chandra/input.py:27-50]().
- **Images**: Handled by `load_image` [chandra/input.py:16-24]().

### PDF Rendering and Normalization
Chandra uses `pypdfium2` for PDF processing. Key implementation details include:
- **Page Range Parsing**: `parse_range_str` [chandra/input.py:53-63]() converts strings like `"1-3,5"` into sorted, deduplicated integer lists.
- **Form Flattening**: The `flatten` function [chandra/input.py:10-14]() calls `FPDFPage_Flatten` to ensure annotations and form fields are visible in the rendered image.
- **Dynamic DPI Scaling**: To maintain OCR accuracy, `load_pdf_images` calculates a `scale_dpi` [chandra/input.py:41-42]() to ensure the minimum page dimension meets `settings.MIN_PDF_IMAGE_DIM`.

### Image Preprocessing
For standalone images, `load_image` [chandra/input.py:16-24]() ensures that small images are upscaled using `Image.Resampling.LANCZOS` if they fall below `settings.MIN_IMAGE_DIM`.

**Sources:** [chandra/input.py:10-76]()

---

## Stage 2: Inference Orchestration

The `InferenceManager` coordinates the transition from "Image Space" to "Token Space".

### The InferenceManager Class
Defined in `chandra/model/__init__.py`, this class manages the lifecycle of the inference session.
- **Initialization**: Validates the `method` ("vllm" or "hf") and loads the local model if required [chandra/model/__init__.py:11-18]().
- **Execution Routing**: The `generate` method [chandra/model/__init__.py:20-49]() dispatches the `BatchInputItem` list to either `generate_vllm` or `generate_hf`.

### Batch Creation
Data is encapsulated in `BatchInputItem` objects before being sent to the backends. This ensures that every image is accompanied by its specific prompt and configuration overrides like `bbox_scale` [chandra/model/__init__.py:30-48]().

**Sources:** [chandra/model/__init__.py:10-49]()

---

## Stage 3: Output Transformation

Once the model returns raw HTML strings via `GenerationResult`, the pipeline enters the post-processing phase to generate structured assets.

### HTML and Markdown Parsing
The raw output from the model is a custom HTML dialect. Chandra performs several cleanup steps:
1. **Cleaning**: `parse_html` [chandra/output.py:44-97]() removes hallucinated `<img>` tags [chandra/output.py:79-83](), wraps naked text in `<p>` tags [chandra/output.py:85-93](), and filters headers/footers based on user settings [chandra/output.py:59-65]().
2. **Markdown Conversion**: The `Markdownify` class [chandra/output.py:100-165]() extends `MarkdownConverter` to provide specialized handling for:
    - **Math**: Converts `<math>` tags to LaTeX delimiters (`$` or `$$`) [chandra/output.py:111-128]().
    - **Tables**: Preserves HTML tables within the Markdown for better rendering [chandra/output.py:130-131]().
    - **Escaping**: Handles dollar signs and underscores to prevent Markdown formatting errors [chandra/output.py:139-143]().

### Layout and Asset Extraction
The pipeline bridges the visual layout with the text content:

```mermaid
graph LR
    subgraph "Layout Extraction"
        Raw["Raw HTML"] --> PC["parse_chunks()"]
        PC --> LB["LayoutBlock (dataclass)"]
        LB --> BBox["Normalize BBox to Image Pixels"]
    end

    subgraph "Asset Management"
        LB --> EI["extract_images()"]
        EI --> Crop["PIL Image.crop()"]
        Crop --> Hash["MD5 Hash Filename"]
        Hash --> FinalImg["Extracted .webp"]
    end
```

- **BBox Normalization**: `parse_layout` [chandra/output.py:199-228]() converts the model's normalized coordinates (default 0-1000) back into pixel coordinates based on the original image dimensions [chandra/output.py:202-204]().
- **Image Cropping**: `extract_images` [chandra/output.py:24-41]() iterates through layout chunks, identifies "Image" or "Figure" labels, and crops the corresponding region from the source image [chandra/output.py:35]().

**Sources:** [chandra/output.py:24-228](), [chandra/model/__init__.py:51-64]()

---

## Data Flow Summary

The final result of the pipeline is a `BatchOutputItem` [chandra/model/__init__.py:54-63]().

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Markdown** | `parse_markdown()` | ATX-style Markdown with LaTeX and HTML tables. |
| **HTML** | `parse_html()` | Sanitized HTML with unique image `src` paths. |
| **Chunks** | `parse_chunks()` | List of dictionaries containing `bbox`, `label`, and `content`. |
| **Images** | `extract_images()` | Dictionary mapping generated filenames to PIL Image crops. |
| **Metadata** | `BatchOutputItem` | `token_count`, `page_box`, and error status. |

**Sources:** [chandra/model/__init__.py:50-65](), [chandra/output.py:192-197]()

---

# Page: Data Schemas

# Data Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/__init__.py](chandra/model/__init__.py)
- [chandra/model/schema.py](chandra/model/schema.py)
- [chandra/output.py](chandra/output.py)

</details>



This page documents the core data schemas used throughout the Chandra OCR system. These schemas define the structure of data as it flows through the processing pipeline, from input preparation through inference to output generation.

The four primary schemas are:
- **BatchInputItem** and **BatchOutputItem**: Request and response objects for batch processing.
- **GenerationResult**: Raw output from inference backends.
- **LayoutBlock**: Structured representation of document layout elements.

---

## Schema Overview

The Chandra system uses dataclasses to define four core schemas that represent data at different stages of the OCR pipeline:

| Schema | Location | Purpose | Stage |
|--------|----------|---------|-------|
| `BatchInputItem` | [chandra/model/schema.py:15-19]() | Input specification for OCR processing | Input |
| `GenerationResult` | [chandra/model/schema.py:8-11]() | Raw output from inference backend | Inference |
| `LayoutBlock` | [chandra/output.py:193-196]() | Structured document layout element | Post-processing |
| `BatchOutputItem` | [chandra/model/schema.py:22-31]() | Complete processed output with multiple formats | Output |

**Sources:** [chandra/model/schema.py:1-31](), [chandra/output.py:192-196]()

---

## Pipeline Data Flow

The following diagram bridges the natural language processing stages to the specific code entities that handle data transitions.

**Title: Natural Language Space to Code Entity Space Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InputDoc["Input Document"]
        RawInference["Raw Model Output"]
        StructuredData["Structured Layout"]
        FinalFormats["Final Export Formats"]
    end

    subgraph "Code Entity Space"
        BII["BatchInputItem<br/>(chandra/model/schema.py)"]
        IM["InferenceManager.generate()<br/>(chandra/model/__init__.py)"]
        GR["GenerationResult<br/>(chandra/model/schema.py)"]
        LB["LayoutBlock<br/>(chandra/output.py)"]
        BOI["BatchOutputItem<br/>(chandra/model/schema.py)"]
        PH["parse_html()<br/>(chandra/output.py)"]
        PM["parse_markdown()<br/>(chandra/output.py)"]
    end

    InputDoc --> BII
    BII --> IM
    IM --> GR
    GR --> PH
    GR --> PM
    GR --> LB
    PH --> BOI
    PM --> BOI
    LB --> BOI
    BOI --> FinalFormats
```

**Sources:** [chandra/model/__init__.py:20-65](), [chandra/model/schema.py:7-31](), [chandra/output.py:44-196]()

---

## BatchInputItem

`BatchInputItem` is the input schema that specifies what to process and how to process it. Each item represents a single page or image to be OCR'd.

### Definition

[chandra/model/schema.py:15-19]()

```python
@dataclass
class BatchInputItem:
    image: Image.Image
    prompt: str | None = None
    prompt_type: str | None = None
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | `PIL.Image.Image` | Yes | The source image to process (PDF page or standalone image). |
| `prompt` | `str \| None` | No | Custom prompt text to override the default prompt. |
| `prompt_type` | `str \| None` | No | Prompt template identifier (e.g., "ocr_layout", "ocr_plain"). |

**Sources:** [chandra/model/schema.py:14-19]()

---

## GenerationResult

`GenerationResult` represents the raw output from an inference backend (HuggingFace or vLLM) before post-processing.

### Definition

[chandra/model/schema.py:8-11]()

```python
@dataclass
class GenerationResult:
    raw: str
    token_count: int
    error: bool = False
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `raw` | `str` | Raw HTML output from the model containing `data-bbox` and `data-label` attributes. |
| `token_count` | `int` | Number of tokens generated by the model. |
| `error` | `bool` | Indicates whether an error occurred during inference. |

**Sources:** [chandra/model/schema.py:7-11]()

---

## LayoutBlock

`LayoutBlock` represents a single structured element from the document layout, extracted from the raw HTML output by the `parse_layout()` function.

### Definition

[chandra/output.py:193-196]()

```python
@dataclass
class LayoutBlock:
    bbox: list[int]
    label: str
    content: str
```

### Bounding Box Normalization

The `parse_layout()` function [chandra/output.py:199-221]() performs coordinate normalization:

1. Parses `data-bbox` attribute from the div (space-separated string).
2. Scales coordinates from model coordinate space (determined by `bbox_scale` setting) to actual image dimensions.
3. Clamps coordinates to valid image bounds.

The scaling logic uses `width_scaler = width / bbox_scale` and `height_scaler = height / bbox_scale` [chandra/output.py:203-204]().

**Sources:** [chandra/output.py:192-221]()

---

## BatchOutputItem

`BatchOutputItem` is the comprehensive output schema containing the same content in multiple representations.

### Definition

[chandra/model/schema.py:22-31]()

```python
@dataclass
class BatchOutputItem:
    markdown: str
    html: str
    chunks: dict
    raw: str
    page_box: List[int]
    token_count: int
    images: dict
    error: bool
```

### Field Relationships and Processing

The following diagram illustrates how the `InferenceManager` populates the `BatchOutputItem` by calling various processing functions.

**Title: InferenceManager Post-Processing Logic**
```mermaid
graph TD
    subgraph "Inference Logic"
        GV["generate_vllm()"]
        GH["generate_hf()"]
    end

    subgraph "Schema Entities"
        GR["GenerationResult"]
        BII["BatchInputItem"]
        BOI["BatchOutputItem"]
    end

    subgraph "Post-Processing Functions"
        PC["parse_chunks()"]
        PM["parse_markdown()"]
        PH["parse_html()"]
        EI["extract_images()"]
    end

    GV --> GR
    GH --> GR
    GR --> PC
    GR --> PM
    GR --> PH
    PC --> BOI
    PM --> BOI
    PH --> BOI
    PC --> EI
    BII --> EI
    EI --> BOI
```

**Sources:** [chandra/model/__init__.py:33-65](), [chandra/output.py:24-189]()

### Output Formats

#### Markdown Format
Generated by `parse_markdown()` [chandra/output.py:167-189](). It uses a specialized `Markdownify` class [chandra/output.py:100-165]() to:
- Handle math delimiters (`$` and `$$`) [chandra/output.py:111-128]().
- Preserve HTML tables [chandra/output.py:130-131]().
- Escape special characters like brackets in links [chandra/output.py:133-137]().

#### HTML Format
Generated by `parse_html()` [chandra/output.py:44-97](). It cleans the model output by:
- Filtering headers/footers based on `include_headers_footers` [chandra/output.py:60-62]().
- Injecting `src` attributes into `<img>` tags for extracted images [chandra/output.py:67-77]().
- Stripping hallucinated `<img>` tags from non-image blocks [chandra/output.py:80-83]().

#### Images Format
Generated by `extract_images()` [chandra/output.py:24-41](). It:
- Iterates through chunks with labels "Image" or "Figure" [chandra/output.py:29]().
- Crops the original `PIL.Image.Image` using the normalized `bbox` [chandra/output.py:35]().
- Generates a unique filename based on the HTML hash and block index [chandra/output.py:39]().

**Sources:** [chandra/output.py:19-189](), [chandra/model/__init__.py:51-64]()

---

## Data Serialization

### Chunk Extraction
The `parse_chunks` function (imported in `chandra/model/__init__.py:6`) converts `LayoutBlock` objects into a list of dictionaries. This allows the `chunks` field in `BatchOutputItem` to be easily serialized to JSON.

### Image Naming
Image filenames in the `images` dictionary are generated using `get_image_name()` [chandra/output.py:19-21](), which creates a deterministic name based on the MD5 hash of the raw HTML and the element's position.

**Sources:** [chandra/output.py:14-21](), [chandra/model/__init__.py:52-61]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/__init__.py](chandra/model/__init__.py)

</details>



## Purpose and Scope

The Inference System provides a unified abstraction layer for running OCR inference on document images using vision-language models. It orchestrates the entire inference pipeline from receiving batch input items through model execution to producing structured output in multiple formats. The system supports two inference backends: local HuggingFace models and remote vLLM servers.

This page covers the overall inference architecture and the `InferenceManager` orchestration layer. For detailed information about specific components:
- Backend implementations: see [HuggingFace Backend](#5.2) and [vLLM Backend](#5.3)
- Input/output data structures: see [Data Schemas](#4.3)
- Prompt construction: see [Prompts System](#6.3)

**Sources:** [chandra/model/__init__.py:1-66]()

---

## System Architecture

The inference system uses a dual-backend architecture where the `InferenceManager` class abstracts over two distinct inference methods. This design allows the same client code to work with either local HuggingFace models or remote vLLM servers.

### Component Relationship

The following diagram illustrates how the `InferenceManager` bridges high-level application code with low-level model execution backends.

```mermaid
graph TB
    subgraph "Application_Space"
        CLI["chandra.scripts.cli"]
        WebApp["chandra.app.screenshot_app"]
    end
    
    subgraph "Orchestration_Space"
        IM["InferenceManager [chandra/model/__init__.py]"]
    end
    
    subgraph "Backend_Space"
        HFB["generate_hf [chandra/model/hf.py]"]
        VLB["generate_vllm [chandra/model/vllm.py]"]
    end
    
    subgraph "Execution_Space"
        LModel["Qwen2VL Model [transformers]"]
        VServer["vLLM OpenAI Server"]
    end
    
    CLI --> IM
    WebApp --> IM
    
    IM -- "self.method == 'hf'" --> HFB
    IM -- "self.method == 'vllm'" --> VLB
    
    HFB --> LModel
    VLB --> VServer
```

**Diagram: Inference System Component Architecture**

The architecture separates concerns into three layers:

1. **Orchestration Layer**: `InferenceManager` [chandra/model/__init__.py:10]() provides method selection and output transformation.
2. **Backend Layer**: Two implementations (`generate_hf` [chandra/model/hf.py]() and `generate_vllm` [chandra/model/vllm.py]()) handle model execution.
3. **Output Processing**: Unified parsing layer transforms raw model output into multiple formats via `parse_markdown`, `parse_html`, and `parse_chunks` [chandra/model/__init__.py:52-61]().

**Sources:** [chandra/model/__init__.py:1-66]()

---

## InferenceManager Class

The `InferenceManager` class is the primary entry point for running inference. It is initialized with a method selection and provides a single `generate()` method that handles backend routing, execution, and output transformation.

### Initialization

```python
manager = InferenceManager(method="vllm")  # or "hf"
```

The constructor performs method validation and model loading:

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `method` | `str` | `"vllm"`, `"hf"` | Selects inference backend [chandra/model/__init__.py:12-13]() |

When `method="hf"`, the constructor calls `load_model()` [chandra/model/__init__.py:16]() to load the HuggingFace model into memory. When `method="vllm"`, no local model is loaded since inference is performed via API calls [chandra/model/__init__.py:18]().

**Sources:** [chandra/model/__init__.py:10-18]()

### Generation Method

The `generate()` method accepts a batch of `BatchInputItem` [chandra/model/schema.py]() objects and returns a batch of `BatchOutputItem` [chandra/model/schema.py]() objects:

```python
def generate(
    self, 
    batch: List[BatchInputItem], 
    max_output_tokens=None, 
    **kwargs
) -> List[BatchOutputItem]
```

**Input Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch` | `List[BatchInputItem]` | Required | Input images with prompts |
| `max_output_tokens` | `int` | `None` | Maximum tokens to generate |
| `include_images` | `bool` | `None` | Include extracted images in output [chandra/model/__init__.py:24-25]() |
| `include_headers_footers` | `bool` | `None` | Include page headers/footers [chandra/model/__init__.py:26-29]() |
| `bbox_scale` | `float` | `settings.BBOX_SCALE` | Coordinate scaling factor [chandra/model/__init__.py:30]() |
| `vllm_api_base` | `str` | `settings.VLLM_API_BASE` | vLLM server URL [chandra/model/__init__.py:31]() |

**Sources:** [chandra/model/__init__.py:20-48]()

---

## Inference Pipeline

The generation pipeline progresses through backend-specific execution followed by unified output transformation:

```mermaid
flowchart TD
    Input["List[BatchInputItem]"]
    
    subgraph "Routing_Logic [chandra/model/__init__.py]"
        MSelect{"self.method"}
        HFCall["generate_hf()"]
        VLLMCall["generate_vllm()"]
    end
    
    subgraph "Post_Processing [chandra/output.py]"
        PChunks["parse_chunks()"]
        PMD["parse_markdown()"]
        PHTML["parse_html()"]
        ExImg["extract_images()"]
    end
    
    Output["List[BatchOutputItem]"]
    
    Input --> MSelect
    MSelect -- "hf" --> HFCall
    MSelect -- "vllm" --> VLLMCall
    
    HFCall --> PChunks
    VLLMCall --> PChunks
    
    PChunks --> PMD
    PChunks --> PHTML
    PChunks --> ExImg
    
    PMD --> Output
    PHTML --> Output
    ExImg --> Output
```

**Diagram: Inference Execution Flow**

The pipeline consists of two main phases:

### Phase 1: Backend Execution

The method selection determines which backend function is called [chandra/model/__init__.py:33-48]():

- **vLLM path**: Calls `generate_vllm()` [chandra/model/vllm.py]() with batch, configuration parameters, and API base URL.
- **HuggingFace path**: Calls `generate_hf()` [chandra/model/hf.py]() with batch, loaded model reference, and configuration.

Both backends return a list of `GenerationResult` objects containing raw text output, token counts, and any errors.

### Phase 2: Output Transformation

For each result-input pair, the manager performs parallel parsing [chandra/model/__init__.py:50-64]():

1. **Layout extraction**: `parse_chunks()` [chandra/model/__init__.py:52]() extracts bounding box information for layout blocks.
2. **Markdown conversion**: `parse_markdown()` [chandra/model/__init__.py:55]() converts raw output to clean Markdown.
3. **HTML cleaning**: `parse_html()` [chandra/model/__init__.py:56]() processes and validates HTML structure.
4. **Image extraction**: `extract_images()` [chandra/model/__init__.py:61]() extracts base64-encoded images from layout chunks.

All outputs are packaged into a `BatchOutputItem` [chandra/model/__init__.py:54]() along with metadata (page dimensions, token count, errors).

**Sources:** [chandra/model/__init__.py:20-65]()

---

## Backend Selection Criteria

The choice between HuggingFace and vLLM backends depends on deployment requirements:

| Factor | HuggingFace (`method="hf"`) | vLLM (`method="vllm"`) |
|--------|----------------------------|----------------------|
| **Deployment** | Local, single machine | Remote server, distributed |
| **Batch Size** | 1 (sequential processing) | Large batches (parallel) |
| **GPU Memory** | Requires full model in VRAM | Shared across requests |
| **Setup** | Simple, no server needed | Requires vLLM server setup |
| **Use Case** | Development, testing | Production, batch processing |

The vLLM backend is the default [chandra/model/__init__.py:11]() and recommended method for production use due to its superior throughput. The HuggingFace backend is suitable for local development.

**Sources:** [chandra/model/__init__.py:11-18]()

---

## Configuration Parameters

The inference system accepts several configuration parameters that control behavior across both backends:

### Parameter Processing

The `generate()` method separates configuration parameters into three categories [chandra/model/__init__.py:23-31]():

1. **Output kwargs**: Parameters like `include_images` and `include_headers_footers` are extracted and passed to output parsers [chandra/model/__init__.py:23-29]().
2. **Backend kwargs**: Parameters like `bbox_scale` and `vllm_api_base` are passed to backend generation functions [chandra/model/__init__.py:30-31]().
3. **General kwargs**: Remaining `**kwargs` are passed through to the respective generation backends [chandra/model/__init__.py:39, 47]().

**Sources:** [chandra/model/__init__.py:20-48]()

---

## Error Handling

The inference system implements a multi-layer error handling strategy:

### Backend-Level Errors

Both backends return `GenerationResult` objects that include an `error` field. When inference fails, the error message is captured within the result object.

### Manager-Level Propagation

The `InferenceManager` propagates errors from backends to output items [chandra/model/__init__.py:62]():

```python
BatchOutputItem(
    ...,
    error=result.error
)
```

This ensures that errors are preserved through the entire pipeline and can be inspected by client code without crashing the batch process.

**Sources:** [chandra/model/__init__.py:50-64]()

---

## Integration Points

The inference system integrates with other Chandra components through well-defined interfaces:

- **Input Integration**: Accepts `BatchInputItem` objects created by the input processing layer.
- **Output Integration**: Produces `BatchOutputItem` objects containing Markdown, HTML, chunks, and images.
- **Settings Integration**: Reads default configuration (e.g., `BBOX_SCALE`, `VLLM_API_BASE`) from `chandra.settings.settings` [chandra/model/__init__.py:7, 30-31]().

**Sources:** [chandra/model/__init__.py:1-8]()

---

## Summary

The Inference System provides a clean abstraction over two distinct inference backends through the `InferenceManager` class. Key architectural decisions include:

1. **Unified Interface**: Single `generate()` method works with both backends.
2. **Automatic Output Transformation**: Raw output is automatically parsed into multiple structured formats.
3. **Flexible Configuration**: Parameters can be passed directly or loaded from settings.
4. **Error Propagation**: Errors from backends are preserved in output items.

For implementation details of specific components, see:
- [Inference Manager](#5.1) - Detailed manager implementation.
- [HuggingFace Backend](#5.2) - Local model inference.
- [vLLM Backend](#5.3) - Remote server inference.
- [Model Utilities](#5.4) - Supporting utility functions.

**Sources:** [chandra/model/__init__.py:1-66]()

---

# Page: Inference Manager

# Inference Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/__init__.py](chandra/model/__init__.py)
- [chandra/model/schema.py](chandra/model/schema.py)

</details>



## Purpose and Scope

The **Inference Manager** is the central orchestration component in Chandra's inference system. It provides a unified interface for document OCR processing while abstracting the choice between two backend implementations: local HuggingFace models and remote vLLM servers. The manager handles model initialization, coordinates batch inference requests, and transforms raw model outputs into structured formats.

Sources: [chandra/model/__init__.py:10-66]()

---

## Overview

The `InferenceManager` class serves as the primary entry point for all OCR inference operations in Chandra. It implements a strategy pattern that allows runtime selection between two inference backends while presenting a consistent API to client code. This design enables the system to support both local development scenarios (using HuggingFace) and production deployments (using vLLM) without requiring changes to client code.

The manager handles three primary responsibilities:
1. **Backend Selection and Initialization** - choosing and configuring the appropriate inference backend.
2. **Inference Coordination** - routing batch requests to the selected backend.
3. **Output Transformation** - converting raw model outputs into multiple structured formats using the output processing pipeline.

Sources: [chandra/model/__init__.py:10-19]()

---

## Class Architecture

### InferenceManager Class Structure

The `InferenceManager` class maintains minimal state: only the selected inference method and an optional model object (used only for HuggingFace backend). The class imports its dependencies from four main modules: model backends, output processors, schema definitions, and settings.

Title: InferenceManager Class Structure and Dependencies
```mermaid
graph TD
    IM["InferenceManager<br/>chandra/model/__init__.py"]
    
    subgraph "Initialization"
        Init["__init__(method='vllm')"]
        MethodAttr["self.method: str"]
        ModelAttr["self.model: object | None"]
    end
    
    subgraph "Generation"
        Generate["generate(batch, max_output_tokens, **kwargs)"]
        Returns["Returns: List[BatchOutputItem]"]
    end
    
    subgraph "Backend_Imports"
        HFLoad["load_model()"]
        HFGen["generate_hf()"]
        VLLMGen["generate_vllm()"]
    end
    
    subgraph "Output_Imports"
        ParseMD["parse_markdown()"]
        ParseHTML["parse_html()"]
        ParseChunks["parse_chunks()"]
        ExtractImg["extract_images()"]
    end
    
    subgraph "Schema_Imports"
        BatchIn["BatchInputItem"]
        BatchOut["BatchOutputItem"]
        GenResult["GenerationResult"]
    end
    
    subgraph "Settings_Import"
        Settings["settings.BBOX_SCALE<br/>settings.VLLM_API_BASE"]
    end
    
    IM --> Init
    IM --> Generate
    
    Init --> MethodAttr
    Init --> ModelAttr
    Init --> HFLoad
    
    Generate --> HFGen
    Generate --> VLLMGen
    Generate --> ParseMD
    Generate --> ParseHTML
    Generate --> ParseChunks
    Generate --> ExtractImg
    Generate --> BatchIn
    Generate --> BatchOut
    Generate --> GenResult
    Generate --> Settings
    
    Generate --> Returns
```

Sources: [chandra/model/__init__.py:1-19](), [chandra/model/schema.py:1-31]()

---

## Initialization and Method Selection

### Constructor Parameters

The `InferenceManager` constructor accepts a single required parameter:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `method` | `str` | `"vllm"` | Backend selection: `"vllm"` or `"hf"` |

### Backend Selection Logic

The constructor validates the method parameter and performs backend-specific initialization. For the `"hf"` method, the constructor eagerly loads the HuggingFace model into memory using `load_model()`. For the `"vllm"` method, no model loading occurs since inference will be performed via remote API calls.

Title: Backend Initialization Flow
```mermaid
graph TD
    Start["InferenceManager(method)"]
    Validate{"method in<br/>('vllm', 'hf')?"}
    VLLMPath["method == 'vllm'"]
    HFPath["method == 'hf'"]
    
    VLLMInit["self.model = None"]
    HFInit["self.model = load_model()"]
    
    SetMethod["self.method = method"]
    
    Error["AssertionError:<br/>'method must be vllm or hf'"]
    Ready["InferenceManager Ready"]
    
    Start --> Validate
    Validate -->|No| Error
    Validate -->|Yes| SetMethod
    
    SetMethod --> VLLMPath
    SetMethod --> HFPath
    
    VLLMPath --> VLLMInit
    HFPath --> HFInit
    
    VLLMInit --> Ready
    HFInit --> Ready
```

Sources: [chandra/model/__init__.py:11-18]()

---

## The Generate Method

### Method Signature

```python
def generate(
    self, 
    batch: List[BatchInputItem], 
    max_output_tokens=None, 
    **kwargs
) -> List[BatchOutputItem]
```

The `generate()` method is the primary interface for performing OCR inference on a batch of documents. It accepts a list of `BatchInputItem` objects and returns a list of `BatchOutputItem` objects.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch` | `List[BatchInputItem]` | Required | List of input items with images and prompts [chandra/model/schema.py:15-19]() |
| `max_output_tokens` | `int` | `None` | Maximum tokens to generate per item |
| `include_images` | `bool` | via kwargs | Whether to include extracted images in output |
| `include_headers_footers` | `bool` | via kwargs | Whether to preserve headers/footers in output |
| `bbox_scale` | `float` | `settings.BBOX_SCALE` | Scaling factor for bounding boxes |
| `vllm_api_base` | `str` | `settings.VLLM_API_BASE` | Base URL for vLLM API |

Sources: [chandra/model/__init__.py:20-32](), [chandra/model/schema.py:15-19]()

---

## Processing Pipeline

### Data Flow Through generate()

The processing pipeline consists of three main stages:
1. **Parameter Extraction**: Separates output-specific kwargs from backend-specific kwargs.
2. **Backend Inference**: Routes to the appropriate backend (`generate_vllm` or `generate_hf`) and receives raw `GenerationResult` objects.
3. **Output Transformation**: Iterates through results and input items to perform post-processing and construct `BatchOutputItem` objects.

Title: Complete Data Flow Through generate() Method
```mermaid
graph TD
    Input["List[BatchInputItem]<br/>image + prompt"]
    
    ExtractKwargs["Extract kwargs:<br/>include_images<br/>include_headers_footers<br/>bbox_scale<br/>vllm_api_base"]
    
    RouteDecision{"self.method"}
    
    VLLMCall["generate_vllm(batch,<br/>max_output_tokens,<br/>bbox_scale,<br/>vllm_api_base,<br/>**kwargs)"]
    
    HFCall["generate_hf(batch,<br/>self.model,<br/>max_output_tokens,<br/>bbox_scale,<br/>**kwargs)"]
    
    Results["List[GenerationResult]<br/>raw + token_count + error"]
    
    ProcessLoop["For each result, input_item in zip(results, batch)"]
    
    ParseChunksCall["chunks = parse_chunks(result.raw,<br/>input_item.image,<br/>bbox_scale)"]
    
    CreateOutput["BatchOutputItem:<br/>- markdown = parse_markdown(raw, **output_kwargs)<br/>- html = parse_html(raw, **output_kwargs)<br/>- chunks = chunks<br/>- raw = raw<br/>- page_box = [0, 0, width, height]<br/>- token_count = token_count<br/>- images = extract_images(raw, chunks, image)<br/>- error = error"]
    
    OutputList["List[BatchOutputItem]"]
    
    Input --> ExtractKwargs
    ExtractKwargs --> RouteDecision
    
    RouteDecision -->|"'vllm'"| VLLMCall
    RouteDecision -->|"'hf'"| HFCall
    
    VLLMCall --> Results
    HFCall --> Results
    
    Results --> ProcessLoop
    ProcessLoop --> ParseChunksCall
    ParseChunksCall --> CreateOutput
    CreateOutput --> OutputList
```

Sources: [chandra/model/__init__.py:20-65](), [chandra/model/schema.py:8-31]()

---

## Output Processing Pipeline

The `InferenceManager` performs parallel output transformation on each inference result, creating distinct output representations simultaneously.

### Output Transformation Steps

Title: Output Processing Transformations
```mermaid
graph LR
    RawHTML["result.raw<br/>(HTML string)"]
    
    subgraph "Parallel_Transformations"
        MD["parse_markdown(raw)<br/>→ Markdown string"]
        HTML["parse_html(raw)<br/>→ Cleaned HTML"]
        Chunks["parse_chunks(raw, image)<br/>→ Layout chunks + bboxes"]
        Images["extract_images(raw, chunks, image)<br/>→ Image dictionary"]
    end
    
    Output["BatchOutputItem<br/>markdown, html, chunks,<br/>images, raw, page_box,<br/>token_count, error"]
    
    RawHTML --> MD
    RawHTML --> HTML
    RawHTML --> Chunks
    RawHTML --> Images
    
    MD --> Output
    HTML --> Output
    Chunks --> Output
    Images --> Output
```

### Output Fields in BatchOutputItem

| Field | Type | Source Function | Description |
|-------|------|-----------------|-------------|
| `markdown` | `str` | `parse_markdown()` | Cleaned Markdown representation [chandra/model/__init__.py:55]() |
| `html` | `str` | `parse_html()` | Cleaned HTML representation [chandra/model/__init__.py:56]() |
| `chunks` | `dict` | `parse_chunks()` | Layout blocks with bounding boxes [chandra/model/__init__.py:52]() |
| `raw` | `str` | Direct from result | Original HTML from model [chandra/model/__init__.py:58]() |
| `page_box` | `List[int]` | Computed | Page dimensions `[0, 0, width, height]` [chandra/model/__init__.py:59]() |
| `token_count` | `int` | Direct from result | Number of tokens generated [chandra/model/__init__.py:60]() |
| `images` | `dict` | `extract_images()` | Extracted embedded images [chandra/model/__init__.py:61]() |
| `error` | `bool` | Direct from result | Whether an error occurred [chandra/model/__init__.py:62]() |

Sources: [chandra/model/__init__.py:50-64](), [chandra/model/schema.py:22-30]()

---

## Configuration Management

The `InferenceManager` retrieves configuration values from multiple sources with a clear precedence hierarchy:

1. **Explicit kwargs**: highest priority, passed directly to `generate()`.
2. **Settings defaults**: fallback values from `settings.py`.
3. **Backend defaults**: lowest priority, defined in backend implementations.

Title: Configuration Extraction and Routing
```mermaid
graph TD
    Kwargs["**kwargs"]
    
    Extract1["output_kwargs = {}<br/>if 'include_images' in kwargs:<br/>  output_kwargs['include_images'] = kwargs.pop('include_images')"]
    
    Extract2["if 'include_headers_footers' in kwargs:<br/>  output_kwargs['include_headers_footers'] = kwargs.pop(...)"]
    
    Extract3["bbox_scale = kwargs.pop('bbox_scale',<br/>  settings.BBOX_SCALE)"]
    
    Extract4["vllm_api_base = kwargs.pop('vllm_api_base',<br/>  settings.VLLM_API_BASE)"]
    
    OutputKwargs["output_kwargs<br/>→ to parse functions"]
    BackendKwargs["kwargs<br/>→ to backend"]
    BboxScale["bbox_scale<br/>→ to backend + parse_chunks"]
    ApiBase["vllm_api_base<br/>→ to generate_vllm"]
    
    Kwargs --> Extract1
    Extract1 --> Extract2
    Extract2 --> Extract3
    Extract3 --> Extract4
    
    Extract1 --> OutputKwargs
    Extract2 --> OutputKwargs
    Extract3 --> BboxScale
    Extract4 --> ApiBase
    Extract4 --> BackendKwargs
```

Sources: [chandra/model/__init__.py:23-31]()

---

## Integration with Backends

### Backend Interface Requirements

Both backends (`generate_hf()` and `generate_vllm()`) must implement a consistent interface to be consumed by the manager.

Title: Backend Interface and Routing
```mermaid
graph TD
    Manager["InferenceManager.generate()"]
    
    subgraph "HuggingFace_Path"
        HFCheck["method == 'hf'"]
        HFParams["Parameters:<br/>- batch<br/>- self.model<br/>- max_output_tokens<br/>- bbox_scale<br/>- **kwargs"]
        HFFunc["generate_hf()"]
    end
    
    subgraph "vLLM_Path"
        VLLMCheck["method == 'vllm'"]
        VLLMParams["Parameters:<br/>- batch<br/>- max_output_tokens<br/>- bbox_scale<br/>- vllm_api_base<br/>- **kwargs"]
        VLLMFunc["generate_vllm()"]
    end
    
    Results["List[GenerationResult]"]
    
    Manager --> HFCheck
    Manager --> VLLMCheck
    
    HFCheck --> HFParams
    VLLMCheck --> VLLMParams
    
    HFParams --> HFFunc
    VLLMParams --> VLLMFunc
    
    HFFunc --> Results
    VLLMFunc --> Results
```

Sources: [chandra/model/__init__.py:33-48]()

---

## Error Handling

The `InferenceManager` does not perform internal error handling for the generation process; instead, it relies on the backend implementations to catch and report errors via the `error` field in the `GenerationResult` object.

Title: Error Flag Propagation
```mermaid
graph LR
    Backend["Backend Function<br/>(generate_hf or generate_vllm)"]
    GenResult["GenerationResult<br/>error=True/False"]
    Manager["InferenceManager.generate()"]
    BatchOut["BatchOutputItem<br/>error=True/False"]
    Client["Client Code"]
    
    Backend -->|"Returns"| GenResult
    GenResult -->|"Processed by"| Manager
    Manager -->|"Creates"| BatchOut
    BatchOut -->|"Returned to"| Client
```

Sources: [chandra/model/__init__.py:51-62](), [chandra/model/schema.py:8-11](), [chandra/model/schema.py:22-30]()

---

# Page: HuggingFace Backend

# HuggingFace Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/hf.py](chandra/model/hf.py)
- [tests/integration/test_image_inference.py](tests/integration/test_image_inference.py)

</details>



## Purpose and Scope

The HuggingFace Backend provides local inference capabilities using the HuggingFace Transformers library. It is specifically optimized for the **Qwen2-VL** architecture (referenced as Qwen3-VL in high-level documentation but implemented via `AutoModelForImageTextToText` for compatibility). This backend is designed for local development, testing, and environments where a standalone vLLM server is not available.

The backend is implemented in `chandra/model/hf.py` and handles the complete lifecycle of local model execution: loading weights, preprocessing images and text prompts, managing EOS (End of Sequence) tokens, and batch decoding.

**Sources:** [chandra/model/hf.py:1-102](), [tests/integration/test_image_inference.py:1-19]()

## Architecture Overview

The HuggingFace backend operates as a functional pipeline that transforms a list of `BatchInputItem` objects into `GenerationResult` objects.

### Data Flow and Code Entities

The following diagram maps the transformation from natural language/image inputs to the code entities that process them.

```mermaid
graph TD
    subgraph "Input Space"
        BII["BatchInputItem<br/>(image, prompt_type)"]
    end

    subgraph "Preprocessing (Natural Language to Tensor)"
        PBE["process_batch_element()<br/>[hf.py:59]"]
        STF["scale_to_fit()<br/>[util.py:4]"]
        PM["PROMPT_MAPPING<br/>[prompts.py:5]"]
        ACT["processor.apply_chat_template()<br/>[hf.py:21]"]
    end

    subgraph "Inference (Tensor Space)"
        GEN["model.generate()<br/>[hf.py:40]"]
        EOS["EOS Token Logic<br/>(im_end handling)<br/>[hf.py:31-38]"]
    end

    subgraph "Output Space"
        BD["processor.batch_decode()<br/>[hf.py:47]"]
        GR["GenerationResult<br/>(raw text, token_count)"]
    end

    BII --> PBE
    PBE --> STF
    PBE --> PM
    STF --> ACT
    PM --> ACT
    ACT --> GEN
    GEN --> EOS
    EOS --> BD
    BD --> GR
```

**Sources:** [chandra/model/hf.py:9-56](), [chandra/model/hf.py:59-70](), [chandra/model/schema.py:3-3]()

## Model Loading

The `load_model()` function initializes the model and processor using `transformers`. It uses `bfloat16` precision by default to optimize memory and performance on supported hardware.

### Initialization Logic

```mermaid
flowchart TD
    A["load_model()<br/>[hf.py:73]"] --> B{"Check Settings<br/>TORCH_DEVICE"}
    B -- "None" --> C["device_map = 'auto'"]
    B -- "Specified" --> D["device_map = {'': settings.TORCH_DEVICE}"]
    C --> E["AutoModelForImageTextToText<br/>.from_pretrained()<br/>[hf.py:94]"]
    D --> E
    E --> F["model.eval()"]
    F --> G["AutoProcessor<br/>.from_pretrained()"]
    G --> H["Set processor.tokenizer<br/>.padding_side = 'left'"]
    H --> I["Return model with<br/>.processor attribute"]
```

Key implementation details:
*   **Precision:** Forced to `torch.bfloat16` [chandra/model/hf.py:88]().
*   **Attention:** Supports custom attention implementations (e.g., Flash Attention 2) via `settings.TORCH_ATTN` [chandra/model/hf.py:91-92]().
*   **Padding:** Explicitly sets `padding_side = "left"` to support batch inference [chandra/model/hf.py:99]().

**Sources:** [chandra/model/hf.py:73-101](), [chandra/settings.py:6-6]()

## Generation Pipeline

The `generate_hf()` function is the primary entry point for inference. It performs the following critical steps:

### 1. Preprocessing and Scaling
For each item in the batch, `process_batch_element()` is called. It ensures the image is scaled to fit model constraints using `scale_to_fit()` and resolves the prompt from the `PROMPT_MAPPING` if not explicitly provided in the input item.

**Sources:** [chandra/model/hf.py:59-70]()

### 2. Chat Template and Tokenization
The backend uses the `processor.apply_chat_template` method to format the conversation into the model's expected syntax (ChatML).
*   `tokenize=True` and `add_generation_prompt=True` are used to prepare the tensors for immediate generation [chandra/model/hf.py:23-24]().
*   `padding=True` ensures all items in the batch have uniform dimensions [chandra/model/hf.py:27]().

### 3. EOS Token Handling
A specific challenge with Qwen-based models is the handling of turn boundaries. While the model's `generation_config` typically includes `<|endoftext|>`, the model often emits `<|im_end|>` at the end of a response.
*   The code retrieves `eos_token_id` from the model config [chandra/model/hf.py:33]().
*   It manually converts `<|im_end|>` to its ID and appends it to the list of stop tokens to prevent "run-on" generations [chandra/model/hf.py:34-38]().

### 4. Batch Decoding
After `model.generate()` returns the full sequence (input + output), the backend trims the input tokens:
```python
generated_ids_trimmed = [
    out_ids[len(in_ids) :]
    for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
```
[chandra/model/hf.py:43-46]()

The resulting IDs are decoded using `processor.batch_decode()` with `skip_special_tokens=True` [chandra/model/hf.py:47-51]().

**Sources:** [chandra/model/hf.py:19-56]()

## Configuration Reference

The HuggingFace backend relies on several global settings:

| Setting | Usage in HF Backend | Code Reference |
| :--- | :--- | :--- |
| `MODEL_CHECKPOINT` | Path or ID for `from_pretrained` | [chandra/model/hf.py:95]() |
| `TORCH_DEVICE` | Map model to specific GPU/CPU | [chandra/model/hf.py:85]() |
| `TORCH_ATTN` | Enable Flash Attention | [chandra/model/hf.py:92]() |
| `MAX_OUTPUT_TOKENS` | Default limit for `max_new_tokens` | [chandra/model/hf.py:17]() |
| `BBOX_SCALE` | Coordinate normalization | [chandra/model/hf.py:13]() |

**Sources:** [chandra/model/hf.py:13-17](), [chandra/model/hf.py:84-95](), [chandra/settings.py:6-6]()

## Performance and Constraints

*   **Memory:** Because the model is loaded locally, GPU VRAM must be sufficient to hold the weights and the activation tensors for the batch size provided.
*   **Dependencies:** This backend requires the `hf` extra (e.g., `pip install chandra-ocr[hf]`). If missing, `load_model()` will raise a descriptive `ImportError` [chandra/model/hf.py:77-81]().
*   **Sequential vs Parallel:** Unlike the vLLM backend which can handle high-concurrency requests, the HuggingFace backend is constrained by the local Python process and hardware.

**Sources:** [chandra/model/hf.py:74-81]()

---

# Page: vLLM Backend

# vLLM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/vllm.py](chandra/model/vllm.py)

</details>



## Purpose and Scope

The vLLM Backend provides high-performance remote inference capabilities for the Chandra OCR system. This module implements a client interface to communicate with a vLLM server via the OpenAI-compatible API, offering significantly higher throughput than local inference through batch parallelization and efficient GPU utilization.

This document covers the implementation in [chandra/model/vllm.py](), including the main `generate_vllm()` function, retry logic with temperature jitter, parallel processing mechanisms, and error handling. For information about the abstraction layer that selects between backends, see [Inference Manager](5.1). For the alternative local inference approach, see [HuggingFace Backend](5.2).

**Sources:** [chandra/model/vllm.py:1-143]()

---

## Architecture Overview

The vLLM backend acts as a client to a remote vLLM server, using the OpenAI Python SDK to communicate via HTTP. The architecture is designed for high-throughput batch processing with automatic retry logic.

### System Components and Code Entities

```mermaid
graph TB
    subgraph "Client Side: chandra/model/vllm.py"
        GenerateVLLM["generate_vllm()"]
        ProcessItem["process_item()"]
        InternalGenerate["_generate()"]
        ShouldRetry["_should_retry()"]
        ImageToB64["image_to_base64()"]
    end
    
    subgraph "Utilities"
        ScaleToFit["scale_to_fit()<br/>chandra/model/util.py"]
        DetectRepeat["detect_repeat_token()<br/>chandra/model/util.py"]
    end
    
    subgraph "Configuration"
        SettingsObj["settings<br/>chandra/settings.py"]
        PromptMapping["PROMPT_MAPPING<br/>chandra/prompts.py"]
    end
    
    subgraph "Data Structures"
        BatchInputItem["BatchInputItem<br/>chandra/model/schema.py"]
        GenerationResult["GenerationResult<br/>chandra/model/schema.py"]
    end
    
    subgraph "OpenAI SDK"
        OpenAIClient["OpenAI client"]
        ChatCompletions["client.chat.completions.create()"]
    end
    
    subgraph "Remote Server"
        VLLMServer["vLLM Server<br/>VLLM_API_BASE"]
    end
    
    GenerateVLLM --> ProcessItem
    ProcessItem --> InternalGenerate
    ProcessItem --> ShouldRetry
    
    InternalGenerate --> ImageToB64
    InternalGenerate --> ScaleToFit
    InternalGenerate --> OpenAIClient
    
    ShouldRetry --> DetectRepeat
    
    GenerateVLLM --> SettingsObj
    InternalGenerate --> PromptMapping
    
    BatchInputItem --> GenerateVLLM
    GenerationResult --> GenerateVLLM
    
    OpenAIClient --> ChatCompletions
    ChatCompletions --> VLLMServer
```

**Sources:** [chandra/model/vllm.py:24-143](), [chandra/settings.py:1-25](), [chandra/model/schema.py:1-50]()

---

## Core Function: generate_vllm()

The `generate_vllm()` function is the primary entry point for vLLM-based inference. It initializes an `OpenAI` client using `settings.VLLM_API_KEY` and `settings.VLLM_API_BASE` [chandra/model/vllm.py:36-40](). If `model_name` is not provided, it fetches the first available model from the server [chandra/model/vllm.py:52-54]().

### Function Signature and Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch` | `List[BatchInputItem]` | Required | Input items containing images and prompts [chandra/model/vllm.py:25]() |
| `max_output_tokens` | `int` | `settings.MAX_OUTPUT_TOKENS` | Maximum tokens to generate [chandra/model/vllm.py:49-50]() |
| `max_retries` | `int` | `settings.MAX_VLLM_RETRIES` | Standard retry attempts [chandra/model/vllm.py:43-44]() |
| `max_workers` | `int` | `min(64, len(batch))` | Thread pool size [chandra/model/vllm.py:46-47]() |
| `custom_headers` | `dict` | `None` | Additional HTTP headers [chandra/model/vllm.py:29]() |
| `max_failure_retries` | `int` | `None` | Extended retries for API errors [chandra/model/vllm.py:30]() |
| `temperature` | `float` | `0.0` | Initial sampling temperature [chandra/model/vllm.py:33]() |
| `top_p` | `float` | `0.1` | Initial nucleus sampling [chandra/model/vllm.py:34]() |

**Sources:** [chandra/model/vllm.py:24-54]()

---

## Image Processing Pipeline

Before transmission, images are scaled and encoded. The `_generate` function calls `scale_to_fit(item.image)` [chandra/model/vllm.py:62]() to ensure dimensions are within limits, then uses `image_to_base64()` to convert the PIL image to a PNG data URI [chandra/model/vllm.py:63-67]().

### Image Conversion Flow

```mermaid
graph LR
    Input["BatchInputItem.image"]
    ScaleToFit["scale_to_fit()<br/>chandra/model/util.py"]
    Scaled["Scaled PIL Image"]
    ImageToB64["image_to_base64()"]
    BytesIO["io.BytesIO()"]
    Base64Enc["base64.b64encode()"]
    B64String["Base64 String"]
    ContentDict["'image_url': 'data:image/png;base64,...'"]
    
    Input --> ScaleToFit
    ScaleToFit --> Scaled
    Scaled --> ImageToB64
    ImageToB64 --> BytesIO
    BytesIO --> Base64Enc
    Base64Enc --> B64String
    B64String --> ContentDict
```

**Sources:** [chandra/model/vllm.py:17-21](), [chandra/model/vllm.py:62-67]()

---

## Parallel Batch Processing

The backend uses `ThreadPoolExecutor` to handle concurrent requests [chandra/model/vllm.py:135](). Each item in the batch is processed via `process_item`, which manages the lifecycle of a single generation including retries [chandra/model/vllm.py:93-102]().

### Worker Pool Configuration

The number of workers is capped at 64 or the batch size, whichever is smaller [chandra/model/vllm.py:47](). This allows for high-concurrency I/O against the vLLM server without overwhelming the local system resources.

**Sources:** [chandra/model/vllm.py:46-47](), [chandra/model/vllm.py:135-140]()

---

## Retry Logic and Optimization

Chandra implements a sophisticated retry mechanism in `_should_retry()` to handle common LLM failure modes like repetitive token generation ("loops") and transient API errors [chandra/model/vllm.py:104-133]().

### Retry Decision Flow

```mermaid
graph TD
    Start["GenerationResult received"]
    CheckRepeat["detect_repeat_token(result.raw)"]
    CheckRepeatEnd["detect_repeat_token(result.raw,<br/>cut_from_end=50)"]
    CheckError["result.error == True"]
    CheckRetries["retries < max_retries"]
    CheckFailureRetries["retries < max_failure_retries"]
    
    DoRetry["Retry with<br/>temperature jitter<br/>top_p=0.95"]
    Sleep["time.sleep(2 * (retries + 1))"]
    Return["Return result"]
    
    Start --> CheckRepeat
    CheckRepeat -->|Has repeat| CheckRetries
    CheckRepeat -->|No repeat| CheckRepeatEnd
    CheckRepeatEnd -->|Has repeat in tail| CheckRetries
    CheckRepeatEnd -->|No repeat| CheckError
    
    CheckRetries -->|Yes| DoRetry
    CheckRetries -->|No| CheckError
    
    CheckError -->|True| CheckRetries
    CheckError -->|False| Return
    
    DoRetry --> Start
    
    CheckError -->|True + retries exhausted| CheckFailureRetries
    CheckFailureRetries -->|Yes| Sleep
    CheckFailureRetries -->|No| Return
    Sleep --> DoRetry
```

**Sources:** [chandra/model/vllm.py:97-133]()

### Temperature Jitter and Parameters

When a retry is triggered, the system adjusts sampling parameters to break out of deterministic failure patterns:
*   **Temperature Jitter**: The temperature is increased using `min(temperature + 0.2 * (retries + 1), 0.8)` [chandra/model/vllm.py:98]().
*   **Top_P Adjustment**: `top_p` is increased to `0.95` to allow for more diverse token selection [chandra/model/vllm.py:99]().
*   **Exponential Backoff**: For API errors (`result.error`), the thread sleeps for `2 * (retries + 1)` seconds [chandra/model/vllm.py:119, 130]().

### Repeat Detection Logic

The system checks for repetitions in the entire output and specifically in the last 50 characters [chandra/model/vllm.py:105-107](). This catch-all approach identifies both long-range loops and end-of-generation stuttering.

**Sources:** [chandra/model/vllm.py:98-120](), [chandra/model/util.py:1-50]()

---

## Error Handling

Errors during the `client.chat.completions.create` call are caught in a `try...except` block within `_generate` [chandra/model/vllm.py:73-89](). 

*   **Success**: Returns a `GenerationResult` with `raw` text, `token_count` from `usage.completion_tokens`, and `error=False` [chandra/model/vllm.py:81-86]().
*   **Failure**: Returns a `GenerationResult` with empty text and `error=True` [chandra/model/vllm.py:89]().

The `_should_retry` function then uses this `error` flag to decide whether to sleep and attempt the request again [chandra/model/vllm.py:115-120]().

**Sources:** [chandra/model/vllm.py:73-91](), [chandra/model/vllm.py:115-131]()

---

# Page: Model Utilities

# Model Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/hf.py](chandra/model/hf.py)
- [chandra/model/util.py](chandra/model/util.py)
- [chandra/model/vllm.py](chandra/model/vllm.py)
- [tests/integration/test_image_inference.py](tests/integration/test_image_inference.py)

</details>



## Purpose and Scope

This page documents the utility functions in `chandra/model/util.py` that support the inference backends. These functions provide:

1.  **Grid-based image scaling** (`scale_to_fit`) to normalize image dimensions for vision-language models like Qwen2-VL.
2.  **Repeat token detection** (`detect_repeat_token`) to identify and recover from model hallucination or "looping" failures.

These utilities are essential for the HuggingFace backend [chandra/model/hf.py:4]() and vLLM backend [chandra/model/vllm.py:12]().

Sources: [chandra/model/util.py:1-102](), [chandra/model/vllm.py:12](), [chandra/model/hf.py:4]()

---

## Image Scaling

### Overview

The `scale_to_fit` function ensures that input images satisfy the specific architectural constraints of the underlying vision model while maintaining the aspect ratio. It uses a grid-based approach where dimensions are rounded to multiples of a specific `grid_size` (default 28).

Sources: [chandra/model/util.py:6-11]()

### Function Signature

```python
def scale_to_fit(
    img: Image.Image,
    max_size: Tuple[int, int] = (3072, 2048),
    min_size: Tuple[int, int] = (1792, 28),
    grid_size: int = 28,
):
```

### Scaling Algorithm

The implementation follows a four-step process to reach the final dimensions:

1.  **Initial Scale Calculation**: Determines a float scale factor based on whether the total pixels exceed `max_pixels` or fall below `min_pixels` [chandra/model/util.py:25-30]().
2.  **Grid Block Conversion**: Converts the scaled dimensions into integer "blocks" of size `grid_size` [chandra/model/util.py:32-34]().
3.  **Refinement Loop**: If the resulting grid exceeds the maximum pixel limit, it iteratively reduces the width or height blocks, choosing the reduction that best preserves the original aspect ratio [chandra/model/util.py:37-55]().
4.  **Resizing**: Performs the final resize using `Image.Resampling.LANCZOS` [chandra/model/util.py:65]().

```mermaid
graph TD
    subgraph ScaleLogic["scale_to_fit() Implementation"]
        Input["PIL Image"] --> Val["Validate Dimensions<br/>(width/height > 0)"]
        Val --> CalcScale["Calculate Scale Factor<br/>based on min/max pixels"]
        CalcScale --> ToBlocks["Convert to w_blocks/h_blocks<br/>(round to grid_size)"]
        ToBlocks --> Loop{"(blocks * grid)^2 > max_pixels?"}
        Loop -- "Yes" --> AR_Check["Compare AR loss for<br/>w_blocks-1 vs h_blocks-1"]
        AR_Check --> Reduce["Reduce block count for<br/>best AR preservation"]
        Reduce --> Loop
        Loop -- "No" --> FinalDim["new_width = w_blocks * grid<br/>new_height = h_blocks * grid"]
        FinalDim --> Resize["img.resize(LANCZOS)"]
    end
```

**Diagram: Grid-Based Image Scaling Logic**

Sources: [chandra/model/util.py:14-65]()

### Default Constraints

| Constraint | Value | Purpose |
| :--- | :--- | :--- |
| `max_size` | (3072, 2048) | Prevents OOM and excessive token counts [chandra/model/util.py:8](). |
| `min_size` | (1792, 28) | Ensures sufficient resolution for small text [chandra/model/util.py:9](). |
| `grid_size` | 28 | Alignment requirement for Qwen2-VL patches [chandra/model/util.py:10](). |
| `resample` | LANCZOS | High-quality interpolation for OCR accuracy [chandra/model/util.py:12](). |

Sources: [chandra/model/util.py:8-12]()

---

## Repeat Token Detection

### Overview

Large Language Models (LLMs) occasionally enter infinite loops, repeating the same sequence of tokens. `detect_repeat_token` identifies these patterns so the system can trigger retries with higher temperature to break the loop.

Sources: [chandra/model/util.py:68-102]()

### Detection Logic

The algorithm scans the end of the generated string for repeating substrings. It uses an adaptive threshold: shorter sequences require more repetitions to trigger a "failure" than longer sequences.

```mermaid
graph LR
    subgraph Detection["detect_repeat_token()"]
        In["predicted_tokens (str)"] --> Trunc["Optional cut_from_end"]
        Trunc --> Loop["Iterate seq_len<br/>(1 to window_size/2)"]
        Loop --> Cand["Extract candidate_seq<br/>(last seq_len chars)"]
        Cand --> Thresh["Calculate max_repeats:<br/>base * (1 + factor / seq_len)"]
        Thresh --> Count["Count consecutive<br/>occurrences at end"]
        Count --> Compare{"count > max_repeats?"}
        Compare -- "Yes" --> RetTrue["Return True"]
        Compare -- "No" --> Loop
        Loop -- "Done" --> RetFalse["Return False"]
    end
```

**Diagram: Adaptive Repeat Detection Algorithm**

Sources: [chandra/model/util.py:75-101]()

### Adaptive Threshold Formula

The threshold is calculated as:
`max_repeats = int(base_max_repeats * (1 + scaling_factor / seq_len))` [chandra/model/util.py:83]().

Using default values (`base_max_repeats=4`, `scaling_factor=3.0`):
*   **Single character repeat**: `4 * (1 + 3/1) = 16`. (e.g., "aaaaaaaaaaaaaaaa")
*   **10-character repeat**: `int(4 * (1 + 3/10)) = 5`. (e.g., "word word word word word ")

Sources: [chandra/model/util.py:70-73](), [chandra/model/util.py:83]()

---

## Backend Integration

The utilities are integrated into the generation pipelines of both backends to ensure robustness.

### Integration in vLLM Backend

The `vllm` backend uses these utilities within a retry loop to recover from errors.

```mermaid
graph TD
    subgraph VLLM["chandra/model/vllm.py"]
        GenV["generate_vllm()"] --> Proc["process_item()"]
        Proc --> Inner["_generate()"]
        Inner --> Scale["scale_to_fit()"]
        Scale --> API["OpenAI Chat Completion"]
        API --> Res["GenerationResult"]
        Res --> ShouldRetry["_should_retry()"]
        ShouldRetry --> DetRep["detect_repeat_token()"]
        DetRep -- "Loop Detected" --> Proc
    end
```

**Diagram: Utility Integration in vLLM Workflow**

In `vllm.py`, the system checks for repeats twice: once on the full output and once on the last 50 characters to catch late-onset loops [chandra/model/vllm.py:105-107](). If detected, it increments temperature (up to 0.8) and retries [chandra/model/vllm.py:98-99]().

Sources: [chandra/model/vllm.py:62](), [chandra/model/vllm.py:94-107](), [chandra/model/vllm.py:12-14]()

### Integration in HuggingFace Backend

The `hf` backend applies `scale_to_fit` during the preprocessing of each batch element to ensure the tensors passed to the model are correctly sized.

```python
def process_batch_element(item: BatchInputItem):
    # ...
    image = scale_to_fit(item.image)  # Guarantee max size
    content.append({"type": "image", "image": image})
    # ...
```

Sources: [chandra/model/hf.py:67](), [chandra/model/hf.py:4]()

---

## Configuration Impact

The behavior of these utilities is influenced by global settings:

| Setting | Usage | Source |
| :--- | :--- | :--- |
| `MAX_OUTPUT_TOKENS` | Limits generation length, affecting the window for repeat detection. | [chandra/model/vllm.py:50]() |
| `MAX_VLLM_RETRIES` | Determines how many times `detect_repeat_token` can trigger a retry. | [chandra/model/vllm.py:44]() |
| `BBOX_SCALE` | Passed to generation functions, though scaling logic maintains AR for these coordinates. | [chandra/model/vllm.py:31]() |

Sources: [chandra/model/vllm.py:31-50]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/input.py](chandra/input.py)
- [chandra/output.py](chandra/output.py)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



This document covers the three essential processing components that handle data transformation in Chandra: **Input Processing**, **Output Processing**, and **Prompts System**. These components form the boundaries of the inference pipeline, preparing data for model inference and transforming model outputs into usable formats.

For information about the inference system itself (InferenceManager and backends), see [Inference System](#5). For details about data schemas used between these components, see [Data Schemas](#4.3).

## Overview

The core components work together to transform raw files into structured OCR outputs:

```mermaid
graph LR
    Input["Input Processing<br/>chandra.input"]
    Prompts["Prompts System<br/>chandra.prompts"]
    Inference["Inference Pipeline<br/>(see section 5)"]
    Output["Output Processing<br/>chandra.output"]
    
    Files["PDF/Image Files"] --> Input
    Input --> Images["PIL.Image objects"]
    Images --> Inference
    Prompts -.provides templates.-> Inference
    Inference --> RawHTML["Raw HTML<br/>with annotations"]
    RawHTML --> Output
    Images --> Output
    Output --> Formats["Markdown<br/>HTML<br/>JSON<br/>Images"]
```

**Sources:** [chandra/input.py:1-77](), [chandra/output.py:1-229](), [chandra/prompts.py:1-108]()

## Component Interaction

The three components are loosely coupled through well-defined interfaces:

| Component | Input | Output | Primary Responsibility |
|-----------|-------|--------|----------------------|
| **Input Processing** | File paths, configuration | `List[PIL.Image]` | Load and preprocess documents |
| **Prompts System** | Prompt type string | Template string | Define OCR instructions |
| **Output Processing** | Raw HTML, PIL Image | Markdown, HTML, JSON, Image dict | Parse and format results |

```mermaid
flowchart TB
    subgraph InputModule["chandra.input module"]
        LoadFile["load_file()<br/>Entry point"]
        LoadPDF["load_pdf_images()<br/>PDF → Images"]
        LoadImage["load_image()<br/>Image → PIL.Image"]
        ParseRange["parse_range_str()<br/>Parse page ranges"]
        Flatten["flatten()<br/>Flatten PDF annotations"]
    end
    
    subgraph PromptsModule["chandra.prompts module"]
        PromptMapping["PROMPT_MAPPING dict<br/>'ocr_layout': template<br/>'ocr': template"]
        AllowedTags["ALLOWED_TAGS list<br/>37 HTML tags"]
        AllowedAttrs["ALLOWED_ATTRIBUTES list<br/>13 attributes"]
        LayoutPrompt["OCR_LAYOUT_PROMPT str<br/>Instructions + labels"]
        OCRPrompt["OCR_PROMPT str<br/>Simple OCR instructions"]
    end
    
    subgraph OutputModule["chandra.output module"]
        ParseLayout["parse_layout()<br/>HTML → LayoutBlock list"]
        ParseHTML["parse_html()<br/>Filter and modify HTML"]
        ParseMD["parse_markdown()<br/>HTML → Markdown"]
        ExtractImages["extract_images()<br/>Crop image regions"]
        LayoutBlock["LayoutBlock dataclass<br/>bbox, label, content"]
        Markdownify["Markdownify class<br/>Custom converter"]
    end
    
    LoadFile --> LoadPDF
    LoadFile --> LoadImage
    LoadPDF --> ParseRange
    LoadPDF --> Flatten
    
    PromptMapping --> LayoutPrompt
    PromptMapping --> OCRPrompt
    LayoutPrompt --> AllowedTags
    LayoutPrompt --> AllowedAttrs
    
    ParseLayout --> LayoutBlock
    ParseMD --> Markdownify
```

**Sources:** [chandra/input.py:1-77](), [chandra/output.py:1-229](), [chandra/prompts.py:1-108]()

## Input Processing Module

The `chandra.input` module handles loading and preprocessing of PDF and image files. It provides a unified interface through `load_file()` that dispatches to appropriate handlers based on file type.

### Core Functions

```mermaid
graph TB
    LoadFile["load_file(filepath, config)<br/>Main entry point"]
    ParseRange["parse_range_str(range_str)<br/>Returns List[int]"]
    LoadPDF["load_pdf_images(filepath, page_range,<br/>image_dpi, min_pdf_image_dim)<br/>Returns List[Image.Image]"]
    LoadImage["load_image(filepath, min_image_dim)<br/>Returns Image.Image"]
    Flatten["flatten(page, flag)<br/>Flattens PDF annotations"]
    
    LoadFile --> ParseRange
    LoadFile --> LoadPDF
    LoadFile --> LoadImage
    LoadPDF --> Flatten
```

**Key Functions:**

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `load_file()` | `filepath: str, config: dict` | `List[Image.Image]` | Auto-detect file type and load [chandra/input.py:66-76]() |
| `load_pdf_images()` | `filepath, page_range, image_dpi, min_pdf_image_dim` | `List[Image.Image]` | Extract PDF pages as images [chandra/input.py:27-50]() |
| `load_image()` | `filepath, min_image_dim` | `Image.Image` | Load and scale image [chandra/input.py:16-24]() |
| `parse_range_str()` | `range_str: str` | `List[int]` | Parse "1,3-5,7" to [1,3,4,5,7] [chandra/input.py:53-63]() |
| `flatten()` | `page, flag` | `None` | Flatten PDF form fields [chandra/input.py:10-14]() |

**Sources:** [chandra/input.py:10-77]()

### PDF Processing Details

The PDF loading pipeline uses `pypdfium2` for rendering and includes several preprocessing steps:

1. **Page Range Parsing** - [chandra/input.py:53-63]() converts range strings like `"1-5,10,15-20"` into integer lists.
2. **DPI Calculation** - [chandra/input.py:40-42]() computes appropriate DPI based on minimum page dimension to ensure minimum output size.
3. **Annotation Flattening** - [chandra/input.py:10-14]() converts form fields and annotations to static content using `pdfium_c.FPDFPage_Flatten`.
4. **RGB Conversion** - [chandra/input.py:46]() ensures consistent color space.

**Sources:** [chandra/input.py:27-50]()

### Image Scaling

Images are automatically scaled to meet minimum dimension requirements:

- **Regular images:** Minimum dimension of `settings.MIN_IMAGE_DIM` (default: 28 pixels) - [chandra/input.py:20-23]().
- **PDF pages:** Minimum dimension of `settings.MIN_PDF_IMAGE_DIM` (default: 2048 pixels) - [chandra/input.py:40-42]().

The scaling maintains aspect ratio using `Image.Resampling.LANCZOS` for high-quality results.

**Sources:** [chandra/input.py:16-24]()

## Output Processing Module

The `chandra.output` module transforms raw HTML from the inference model into multiple output formats. It handles layout extraction, hallucination cleanup, and Markdown conversion.

### Processing Pipeline

```mermaid
flowchart TB
    RawHTML["Raw HTML from model<br/>Contains data-bbox and<br/>data-label attributes"]
    SourceImage["Source PIL.Image<br/>Original document"]
    
    subgraph ParseLayout["parse_layout(html, image, bbox_scale)"]
        ExtractDivs["Extract top-level divs"]
        ParseBBox["Parse data-bbox attributes"]
        ScaleBBox["Scale to image dimensions"]
        CreateBlocks["Create LayoutBlock objects"]
    end
    
    subgraph ParseHTML["parse_html(html, include_headers_footers,<br/>include_images)"]
        FilterDivs["Filter headers/footers"]
        UpdateImgSrc["Update img src attributes"]
        WrapText["Wrap text in p tags"]
        Cleanup["Strip img without src"]
    end
    
    subgraph ParseMD["parse_markdown(html, include_headers_footers,<br/>include_images)"]
        CallParseHTML["Call parse_html()"]
        InitMarkdownify["Initialize Markdownify"]
        ConvertMath["Convert math delimiters"]
        ConvertTable["Preserve tables"]
    end
    
    RawHTML --> ParseLayout
    SourceImage --> ParseLayout
    ParseLayout --> LayoutBlocks["List[LayoutBlock]"]
    
    RawHTML --> ParseHTML
    ParseHTML --> CleanHTML["Cleaned HTML string"]
    
    RawHTML --> ParseMD
    ParseMD --> Markdown["Markdown string"]
```

**Sources:** [chandra/output.py:24-229]()

### Layout Block Extraction

The `parse_layout()` function extracts structural information from annotated HTML:

```mermaid
graph LR
    HTML["HTML with<br/>data-bbox='x0 y0 x1 y1'<br/>data-label='Text'"]
    Parse["parse_layout()"]
    Block1["LayoutBlock<br/>bbox: [10,20,100,50]<br/>label: 'Text'<br/>content: 'p>Hello</p>'"]
    
    HTML --> Parse
    Parse --> Block1
```

**Processing Steps:**
1. Extract top-level `<div>` elements [chandra/output.py:201]().
2. Parse `data-bbox` attribute (space-separated integers) [chandra/output.py:211-216]().
3. Scale bounding boxes from model space to image dimensions [chandra/output.py:203-204, 222-227]().
4. Create `LayoutBlock` dataclass instances [chandra/output.py:229]().

The `LayoutBlock` dataclass is defined at [chandra/output.py:192-196]():
```python
@dataclass
class LayoutBlock:
    bbox: list[int]
    label: str
    content: str
```

**Sources:** [chandra/output.py:192-229]()

### HTML Filtering and Modification

The `parse_html()` function performs several transformations:

| Transformation | Implementation | Purpose |
|----------------|----------------|---------|
| **Header/Footer Filtering** | [chandra/output.py:59-62]() | Remove page headers/footers when `include_headers_footers=False` |
| **Image Filtering** | [chandra/output.py:63-65]() | Remove images when `include_images=False` |
| **Image Source Update** | [chandra/output.py:67-77]() | Replace img src with generated filenames [chandra/output.py:19-21]() |
| **Hallucination Cleanup** | [chandra/output.py:79-83]() | Strip `<img>` tags without `src` in non-image blocks |
| **Text Wrapping** | [chandra/output.py:85-93]() | Wrap bare text in `<p>` tags |

**Sources:** [chandra/output.py:44-97]()

### Markdown Conversion

The `Markdownify` class [chandra/output.py:100-164]() extends the base `MarkdownConverter` with custom handlers for mathematical expressions and tables.

**Math Delimiter Handling:**
- **Inline math:** `<math>` → `$ ... $` [chandra/output.py:121-128]().
- **Block math:** `<math display="block">` → `$$ ... $$` [chandra/output.py:112-120]().

**Table Preservation:**
Tables are kept as raw HTML rather than converted to Markdown tables [chandra/output.py:130-131](). This preserves complex table structures.

**Sources:** [chandra/output.py:100-189]()

## Prompts System Module

The `chandra.prompts` module defines the instructions and constraints for OCR inference.

### Allowed Elements

**Tag List:** [chandra/prompts.py:1-38]() defines 37 allowed HTML tags including `math`, `table`, `chem`, and `mermaid` (via `img` alt).

**Attribute List:** [chandra/prompts.py:39-54]() defines 15 allowed attributes including `data-bbox` and `data-label`.

**Sources:** [chandra/prompts.py:1-54]()

### Prompt Templates

The module provides two prompt types through `PROMPT_MAPPING` [chandra/prompts.py:105-108]():

1.  **OCR Layout Prompt (`ocr_layout`):** Instructs the model to produce HTML with `data-bbox` and `data-label` annotations using 20 specific labels [chandra/prompts.py:72-97]().
2.  **Simple OCR Prompt (`ocr`):** Instructs the model to produce standard HTML without layout metadata [chandra/prompts.py:99-103]().

### Formatting Guidelines

The `PROMPT_ENDING` [chandra/prompts.py:56-70]() provides detailed instructions:
- **Math:** Use `<math>` tags with KaTeX-compatible LaTeX.
- **Images:** Describe images in the `alt` attribute of `<img>`. Convert charts to high-fidelity data and diagrams to Mermaid.
- **Chemistry:** Use `<chem>` tags for formulas with SMILES.

**Sources:** [chandra/prompts.py:56-108]()

## Child Pages

For detailed technical specifications of these components, see:
- [Input Processing](#6.1)
- [Output Processing](#6.2)
- [Prompts System](#6.3)

---

# Page: Input Processing

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/input.py](chandra/input.py)

</details>



## Purpose and Scope

The Input Processing module is responsible for loading and preparing documents (PDFs and images) for OCR inference. This module handles file type detection, PDF page extraction, image loading, and image normalization to ensure all inputs meet the requirements of the vision-language models. It provides specialized handling for PDF flattening and high-quality LANCZOS upscaling for low-resolution inputs.

This document covers the `chandra.input` module. For information about the complete inference pipeline that consumes these inputs, see [Processing Pipeline](). For details on the data structures produced by input processing, see [Data Schemas]().

**Sources:** [chandra/input.py:1-77]()

## Overview

The input processing flow follows a three-stage pipeline:

1.  **File Type Detection**: Determine whether the input is a PDF or image file using magic bytes.
2.  **Page Extraction/Loading**: Extract pages from PDFs (with optional range parsing) or load image files directly.
3.  **Preprocessing & Scaling**: Flatten PDF annotations, convert to RGB, and upscale images that fall below minimum dimension thresholds.

All outputs are normalized to a `List` of `PIL.Image` objects in RGB color mode.

**Sources:** [chandra/input.py:16-24](), [chandra/input.py:27-50](), [chandra/input.py:66-76]()

## Input Processing Flow

```mermaid
graph TB
    subgraph "Entry Point"
        FilePath["filepath (str)"]
        Config["config (dict)"]
        LoadFile["load_file()<br/>chandra/input.py:66"]
    end

    subgraph "Type Detection"
        FileTypeCheck{"filetype.guess()<br/>chandra/input.py:71"}
    end

    subgraph "PDF Pipeline"
        ParseRange["parse_range_str()<br/>chandra/input.py:53"]
        LoadPDF["load_pdf_images()<br/>chandra/input.py:27"]
        PDFDoc["pdfium.PdfDocument"]
        Flatten["flatten()<br/>chandra/input.py:10"]
        Render["page_obj.render()"]
    end

    subgraph "Image Pipeline"
        LoadImg["load_image()<br/>chandra/input.py:16"]
        Upscale{"Below min_dim?"}
        Lanczos["LANCZOS Resize<br/>chandra/input.py:23"]
    end

    FilePath --> LoadFile
    Config --> LoadFile
    LoadFile --> FileTypeCheck

    FileTypeCheck -- "is pdf" --> ParseRange
    ParseRange --> LoadPDF
    LoadPDF --> PDFDoc
    PDFDoc --> Flatten
    Flatten --> Render

    FileTypeCheck -- "else" --> LoadImg
    LoadImg --> Upscale
    Upscale -- "Yes" --> Lanczos
    
    Render --> Result["List[Image.Image]"]
    Lanczos --> Result
    Upscale -- "No" --> Result
```

**Diagram: Input Processing Logic**

This diagram illustrates how `load_file` acts as the orchestrator, routing data through specialized PDF or Image loaders before returning a unified list of PIL images.

**Sources:** [chandra/input.py:10-76]()

## File Type Detection and Loading

The `load_file()` function serves as the main entry point. It accepts a file path and a configuration dictionary (containing optional `page_range`), automatically detects the file type, and returns a list of PIL Image objects.

### Function Signature
[chandra/input.py:66-66]()
```python
def load_file(filepath: str, config: dict):
```

### Logic
1.  **Page Range**: If `page_range` exists in the config, it is passed to `parse_range_str`. [chandra/input.py:67-69]()
2.  **Magic Byte Detection**: Uses `filetype.guess(filepath)` to identify the file. [chandra/input.py:71]()
3.  **Routing**: 
    *   If the extension is "pdf", it calls `load_pdf_images`. [chandra/input.py:72-73]()
    *   Otherwise, it calls `load_image` and wraps the result in a list. [chandra/input.py:75]()

**Sources:** [chandra/input.py:66-77]()

## PDF Processing

PDF processing uses `pypdfium2` to render pages. This process includes DPI scaling and annotation flattening.

### Annotation Flattening
The `flatten()` function uses `pdfium_c.FPDFPage_Flatten` to merge annotations and form fields into the page contents. This ensures that form data or highlights are visible in the rendered image. [chandra/input.py:10-13]()

### PDF Rendering Pipeline
The `load_pdf_images()` function performs the following:
1.  **Initialization**: Opens the document and initializes forms. [chandra/input.py:33-34]()
2.  **Filtering**: Iterates through pages; if a `page_range` is provided, it skips indices not in the list. [chandra/input.py:37-38]()
3.  **DPI Scaling**: 
    *   Calculates `scale_dpi` to ensure the smaller dimension of the page meets `settings.MIN_PDF_IMAGE_DIM`. [chandra/input.py:40-41]()
    *   The final DPI is the maximum of the calculated scale and `settings.IMAGE_DPI`. [chandra/input.py:42]()
4.  **Rendering**: Calls `page_obj.render(scale=scale_dpi / 72)` and converts the output to an RGB PIL Image. [chandra/input.py:46]()

**Sources:** [chandra/input.py:10-50]()

## Image Loading and Upscaling

The `load_image()` function handles standard image files (PNG, JPEG, etc.) with a focus on ensuring sufficient resolution for the OCR model.

### Preprocessing Steps
1.  **Conversion**: Opens the image and immediately converts to `"RGB"`. [chandra/input.py:19]()
2.  **Dimension Check**: If either width or height is less than `settings.MIN_IMAGE_DIM` (defaulting to `min_image_dim` parameter), the image is upscaled. [chandra/input.py:20]()
3.  **LANCZOS Upscaling**: 
    *   Calculates a scale factor based on the minimum dimension. [chandra/input.py:21]()
    *   Resizes the image using `Image.Resampling.LANCZOS` to preserve edge detail for the vision model. [chandra/input.py:23]()

**Sources:** [chandra/input.py:16-24]()

## Page Range Parsing

The `parse_range_str()` function converts a string representation of page numbers into a sorted, deduplicated list of integers.

| Input Format | Example | Resulting `page_lst` |
| :--- | :--- | :--- |
| Single Page | `"1"` | `[1]` |
| Comma Separated | `"1,3,5"` | `[1, 3, 5]` |
| Hyphenated Range | `"1-3"` | `[1, 2, 3]` |
| Mixed | `"5,1-2"` | `[1, 2, 5]` |

**Implementation Detail**: The function splits by commas, then by hyphens to generate ranges using `list(range(int(start), int(end) + 1))`. [chandra/input.py:54-61]() Finally, it uses `sorted(list(set(page_lst)))` to ensure order and uniqueness. [chandra/input.py:62]()

**Sources:** [chandra/input.py:53-63]()

## Component Interaction

The following diagram maps the logical operations to the specific code entities in `chandra/input.py`.

```mermaid
graph LR
    subgraph "chandra/input.py"
        direction TB
        F1["load_file()"]
        F2["parse_range_str()"]
        F3["load_pdf_images()"]
        F4["load_image()"]
        F5["flatten()"]
    end

    User["User/CLI"] -- "filepath, config" --> F1
    F1 -- "if range string" --> F2
    F1 -- "if PDF" --> F3
    F1 -- "if Image" --> F4
    
    subgraph "External Libraries"
        P1["pypdfium2"]
        P2["PIL (Pillow)"]
        P3["filetype"]
    end

    F1 -- "guess()" --> P3
    F3 -- "PdfDocument()" --> P1
    F3 -- "Flatten API" --> F5
    F4 -- "open() / resize()" --> P2
```

**Diagram: Code Entity Map**

**Sources:** [chandra/input.py:1-77]()

## Configuration Dependencies

Input processing behavior is governed by the `chandra.settings.settings` object:

| Setting | Usage | File:Line |
| :--- | :--- | :--- |
| `MIN_IMAGE_DIM` | Minimum width/height for standard image loading. | [chandra/input.py:17]() |
| `IMAGE_DPI` | Target DPI for PDF rendering. | [chandra/input.py:30]() |
| `MIN_PDF_IMAGE_DIM` | Minimum dimension threshold for PDF pages. | [chandra/input.py:31]() |

**Sources:** [chandra/input.py:7](), [chandra/input.py:17](), [chandra/input.py:30-31]()

---

# Page: Output Processing

# Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/output.py](chandra/output.py)

</details>



## Purpose and Scope

This document details the output processing module ([chandra/output.py]()), which transforms raw HTML generated by vision-language models into structured output formats. After the inference stage produces HTML with layout annotations, the output processing system performs parallel transformations to create Markdown, clean HTML, layout chunks with bounding boxes, and extracted images. This stage includes normalization of bounding boxes, hallucination cleanup (such as removing empty image tags), and specialized LaTeX math handling.

**Sources:** [chandra/output.py:1-239]()

---

## Overview

The output processing system transforms model-generated HTML through four parallel conversion paths:

```mermaid
graph TB
    RawHTML["Raw HTML from Model<br/>(with data-bbox, data-label attributes)"]
    
    ParseLayout["parse_layout()<br/>Extract LayoutBlock objects"]
    ParseHTML["parse_html()<br/>Filter & clean HTML"]
    ParseMarkdown["parse_markdown()<br/>Convert to Markdown"]
    ExtractImages["extract_images()<br/>Crop image regions"]
    
    LayoutBlocks["List[LayoutBlock]<br/>bbox, label, content"]
    CleanHTML["Cleaned HTML string<br/>with relative image paths"]
    Markdown["Markdown string<br/>with escaped special chars"]
    ImageDict["Dict[str, PIL.Image]<br/>filename → cropped image"]
    
    BatchOutput["BatchOutputItem<br/>markdown, html, chunks,<br/>raw, page_box,<br/>token_count, images"]
    
    RawHTML --> ParseLayout
    RawHTML --> ParseHTML
    RawHTML --> ParseMarkdown
    RawHTML --> ExtractImages
    
    ParseLayout --> LayoutBlocks
    ParseHTML --> CleanHTML
    ParseMarkdown --> Markdown
    ExtractImages --> ImageDict
    
    LayoutBlocks --> BatchOutput
    CleanHTML --> BatchOutput
    Markdown --> BatchOutput
    ImageDict --> BatchOutput
```

**Sources:** [chandra/output.py:24-41](), [chandra/output.py:44-97](), [chandra/output.py:167-190](), [chandra/output.py:199-232]()

---

## Data Structures

### LayoutBlock

The `LayoutBlock` dataclass represents a single content block extracted from the HTML:

| Field | Type | Description |
|-------|------|-------------|
| `bbox` | `list[int]` | Bounding box coordinates `[x1, y1, x2, y2]` in pixel space |
| `label` | `str` | Content type label (e.g., "Text", "Image", "Table", "Page-Header") |
| `content` | `str` | HTML content string for this block |

**Sources:** [chandra/output.py:192-197]()

---

## HTML Processing

### parse_html Function

The `parse_html()` function filters and cleans the raw HTML, optionally excluding headers, footers, and images. It also performs "hallucination cleanup" and structural normalization.

```mermaid
graph TB
    Input["HTML string with<br/>top-level div elements"]
    
    ParseSoup["BeautifulSoup(html, 'html.parser')<br/>find_all('div', recursive=False)"]
    
    CheckLabel["Check data-label attribute"]
    
    FilterLabel{"Skip Label?"}
    
    HallucinationCleanup["Strip img tags without src<br/>in non-image blocks"]
    
    TextNormalization["Wrap bare text in &lt;p&gt; tags<br/>for 'Text' blocks"]
    
    HandleImage["For Image/Figure:<br/>set img src to generated filename<br/>get_image_name(html, div_idx)"]
    
    ExtractContent["Extract div.decode_contents()<br/>concatenate to output"]
    
    Output["Cleaned HTML string"]
    
    Input --> ParseSoup
    ParseSoup --> CheckLabel
    CheckLabel --> FilterLabel
    FilterLabel -->|"Blank-Page"| Skip["Continue loop"]
    FilterLabel -->|"Header/Footer/Image skip flags"| Skip
    FilterLabel -->|"Valid Block"| HallucinationCleanup
    HallucinationCleanup --> TextNormalization
    TextNormalization --> HandleImage
    HandleImage --> ExtractContent
    ExtractContent --> Output
```

**Key behaviors:**

- **Top-level div filtering**: Only processes direct children of the root, ignoring nested elements [chandra/output.py:48-52]().
- **Label-based filtering**: Removes `Blank-Page` [chandra/output.py:56-57](), and optionally `Page-Header`, `Page-Footer` [chandra/output.py:60-62](), or `Image`/`Figure` blocks [chandra/output.py:63-65]().
- **Hallucination Cleanup**: Strips `<img>` tags that lack a `src` attribute if they appear in non-image blocks [chandra/output.py:80-83]().
- **Text Normalization**: For blocks labeled `Text`, if no inner HTML tags exist, the content is wrapped in `<p>` tags [chandra/output.py:86-93]().
- **Image handling**: For divs with `data-label="Image"` or `"Figure"`, generates deterministic filenames and ensures an `<img>` tag with the correct `src` exists [chandra/output.py:67-77]().

**Sources:** [chandra/output.py:44-97]()

### Image Naming Convention

Image filenames are generated using the `get_image_name()` function, which relies on an MD5 hash of the original HTML to ensure consistency.

```python
# Format: {html_hash}_{div_idx}_img.webp
def get_image_name(html: str, div_idx: int):
    html_hash = _hash_html(html)
    return f"{html_hash}_{div_idx}_img.webp"
```

**Sources:** [chandra/output.py:14-21]()

---

## Markdown Conversion

### Custom Markdownify Converter

The system extends the `markdownify` library with a custom `Markdownify` class to handle LaTeX math and preserve specific HTML structures.

```mermaid
graph TB
    BaseConverter["MarkdownConverter<br/>(markdownify library)"]
    
    CustomConverter["Markdownify<br/>(chandra/output.py)"]
    
    MathMethod["convert_math()<br/>inline: $...$<br/>block: $$...$$"]
    
    TableMethod["convert_table()<br/>Preserve HTML &lt;table&gt;"]
    
    LinkMethod["convert_a()<br/>Escape brackets/parentheses in text"]
    
    EscapeMethod["escape()<br/>Optionally escape dollar signs"]
    
    ProcessTextMethod["process_text()<br/>Normalize whitespace<br/>Exclude pre/code/math from escaping"]
    
    BaseConverter --> CustomConverter
    CustomConverter --> MathMethod
    CustomConverter --> TableMethod
    CustomConverter --> LinkMethod
    CustomConverter --> EscapeMethod
    CustomConverter --> ProcessTextMethod
```

**Special handling:**

- **Math elements**: Detected via tags that the model generates. `convert_math` uses `inline_math_delimiters` (default `$`) and `block_math_delimiters` (default `$$`) [chandra/output.py:111-128]().
- **Tables**: Explicitly preserved as raw HTML strings rather than being converted to Markdown tables to maintain complex formatting [chandra/output.py:130-131]().
- **Links**: Brackets and parentheses in link text are escaped to prevent breaking Markdown link syntax [chandra/output.py:133-137]().
- **Whitespace**: Normalized using `re_whitespace.sub(" ", text)` unless inside a `<pre>` tag [chandra/output.py:145-150]().

**Sources:** [chandra/output.py:100-164]()

---

## Layout Extraction and Normalization

### parse_layout Function

The `parse_layout()` function extracts structured layout information and normalizes bounding boxes from the model's coordinate space (defined by `settings.BBOX_SCALE`, usually 1000 or 1024) to the actual pixel dimensions of the source image.

```mermaid
graph TB
    Input["HTML string + PIL.Image"]
    
    GetImageSize["Get image.size<br/>(width, height)"]
    
    ComputeScaler["width_scaler = width / bbox_scale<br/>height_scaler = height / bbox_scale"]
    
    LoopDivs["Iterate top-level divs"]
    
    ExtractBbox["Get 'data-bbox' string<br/>e.g., '100 200 300 400'"]
    
    NormalizeBbox["Scale coordinates:<br/>x * width_scaler<br/>y * height_scaler"]
    
    ClampBbox["Clamp to [0, width] and [0, height]"]
    
    CreateBlock["Create LayoutBlock"]
    
    Input --> GetImageSize
    GetImageSize --> ComputeScaler
    ComputeScaler --> LoopDivs
    LoopDivs --> ExtractBbox
    ExtractBbox --> NormalizeBbox
    NormalizeBbox --> ClampBbox
    ClampBbox --> CreateBlock
```

**Coordinate system transformation:**

1. **Extraction**: The `data-bbox` attribute is split into four integers [chandra/output.py:213-216]().
2. **Scaling**: Coordinates are multiplied by `width_scaler` or `height_scaler` [chandra/output.py:223-226]().
3. **Clamping**: Coordinates are constrained using `max(0, ...)` and `min(width/height, ...)` to ensure they remain within the image boundaries [chandra/output.py:223-226]().
4. **Fallback**: If the bbox format is invalid, it defaults to `[0, 0, 1, 1]` [chandra/output.py:217-219]().

**Sources:** [chandra/output.py:199-232]()

---

## Image Extraction

### extract_images Function

The `extract_images()` function crops image regions from the source document based on the normalized bounding boxes extracted during layout parsing.

```mermaid
graph TB
    Inputs["Inputs:<br/>html, chunks, image"]
    
    IterateChunks["Iterate over chunks"]
    
    CheckLabel{"label in<br/>['Image', 'Figure']?"}
    
    FindImgTag["Find &lt;img&gt; in chunk['content']"]
    
    CropImage["image.crop(bbox)"]
    
    GenFilename["get_image_name(html, div_idx)"]
    
    StoreImage["images[img_name] = block_image"]
    
    Inputs --> IterateChunks
    IterateChunks --> CheckLabel
    CheckLabel -->|Yes| FindImgTag
    FindImgTag -->|Found| CropImage
    CropImage --> GenFilename
    GenFilename --> StoreImage
    StoreImage --> IterateChunks
```

**Key implementation details:**

- **Selective extraction**: Only processes chunks labeled `"Image"` or `"Figure"` [chandra/output.py:29]().
- **Bounding box cropping**: Uses `image.crop(bbox)` where `bbox` is the normalized pixel coordinate list [chandra/output.py:33-35]().
- **Error Handling**: If `image.crop` raises a `ValueError` (due to invalid coordinates), the block is skipped [chandra/output.py:36-38]().
- **Output**: Returns a dictionary mapping the generated filename (e.g., `hash_idx_img.webp`) to the cropped `PIL.Image` object [chandra/output.py:40-41]().

**Sources:** [chandra/output.py:24-41]()

---

## Summary of Processing Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `parse_html` | `html`, `flags` | `str` | Cleans HTML, handles hallucinations, adds image `src`. |
| `parse_markdown` | `html`, `flags` | `str` | Converts cleaned HTML to Markdown using custom `Markdownify`. |
| `parse_layout` | `html`, `image` | `List[LayoutBlock]` | Extracts and normalizes bboxes to pixel space. |
| `extract_images` | `html`, `chunks`, `image` | `Dict[str, Image]` | Crops sub-images from the original page image. |
| `parse_chunks` | `html`, `image` | `List[Dict]` | Wrapper for `parse_layout` that returns dicts for JSON serialization. |

**Sources:** [chandra/output.py:44-239]()

---

# Page: Prompts System

# Prompts System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



## Purpose and Scope

This document describes the prompt system defined in [chandra/prompts.py:1-108](). The prompts guide the vision-language model (VLM) to produce structured HTML output with layout annotations. These templates ensure that the model follows a specific taxonomy of layout blocks and adheres to a whitelist of HTML tags and attributes. For how prompts are applied during inference, see pages 5.2 and 5.3. For HTML parsing and conversion, see page 6.2.

---

## System Components

The prompts system consists of four elements defined in [chandra/prompts.py:1-108]():

| Component | Symbol | Purpose |
|-----------|--------|---------|
| Prompt Templates | `OCR_LAYOUT_PROMPT`, `OCR_PROMPT` | Task instructions for the model |
| HTML Tag Constraints | `ALLOWED_TAGS` (37 tags) | Whitelist of permitted HTML elements |
| HTML Attribute Constraints | `ALLOWED_ATTRIBUTES` (15 attributes) | Whitelist of permitted element attributes |
| Prompt Mapping | `PROMPT_MAPPING` | Dictionary mapping prompt keys to templates |

The primary prompt type is `"ocr_layout"`, which generates HTML with `data-bbox` and `data-label` attributes for layout analysis.

**Sources:** [chandra/prompts.py:1-108]()

---

## Prompt Selection Flow

**Diagram: Prompt Selection and Application**

```mermaid
graph TD
    BatchInputItem["BatchInputItem<br/>chandra/model/schema.py"]
    
    subgraph "Inference Backends"
        HF_Process["process_batch_element()<br/>chandra/model/hf.py:52"]
        VLLM_Generate["_generate()<br/>chandra/model/vllm.py:51"]
    end
    
    subgraph "Prompt Resolution"
        CheckCustom{"item.prompt<br/>exists?"}
        CustomPrompt["Use item.prompt"]
        UseMapped["PROMPT_MAPPING<br/>[item.prompt_type]"]
    end
    
    subgraph "PROMPT_MAPPING Dictionary"
        Map["PROMPT_MAPPING<br/>chandra/prompts.py:105"]
        OCR_LAYOUT["'ocr_layout' →<br/>OCR_LAYOUT_PROMPT"]
        OCR["'ocr' →<br/>OCR_PROMPT"]
    end
    
    subgraph "Model Input"
        Content["Message content:<br/>image + text"]
        VLM["Qwen2-VL Model"]
    end
    
    BatchInputItem --> HF_Process
    BatchInputItem --> VLLM_Generate
    
    HF_Process --> CheckCustom
    VLLM_Generate --> CheckCustom
    
    CheckCustom -->|"Yes"| CustomPrompt
    CheckCustom -->|"No"| UseMapped
    
    UseMapped --> Map
    Map --> OCR_LAYOUT
    Map --> OCR
    
    CustomPrompt --> Content
    OCR_LAYOUT --> Content
    OCR --> Content
    
    Content --> VLM
```

Both `process_batch_element()` [chandra/model/hf.py:52-58]() and `_generate()` [chandra/model/vllm.py:51-56]() follow the same prompt selection logic:
1. If `item.prompt` is set, use it directly.
2. Otherwise, look up `item.prompt_type` in `PROMPT_MAPPING`.

**Sources:** [chandra/prompts.py:105-108](), [chandra/model/hf.py:52-58](), [chandra/model/vllm.py:51-56]()

---

## PROMPT_MAPPING Dictionary

The `PROMPT_MAPPING` [chandra/prompts.py:105-108]() defines two standard prompt types:

| Key | Value (Constant) | Output Format |
|-----|------------------|---------------|
| `"ocr_layout"` | `OCR_LAYOUT_PROMPT` | HTML with `data-bbox` and `data-label` attributes |
| `"ocr"` | `OCR_PROMPT` | HTML without layout annotations |

Users can override these by setting `BatchInputItem.prompt` to a custom string, which bypasses `PROMPT_MAPPING`.

**Sources:** [chandra/prompts.py:105-108]()

---

## HTML Constraints

### ALLOWED_TAGS List

The `ALLOWED_TAGS` list [chandra/prompts.py:1-38]() restricts output to 37 HTML tags to ensure compatibility with the `Markdownify` post-processor:

| Category | Tags |
|----------|------|
| Structure | `div`, `p`, `h1`-`h5`, `span`, `hr` |
| Formatting | `b`, `i`, `u`, `del`, `sup`, `sub`, `strong`, `small`, `big`, `code`, `pre` |
| Lists | `ul`, `ol`, `li` |
| Tables | `table`, `thead`, `tbody`, `tr`, `th`, `td`, `caption` |
| Forms | `input` |
| Media | `a`, `img` |
| Math | `math` |
| Chemistry | `chem` |
| Other | `br` |

### ALLOWED_ATTRIBUTES List

The `ALLOWED_ATTRIBUTES` list [chandra/prompts.py:39-54]() permits specific attributes for layout and formatting:

| Attribute | Primary Use |
|-----------|------------|
| `class` | CSS styling / semantic markers |
| `colspan`, `rowspan` | Table cell spanning [chandra/prompts.py:61]() |
| `display` | Math block mode [chandra/prompts.py:60]() |
| `checked`, `type`, `value` | Form inputs [chandra/prompts.py:64]() |
| `border`, `style`, `align` | Element styling |
| `href`, `alt` | Links and image descriptions [chandra/prompts.py:63]() |
| `data-bbox` | Bounding box coordinates (x0 y0 x1 y1) [chandra/prompts.py:73]() |
| `data-label` | Semantic block label [chandra/prompts.py:73]() |

**Sources:** [chandra/prompts.py:1-54]()

---

## OCR_LAYOUT_PROMPT Structure

The `OCR_LAYOUT_PROMPT` [chandra/prompts.py:72-97]() consists of three sections:

### Task Definition

```
OCR this image to HTML, arranged as layout blocks. Each layout block should be a div with the data-bbox attribute representing the bounding box of the block in x0 y0 x1 y1 format. Bboxes are normalized 0-1000. The data-label attribute is the label for the block.
```

This instructs the model to output `<div>` elements with:
- `data-bbox="x0 y0 x1 y1"` (coordinates normalized to 0-1000) [chandra/prompts.py:73]().
- `data-label="<label>"` (semantic block type) [chandra/prompts.py:73]().

### Layout Labels (19 types)

The model is restricted to the following labels [chandra/prompts.py:75-94]():

| Label | Content Type |
|-------|-------------|
| `Caption` | Image/figure captions |
| `Footnote` | Footnotes and references |
| `Equation-Block` | Block-level equations |
| `List-Group` | Bulleted/numbered lists |
| `Page-Header` / `Page-Footer` | Header/Footer content |
| `Image` / `Figure` / `Diagram` | Visual content |
| `Section-Header` | Section titles |
| `Table` | Tabular data |
| `Text` | Paragraph text |
| `Complex-Block` | Mixed content |
| `Code-Block` | Code snippets |
| `Form` | Form elements |
| `Table-Of-Contents` | TOC sections |
| `Chemical-Block` | Chemistry formulas |
| `Bibliography` | Citations |
| `Blank-Page` | Empty pages |

### PROMPT_ENDING Guidelines

The `PROMPT_ENDING` constant [chandra/prompts.py:56-70]() defines formatting rules shared by all prompts:

| Rule Category | Specification |
|---------------|--------------|
| Math | Inline: `<math>...</math>`, KaTeX-compatible LaTeX. Use `display` for blocks [chandra/prompts.py:60](). |
| Tables | Use `colspan`/`rowspan` for cell spanning [chandra/prompts.py:61](). |
| Images | Populate `alt` with descriptions. Convert charts to data, diagrams to Mermaid [chandra/prompts.py:63](). |
| Chemistry | Use `<chem>...</chem>` tags with reactive SMILES [chandra/prompts.py:66](). |
| Text | Join lines into `<p>` tags. Use `<br>` only when necessary [chandra/prompts.py:65](). |
| Structure | Use the simplest possible HTML structure [chandra/prompts.py:68](). |

**Sources:** [chandra/prompts.py:56-97]()

---

## OCR_PROMPT (Simple)

The `OCR_PROMPT` [chandra/prompts.py:99-103]() omits layout analysis:

```
OCR this image to HTML.

[PROMPT_ENDING guidelines]
```

Differences from `OCR_LAYOUT_PROMPT`:
- No `data-bbox` or `data-label` requirements.
- No layout block structure instruction.
- Used when only the content stream is needed without positional metadata.

**Sources:** [chandra/prompts.py:99-103]()

---

## Prompt Composition in Inference Backends

### HuggingFace Backend (process_batch_element)

**Diagram: HuggingFace Prompt Composition**

```mermaid
graph LR
    Item["BatchInputItem<br/>chandra/model/schema.py"]
    SelectPrompt["Prompt selection:<br/>item.prompt or<br/>PROMPT_MAPPING"]
    Scale["scale_to_fit()<br/>chandra/model/util.py"]
    BuildMsg["Build message<br/>chandra/model/hf.py:61"]
    Template["processor.apply_chat_template()"]
    
    Item --> SelectPrompt
    Item --> Scale
    SelectPrompt --> BuildMsg
    Scale --> BuildMsg
    BuildMsg --> Template
```

The `process_batch_element()` function [chandra/model/hf.py:52-65]() builds a message structure:

```python
{
    "role": "user",
    "content": [
        {"type": "image", "image": scaled_image},
        {"type": "text", "text": prompt}
    ]
}
```

**Sources:** [chandra/model/hf.py:52-65]()

### vLLM Backend (_generate)

**Diagram: vLLM Prompt Composition**

```mermaid
graph LR
    Item["BatchInputItem<br/>chandra/model/schema.py"]
    SelectPrompt["Prompt selection:<br/>item.prompt or<br/>PROMPT_MAPPING"]
    Scale["scale_to_fit()<br/>chandra/model/util.py"]
    Encode["image_to_base64()<br/>chandra/model/vllm.py:64"]
    BuildContent["Build content array<br/>chandra/model/vllm.py:68"]
    API["client.chat.completions.create()"]
    
    Item --> SelectPrompt
    Item --> Scale
    Scale --> Encode
    SelectPrompt --> BuildContent
    Encode --> BuildContent
    BuildContent --> API
```

The `_generate()` function [chandra/model/vllm.py:51-77]() builds a content array for the OpenAI-compatible API:

```python
[
    {
        "type": "image_url",
        "image_url": {"url": f"data:image/png;base64,{image_b64}"}
    },
    {
        "type": "text", 
        "text": prompt}
]
```

**Sources:** [chandra/model/vllm.py:51-77]()

---

## Design Considerations

### Bounding Box Normalization
Bounding boxes use a normalized 0-1000 coordinate space [chandra/prompts.py:73](). This provides resolution-independent coordinates and a consistent format across different image sizes. The `parse_layout()` function (see page 6.2) denormalizes these coordinates using actual image dimensions.

### Specialized Content Handling
- **Mermaid Diagrams:** The prompt explicitly asks the model to convert diagrams into Mermaid code within the HTML [chandra/prompts.py:63]().
- **Chemical SMILES:** Chemical formulas are requested as reactive SMILES inside `<chem>` tags [chandra/prompts.py:66]().
- **High Fidelity Charts:** Charts are requested to be converted to high-fidelity data representations [chandra/prompts.py:63]().

### vLLM Server Optimization
The `chandra/scripts/vllm.py` script configures the vLLM server to handle these complex prompts by setting `max-model-len` to 18000 [chandra/scripts/vllm.py:86]() and passing `mm-processor-kwargs` to the model [chandra/scripts/vllm.py:92-93]().

**Sources:** [chandra/prompts.py:63-66](), [chandra/scripts/vllm.py:86-93]()

---

## Summary

The Chandra prompt system provides a structured approach to guiding VLM output:

- **Two standard prompts:** `ocr_layout` (with bounding boxes) and `ocr` (simple).
- **Strict HTML constraints:** 37 allowed tags, 15 allowed attributes.
- **19 layout labels:** Comprehensive taxonomy for semantic document structure.
- **Detailed guidelines:** Specialized handling for math, chemistry, tables, and diagrams.
- **Flexible customization:** Ability to provide per-item custom prompts via `BatchInputItem`.

The prompt engineering choices prioritize structured, parseable output that supports downstream conversion to Markdown while maintaining document fidelity.

**Sources:** [chandra/prompts.py:1-108](), [chandra/model/hf.py:51-64](), [chandra/model/vllm.py:48-84]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/settings.py](chandra/settings.py)

</details>



Chandra uses a centralized configuration system built on `pydantic-settings`. This allows for a hierarchical configuration approach where settings can be defined via environment variables, local configuration files, or code-level defaults.

All application settings are managed by the `Settings` class in [chandra/settings.py:6-28]() and accessed via the `settings` singleton instantiated in [chandra/settings.py:30]().

For detailed configuration references, see:
- [Settings System](#7.1) — Centralized settings architecture using pydantic-settings and BaseSettings, covering the `Settings` class, `local.env` loading, and configuration lifecycle.
- [Environment Variables](#7.2) — Complete reference of all environment variables and their usage including `MODEL_CHECKPOINT`, `VLLM_API_BASE`, `TORCH_DEVICE`, `IMAGE_DPI`, `BBOX_SCALE`, and `MAX_OUTPUT_TOKENS`.
- [Configuration Files](#7.3) — Guide to `local.env`, `pyproject.toml`, and other configuration files including optional dependency groups and the `uv.lock` reproducible build manifest.

---

## Configuration Architecture

Chandra resolves configuration values using a specific priority order. If a variable is defined in multiple places, the higher-priority source overrides the others.

### Resolution Priority
1.  **Environment Variables**: Highest priority. Set directly in the shell or via export.
2.  **`local.env` File**: Medium priority. Loaded automatically from the project root or parent directories.
3.  **Class Defaults**: Lowest priority. Hardcoded values defined in the `Settings` class.

### Configuration Flow
This diagram illustrates how the `Settings` class (the "Code Entity") interacts with the various configuration sources ("Natural Language Space").

```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV["Shell Environment Variables"]
        DOTENV["local.env File"]
        DEFAULTS["Default Settings"]
    end

    subgraph "Code Entity Space"
        S_CLASS["class Settings(BaseSettings)"]
        S_OBJ["settings singleton"]
        FIND_ENV["find_dotenv()"]
    end

    ENV -->|"1. Override"| S_CLASS
    DOTENV -->|"2. Load via"| FIND_ENV
    FIND_ENV --> S_CLASS
    DEFAULTS -->|"3. Base Values"| S_CLASS
    S_CLASS -->|"Instantiates"| S_OBJ
    
    S_OBJ -->|"Injected into"| INF_MAN["InferenceManager"]
    S_OBJ -->|"Injected into"| CLI["CLI Entrypoints"]
```
Sources: [chandra/settings.py:1-30]()

---

## Core Configuration Categories

The system settings are broadly categorized into model execution, image processing, and remote server configuration.

### Model & Execution Settings
These settings control the local HuggingFace transformers backend and general model constraints.

| Setting | Default | Description |
| :--- | :--- | :--- |
| `MODEL_CHECKPOINT` | `"datalab-to/chandra-ocr-2"` | The HuggingFace repository ID or local path. |
| `TORCH_DEVICE` | `None` | Target device (e.g., `cuda`, `cpu`). If `None`, it is auto-detected. |
| `MAX_OUTPUT_TOKENS` | `12384` | Hard limit on the number of tokens generated per page. |
| `TORCH_ATTN` | `None` | Specific attention implementation (e.g., `flash_attention_2`). |

Sources: [chandra/settings.py:12-15]()

### Image & PDF Processing
These parameters define how documents are rasterized and scaled before being sent to the vision-language model.

| Setting | Default | Description |
| :--- | :--- | :--- |
| `IMAGE_DPI` | `192` | Dots Per Inch used when converting PDF pages to images. |
| `MIN_PDF_IMAGE_DIM` | `1024` | Minimum pixel dimension for rendered PDF pages. |
| `MIN_IMAGE_DIM` | `1536` | Minimum pixel dimension for standalone image files. |
| `BBOX_SCALE` | `1000` | The coordinate system scale used for bounding box normalization. |

Sources: [chandra/settings.py:9-11](), [chandra/settings.py:16-16]()

### vLLM Server Settings
When using the `vllm` inference method, these settings define how Chandra communicates with the inference server.

| Setting | Default | Description |
| :--- | :--- | :--- |
| `VLLM_API_BASE` | `"http://localhost:8000/v1"` | The OpenAI-compatible API endpoint for vLLM. |
| `VLLM_MODEL_NAME` | `"chandra"` | The model identifier expected by the vLLM server. |
| `MAX_VLLM_RETRIES` | `6` | Number of retry attempts for failed API calls. |

Sources: [chandra/settings.py:19-23]()

---

## Environment Setup Patterns

### Local Inference (HuggingFace)
For local execution using `transformers`, configuration typically focuses on hardware utilization.

```mermaid
graph LR
    subgraph "Code Entities"
        S["settings.TORCH_DEVICE"]
        M["chandra.model.hf.load_model"]
    end
    
    SET["export TORCH_DEVICE=cuda:0"] --> S
    S --> M
```
For details on local setup, see [Settings System](#7.1).

### Remote Inference (vLLM)
For production environments using a separate vLLM server, configuration focuses on network endpoints and API keys.

```mermaid
graph LR
    subgraph "Code Entities"
        B["settings.VLLM_API_BASE"]
        K["settings.VLLM_API_KEY"]
        V["chandra.model.vllm.generate_vllm"]
    end

    SET_URL["export VLLM_API_BASE=http://vllm-cluster:8000/v1"] --> B
    B --> V
    K --> V
```
For details on server configuration, see [Environment Variables](#7.2).

---

## Configuration Discovery
The `Settings` class uses `find_dotenv("local.env")` to locate configuration files. This search starts in the current directory and moves up the file system tree until the file is found or the root is reached.

Sources: [chandra/settings.py:26-26]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/settings.py](chandra/settings.py)

</details>



## Purpose and Scope

This document describes the centralized configuration architecture in Chandra, implemented through the `Settings` class in `chandra/settings.py`. The settings system uses `pydantic-settings` to provide type-safe configuration management with automatic environment variable loading and validation.

The system ensures that parameters for image processing, model inference, and server communication are defined in a single location and validated at runtime.

**Sources:** [chandra/settings.py:1-31]()

---

## Architecture Overview

The settings system follows a singleton pattern where a single `Settings` instance is instantiated at module load time and shared across the entire application.

### Configuration Loading Flow

```mermaid
graph TB
    subgraph "Configuration_Sources"
        EnvFile["local.env file<br/>(via find_dotenv)"]
        SystemEnv["System Environment<br/>Variables"]
        Defaults["Class Field Defaults<br/>in Settings"]
    end
    
    subgraph "Loading_Process"
        FindDotenv["find_dotenv('local.env')<br/>Search for file"]
        BaseSettings["BaseSettings<br/>(pydantic_settings)"]
        Validation["Field Type Validation<br/>& Coercion"]
    end
    
    subgraph "Settings_Instance"
        SettingsClass["class Settings(BaseSettings)<br/>chandra/settings.py"]
        SettingsSingleton["settings = Settings()<br/>Global singleton"]
    end
    
    subgraph "Code_Consumers"
        Inference["Inference Logic<br/>chandra/model/"]
        InputProc["Input Processing<br/>chandra/input.py"]
        VLLMLauncher["vLLM Launcher<br/>chandra_vllm.py"]
    end
    
    EnvFile --> FindDotenv
    FindDotenv --> BaseSettings
    SystemEnv --> BaseSettings
    Defaults --> BaseSettings
    
    BaseSettings --> Validation
    Validation --> SettingsClass
    SettingsClass --> SettingsSingleton
    
    SettingsSingleton --> Inference
    SettingsSingleton --> InputProc
    SettingsSingleton --> VLLMLauncher
```

**Configuration Precedence:** System environment variables override values from `local.env`, which in turn override the hardcoded class field defaults.

**Sources:** [chandra/settings.py:1-31]()

---

## Settings Class Structure

The `Settings` class inherits from `pydantic_settings.BaseSettings`, providing automatic environment variable binding and type validation.

### Class Definition

```mermaid
classDiagram
    class BaseSettings {
        <<pydantic_settings>>
        +Config
    }
    
    class Settings {
        +BASE_DIR: str
        +IMAGE_DPI: int
        +MIN_PDF_IMAGE_DIM: int
        +MIN_IMAGE_DIM: int
        +MODEL_CHECKPOINT: str
        +TORCH_DEVICE: str | None
        +MAX_OUTPUT_TOKENS: int
        +TORCH_ATTN: str | None
        +BBOX_SCALE: int
        +VLLM_API_KEY: str
        +VLLM_API_BASE: str
        +VLLM_MODEL_NAME: str
        +VLLM_GPUS: str
        +MAX_VLLM_RETRIES: int
    }
    
    class Config {
        +env_file: str
        +extra: str = "ignore"
    }
    
    BaseSettings <|-- Settings
    Settings *-- Config
```

The `Config` inner class [chandra/settings.py:25-27]() configures the behavior of the settings loader:
- `env_file = find_dotenv("local.env")`: Automatically locates the environment file in the project hierarchy [chandra/settings.py:26]().
- `extra = "ignore"`: Ensures that extra environment variables do not cause validation errors [chandra/settings.py:27]().

**Sources:** [chandra/settings.py:6-27]()

---

## Configuration Categories

### Path and Base Settings

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `BASE_DIR` | `str` | Calculated | Root directory of the repository [chandra/settings.py:8](). |

### Image Processing Settings

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `IMAGE_DPI` | `int` | `192` | DPI used for PDF to image conversion [chandra/settings.py:9](). |
| `MIN_PDF_IMAGE_DIM` | `int` | `1024` | Minimum pixel dimension for images extracted from PDF [chandra/settings.py:10](). |
| `MIN_IMAGE_DIM` | `int` | `1536` | Minimum pixel dimension for input images [chandra/settings.py:11](). |
| `BBOX_SCALE` | `int` | `1000` | Scale used for normalizing bounding box coordinates [chandra/settings.py:16](). |

**Sources:** [chandra/settings.py:9-11,16]()

### Model and Inference Settings

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `MODEL_CHECKPOINT` | `str` | `"datalab-to/chandra-ocr-2"` | HuggingFace model identifier [chandra/settings.py:12](). |
| `TORCH_DEVICE` | `str \| None` | `None` | Target device for PyTorch (e.g., "cuda", "cpu") [chandra/settings.py:13](). |
| `MAX_OUTPUT_TOKENS` | `int` | `12384` | Limit on the number of generated tokens [chandra/settings.py:14](). |
| `TORCH_ATTN` | `str \| None` | `None` | Attention implementation (e.g., "flash_attention_2") [chandra/settings.py:15](). |

**Sources:** [chandra/settings.py:12-15]()

### vLLM Server Settings

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `VLLM_API_KEY` | `str` | `"EMPTY"` | Authentication key for the vLLM API [chandra/settings.py:19](). |
| `VLLM_API_BASE` | `str` | `"http://localhost:8000/v1"` | Base URL for the vLLM inference server [chandra/settings.py:20](). |
| `VLLM_MODEL_NAME` | `str` | `"chandra"` | Model identifier used in API requests [chandra/settings.py:21](). |
| `VLLM_GPUS` | `str` | `"0"` | CUDA devices assigned to the vLLM server [chandra/settings.py:22](). |
| `MAX_VLLM_RETRIES` | `int` | `6` | Number of retry attempts for vLLM requests [chandra/settings.py:23](). |

**Sources:** [chandra/settings.py:19-23]()

---

## Global Settings Instance

The module exports a singleton instance that all application code imports:

```python
# chandra/settings.py:30
settings = Settings()
```

This pattern ensures consistent configuration across all components without requiring dependency injection. Components simply import `settings` and access fields directly.

### Usage Pattern

```python
from chandra.settings import settings

# Example usage in other modules
checkpoint = settings.MODEL_CHECKPOINT
dpi = settings.IMAGE_DPI
```

**Sources:** [chandra/settings.py:30]()

---

## Settings Integration Map

The following diagram maps specific settings fields to the code entities that consume them.

```mermaid
graph LR
    subgraph "Settings_Object"
        S_DPI["settings.IMAGE_DPI"]
        S_CKPT["settings.MODEL_CHECKPOINT"]
        S_VBASE["settings.VLLM_API_BASE"]
        S_BBOX["settings.BBOX_SCALE"]
    end

    subgraph "Code_Entities"
        InputModule["chandra/input.py"]
        HFBackend["chandra/model/hf.py"]
        VLLMBackend["chandra/model/vllm.py"]
        OutputModule["chandra/output.py"]
    end

    S_DPI --> InputModule
    S_CKPT --> HFBackend
    S_VBASE --> VLLMBackend
    S_BBOX --> OutputModule
```

**Sources:** [chandra/settings.py:9,12,16,20]()

---

## Configuration File Discovery

The system uses `find_dotenv("local.env")` [chandra/settings.py:1,26]() to locate configuration files. This function performs a recursive search:

1. Checks the current working directory for `local.env`.
2. Traverses parent directories until the file is found or the root is reached.
3. If found, the path is passed to `BaseSettings` to populate the class fields.

This mechanism allows developers to maintain local overrides in a `local.env` file at the project root without modifying the source code or system-wide environment variables.

**Sources:** [chandra/settings.py:1,26]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/settings.py](chandra/settings.py)

</details>



This page provides a complete reference of all environment variables used in the Chandra OCR system and their effects on system behavior. Environment variables control model selection, inference backend configuration, image processing parameters, and server deployment settings.

## Configuration Loading Mechanism

Environment variables in Chandra are managed through a Pydantic `BaseSettings` class that automatically loads values from multiple sources with the following priority order:

```mermaid
flowchart TB
    ENV["Environment Variables<br/>(highest priority)"]
    DOTENV["local.env File<br/>(loaded via find_dotenv)"]
    DEFAULTS["Default Values<br/>(settings.py)"]
    SETTINGS["Settings Instance<br/>(singleton object)"]
    
    ENV --> SETTINGS
    DOTENV --> SETTINGS
    DEFAULTS --> SETTINGS
    
    SETTINGS --> PATH["BASE_DIR"]
    SETTINGS --> IMAGE["IMAGE_DPI<br/>MIN_PDF_IMAGE_DIM<br/>MIN_IMAGE_DIM"]
    SETTINGS --> MODEL["MODEL_CHECKPOINT<br/>TORCH_DEVICE<br/>MAX_OUTPUT_TOKENS<br/>TORCH_ATTN"]
    SETTINGS --> VLLM["VLLM_API_KEY<br/>VLLM_API_BASE<br/>VLLM_MODEL_NAME<br/>VLLM_GPUS<br/>MAX_VLLM_RETRIES"]
    SETTINGS --> BBOX["BBOX_SCALE"]
```

**Configuration Loading Flow**

Sources: [chandra/settings.py:1-30]()

The `Settings` class at [chandra/settings.py:6-28]() uses `pydantic_settings.BaseSettings` to implement automatic environment variable loading. The `find_dotenv("local.env")` call at [chandra/settings.py:26]() searches for a `local.env` file in the current directory and parent directories.

## Environment Variable Categories

```mermaid
graph TB
    subgraph "Settings Class"
        SETTINGS["Settings<br/>chandra/settings.py:6"]
    end
    
    subgraph "Path Configuration"
        BASE_DIR["BASE_DIR<br/>Project root path"]
    end
    
    subgraph "Image Processing"
        IMAGE_DPI["IMAGE_DPI<br/>PDF rasterization DPI"]
        MIN_PDF_IMAGE_DIM["MIN_PDF_IMAGE_DIM<br/>Min dimension for PDFs"]
        MIN_IMAGE_DIM["MIN_IMAGE_DIM<br/>Min dimension for images"]
        BBOX_SCALE["BBOX_SCALE<br/>Coordinate normalization"]
    end
    
    subgraph "Model Configuration"
        MODEL_CHECKPOINT["MODEL_CHECKPOINT<br/>HuggingFace model ID"]
        TORCH_DEVICE["TORCH_DEVICE<br/>Device placement"]
        MAX_OUTPUT_TOKENS["MAX_OUTPUT_TOKENS<br/>Generation limit"]
        TORCH_ATTN["TORCH_ATTN<br/>Attention implementation"]
    end
    
    subgraph "vLLM Server"
        VLLM_API_KEY["VLLM_API_KEY<br/>Authentication"]
        VLLM_API_BASE["VLLM_API_BASE<br/>Server endpoint"]
        VLLM_MODEL_NAME["VLLM_MODEL_NAME<br/>Model identifier"]
        VLLM_GPUS["VLLM_GPUS<br/>GPU device selection"]
        MAX_VLLM_RETRIES["MAX_VLLM_RETRIES<br/>Retry attempts"]
    end
    
    SETTINGS --> BASE_DIR
    SETTINGS --> IMAGE_DPI
    SETTINGS --> MIN_PDF_IMAGE_DIM
    SETTINGS --> MIN_IMAGE_DIM
    SETTINGS --> BBOX_SCALE
    SETTINGS --> MODEL_CHECKPOINT
    SETTINGS --> TORCH_DEVICE
    SETTINGS --> MAX_OUTPUT_TOKENS
    SETTINGS --> TORCH_ATTN
    SETTINGS --> VLLM_API_KEY
    SETTINGS --> VLLM_API_BASE
    SETTINGS --> VLLM_MODEL_NAME
    SETTINGS --> VLLM_GPUS
    SETTINGS --> MAX_VLLM_RETRIES
```

**Settings Class Structure and Environment Variable Organization**

Sources: [chandra/settings.py:6-23]()

## Complete Environment Variable Reference

### Path and Image Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `BASE_DIR` | `str` | Project root | Computed base directory of the project. |
| `IMAGE_DPI` | `int` | `192` | DPI used when rasterizing PDF pages to images. |
| `MIN_PDF_IMAGE_DIM` | `int` | `1024` | Minimum dimension for images extracted from PDFs. |
| `MIN_IMAGE_DIM` | `int` | `1536` | Minimum dimension for standalone image inputs. |
| `BBOX_SCALE` | `int` | `1000` | Scale factor for normalizing bounding box coordinates. |

**Details:**
- **IMAGE_DPI**: Controls the resolution of PDF-to-image conversion. Higher values improve OCR accuracy for small text but increase memory usage. [chandra/settings.py:9]()
- **BBOX_SCALE**: Defines the coordinate space for layout blocks (e.g., 0-1000). [chandra/settings.py:16]()

Sources: [chandra/settings.py:8-16]()

### Model Configuration Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MODEL_CHECKPOINT` | `str` | `"datalab-to/chandra-ocr-2"` | HuggingFace model ID or local path. |
| `TORCH_DEVICE` | `str \| None` | `None` | Target device (`"cuda"`, `"cpu"`, etc.). Auto-detected if `None`. |
| `MAX_OUTPUT_TOKENS` | `int` | `12384` | Maximum tokens the model can generate per page. |
| `TORCH_ATTN` | `str \| None` | `None` | Attention implementation (e.g., `"flash_attention_2"`). |

**Details:**
- **MODEL_CHECKPOINT**: The primary model identifier used by both HuggingFace and vLLM backends. [chandra/settings.py:12]()
- **MAX_OUTPUT_TOKENS**: Crucial for dense documents; the default of 12384 is optimized for Chandra 2's long-context capabilities. [chandra/settings.py:14]()

Sources: [chandra/settings.py:12-15]()

### vLLM Server Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VLLM_API_KEY` | `str` | `"EMPTY"` | API key for the vLLM server. |
| `VLLM_API_BASE` | `str` | `"http://localhost:8000/v1"` | URL for the vLLM server API. |
| `VLLM_MODEL_NAME` | `str` | `"chandra"` | Model name used in vLLM API requests. |
| `VLLM_GPUS` | `str` | `"0"` | GPU IDs for the `chandra_vllm` launcher. |
| `MAX_VLLM_RETRIES` | `int` | `6` | Number of retries for failed vLLM requests. |

**Details:**
- **VLLM_API_BASE**: The endpoint used when `--method vllm` is specified in the CLI. [chandra/settings.py:20]()
- **MAX_VLLM_RETRIES**: Controls resilience against transient network errors or inference timeouts. [chandra/settings.py:23]()

Sources: [chandra/settings.py:19-23]()

## Environment Variable Usage

### Setting Variables in Shell

```bash
# Override the model and device for local inference
export MODEL_CHECKPOINT="datalab-to/chandra-ocr-2"
export TORCH_DEVICE="cuda:0"
export IMAGE_DPI=300

# Run Chandra
chandra input.pdf ./output --method hf
```

### Using local.env File

Create a `local.env` file in your project root to persist settings. This file is automatically detected by the settings system. [chandra/settings.py:26]()

```env
VLLM_API_BASE=http://192.168.1.50:8000/v1
MAX_OUTPUT_TOKENS=16384
IMAGE_DPI=200
```

### Runtime Configuration Access

```mermaid
flowchart LR
    subgraph "Application Code"
        IMPORT["from chandra.settings import settings"]
        ACCESS["settings.MODEL_CHECKPOINT<br/>settings.VLLM_API_BASE"]
    end
    
    subgraph "Settings Module"
        BASECLASS["BaseSettings<br/>pydantic_settings"]
        SINGLETON["settings = Settings()<br/>Line 30"]
    end
    
    subgraph "Configuration Sources"
        ENV_VARS["Environment Variables"]
        LOCAL_ENV["local.env File"]
        DEFAULTS["Class Defaults"]
    end
    
    IMPORT --> SINGLETON
    ACCESS --> SINGLETON
    SINGLETON --> BASECLASS
    
    ENV_VARS --> BASECLASS
    LOCAL_ENV --> BASECLASS
    DEFAULTS --> BASECLASS
```

**Runtime Configuration Flow**

The singleton `settings` instance at [chandra/settings.py:30]() is used throughout the codebase to ensure consistent configuration across the CLI, Web App, and Inference backends.

Sources: [chandra/settings.py:6-30]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the configuration files used by the Chandra OCR system. It covers the structure, purpose, and usage of `local.env`, `pyproject.toml`, and the dependency management files like `uv.lock`. For information about the Settings class architecture and how configuration values are loaded and validated, see [Settings System](). For a complete reference of available environment variables and their meanings, see [Environment Variables]().

## Configuration Files Overview

Chandra uses several configuration files for different purposes:

| File | Purpose | Scope | Format |
|------|---------|-------|--------|
| `local.env` | Developer-specific environment variables | Per-developer, gitignored | ENV format (KEY=value) |
| `pyproject.toml` | Package metadata, dependencies, entry points | Project-wide, version-controlled | TOML |
| `uv.lock` | Reproducible build manifest (locked versions) | Project-wide, version-controlled | TOML |
| `.gitignore` | Git exclusion patterns | Project-wide, version-controlled | Plain text patterns |

**Sources:** [pyproject.toml:1-60](), [.gitignore:1-227](), [uv.lock:1-15]()

## Configuration File Loading Flow

The following diagram illustrates how configuration files are resolved into the runtime `Settings` object used by the system components.

**Configuration Resolution Flow**
```mermaid
graph TB
    subgraph "File System"
        LocalEnv["local.env<br/>(optional, gitignored)"]
        SystemEnv["System Environment<br/>Variables"]
        PyProject["pyproject.toml<br/>(required)"]
        UVLock["uv.lock<br/>(reproducible build)"]
    end
    
    subgraph "Loading Mechanism"
        FindDotenv["find_dotenv()<br/>from python-dotenv"]
        PydanticSettings["BaseSettings<br/>from pydantic_settings"]
    end
    
    subgraph "Runtime Configuration"
        SettingsClass["Settings class<br/>chandra.settings"]
        SettingsInstance["settings instance<br/>singleton"]
    end
    
    subgraph "Consumption"
        CLI["chandra CLI"]
        App["chandra_app (Streamlit)"]
        Screenshot["chandra_screenshot (Flask)"]
        VLLM["chandra_vllm (vLLM Launcher)"]
    end
    
    LocalEnv --> FindDotenv
    FindDotenv --> PydanticSettings
    SystemEnv --> PydanticSettings
    PydanticSettings --> SettingsClass
    SettingsClass --> SettingsInstance
    
    PyProject -.defines scripts.-> CLI
    PyProject -.defines scripts.-> App
    PyProject -.defines scripts.-> Screenshot
    PyProject -.defines scripts.-> VLLM
    
    SettingsInstance --> CLI
    SettingsInstance --> App
    SettingsInstance --> Screenshot
    SettingsInstance --> VLLM
```
**Sources:** [pyproject.toml:44-48](), [chandra/settings.py:1-31]()

## local.env File

### Purpose and Location

The `local.env` file provides developer-specific environment variable overrides that are not committed to version control. This file is discovered automatically using the `find_dotenv()` function from the `python-dotenv` library, which searches for `local.env` in the current directory and parent directories.

The system is configured to load from this file specifically:
[chandra/settings.py:26-27]()
```python
class Config:
    env_file = find_dotenv("local.env")
    extra = "ignore"
```

### File Format

The `local.env` file uses standard environment variable syntax. It is explicitly ignored by Git to prevent local secrets or paths from being leaked.
[ .gitignore:1-1]()

### Relationship to Settings Class

All variables defined in `local.env` must correspond to fields in the `Settings` class. Unknown variables are ignored due to the `extra = "ignore"` configuration [chandra/settings.py:27](). The settings loading order is:

1.  **Default values** from `Settings` class field definitions.
2.  **local.env file** values (if the file exists).
3.  **System environment variables** (highest precedence).

**Sources:** [chandra/settings.py:1-31](), [.gitignore:1-1]()

## pyproject.toml

### Purpose and Structure

The `pyproject.toml` file is the central package configuration file following [PEP 621](https://peps.python.org/pep-0621/) standards. It defines package metadata, dependencies, build configuration, and command-line entry points.

### [project] Section

The `[project]` section [pyproject.toml:1-11]() defines package metadata:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"chandra-ocr"` | PyPI package name |
| `version` | `"0.2.0"` | Package version |
| `requires-python` | `">=3.10"` | Minimum Python version requirement |
| `license` | `Apache-2.0` | License identifier |

### Dependencies and Optional Groups

Chandra uses optional dependency groups to keep the core installation lightweight while allowing for specialized environments (e.g., local inference vs. remote vLLM).

**Core Dependencies:** [pyproject.toml:12-24]()
Includes essential libraries for document processing (`pypdfium2`, `pillow`), parsing (`beautifulsoup4`, `markdownify`), and configuration (`pydantic-settings`).

**Optional Extras:** [pyproject.toml:26-38]()
- `hf`: Includes `torch`, `transformers`, and `accelerate` for local HuggingFace backend execution.
- `app`: Includes `streamlit` for the web interface.
- `all`: Combines `hf` and `app` groups.

**Dependency Group Mapping**
```mermaid
graph TD
    subgraph "pyproject.toml Groups"
        Core["dependencies<br/>(Required)"]
        HF["optional-dependencies.hf<br/>(Local Inference)"]
        App["optional-dependencies.app<br/>(Web UI)"]
        Dev["dependency-groups.dev<br/>(Testing/Linting)"]
    end

    subgraph "Code Entities"
        IM["chandra.model.inference.InferenceManager"]
        HFB["chandra.model.inference.hf.HFInference"]
        VLLMB["chandra.model.inference.vllm.VLLMInference"]
        StreamlitApp["chandra.scripts.run_app"]
        FlaskScreenshot["chandra.scripts.screenshot_app"]
    end

    Core --> IM
    Core --> VLLMB
    HF --> HFB
    App --> StreamlitApp
    Dev --> FlaskScreenshot
```
**Sources:** [pyproject.toml:12-59]()

### [project.scripts] Entry Points

The `[project.scripts]` section [pyproject.toml:44-48]() defines the command-line entry points installed with the package:

| Command | Module Path | Purpose |
|---------|-------------|---------|
| `chandra` | `chandra.scripts.cli:main` | Main batch OCR CLI |
| `chandra_app` | `chandra.scripts.run_app:main` | Streamlit web UI launcher |
| `chandra_screenshot` | `chandra.scripts.screenshot_app:main` | Layout visualization tool |
| `chandra_vllm` | `chandra.scripts.vllm:main` | vLLM server launcher |

**Sources:** [pyproject.toml:44-48]()

## uv.lock and Reproducible Builds

The `uv.lock` file is a machine-generated TOML file that records the exact versions and hashes of every package in the dependency tree. It ensures that every developer and production environment uses the identical environment.

- **Version 1**: The lockfile uses the `uv` lockfile version 1 format [uv.lock:1-1]().
- **Resolution Markers**: It contains environment markers to handle platform-specific dependencies (e.g., different wheels for Darwin vs Linux) [uv.lock:3-13]().
- **Package Integrity**: Each package entry includes a `hash` and `size` for the source distribution (`sdist`) and `wheels` to prevent supply chain attacks [uv.lock:29-32]().

**Sources:** [uv.lock:1-32]()

## Configuration Precedence

The precedence hierarchy from lowest to highest:

1.  **Settings class defaults**: Baseline values defined in the code.
2.  **local.env file**: Developer overrides (gitignored).
3.  **System environment variables**: Highest precedence, typically set in shell or Docker.

This hierarchy is enforced by `pydantic-settings`. Any value provided in a higher-precedence source will overwrite values from lower-precedence sources. For example, if `IMAGE_DPI` is set to `192` in the class but `300` in `local.env`, the runtime value will be `300`.

**Sources:** [chandra/settings.py:1-31](), [pyproject.toml:12-24]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



## Purpose and Scope

This page describes the deployment architecture for the Chandra OCR system, covering the available deployment modes and how they map to inference backends. It provides an overview of deployment options, their characteristics, and guidance on selecting the appropriate mode for your use case.

For detailed instructions on setting up local development environments, see [Local Development](#8.1). For production deployment with vLLM and Docker, see [Production with vLLM](#8.2). For information about the hosted API service, see [Hosted API](#8.3).

For configuration details applicable across all deployment modes, see [Configuration](#7).

---

## Deployment Modes Overview

Chandra supports three distinct deployment modes, each optimized for different use cases:

| Deployment Mode | Inference Backend | Computational Requirements | Best For |
|----------------|-------------------|---------------------------|----------|
| **Local Development** | HuggingFace (`method='hf'`) | Local GPU with 16GB+ VRAM | Development, testing, single documents |
| **Production with vLLM** | vLLM Server (`method='vllm'`) | GPU server with Docker support | Batch processing, high throughput |
| **Hosted API** | Managed vLLM | None (cloud-based) | Production without infrastructure |

The deployment mode determines how the system loads models and executes inference, but all modes share the same core processing pipeline defined in `InferenceManager` [chandra/model/__init__.py:12-16]() and the output generation logic in `process_output` [chandra/output.py:277-280]().

**Sources:** [README.md:25-42](), [README.md:97-113](), [chandra/model/__init__.py:12-85]()

---

## Deployment Architecture

The following diagram illustrates how deployment modes, entry points, and inference backends interact:

### Deployment Modes and Entry Points

```mermaid
graph TB
    subgraph DeploymentModes["Deployment Modes"]
        LocalDev["Local Development<br/>pip install chandra-ocr[hf]"]
        ProductionVLLM["Production vLLM<br/>Docker + GPU"]
        HostedAPI["Hosted API<br/>datalab.to"]
    end
    
    subgraph EntryPoints["Entry Points (pyproject.toml)"]
        CLI["chandra<br/>chandra.scripts.cli:main"]
        App["chandra_app<br/>chandra_app.__main__:main"]
        VLLMLauncher["chandra_vllm<br/>chandra.scripts.vllm:main"]
    end
    
    subgraph InferenceBackends["Inference Backends"]
        HF["HuggingFace Backend<br/>chandra/model/hf.py<br/>generate_hf()"]
        VLLM["vLLM Backend<br/>chandra/model/vllm.py<br/>generate_vllm()"]
    end
    
    subgraph Configuration["Configuration Layer"]
        Settings["chandra/settings.py<br/>Settings class"]
        EnvVars["Environment Variables<br/>VLLM_API_BASE, etc"]
    end
    
    LocalDev --> CLI
    LocalDev --> App
    
    ProductionVLLM --> VLLMLauncher
    VLLMLauncher --> DockerContainer["Docker Container<br/>vllm/vllm-openai"]
    
    CLI -->|--method hf| HF
    CLI -->|--method vllm| VLLM
    App -->|--method hf| HF
    App -->|--method vllm| VLLM
    
    DockerContainer --> VLLMServer["vLLM Server<br/>localhost:8000/v1"]
    VLLMServer --> VLLM
    
    HostedAPI -->|Alternative to| VLLMServer
    
    EnvVars --> Settings
    Settings -.->|Configures| HF
    Settings -.->|Configures| VLLM
```

**Sources:** [README.md:43-61](), [chandra/scripts/vllm.py:46-116](), [chandra/settings.py:10-50]()

---

## Inference Backend Selection

The `InferenceManager` class in [chandra/model/__init__.py:12-16]() provides method selection through the `method` parameter:

### Backend Characteristics

| Backend | Function | Default Batch Size | Parallelism | Use Case |
|---------|----------|--------------------|-------------|----------|
| **HuggingFace** | `generate_hf()` | 1 | Sequential | Local development |
| **vLLM** | `generate_vllm()` | 28 | Multi-worker | Production, batch processing |

The vLLM backend is the default [README.md:138-138]() and recommended option for production use due to its superior throughput. The HuggingFace backend is simpler for local testing but requires the `[hf]` extra [README.md:105-106]().

**Example CLI usage:**

```bash
# Local HuggingFace inference
chandra input.pdf ./output --method hf

# vLLM server inference (default)
chandra input.pdf ./output --method vllm
```

**Sources:** [README.md:130-145](), [chandra/model/__init__.py:12-85]()

---

## Configuration System

All deployment modes use the centralized configuration system defined in [chandra/settings.py:10-50](), which supports environment variables via `pydantic-settings`.

### Configuration Flow

```mermaid
graph LR
    EnvVars["Environment Variables<br/>Highest Priority"]
    Defaults["Default Values<br/>settings.py"]
    
    Settings["Settings Class<br/>BaseSettings"]
    
    EnvVars --> Settings
    Defaults --> Settings
    
    Settings --> ModelConfig["Model Config<br/>MODEL_CHECKPOINT<br/>TORCH_DEVICE"]
    Settings --> VLLMConfig["vLLM Config<br/>VLLM_API_BASE<br/>VLLM_MODEL_NAME"]
    Settings --> ImageConfig["Image Config<br/>IMAGE_DPI<br/>BBOX_SCALE"]
    
    ModelConfig -.-> HFBackend["generate_hf()"]
    VLLMConfig -.-> VLLMBackend["generate_vllm()"]
    ImageConfig -.-> InputProc["chandra/input.py<br/>load_file()"]
```

**Key Configuration Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `MODEL_CHECKPOINT` | HuggingFace model path | `datalab-to/chandra` |
| `VLLM_API_BASE` | vLLM server endpoint | `http://localhost:8000/v1` |
| `VLLM_MODEL_NAME` | Model name for vLLM | `chandra` |
| `IMAGE_DPI` | DPI for PDF rendering | `200` |

**Sources:** [chandra/settings.py:10-50](), [README.md:146-159]()

---

## Deployment Mode Selection Guide

### When to Use Local Development

- **Scenario:** Single documents, development, testing.
- **Setup:** `pip install chandra-ocr[hf]`.
- **Command:** `chandra input.pdf ./output --method hf`.
- **Requirements:** GPU with 16GB+ VRAM, Flash Attention recommended [README.md:112-113]().

See [Local Development](#8.1) for detailed setup instructions.

### When to Use Production vLLM

- **Scenario:** Batch processing, high throughput, production workloads.
- **Setup:** `chandra_vllm` to launch Docker container [chandra/scripts/vllm.py:64-96]().
- **Command:** `chandra input.pdf ./output --method vllm`.
- **Requirements:** Docker, NVIDIA GPU (H100, A100, etc.) [chandra/scripts/vllm.py:15-26]().
- **Advantages:** Prefix caching [chandra/scripts/vllm.py:91-91](), automatic VRAM-based parameter scaling [chandra/scripts/vllm.py:29-43]().

See [Production with vLLM](#8.2) for deployment instructions.

### When to Use Hosted API

- **Scenario:** Production without infrastructure management.
- **Setup:** Hosted API at [datalab.to](https://www.datalab.to/).
- **Advantages:** Faster, more accurate, no infrastructure maintenance [README.md:38-41]().

See [Hosted API](#8.3) for service details.

---

## Infrastructure Requirements

### Local Development Infrastructure

- **Python:** 3.11 or higher.
- **GPU:** NVIDIA GPU with 16GB+ VRAM.
- **Storage:** Space for model weights (~15-20GB).

**Sources:** [README.md:97-113]()

### Production vLLM Infrastructure

- **Container Runtime:** Docker with NVIDIA runtime [chandra/scripts/vllm.py:68-69]().
- **GPU:** Supported GPUs include H100 (80GB), A100 (40/80GB), L40S (48GB), 3090/4090 (24GB) [chandra/scripts/vllm.py:15-26]().
- **Network:** Port 8000 for API access [chandra/scripts/vllm.py:74-74]().

The `chandra_vllm` script automatically calculates optimal `max-num-batched-tokens` and `max-num-seqs` based on the detected or specified GPU VRAM [chandra/scripts/vllm.py:29-43]().

**Sources:** [chandra/scripts/vllm.py:10-43](), [README.md:162-168]()

---

# Page: Local Development

# Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/hf.py](chandra/model/hf.py)
- [chandra/settings.py](chandra/settings.py)
- [tests/integration/test_image_inference.py](tests/integration/test_image_inference.py)

</details>



This page provides instructions for setting up a local development environment for the Chandra OCR system. It covers cloning the repository, installing dependencies, configuring the environment, and running the application locally for development and testing purposes.

For production deployment using Docker and vLLM, see [Production with vLLM](#8.2). For information about the hosted API service, see [Hosted API](#8.3).

## Overview

Local development uses the HuggingFace inference backend by default, allowing you to develop and test without requiring a vLLM server. This mode runs the Qwen3VL model directly on your local machine using PyTorch and Transformers. The `load_model` function in `chandra/model/hf.py` handles the initialization of the model and processor from the configured checkpoint [chandra/model/hf.py:73-101]().

## Prerequisites

### System Requirements

- **Python Version**: 3.10 or higher.
- **Operating System**: Linux, macOS, or Windows with WSL2.
- **Hardware**: 
  - Minimum 16GB RAM.
  - GPU with CUDA support recommended (8GB+ VRAM for local inference).
  - ~10GB disk space for model weights and dependencies.

### Required Tools

- **Git**: For cloning the repository.
- **uv**: Modern Python package installer (recommended) or `pip`.
- **Python 3.10+**: With pip and venv support.

---

## Setup Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install uv<br/>(optional but recommended)"]
    B --> C["Run 'uv sync'"]
    C --> D["Activate Virtual Environment<br/>'.venv/bin/activate'"]
    D --> E["Configure local.env<br/>(optional)"]
    E --> F["Verify Installation"]
    
    F --> G{"Choose Development Mode"}
    G -->|"Local Inference"| H["Run with method='hf'"]
    G -->|"Remote Inference"| I["Start vLLM Server<br/>chandra_vllm"]
    
    H --> J["Run CLI/App<br/>chandra/chandra_app"]
    I --> J
    
    J --> K["Make Code Changes"]
    K --> L["Run Tests<br/>pytest"]
    L --> M{"Tests Pass?"}
    M -->|"Yes"| N["Commit Changes"]
    M -->|"No"| K
```

**Diagram**: Local development setup and workflow from repository cloning to code changes.

---

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/datalab-to/chandra.git
cd chandra
```

### 2. Install Dependencies

#### Option A: Using uv (Recommended)

```bash
# Install uv if not already installed
pip install uv

# Sync all dependencies including dev tools
uv sync

# Activate the virtual environment
source .venv/bin/activate  # On Linux/macOS
```

#### Option B: Using pip

```bash
# Create a virtual environment
python -m venv .venv
source .venv/bin/activate

# Install the package in editable mode with HF support and dev dependencies
pip install -e ".[hf,dev]"
```

**Sources**: [chandra/model/hf.py:77-81]()

### 3. Install Optional Dependencies

For improved performance with local HuggingFace inference, install Flash Attention. The system checks `settings.TORCH_ATTN` to decide whether to enable `flash_attention_2` or other implementations during model loading [chandra/model/hf.py:91-92]().

```bash
pip install flash-attn --no-build-isolation
```

**Sources**: [chandra/model/hf.py:91-92](), [chandra/settings.py:15]()

### 4. Verify Installation

Check that the console scripts are properly installed:

```bash
# Check CLI is available
chandra --help

# Check app launcher is available
chandra_app --version
```

---

## Console Scripts Mapping

```mermaid
graph LR
    subgraph "Console Scripts"
        CS1["chandra"]
        CS2["chandra_app"]
        CS3["chandra_screenshot"]
        CS4["chandra_vllm"]
    end
    
    subgraph "Entry Points"
        EP1["chandra.scripts.cli:main"]
        EP2["chandra.scripts.run_app:main"]
        EP3["chandra.scripts.screenshot_app:main"]
        EP4["chandra.scripts.vllm:main"]
    end
    
    subgraph "Internal Logic"
        L1["InferenceManager(method='hf')"]
        L2["generate_hf()"]
        L3["load_model()"]
    end
    
    CS1 --> EP1
    CS2 --> EP2
    CS3 --> EP3
    CS4 --> EP4
    
    EP1 --> L1
    L1 --> L2
    L2 --> L3
```

**Diagram**: Mapping of console script names to their entry point functions and the internal HuggingFace backend flow.

| Script | Purpose |
|--------|---------|
| `chandra` | Batch document processing CLI. |
| `chandra_app` | Launch Streamlit web app for interactive processing. |
| `chandra_screenshot` | Visualize OCR results with layout overlays. |
| `chandra_vllm` | Launch vLLM Docker server for remote inference. |

---

## Environment Configuration

### Configuration File Structure

Create a `local.env` file in the repository root for development settings. The `Settings` class automatically looks for this file [chandra/settings.py:26]().

```bash
# local.env

# Model Configuration
MODEL_CHECKPOINT=datalab-to/chandra-ocr-2
TORCH_DEVICE=cuda
TORCH_ATTN=flash_attention_2
MAX_OUTPUT_TOKENS=12384

# Image Processing
IMAGE_DPI=192
BBOX_SCALE=1000

# vLLM Server Configuration (for remote inference)
VLLM_API_BASE=http://localhost:8000/v1
```

### Configuration Loading

The `Settings` class in [chandra/settings.py]() uses `pydantic-settings` to load configuration from:

1. Environment variables.
2. `local.env` file in the repository root [chandra/settings.py:26]().
3. Default values defined in the `Settings` class (e.g., `MODEL_CHECKPOINT` defaults to `"datalab-to/chandra-ocr-2"`) [chandra/settings.py:12]().

**Sources**: [chandra/settings.py:6-30]()

---

## Running Locally

### Local Inference Data Flow

The following diagram illustrates how a request flows through the HuggingFace backend during local development.

```mermaid
sequenceDiagram
    participant U as User/CLI
    participant IM as InferenceManager
    participant HF as generate_hf (hf.py)
    participant M as Model/Processor (hf.py)
    
    U->>IM: generate(batch, method="hf")
    IM->>HF: generate_hf(batch, model)
    HF->>HF: process_batch_element()
    Note right of HF: Applies PROMPT_MAPPING and scale_to_fit()
    HF->>M: apply_chat_template()
    M-->>HF: tokenized inputs
    HF->>M: generate(eos_token_id=[eos, im_end])
    M-->>HF: generated_ids
    HF->>M: batch_decode()
    M-->>HF: output_text
    HF-->>IM: List[GenerationResult]
    IM-->>U: Final Results
```

**Diagram**: Sequence of operations for local HuggingFace inference.

**Sources**: [chandra/model/hf.py:9-56](), [chandra/model/hf.py:59-70]()

### Running the CLI

Process documents using the HuggingFace backend (no vLLM server required):

```bash
# Process a single PDF
chandra input.pdf ./output --method hf
```

The `--method hf` flag triggers `InferenceManager` to route requests to `generate_hf` [chandra/model/hf.py:9]().

### Running the Web Application

Launch the Streamlit interactive application:

```bash
chandra_app
```

---

## Development Workflow

### Testing

The project uses `pytest` for testing. Integration tests verify the HF backend specifically.

```bash
# Run integration tests for image inference
pytest tests/integration/test_image_inference.py
```

In `test_inference_image`, the `InferenceManager` is initialized with `method="hf"` to test the local model loading and generation pipeline [tests/integration/test_image_inference.py:5-12]().

**Sources**: [tests/integration/test_image_inference.py:1-19]()

### Modifying Prompts

OCR prompts are defined in `chandra/prompts.py`. The `process_batch_element` function in the HF backend retrieves the correct prompt from `PROMPT_MAPPING` based on the `item.prompt_type` if a custom prompt is not provided [chandra/model/hf.py:63-64]().

**Sources**: [chandra/model/hf.py:59-70]()

---

## Common Development Tasks

### Adjusting Configuration

Override configuration values in `local.env`:

- **Device Selection**: Set `TORCH_DEVICE` to `cpu`, `cuda`, or `mps` [chandra/settings.py:13](). The HF backend uses this to set the `device_map` [chandra/model/hf.py:84-85]().
- **Attention Implementation**: Set `TORCH_ATTN` to `flash_attention_2` or `sdpa` [chandra/settings.py:15]().
- **Output Limits**: Adjust `MAX_OUTPUT_TOKENS` (default 12384) [chandra/settings.py:14]().

### Debugging Model Loading

The `load_model` function in `chandra/model/hf.py` handles model instantiation:
1. It checks for `torch` and `transformers` [chandra/model/hf.py:74-76]().
2. It configures `dtype` as `torch.bfloat16` [chandra/model/hf.py:88]().
3. It sets `padding_side = "left"` on the tokenizer to support batch inference [chandra/model/hf.py:99]().
4. It injects the processor into the model object as `model.processor` for easier access during generation [chandra/model/hf.py:100]().

**Sources**: [chandra/model/hf.py:73-101]()

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `ImportError: HuggingFace backend requires...` | Missing `hf` extra | `pip install chandra-ocr[hf]` [chandra/model/hf.py:78-81]() |
| `CUDA out of memory` | Model too large for VRAM | Set `TORCH_DEVICE=cpu` in `local.env` [chandra/settings.py:13]() |
| Stop token issues | Model keeps hallucinating | The HF backend explicitly includes both `<|endoftext|>` and `<|im_end|>` as EOS tokens [chandra/model/hf.py:31-38]() |

**Sources**: [chandra/model/hf.py:31-38](), [chandra/model/hf.py:78-81](), [chandra/settings.py:13]()

---

# Page: Production with vLLM

# Production with vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/vllm.py](chandra/model/vllm.py)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



## Purpose and Scope

This document covers deploying the vLLM inference server in production environments using Docker with GPU support. It focuses on the infrastructure setup, configuration, and operational aspects of running Chandra's vLLM backend at scale, including hardware-specific parameter tuning and prefix caching.

For information about the vLLM inference implementation and its client-side logic, see [vLLM Backend](#5.3). For basic usage instructions for end users, see [vLLM Server Launcher](#3.4). For local development without vLLM, see [Local Development](#8.1).

**Sources:** [chandra/scripts/vllm.py:47-60](), [chandra/model/vllm.py:24-35]()

---

## Why vLLM for Production

The vLLM backend is the recommended deployment method for production environments and batch processing workloads. It provides significant advantages over the local HuggingFace method:

| Aspect | vLLM | HuggingFace Local |
|--------|------|-------------------|
| **Batch Size** | Parallelized via `ThreadPoolExecutor` | Sequential processing |
| **Parallel Processing** | Multi-worker support (default min 64 or batch size) | Single thread |
| **GPU Utilization** | Optimized PagedAttention and prefix caching | Standard PyTorch |
| **Throughput** | High (production-grade) | Low (development/testing) |
| **Retry Logic** | Temperature jitter and repeat detection | Basic error handling |
| **Deployment** | Containerized | Direct Python |

The vLLM implementation in `chandra/model/vllm.py` supports concurrent requests via `ThreadPoolExecutor` [chandra/model/vllm.py:135-140](), automatic temperature scaling during retries [chandra/model/vllm.py:97-101](), and robust error handling for "hallucinated" repeat tokens [chandra/model/vllm.py:104-107]().

**Sources:** [chandra/model/vllm.py:46-47](), [chandra/model/vllm.py:93-102](), [chandra/model/vllm.py:135-140]()

---

## Deployment Architecture

The following diagram bridges the high-level deployment concepts with the specific code entities used to manage the vLLM lifecycle and inference.

```mermaid
graph TB
    subgraph "Inference Server (Docker Host)"
        subgraph "vLLM Container [vllm/vllm-openai:v0.17.0]"
            VLLMServer["vLLM OpenAI Server<br/>Port 8000"]
            Model["Model: MODEL_CHECKPOINT<br/>Loaded in GPU memory"]
            HFCache["HuggingFace Cache<br/>/root/.cache/huggingface"]
        end
        
        GPU["NVIDIA GPU(s)<br/>--runtime nvidia"]
    end
    
    subgraph "Chandra Client Logic [chandra/model/vllm.py]"
        GenerateVLLM["generate_vllm()"]
        ProcessItem["process_item()"]
        ShouldRetry["_should_retry()"]
        OpenAIClient["openai.OpenAI<br/>(Client instance)"]
    end

    subgraph "Configuration [chandra/settings.py]"
        Settings["Settings Class"]
        VLLM_API_BASE["settings.VLLM_API_BASE"]
        VLLM_MODEL_NAME["settings.VLLM_MODEL_NAME"]
    end
    
    VLLMServer -->|REST API| OpenAIClient
    GenerateVLLM -->|Maps| ProcessItem
    ProcessItem -->|Calls| OpenAIClient
    ProcessItem -->|Checks| ShouldRetry
    
    VLLM_API_BASE -.->|Configures| OpenAIClient
    VLLM_MODEL_NAME -.->|Configures| OpenAIClient
    
    Model -->|Uses| GPU
    HFCache -->|Mounted from| HostCache["~/.cache/huggingface"]
    
    style VLLMServer fill:#f9f9f9
    style GPU fill:#f9f9f9
    style GenerateVLLM fill:#f9f9f9
```

**Deployment Flow:**
1. The `main()` function in `chandra/scripts/vllm.py` constructs a `docker run` command [chandra/scripts/vllm.py:64-96]().
2. The server is launched with `vllm/vllm-openai:v0.17.0` [chandra/scripts/vllm.py:77]().
3. Client requests are dispatched via `generate_vllm` using a `ThreadPoolExecutor` [chandra/model/vllm.py:135-140]().
4. The client uses `openai.OpenAI` to communicate with the server [chandra/model/vllm.py:36-40]().

**Sources:** [chandra/scripts/vllm.py:64-96](), [chandra/model/vllm.py:36-40](), [chandra/model/vllm.py:135-140]()

---

## Hardware-Specific Parameter Tuning

Chandra includes a scaling logic in `chandra/scripts/vllm.py` to automatically adjust vLLM parameters based on the detected GPU VRAM.

### GPU Scaling Logic

The function `get_gpu_settings(gpu: str)` calculates optimal `max_batched_tokens` and `max_num_seqs` based on a baseline of an H100 (80GB) [chandra/scripts/vllm.py:29-43]().

| GPU Type | VRAM (GB) | Scaling Factor |
|----------|-----------|----------------|
| `h100`, `a100-80` | 80 | 1.0x |
| `l40s` | 48 | 0.6x |
| `a10`, `l4`, `4090`, `3090` | 24 | 0.3x |
| `t4` | 16 | 0.2x |

**Scaling Formulas:**
- `max_batched_tokens`: Scaled from 8192, rounded down to the nearest power of 2 (minimum 1024) [chandra/scripts/vllm.py:38-39]().
- `max_num_seqs`: Scaled from 64, rounded down to the nearest multiple of 8 (minimum 8) [chandra/scripts/vllm.py:41]().

**Sources:** [chandra/scripts/vllm.py:10-26](), [chandra/scripts/vllm.py:29-43]()

---

## Production Configuration

### Docker Launch Parameters

The launcher script applies several production-critical flags to the vLLM container:

| Parameter | Value / Logic | Purpose |
|-----------|---------------|---------|
| `--max-model-len` | `18000` | Maximum context length for the vision model [chandra/scripts/vllm.py:85-86](). |
| `--gpu-memory-utilization` | `.85` | Reserves 85% of VRAM for the KV cache [chandra/scripts/vllm.py:89-90](). |
| `--enable-prefix-caching` | Enabled | Optimizes prompt processing for identical system prompts [chandra/scripts/vllm.py:91](). |
| `--no-enforce-eager` | Enabled | Uses CUDA graphs to speed up inference [chandra/scripts/vllm.py:80](). |
| `--mm-processor-kwargs` | `3136` to `6291456` pixels | Configures the vision encoder pixel limits [chandra/scripts/vllm.py:92-93](). |

**Sources:** [chandra/scripts/vllm.py:78-95]()

### Speculative Decoding (MTP)

Chandra supports Multi-Token Prediction (MTP) speculative decoding via the `--mtp` flag, though it is marked as unstable with current vLLM versions [chandra/scripts/vllm.py:55-60](). When enabled, it adds `--speculative-config` with `num_speculative_tokens: 1` [chandra/scripts/vllm.py:98-100]().

---

## Client-Side Robustness

In production, LLMs may fail or "hallucinate" by repeating tokens. Chandra's `chandra/model/vllm.py` implements a sophisticated retry loop.

### Retry Logic Flow

```mermaid
graph TD
    Start["generate_vllm()"] --> Map["executor.map(process_item)"]
    Map --> Gen["_generate(temp=0.0, top_p=0.1)"]
    Gen --> Check{"_should_retry()?"}
    
    Check -->|Repeat Detected| Retry["_generate(temp=jitter, top_p=0.95)"]
    Check -->|VLLM Error| Sleep["time.sleep()"] --> Retry
    Check -->|Success| End["Return GenerationResult"]
    
    Retry --> Check
    
    subgraph "Retry Conditions [_should_retry]"
        C1["detect_repeat_token(raw)"]
        C2["result.error == True"]
        C3["retries < MAX_VLLM_RETRIES"]
    end
```

**Key Mechanisms:**
1. **Temperature Jitter:** If a repeat is detected, the temperature is increased by `0.2 * (retries + 1)` (capped at 0.8) to introduce randomness and break the loop [chandra/model/vllm.py:98-99]().
2. **Repeat Detection:** Uses `detect_repeat_token` on the full output and the last 50 characters [chandra/model/vllm.py:105-107]().
3. **Error Backoff:** If the vLLM server returns an error, the client sleeps for `2 * (retries + 1)` seconds before retrying [chandra/model/vllm.py:115-120]().

**Sources:** [chandra/model/vllm.py:93-133](), [chandra/model/vllm.py:12-14]()

---

## Operational Commands

### Launching the Server

```bash
# Launch for a specific GPU type (e.g., A100 40GB)
chandra_vllm --gpu a100

# Enable experimental speculative decoding
chandra_vllm --gpu h100 --mtp
```

### Environment Variables for Clients

To connect a Chandra client to a production vLLM instance, configure the following:

| Variable | Description |
|----------|-------------|
| `VLLM_API_BASE` | The URL of the running container (default: `http://localhost:8000/v1`) [chandra/settings.py:19](). |
| `VLLM_API_KEY` | Authentication key if the server is behind a proxy [chandra/settings.py:20](). |
| `VLLM_MODEL_NAME` | The ID of the model served [chandra/settings.py:21](). |

**Sources:** [chandra/settings.py:18-23](), [chandra/scripts/vllm.py:47-60]()

---

## Performance Tuning Summary

For maximum production throughput:
1. **Use `bfloat16`**: Enabled by default in the launcher for better performance on Ampere+ GPUs [chandra/scripts/vllm.py:83-84]().
2. **Enable Prefix Caching**: Crucial for OCR workloads where the `OCR_LAYOUT_PROMPT` or `OCR_PROMPT` is constant across thousands of pages [chandra/scripts/vllm.py:91](), [chandra/prompts.py:72-108]().
3. **Optimize Pixel Limits**: The `--mm-processor-kwargs` ensure images are processed within the vision encoder's optimal resolution range [chandra/scripts/vllm.py:92-93]().

**Sources:** [chandra/scripts/vllm.py:83-93](), [chandra/prompts.py:105-108]()

---

# Page: Hosted API

# Hosted API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the hosted API service provided by Datalab at [datalab.to](https://www.datalab.to/). This is a managed OCR service that runs the Chandra model on cloud infrastructure with additional accuracy improvements and performance optimizations not available in the open-source release [README.md:38-42]().

For information about running your own inference infrastructure using the open-source components, see [8.1 Local Development]() for HuggingFace-based deployment and [8.2 Production with vLLM]() for high-throughput server deployment.

---

## Overview

The hosted API is a commercial service that provides OCR capabilities using an enhanced version of the Chandra model. Unlike the self-hosted options which use the open-source weights, the hosted service is fully managed by Datalab and includes proprietary improvements for math, tables, layout, and multilingual support [README.md:22-33]().

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Hosting** | Fully managed cloud infrastructure [README.md:40-41]() |
| **Model** | Enhanced version with accuracy improvements beyond open-source release [README.md:40-41]() |
| **Availability** | Free playground available; paid tiers for production use [README.md:41-41]() |
| **Maintenance** | No server management, model loading, or GPU provisioning required |
| **Access** | Web-based playground and REST API [README.md:41-41]() |

**Sources:** [README.md:22-42]()

---

## Deployment Options Comparison

### Deployment Architecture Overview

This diagram bridges the "Natural Language Space" of deployment strategies to the "Code Entity Space" of the `chandra` package.

```mermaid
graph TB
    subgraph UserCode["User Application"]
        App["Application Code"]
    end
    
    subgraph LocalHF["Local Development (8.1)"]
        HFInf["InferenceManager<br/>method='hf'"]
        HFModel["Qwen2-VL Model<br/>Local GPU"]
    end
    
    subgraph ProductionVLLM["Production vLLM (8.2)"]
        VLLMInf["InferenceManager<br/>method='vllm'"]
        VLLMServer["vLLM Server<br/>Docker Container<br/>localhost:8000"]
    end
    
    subgraph HostedAPI["Hosted API (8.3)"]
        Playground["Web Playground<br/>datalab.to/playground"]
        RESTAPI["REST API<br/>Managed Service"]
        EnhancedModel["Enhanced Chandra Model<br/>Proprietary Improvements"]
    end
    
    App -->|"method='hf'"| HFInf
    App -->|"method='vllm'"| VLLMInf
    App -.->|"External API"| RESTAPI
    
    HFInf --> HFModel
    VLLMInf --> VLLMServer
    
    Playground --> EnhancedModel
    RESTAPI --> EnhancedModel
    
    HFModel -.->|"Model Source"| OSWeights["datalab-to/chandra<br/>HuggingFace Hub"]
    VLLMServer -.->|"Model Source"| OSWeights
    EnhancedModel -.->|"Based On"| OSWeights
```

**Sources:** [README.md:34-42](), [README.md:130-135](), [README.md:162-167]()

### Feature Comparison

| Feature | Local HF ([8.1]()) | vLLM Server ([8.2]()) | Hosted API ([8.3]()) |
|---------|---------|-------------|-------------|
| **Model Version** | Open-source weights | Open-source weights | Enhanced with proprietary improvements |
| **Infrastructure** | Local machine | Self-managed Docker | Fully managed cloud |
| **GPU Requirements** | User-provided GPU | User-provided GPU | None (handled by service) |
| **Throughput** | Low (single requests) | High (batched, optimized) | High (managed at scale) |
| **Accuracy** | Baseline model | Baseline model | Enhanced beyond baseline [README.md:40-41]() |
| **Maintenance** | Manual updates | Manual server management | Automatic updates |

**Sources:** [README.md:26-34](), [README.md:40-41](), [README.md:162-167]()

---

## Accessing the Hosted Service

### Web Playground

The hosted API offers a free playground at `https://www.datalab.to/playground` for testing OCR capabilities without installation [README.md:41-41](). This provides:

- **No-code interface** for uploading documents.
- **Immediate results** without local environment setup.
- **Preview of enhanced accuracy** compared to open-source model benchmarks [README.md:63-75]().
- **Testing and evaluation** before committing to a deployment strategy.

### REST API

For programmatic access, the hosted API provides REST endpoints. While this codebase implements the `InferenceManager` class with `method='hf'` and `method='vllm'` backends for local/private server use [README.md:138-138](), integration with the hosted API typically involves standard HTTP requests to the Datalab production endpoints.

**Sources:** [README.md:38-42]()

---

## Licensing and Commercial Usage

### Open-Source Components

The Chandra repository uses a dual-license model:

| Component | License | Terms |
|-----------|---------|-------|
| **Source Code** | Apache 2.0 | Permissive open-source license [README.md:9-9]() |
| **Model Weights** | Modified OpenRAIL-M | Restricted commercial use [README.md:10-10]() |

### Model License Restrictions

The open-source model weights available on HuggingFace (`datalab-to/chandra`) have specific usage restrictions intended to protect the hosted service:

**Permitted Uses:**
- Research and academic purposes.
- Personal and non-commercial use.
- Commercial use by startups with less than $2M in funding or revenue.

**Prohibited Uses:**
- **Competitive Use:** Organizations cannot deploy the open-source model as a competing service to `datalab.to`.
- **Large Enterprise Use:** Large enterprises or well-funded startups require commercial licensing.

### Commercial Licensing

Organizations requiring broader commercial rights should consult the pricing page at `https://www.datalab.to/pricing` [README.md:10-10](). This includes:

- Enterprises above the $2M threshold.
- Organizations deploying OCR services competitively.
- Use cases requiring the enhanced model with proprietary improvements.

**Sources:** [README.md:9-12](), [FULL_BENCHMARKS.md:1-10]()

---

## Decision Framework

### When to Use Hosted API

```mermaid
flowchart TD
    Start["Need OCR Capability"]
    
    TestPhase{"In testing/<br/>evaluation phase?"}
    Scale{"Production scale<br/>> 10K pages/month?"}
    Funding{"Startup with<br/>< $2M funding/revenue?"}
    GPU{"Have GPU<br/>infrastructure?"}
    Competitive{"Building competing<br/>OCR service?"}
    Enhanced{"Need maximum<br/>accuracy?"}
    
    UsePlayground["Use Web Playground<br/>datalab.to/playground"]
    UseHosted["Use Hosted API<br/>Paid Tier"]
    ContactSales["Contact for<br/>Commercial License"]
    UseVLLM["Self-Host with vLLM<br/>Section 8.2"]
    UseHF["Local Development<br/>Section 8.1"]
    
    Start --> TestPhase
    
    TestPhase -->|Yes| UsePlayground
    TestPhase -->|No| Scale
    
    Scale -->|Yes| Competitive
    Scale -->|No| GPU
    
    Competitive -->|Yes| ContactSales
    Competitive -->|No| Funding
    
    Funding -->|Yes| Enhanced
    Funding -->|No| ContactSales
    
    Enhanced -->|Yes| UseHosted
    Enhanced -->|No| GPU
    
    GPU -->|Yes| UseVLLM
    GPU -->|No| UseHF
```

**Sources:** [README.md:38-42](), [README.md:180-182]()

---

## Relationship to Open-Source Codebase

### Integration Architecture

The following diagram illustrates how the `chandra` codebase components relate to the hosted service.

```mermaid
graph TB
    subgraph OpenSource["Open-Source Repository<br/>github.com/datalab-to/chandra"]
        InputMod["chandra.input<br/>PDF/Image Loading"]
        InfMgr["InferenceManager<br/>Backend Selection"]
        OutputMod["chandra.output<br/>Format Generation"]
        HFBackend["HF Backend<br/>Local Inference"]
        VLLMBackend["vLLM Backend<br/>Server Inference"]
    end
    
    subgraph UserApp["User Application"]
        AppCode["Application Logic"]
        HTTPClient["HTTP Client Library"]
    end
    
    subgraph Datalab["Datalab Hosted Service<br/>datalab.to"]
        API["REST API Endpoints"]
        EnhancedInf["Enhanced Inference<br/>Proprietary Model"]
        WebUI["Web Playground"]
    end
    
    AppCode --> InputMod
    InputMod --> InfMgr
    
    InfMgr --> HFBackend
    InfMgr --> VLLMBackend
    
    HFBackend --> OutputMod
    VLLMBackend --> OutputMod
    
    OutputMod --> AppCode
    
    HTTPClient -.->|"External API Call"| API
    API --> EnhancedInf
    EnhancedInf -.->|"JSON Response"| HTTPClient
    
    WebUI --> EnhancedInf
```

**Sources:** [README.md:34-42](), [README.md:130-135](), [README.md:162-167]()

## Summary

The hosted API at [datalab.to](https://www.datalab.to/) provides a managed alternative to self-hosting Chandra:

- **Best for:** Quick testing, maximum accuracy needs, teams without GPU infrastructure.
- **Consider self-hosting when:** Building high-volume internal tools, need on-premises deployment, or have available GPU resources.
- **License compliance:** Review OpenRAIL-M restrictions for commercial use cases [README.md:10-10]().
- **Access:** Free playground for testing, paid tiers for production, commercial licensing for enterprises.

**Sources:** [README.md:38-42](), [README.md:180-182]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides an overview of development resources for contributors and developers extending the Chandra OCR system. It covers the development workflow, build system, entry points, and tools used to maintain code quality.

For detailed information on specific topics, see:
- Project code organization: [Project Structure](#9.1)
- Complete dependency listing: [Dependencies](#9.2)
- Automated testing and publishing: [CI/CD Pipeline](#9.3)
- Local development setup: [Development Environment](#9.4)

For deployment-related information, see [Deployment](#8).

**Sources:** [pyproject.toml:1-60]()

---

## Development Workflow

The Chandra project follows a standard Python development workflow with modern tooling. The project uses `uv` for fast dependency resolution and `pyproject.toml` for centralized configuration.

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Python 3.10+"]
    B --> C["Install uv<br/>(pip install uv)"]
    C --> D["Install Dependencies<br/>(uv sync)"]
    D --> E["Configure Environment<br/>(create local.env)"]
    E --> F["Development Ready"]
    
    F --> G["Make Changes"]
    G --> H["Run Tests<br/>(pytest)"]
    H --> I{"Tests Pass?"}
    I -->|No| G
    I -->|Yes| J["Run Pre-commit<br/>(format, lint)"]
    J --> K{"Quality Pass?"}
    K -->|No| G
    K -->|Yes| L["Commit Changes"]
    L --> M["Push to Repository"]
    
    M --> N["GitHub Actions<br/>CI Pipeline"]
    N --> O["Automated Tests"]
    N --> P["Package Publishing<br/>(on release)"]
```

**Sources:** [pyproject.toml:6-59](), [uv.lock:1-13]()

---

## Build and Package System

Chandra uses a modern Python packaging setup defined entirely in `pyproject.toml`. The build system uses `setuptools` as the backend, with all configuration consolidated in the single project file.

### Package Configuration Structure

```mermaid
graph TB
    subgraph "pyproject.toml Structure"
        Root["[project]<br/>Metadata & Dependencies"]
        Build["[build-system]<br/>setuptools backend"]
        Scripts["[project.scripts]<br/>Entry points"]
        Packages["[tool.setuptools.packages.find]<br/>Package discovery"]
        DevDeps["[dependency-groups]<br/>dev dependencies"]
        OptDeps["[project.optional-dependencies]<br/>extras (hf, app, all)"]
    end
    
    Root --> Meta["name: chandra-ocr<br/>version: 0.2.0<br/>requires-python: >=3.10"]
    Root --> License["license: Apache-2.0"]
    Root --> Deps["11 core dependencies"]
    
    Scripts --> CLI["chandra → cli:main"]
    Scripts --> WebApp["chandra_app → run_app:main"]
    Scripts --> Screenshot["chandra_screenshot → screenshot_app:main"]
    Scripts --> VLLM["chandra_vllm → vllm:main"]
    
    DevDeps --> PreCommit["pre-commit>=4.3.0"]
    DevDeps --> Pytest["pytest>=8.4.2"]
    DevDeps --> Flask["flask>=3.0.0"]
    
    OptDeps --> HFGroup["hf: torch, transformers, accelerate"]
    OptDeps --> AppGroup["app: streamlit"]
    
    Packages --> Include["include: chandra*"]
```

**Sources:** [pyproject.toml:1-60]()

---

## Entry Points

The project defines four console script entry points that provide different interfaces to the Chandra system. These are automatically installed as command-line executables when the package is installed.

| Entry Point | Command | Source Module | Purpose |
|------------|---------|---------------|---------|
| **CLI** | `chandra` | `chandra.scripts.cli:main` | Batch document processing from command line |
| **Web App** | `chandra_app` | `chandra.scripts.run_app:main` | Streamlit web interface launcher |
| **Screenshot Tool** | `chandra_screenshot` | `chandra.scripts.screenshot_app:main` | OCR visualization with layout overlays |
| **vLLM Server** | `chandra_vllm` | `chandra.scripts.vllm:main` | Docker-based vLLM server launcher |

### Entry Point Architecture

```mermaid
graph LR
    subgraph "Package Installation"
        PyProject["pyproject.toml<br/>[project.scripts]"]
    end
    
    subgraph "Installed Commands"
        ChandraCLI["chandra command"]
        ChandraApp["chandra_app command"]
        ChandraScreenshot["chandra_screenshot command"]
        ChandraVLLM["chandra_vllm command"]
    end
    
    subgraph "Code Modules"
        CLIModule["chandra/scripts/cli.py<br/>main() function"]
        AppModule["chandra/scripts/run_app.py<br/>main() function"]
        ScreenshotModule["chandra/scripts/screenshot_app.py<br/>main() function"]
        VLLMModule["chandra/scripts/vllm.py<br/>main() function"]
    end
    
    PyProject -->|defines| ChandraCLI
    PyProject -->|defines| ChandraApp
    PyProject -->|defines| ChandraScreenshot
    PyProject -->|defines| ChandraVLLM
    
    ChandraCLI -->|executes| CLIModule
    ChandraApp -->|executes| AppModule
    ChandraScreenshot -->|executes| ScreenshotModule
    ChandraVLLM -->|executes| VLLMModule
```

**Sources:** [pyproject.toml:44-48]()

---

## Dependency Categories

Chandra's dependencies are grouped by functionality. Core dependencies are required for all modes, while extras enable specific features like local HuggingFace inference or the Streamlit app.

### Runtime Dependencies

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Deep Learning (hf extra)** | `torch>=2.8.0`, `transformers>=5.2.0`, `accelerate>=1.11.0` | Local ML inference with Qwen3-VL |
| **Document Processing** | `pypdfium2>=4.30.0`, `pillow>=10.2.0`, `filetype>=1.2.0` | PDF rendering and image handling |
| **Output Transformation** | `beautifulsoup4>=4.14.2`, `markdownify==1.1.0` | HTML parsing and Markdown conversion |
| **Web Frameworks (app extra)** | `streamlit>=1.50.0` | Interactive web interface |
| **Configuration** | `pydantic>=2.12.0`, `pydantic-settings>=2.11.0`, `python-dotenv>=1.1.1` | Settings management and validation |
| **API Client** | `openai>=2.2.0` | vLLM server communication |
| **CLI** | `click>=8.0.0` | Command-line interface framework |

### Development Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `pre-commit` | `>=4.3.0` | Git hooks for automated quality checks |
| `pytest` | `>=8.4.2` | Unit and integration testing |
| `flask` | `>=3.0.0` | Backend for the screenshot tool |

**Sources:** [pyproject.toml:12-38, 53-59]()

---

## Dependency Management with uv

The project uses `uv` for fast, reliable dependency resolution. The `uv.lock` file pins exact versions of all transitive dependencies for reproducible builds across different Python versions and platforms.

```mermaid
graph TD
    PyProject["pyproject.toml<br/>Declares dependencies"] --> UV["uv sync"]
    UV --> Lock["uv.lock<br/>Locked versions"]
    Lock --> Install["Install exact versions"]
    
    Dev["Development Mode"] --> UVSync["uv sync --group dev"]
    UVSync --> DevInstall["Install with dev dependencies"]
    
    Prod["Production Mode"] --> UVSyncProd["uv sync --no-dev"]
    UVSyncProd --> ProdInstall["Install runtime only"]
```

**Sources:** [pyproject.toml:53-59](), [uv.lock:1-13]()

---

## Code Quality Tools

The project uses `pre-commit` to enforce code quality standards before commits are accepted. This ensures consistent formatting and catches common issues early in the development process.

### Pre-commit Workflow

```mermaid
graph LR
    A["git commit"] --> B["pre-commit hooks trigger"]
    B --> C["Code Formatting"]
    B --> D["Linting Checks"]
    B --> E["Type Checking"]
    
    C --> F{"All Pass?"}
    D --> F
    E --> F
    
    F -->|Yes| G["Commit Accepted"]
    F -->|No| H["Commit Rejected<br/>Fix Issues"]
    H --> A
```

**Sources:** [pyproject.toml:57]()

---

## Package Discovery

The build system automatically discovers packages using the `[tool.setuptools.packages.find]` configuration. This includes all packages matching the `chandra*` pattern.

```mermaid
graph TD
    Config["[tool.setuptools.packages.find]<br/>include = ['chandra*']"] --> Discover["Package Discovery"]
    
    Discover --> Main["chandra/<br/>Main package"]
    Discover --> Model["chandra/model/<br/>Inference backends"]
    Discover --> Scripts["chandra/scripts/<br/>Entry points"]
    
    Main --> Core["Core modules:<br/>input.py, output.py<br/>settings.py, prompts.py"]
    Model --> Backends["hf.py, vllm.py<br/>schema.py, util.py"]
    Scripts --> Entrypoints["cli.py, run_app.py<br/>screenshot_app.py, vllm.py"]
```

**Sources:** [pyproject.toml:50-51]()

---

## Getting Started as a Developer

To begin developing Chandra, follow these steps:

1. **Install Python 3.10 or later** - Required for all dependencies.
2. **Install uv** - Fast dependency management: `pip install uv`.
3. **Clone the repository** - From https://github.com/datalab-to/chandra.
4. **Install dependencies** - Run `uv sync --group dev` to install all dependencies including development tools and extras.
5. **Configure environment** - Create a `local.env` file with required settings (see [Configuration](#2.3)).
6. **Install pre-commit hooks** - Run `pre-commit install` to set up automatic quality checks.
7. **Run tests** - Execute `pytest` to verify the setup.

### Verification Commands

```bash
# Verify installation
chandra --help

# Run tests
pytest

# Check code quality
pre-commit run --all-files
```

For detailed setup instructions, see [Development Environment](#9.4).

**Sources:** [pyproject.toml:1-60]()

---

## Build and Release Process

The package is built using setuptools and follows semantic versioning. The version is defined in `pyproject.toml` and must be manually incremented for releases.

### Version Management

Current version: `0.2.0` (as defined in [pyproject.toml:3]())

### Build Commands

```bash
# Build distribution packages
uv build

# This creates:
# - dist/chandra_ocr-0.2.0-py3-none-any.whl (wheel)
# - dist/chandra-ocr-0.2.0.tar.gz (source)
```

For information on automated publishing through GitHub Actions, see [CI/CD Pipeline](#9.3).

**Sources:** [pyproject.toml:1-4, 40-42]()

---

## Project Metadata

The project includes metadata for package registries and documentation:

| Field | Value |
|-------|-------|
| **Package Name** | `chandra-ocr` |
| **Version** | `0.2.0` |
| **Python Requirement** | `>=3.10` |
| **License** | Apache-2.0 |
| **Author** | Datalab (hi@datalab.to) |
| **Keywords** | ocr, pdf, markdown, layout |

**Sources:** [pyproject.toml:1-11]()

---

## Next Steps

For more detailed information on specific development topics:

- **Code organization**: See [Project Structure](#9.1) for package layout and module purposes.
- **Dependency details**: See [Dependencies](#9.2) for complete dependency documentation.
- **CI/CD**: See [CI/CD Pipeline](#9.3) for GitHub Actions workflows.
- **Environment setup**: See [Development Environment](#9.4) for detailed setup instructions.

For deployment guidance, see [Deployment](#8).

**Sources:** [pyproject.toml:1-60]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [chandra/__init__.py](chandra/__init__.py)
- [chandra/util.py](chandra/util.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the Chandra OCR codebase organization, describing the directory layout, package structure, and the purpose of each module. Chandra is designed as a modular system that separates document ingestion, LLM-based inference, and structured output generation.

## Repository Layout

The Chandra repository follows a standard Python package structure with the main code organized under the `chandra` package and supporting files at the repository root. It uses `uv` for dependency management and `setuptools` as the build backend [pyproject.toml:40-42]().

```mermaid
graph TD
    Root["Repository Root"]
    
    Root --> ChandraPackage["chandra/<br/>(Main Package)"]
    Root --> PyProject["pyproject.toml<br/>(Project Definition)"]
    Root --> PythonVersion[".python-version<br/>(Python 3.12)"]
    Root --> README["README.md<br/>(Documentation)"]
    
    ChandraPackage --> Model["model/<br/>(Inference Backends)"]
    ChandraPackage --> Scripts["scripts/<br/>(Entry Points)"]
    ChandraPackage --> CoreModules["Core Modules:<br/>input.py, output.py,<br/>prompts.py, settings.py, util.py"]
    
    Model --> HF["hf.py<br/>(HuggingFace Backend)"]
    Model --> VLLM["vllm.py<br/>(vLLM Backend)"]
    Model --> Schema["schema.py<br/>(Data Structures)"]
    Model --> ModelUtil["util.py<br/>(Model-specific Utils)"]
    Model --> Init["__init__.py<br/>(InferenceManager)"]
    
    Scripts --> CLI["cli.py<br/>(chandra command)"]
    Scripts --> RunApp["run_app.py<br/>(chandra_app command)"]
    Scripts --> Screenshot["screenshot_app.py<br/>(chandra_screenshot command)"]
    Scripts --> VLLMScript["vllm.py<br/>(chandra_vllm command)"]
```

**High-Level Directory Structure**

| Path | Purpose |
|------|---------|
| `chandra/` | Main Python package containing all core functionality |
| `chandra/model/` | Inference backend implementations (HF/vLLM) and data schemas |
| `chandra/scripts/` | Command-line entry points and web applications [pyproject.toml:44-48]() |
| `pyproject.toml` | Project metadata, dependencies, and entry point mapping [pyproject.toml:1-60]() |
| `.python-version` | Specifies Python 3.12 compatibility [.python-version:1]() |

**Sources:** [pyproject.toml:1-60](), [.python-version:1](), [chandra/__init__.py:1]()

## Package Organization

The `chandra` package is organized into a hierarchical structure with clear separation between inference backends, user interfaces, and core processing logic.

```mermaid
graph LR
    subgraph "chandra Package"
        Init["__init__.py"]
        
        subgraph "Core Modules"
            Input["input.py<br/>File Loading"]
            Output["output.py<br/>Format Conversion"]
            Prompts["prompts.py<br/>Prompt Templates"]
            Settings["settings.py<br/>Configuration"]
            Util["util.py<br/>Layout Drawing"]
        end
        
        subgraph "model/ Subpackage"
            ModelInit["__init__.py<br/>InferenceManager"]
            HFBackend["hf.py<br/>Local Inference"]
            VLLMBackend["vllm.py<br/>Remote Inference"]
            SchemaModule["schema.py<br/>BatchInputItem<br/>BatchOutputItem"]
            ModelUtilModule["util.py<br/>scale_to_fit()"]
        end
        
        subgraph "scripts/ Subpackage"
            CLIScript["cli.py<br/>chandra CLI"]
            AppScript["run_app.py<br/>chandra_app"]
            ScreenshotScript["screenshot_app.py<br/>chandra_screenshot"]
            VLLMScriptModule["vllm.py<br/>chandra_vllm"]
        end
    end
```

**Package Structure**
The package uses the following organizational pattern defined in [pyproject.toml:50-51]():
- **Package discovery**: Includes all packages matching `chandra*`.
- **Namespace**: Single top-level `chandra` package.
- **Subpackages**: `chandra.model` and `chandra.scripts`.

**Sources:** [pyproject.toml:50-51](), [chandra/util.py:1-17]()

## Core Modules

The top-level `chandra` package contains core modules that handle fundamental processing operations.

### Output and Utility Modules
- **`chandra/output.py`**: Contains logic for parsing raw model outputs into structured formats (Markdown, HTML, JSON). It defines the `LayoutBlock` structure used for visual representation [chandra/util.py:4]().
- **`chandra/util.py`**: Provides visualization utilities. Specifically, the `draw_layout` function takes a PIL image and a list of `LayoutBlock` objects to render red bounding boxes and blue labels for debugging [chandra/util.py:7-17]().

### Configuration and Settings
The system uses `pydantic-settings` for centralized configuration [pyproject.toml:20](). This allows for environment-variable driven setup of model checkpoints, API bases, and image processing parameters.

**Sources:** [chandra/util.py:4-17](), [pyproject.toml:20]()

## Model Subpackage (`chandra/model/`)

The `chandra/model/` subpackage contains the inference system implementation, supporting both local execution and remote API calls.

### Inference Backends
- **HuggingFace (`hf.py`)**: Implements local inference using `transformers` and `torch` [pyproject.toml:27-31]().
- **vLLM (`vllm.py`)**: Implements remote inference via an OpenAI-compatible API using the `openai` client [pyproject.toml:17]().
- **InferenceManager (`__init__.py`)**: Orchestrates the selection between these backends.

### Data Schemas (`schema.py`)
Defines the standard data contracts for the pipeline:
- `BatchInputItem`: Wraps images and prompts for the model.
- `BatchOutputItem`: Contains the generated Markdown, HTML, and layout data.

**Sources:** [pyproject.toml:17-31](), [chandra/util.py:4]()

## Scripts Subpackage (`chandra/scripts/`)

The `chandra/scripts/` subpackage contains all command-line entry points defined in the project configuration.

### Entry Point Mapping

```mermaid
graph LR
    subgraph "pyproject.toml [project.scripts]"
        ChandraScript["chandra =<br/>chandra.scripts.cli:main"]
        AppScript["chandra_app =<br/>chandra.scripts.run_app:main"]
        ScreenshotScript["chandra_screenshot =<br/>chandra.scripts.screenshot_app:main"]
        VLLMScript["chandra_vllm =<br/>chandra.scripts.vllm:main"]
    end
    
    subgraph "Executable Commands"
        ChandraCmd["chandra<br/>(General OCR CLI)"]
        AppCmd["chandra_app<br/>(Streamlit Web App)"]
        ScreenshotCmd["chandra_screenshot<br/>(Layout Debugger)"]
        VLLMCmd["chandra_vllm<br/>(vLLM Launcher)"]
    end
    
    ChandraScript --> ChandraCmd
    AppScript --> AppCmd
    ScreenshotScript --> ScreenshotCmd
    VLLMScript --> VLLMCmd
```

- **`cli.py`**: The primary interface for batch processing documents [pyproject.toml:45]().
- **`run_app.py`**: Launches the Streamlit-based web interface for interactive OCR [pyproject.toml:34, 46]().
- **`screenshot_app.py`**: A Flask-based tool for visual debugging of layout blocks [pyproject.toml:47, 56]().
- **`vllm.py`**: A script to manage the lifecycle of a vLLM inference server [pyproject.toml:48]().

**Sources:** [pyproject.toml:33-35, 44-48, 56]()

## Dependency Groups

The project defines several optional dependency groups in [pyproject.toml:26-38]() to keep the core installation lightweight:

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `hf` | Local HuggingFace inference | `torch`, `transformers`, `accelerate` |
| `app` | Web interface | `streamlit` |
| `all` | Full installation | Includes `hf` and `app` |
| `dev` | Development and testing | `pytest`, `flask`, `pre-commit` |

**Sources:** [pyproject.toml:26-38, 53-59]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/datalab-logo.png](assets/datalab-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents Chandra's dependency management system, including the dependency manager tool (`uv`), the project's runtime and development dependencies, version constraints, and the relationship between dependencies and system components. Chandra utilizes optional dependency groups to separate core OCR logic from heavy model weights (HuggingFace) and interactive UI components (Streamlit).

---

## Dependency Management with uv

Chandra uses `uv` as its dependency manager, a fast Python package installer and resolver written in Rust. The dependency management system consists of three key files:

| File | Purpose |
|------|---------|
| `pyproject.toml` | Defines project metadata, direct dependencies, optional extras, and development groups [pyproject.toml:1-60](). |
| `uv.lock` | Contains pinned dependency versions with integrity hashes for reproducibility across platforms [uv.lock:1-13](). |
| `local.env` | Environment-specific configuration (not tracked in git). |

**Dependency Resolution Workflow**

```mermaid
graph TB
    PyProject["pyproject.toml<br/>(Direct & Optional Deps)"]
    UVLock["uv.lock<br/>(Resolved Dependency Tree)"]
    Install["uv sync --all-extras<br/>(Installation)"]
    VEnv[".venv<br/>(Virtual Environment)"]
    Runtime["Runtime Execution"]
    
    PyProject -->|"uv lock"| UVLock
    UVLock -->|"uv sync"| Install
    Install --> VEnv
    VEnv --> Runtime
    
    PyProject -->|"defines constraints"| Install
    
    Note1["Reproducible builds via<br/>locked transitive deps"]
    Note2["Cross-platform hashes<br/>for integrity verification"]
    
    UVLock -.-> Note1
    UVLock -.-> Note2
```

The `uv.lock` file ensures reproducible builds across environments by locking both direct and transitive dependencies with cryptographic hashes. It includes resolution markers for different Python versions and platforms (macOS, Linux aarch64, etc.) [uv.lock:3-13]().

**Sources:** [pyproject.toml:1-60](), [uv.lock:1-32]()

---

## Runtime Dependencies

Chandra's dependencies are structured into a "Core" set required for all operations and "Optional" groups for specific backends or interfaces.

### Dependency Categories

```mermaid
graph LR
    subgraph CoreDeps["Core Dependencies (Always Installed)"]
        BS4["beautifulsoup4>=4.14.2"]
        Click["click>=8.0.0"]
        FT["filetype>=1.2.0"]
        MD["markdownify==1.1.0"]
        OAI["openai>=2.2.0"]
        PIL["pillow>=10.2.0"]
        PYD["pydantic>=2.12.0"]
        PYDS["pydantic-settings>=2.11.0"]
        PDF["pypdfium2>=4.30.0"]
        DOT["python-dotenv>=1.1.1"]
    end
    
    subgraph HFGroup["Optional: [hf]"]
        Torch["torch>=2.8.0"]
        TV["torchvision>=0.23.0"]
        Trans["transformers>=5.2.0"]
        Acc["accelerate>=1.11.0"]
    end
    
    subgraph AppGroup["Optional: [app]"]
        ST["streamlit>=1.50.0"]
    end

    CoreDeps --> HFGroup
    CoreDeps --> AppGroup
```

**Sources:** [pyproject.toml:12-38]()

### Dependency Groups Table

| Group | Dependency | Version | Purpose |
|-------|------------|---------|---------|
| **Core** | `beautifulsoup4` | >=4.14.2 | HTML parsing and cleaning [pyproject.toml:13]() |
| **Core** | `markdownify` | ==1.1.0 | HTML to Markdown conversion (pinned for consistency) [pyproject.toml:16]() |
| **Core** | `openai` | >=2.2.0 | Client for vLLM remote inference [pyproject.toml:17]() |
| **Core** | `pypdfium2` | >=4.30.0 | PDF rendering and page extraction [pyproject.toml:21]() |
| **Core** | `pydantic-settings` | >=2.11.0 | Environment-based configuration management [pyproject.toml:20]() |
| **hf** | `torch` | >=2.8.0 | Local tensor operations and GPU acceleration [pyproject.toml:28]() |
| **hf** | `transformers` | >=5.2.0 | HuggingFace model loading for Qwen3-VL [pyproject.toml:30]() |
| **app** | `streamlit` | >=1.50.0 | Interactive web interface [pyproject.toml:34]() |

**Sources:** [pyproject.toml:12-38]()

---

## Development Dependencies

Development dependencies are managed in a dedicated `[dependency-groups]` section. These are used for testing, linting, and local debugging tools.

```mermaid
graph TB
    subgraph DevDeps["dependency-groups.dev"]
        AllExtras["chandra-ocr[all]"]
        Flask["flask>=3.0.0"]
        PreCommit["pre-commit>=4.3.0"]
        Pytest["pytest>=8.4.2"]
    end

    DevDeps -->|"Used by"| IntegrationTests["tests/"]
    DevDeps -->|"Used by"| ScreenshotTool["chandra.scripts.screenshot_app"]
    DevDeps -->|"Used by"| CI["GitHub Actions"]
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| `chandra-ocr[all]` | - | Includes both `hf` and `app` extras for full dev capability [pyproject.toml:55]() |
| `flask` | >=3.0.0 | Powers the visual debugging screenshot tool [pyproject.toml:56]() |
| `pre-commit` | >=4.3.0 | Manages git hooks for code quality [pyproject.toml:57]() |
| `pytest` | >=8.4.2 | Test runner for the suite in `tests/` [pyproject.toml:58]() |

**Sources:** [pyproject.toml:53-60]()

---

## Dependency-to-Component Mapping

This diagram associates system components (scripts and modules) with their required libraries.

```mermaid
graph TD
    subgraph Scripts["chandra.scripts"]
        CLI["cli.py"]
        RunApp["run_app.py"]
        Screenshot["screenshot_app.py"]
        VLLMLaunch["vllm.py"]
    end

    subgraph CoreLib["chandra Core"]
        Input["chandra.input"]
        Output["chandra.output"]
        Inference["chandra.model"]
    end

    CLI -->|"uses"| Click["click"]
    RunApp -->|"uses"| Streamlit["streamlit"]
    Screenshot -->|"uses"| Flask["flask"]
    
    Input -->|"uses"| PyPDFium["pypdfium2"]
    Input -->|"uses"| Pillow["pillow"]
    
    Output -->|"uses"| BS4["beautifulsoup4"]
    Output -->|"uses"| MDify["markdownify"]
    
    Inference -->|"hf extra"| Torch["torch/transformers"]
    Inference -->|"core"| OpenAI["openai (vLLM client)"]
```

**Sources:** [pyproject.toml:12-48](), [pyproject.toml:53-60]()

---

## Build System and Entry Points

Chandra uses `setuptools` as the build backend [pyproject.toml:40-42](). It defines four primary entry points for the CLI and various application modes.

### Console Script Entry Points

| Command | Entry Point | Description |
|---------|-------------|-------------|
| `chandra` | `chandra.scripts.cli:main` | Main CLI for document processing [pyproject.toml:45]() |
| `chandra_app` | `chandra.scripts.run_app:main` | Streamlit-based web interface [pyproject.toml:46]() |
| `chandra_screenshot` | `chandra.scripts.screenshot_app:main` | Flask-based screenshot/debug tool [pyproject.toml:47]() |
| `chandra_vllm` | `chandra.scripts.vllm:main` | Script to launch/manage vLLM server [pyproject.toml:48]() |

**Sources:** [pyproject.toml:44-48]()

---

## Installation Workflow with uv

Developers should use `uv` to manage the environment to ensure the `uv.lock` file is respected.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant UV as uv CLI
    participant Lock as uv.lock
    participant PyPI as PyPI / Cache
    participant VEnv as .venv

    Dev->>UV: uv sync --all-extras
    UV->>Lock: Read resolution-markers & hashes
    UV->>PyPI: Fetch compatible wheels
    PyPI-->>UV: Downloaded packages
    UV->>VEnv: Link/Install dependencies
    VEnv-->>Dev: Ready (chandra, chandra_app, etc.)
```

**Common Installation Commands:**

```bash
# Basic installation (vLLM client only)
uv sync

# Installation for local model inference
uv sync --extra hf

# Installation for development (includes tests and UI tools)
uv sync --group dev
```

**Sources:** [pyproject.toml:26-38](), [pyproject.toml:53-60](), [uv.lock:1-13]()

---

## Special Dependency Considerations

### Strict Versioning
*   **`markdownify==1.1.0`**: This is strictly pinned to prevent variations in Markdown output structure, which is critical for downstream parsing logic [pyproject.toml:16]().
*   **`python >= 3.10`**: Required for modern type hinting and async support used in the inference pipeline [pyproject.toml:6]().

### Transitive Dependencies
The `uv.lock` file contains deep resolution details. For example, `accelerate` (v1.11.0) brings in `huggingface-hub`, `safetensors`, and platform-specific versions of `numpy` (v2.2.6 for Python <3.11, v2.3.3 for >=3.11) [uv.lock:15-32](). This level of detail ensures that environment drift is minimized across the development team.

**Sources:** [pyproject.toml:6, 16](), [uv.lock:15-32]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) system for the Chandra OCR project. It describes the automated workflows for testing, building, and publishing the package, and maps these processes to specific code and configuration files. For local development setup, see page [9.4](). For dependency management, see page [9.2]().

## CI/CD System Overview

Chandra uses GitHub Actions for CI/CD. The pipeline is composed of two main workflows:

| Workflow            | Trigger                | Purpose                                 | Runner            |
|---------------------|------------------------|-----------------------------------------|-------------------|
| Integration Tests   | Every push             | Run integration tests on GPU hardware   | `t4_gpu` (custom) |
| PyPI Publishing     | Version tag (`v*.*.*`) | Build and publish to PyPI               | `ubuntu-latest`   |

The pipeline uses the `uv` tool for dependency management, building, and publishing.

### CI/CD Workflow and Code Mapping

```mermaid
%% Diagram: CI/CD Workflow Triggers and Code Entities
graph TB
    "GitHubPush"["Push to any branch"]
    "GitHubTag"["Push tag v*.*.*"]
    "IntegrationYML"[[".github/workflows/integration.yml"]]
    "PublishYML"[[".github/workflows/publish.yml"]]
    "t4_gpu"["t4_gpu runner"]
    "ubuntu_latest"["ubuntu-latest runner"]
    "pyproject"["pyproject.toml"]
    "tests_integration"["tests/integration/"]
    "uv"["uv CLI"]
    "PyPI"["PyPI Registry"]

    "GitHubPush" --> "IntegrationYML"
    "IntegrationYML" --> "t4_gpu"
    "t4_gpu" --> "tests_integration"
    "GitHubTag" --> "PublishYML"
    "PublishYML" --> "ubuntu_latest"
    "ubuntu_latest" --> "pyproject"
    "ubuntu_latest" --> "uv"
    "uv" --> "PyPI"
```

**Sources:** [.github/workflows/integration.yml:1-30](), [.github/workflows/publish.yml:1-43]()

## Integration Testing Workflow

The integration workflow validates all code changes by running integration tests on a GPU-enabled runner. This ensures that both the HuggingFace and vLLM inference backends are tested in a realistic environment.

### Integration Workflow Steps and Code Mapping

```mermaid
%% Diagram: Integration Workflow Steps and Code Entities
flowchart TD
    "onPush"["on: push"]
    "integrationYML"[[".github/workflows/integration.yml"]]
    "t4_gpu"["runs-on: t4_gpu"]
    "checkout"["actions/checkout@v3"]
    "aptInstall"["Install apt packages"]
    "setupPython"["actions/setup-python@v4 (3.12)"]
    "setupUV"["astral-sh/setup-uv@v7"]
    "uvSync"["uv sync --group dev"]
    "pytest"["uv run pytest tests/integration"]

    "onPush" --> "integrationYML"
    "integrationYML" --> "t4_gpu"
    "t4_gpu" --> "checkout"
    "checkout" --> "aptInstall"
    "aptInstall" --> "setupPython"
    "setupPython" --> "setupUV"
    "setupUV" --> "uvSync"
    "uvSync" --> "pytest"
```

**Sources:** [.github/workflows/integration.yml:1-30]()

#### System Dependencies

The following system libraries are installed to support PDF and image processing:

| Package                | Purpose                        |
|------------------------|--------------------------------|
| `libpango-1.0-0`       | Text layout/rendering          |
| `libharfbuzz0b`        | OpenType text shaping          |
| `libpangoft2-1.0-0`    | Pango FreeType integration     |
| `libgdk-pixbuf2.0-0`   | Image loading                  |
| `libcairo2`            | 2D graphics rendering          |
| `libffi-dev`           | Foreign function interface     |
| `shared-mime-info`     | MIME type detection            |

These are installed via `apt-get` at [.github/workflows/integration.yml:10-13]().

#### Python and Dependency Setup

- Python 3.12 is installed using `actions/setup-python@v4` [.github/workflows/integration.yml:14-17]().
- The `uv` tool is installed for dependency management using `astral-sh/setup-uv@v7` [.github/workflows/integration.yml:18-19]().
- All dependencies (including the `dev` group) are installed with `uv sync --group dev` [.github/workflows/integration.yml:20-22]().
- Tests are run with `uv run pytest tests/integration` [.github/workflows/integration.yml:23-29]().

#### Test Environment Variables

| Variable      | Purpose                                               |
|---------------|------------------------------------------------------|
| `HF_TOKEN`    | Authenticates with Hugging Face Hub for model access |
| `PYTHONPATH`  | Sets root directory for Python imports               |
| `TORCH_ATTN`  | Forces PyTorch to use Scaled Dot Product Attention   |

These are set at [.github/workflows/integration.yml:24-28](). The `HF_TOKEN` must be configured as a GitHub secret.

**Sources:** [.github/workflows/integration.yml:1-30]()

## PyPI Publishing Workflow

The publishing workflow builds and uploads the package to PyPI when a version tag is pushed. This workflow is defined in [.github/workflows/publish.yml:1-43]().

### Publishing Workflow Steps and Code Mapping

```mermaid
%% Diagram: Publishing Workflow Steps and Code Entities
flowchart TD
    "onTag"["on: push tag v*.*.*"]
    "publishYML"[[".github/workflows/publish.yml"]]
    "ubuntu_latest"["runs-on: ubuntu-latest"]
    "checkout"["actions/checkout@v3"]
    "setupUV"["astral-sh/setup-uv@v7"]
    "setupPython"["actions/setup-python@v4 (3.12)"]
    "verifyVersion"["Extract and verify version"]
    "uvBuild"["uv build"]
    "uvPublish"["uv publish --token $PYPI_TOKEN"]
    "PyPI"["PyPI Registry"]

    "onTag" --> "publishYML"
    "publishYML" --> "ubuntu_latest"
    "ubuntu_latest" --> "checkout"
    "checkout" --> "setupUV"
    "setupUV" --> "setupPython"
    "setupPython" --> "verifyVersion"
    "verifyVersion" --> "uvBuild"
    "uvBuild" --> "uvPublish"
    "uvPublish" --> "PyPI"
```

**Sources:** [.github/workflows/publish.yml:1-43]()

#### Workflow Trigger

The workflow is triggered only by tags matching the pattern `v*.*.*` [.github/workflows/publish.yml:2-5]().

#### Version Consistency Check

Before building, the workflow verifies that the pushed tag matches the version in `pyproject.toml`:

- Extracts tag version from `GITHUB_REF` [.github/workflows/publish.yml:21]().
- Reads version from `pyproject.toml` using `tomllib` via a Python one-liner [.github/workflows/publish.yml:25]().
- Compares the two; fails if they do not match [.github/workflows/publish.yml:29-32]().

This logic is implemented at [.github/workflows/publish.yml:17-35]().

#### Build and Publish

- `uv build` generates wheel and source distributions [.github/workflows/publish.yml:36-38]().
- `uv publish --token "$PYPI_TOKEN"` uploads the artifacts to PyPI using the secret token [.github/workflows/publish.yml:39-43]().

**Sources:** [.github/workflows/publish.yml:1-43]()

## Required GitHub Secrets

The CI/CD workflows require the following GitHub repository secrets:

| Secret        | Used By             | Purpose                                      | Reference Location                |
|---------------|---------------------|----------------------------------------------|-----------------------------------|
| `HF_TOKEN`    | Integration         | Download model weights from Hugging Face Hub | [.github/workflows/integration.yml:25]() |
| `PYPI_TOKEN`  | Publishing          | Authenticate uploads to PyPI                 | [.github/workflows/publish.yml:41]()     |

**Sources:** [.github/workflows/integration.yml:25](), [.github/workflows/publish.yml:41]()

## Workflow Triggers

| Workflow            | Trigger Pattern         | Reference Location                |
|---------------------|------------------------|-----------------------------------|
| Integration Tests   | `on: [push]`           | [.github/workflows/integration.yml:3]() |
| PyPI Publishing     | `on: push: tags: v*.*.*` | [.github/workflows/publish.yml:2-5]()   |

**Sources:** [.github/workflows/integration.yml:3](), [.github/workflows/publish.yml:2-5]()

## Release Process

The recommended release workflow is as follows:

```mermaid
%% Diagram: Release Process Steps and Code Entities
flowchart TD
    "UpdateVersion"["Update version in pyproject.toml"]
    "CommitPush"["Commit and push to main"]
    "IntegrationTests"["Integration tests run"]
    "TagRelease"["Create and push tag vX.Y.Z"]
    "VersionCheck"["Version verification"]
    "Build"["uv build"]
    "Publish"["uv publish"]
    "PyPIAvailable"["Available on PyPI"]

    "UpdateVersion" --> "CommitPush"
    "CommitPush" --> "IntegrationTests"
    "IntegrationTests" --> "TagRelease"
    "TagRelease" --> "VersionCheck"
    "VersionCheck" --> "Build"
    "Build" --> "Publish"
    "Publish" --> "PyPIAvailable"
```

**Step-by-step:**
1. Update the `version` field in `pyproject.toml`.
2. Commit and push to the main branch (triggers integration tests via [.github/workflows/integration.yml:3]()).
3. After tests pass, create and push a tag matching the version (e.g., `v0.1.9`).
4. The publishing workflow verifies the version, builds, and publishes to PyPI [.github/workflows/publish.yml:17-43]().

**Sources:** [.github/workflows/integration.yml:1-30](), [.github/workflows/publish.yml:1-43]()

## Monitoring and Troubleshooting

### Viewing Workflow Runs

Workflow execution status can be monitored at the repository's "Actions" tab. Each workflow run shows:
- Triggered commit or tag.
- Runner type used (`t4_gpu` or `ubuntu-latest`).
- Step-by-step execution logs.

### Integration Test Environment Variables

The integration tests run with specific environment configuration [.github/workflows/integration.yml:24-28]():

```yaml
env:
  HF_TOKEN: ${{ secrets.HF_TOKEN }}
  PYTHONPATH: .
  TORCH_ATTN: "sdpa"
```

- `TORCH_ATTN: "sdpa"` forces PyTorch to use Scaled Dot Product Attention, which is optimized for GPU performance.
- `PYTHONPATH: .` ensures the package modules are importable during the `pytest` run [.github/workflows/integration.yml:26-29]().

**Sources:** [.github/workflows/integration.yml:24-28]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [chandra/model/hf.py](chandra/model/hf.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_image_inference.py](tests/integration/test_image_inference.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide for setting up a development environment for the Chandra OCR system. It covers Python version requirements, virtual environment configuration, dependency installation, testing frameworks, and code quality tools needed for active development. It specifically details the integration test patterns used to validate the inference pipeline and the pre-commit hooks used to maintain code standards.

---

## Python Version Requirements

Chandra requires **Python 3.12**.

### Verifying Python Version

```bash
python --version
# Should output: Python 3.12.x
```

---

## Virtual Environment Setup

The project uses virtual environments to isolate dependencies.

### Creating a Virtual Environment

**Using uv (recommended for faster installation):**
```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

**Using venv (standard library):**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

---

## Dependency Management

The project uses `uv` for dependency management. Dependencies are categorized into core, application, and development groups.

### Installing Development Dependencies

To set up a full development environment including testing tools and linting hooks:

```bash
uv pip install -e ".[dev,hf,app]"
```

The `-e` flag installs the package in editable mode, allowing changes to `chandra/` source files to take effect immediately without reinstallation.

### Pre-commit Hooks

Chandra uses `pre-commit` to enforce code quality before every commit. The configuration in [.pre-commit-config.yaml:1-10]() utilizes `ruff` for both linting and formatting.

**Initialize pre-commit:**
```bash
pre-commit install
```

**Manual execution:**
```bash
pre-commit run --all-files
```

| Hook ID | Tool | Action | Source |
| :--- | :--- | :--- | :--- |
| `ruff-check` | Ruff | Lints code and applies auto-fixes (`--fix`) | [.pre-commit-config.yaml:7-8]() |
| `ruff-format` | Ruff | Formats code to project standards | [.pre-commit-config.yaml:9-10]() |

**Sources:** [.pre-commit-config.yaml:1-10]()

---

## Testing Framework

Chandra uses `pytest` for unit and integration testing.

### Pytest Configuration

The `pytest.ini` file defines the root test directory and warning filters.

```ini
[pytest]
testpaths=tests
filterwarnings =
    ignore::Warning
```

**Sources:** [pytest.ini:1-4]()

### Integration Test Patterns

Integration tests validate the full inference stack, from `InferenceManager` down to specific backends like HuggingFace (`hf`).

#### 1. Test Fixtures
Common test assets, such as synthetic images, are defined in `tests/conftest.py`. The `simple_text_image` fixture [tests/conftest.py:5-10]() creates an 800x600 RGB image with the text "Hello, World!" using `PIL.ImageDraw`.

#### 2. Inference Validation
Tests in `tests/integration/test_image_inference.py` demonstrate how to programmatically trigger the OCR pipeline.

```python
def test_inference_image(simple_text_image):
    manager = InferenceManager(method="hf") # Instantiate manager
    batch = [
        BatchInputItem(
            image=simple_text_image,
            prompt_type="ocr_layout",
        )
    ]
    outputs = manager.generate(batch, max_output_tokens=128)
    assert "Hello, World!" in outputs[0].markdown
```

**Sources:** [tests/conftest.py:5-10](), [tests/integration/test_image_inference.py:4-15]()

---

## HuggingFace Backend Development

When developing for the HuggingFace backend (`chandra/model/hf.py`), the environment must support `torch` and `transformers`.

### Model Loading Logic
The `load_model` function [chandra/model/hf.py:73-101]() handles device mapping and optimization:
- It checks for `settings.TORCH_DEVICE` to pin the model to a specific GPU [chandra/model/hf.py:84-85]().
- It applies `torch.bfloat16` precision by default [chandra/model/hf.py:88]().
- It configures the tokenizer `padding_side` to "left" for batch generation [chandra/model/hf.py:99]().

### Image Processing Flow
The development environment must handle image scaling to ensure consistency with model input requirements. The `process_batch_element` function [chandra/model/hf.py:59-70]() utilizes `scale_to_fit` to guarantee maximum size constraints before converting the image into a chat template format.

### Token Handling
Developers should note that the HuggingFace backend explicitly adds `<|im_end|>` to the `eos_token_id` list if it is not already present, ensuring the model stops correctly at turn boundaries [chandra/model/hf.py:31-38]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'ocr_layout' prompt"]
        InputImage["PIL Image Object"]
    end

    subgraph "Code Entity Space"
        IM["InferenceManager(method='hf')"]
        BII["BatchInputItem"]
        PHF["process_batch_element()"]
        STF["scale_to_fit()"]
        TM["apply_chat_template()"]
        GEN["model.generate()"]
    end

    UserPrompt --> BII
    InputImage --> BII
    BII --> IM
    IM --> PHF
    PHF --> STF
    STF --> TM
    TM --> GEN
    GEN --> Result["GenerationResult"]

    style IM stroke-width:2px
    style PHF stroke-width:2px
    style GEN stroke-width:2px
```

**Diagram: Inference Data Flow from High-Level Input to Model Generation**

**Sources:** [chandra/model/hf.py:9-56](), [chandra/model/hf.py:59-70](), [chandra/model/hf.py:73-101](), [tests/integration/test_image_inference.py:1-18]()

---

## Code Quality and Best Practices

### Formatting and Linting
All contributions must pass `ruff` checks. The configuration in [.pre-commit-config.yaml]() ensures that:
1. `ruff-check --fix` runs to resolve linting errors automatically [chandra/model/hf.py:7-8]().
2. `ruff-format` ensures consistent indentation and style [chandra/model/hf.py:9-10]().

### Error Handling in Backend Development
When implementing new inference logic, ensure results are wrapped in `GenerationResult`. The `generate_hf` function [chandra/model/hf.py:52-55]() demonstrates how to capture raw text, token counts, and error status for each item in a batch.

```mermaid
graph LR
    subgraph "Development Tools"
        UV["uv (Package Manager)"]
        PC["pre-commit (Hooks)"]
        PT["pytest (Test Runner)"]
    end

    subgraph "Validation Logic"
        RC["ruff-check"]
        RF["ruff-format"]
        TI["test_inference_image"]
    end

    UV -->|"Installs"| PC
    UV -->|"Installs"| PT
    PC --> RC
    PC --> RF
    PT --> TI
    TI -->|"Uses"| HF["chandra/model/hf.py"]
    TI -->|"Uses"| IM["chandra/model/manager.py"]

    style UV stroke-dasharray: 5 5
```

**Diagram: Tooling and Validation Architecture**

**Sources:** [.pre-commit-config.yaml:1-10](), [pytest.ini:1-4](), [chandra/model/hf.py:9-15](), [tests/integration/test_image_inference.py:4-12]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



## Purpose and Scope

Chandra uses a **dual licensing model** that separates the licensing terms for the software codebase from the licensing terms for the machine learning model weights. This structure allows for permissive use of the orchestration and processing logic while maintaining specific usage boundaries for the trained model.

- **Code License**: [Code License](#10.1) applies to all source code in the repository.
- **Model License**: [Model License](#10.2) applies to the trained model weights (e.g., Qwen2-VL checkpoints).

For details on third-party libraries used by the system, see [Dependencies](#9.2). For information regarding the hosted version of the model, see [Hosted API](#8.3).

---

## Dual Licensing Structure

The Chandra project maintains separate licenses to provide different rights and restrictions for different components of the system. The source code is treated as a standard open-source utility, while the model weights carry use-based restrictions.

```mermaid
graph TB
    subgraph "Chandra Repository"
        Code["Source Code<br/>chandra/*.py<br/>scripts/*.py"]
        Model["Model Weights<br/>Qwen2-VL Checkpoints<br/>HuggingFace Hub"]
    end
    
    subgraph "Apache 2.0 License"
        ApacheLic["LICENSE file"]
        ApachePerms["Permissions:<br/>- Commercial use<br/>- Modification<br/>- Distribution<br/>- Patent grant"]
        ApacheCond["Conditions:<br/>- Include license copy<br/>- State changes<br/>- Include notices"]
    end
    
    subgraph "Modified OpenRAIL-M License"
        ModelLic["MODEL_LICENSE file"]
        ModelPerms["Permissions:<br/>- Non-commercial use<br/>- Research use<br/>- Personal use"]
        ModelRestr["Restrictions:<br/>- Revenue < $2M<br/>- Funding < $2M<br/>- No competing products<br/>- Share-alike"]
    end
    
    Code --> ApacheLic
    ApacheLic --> ApachePerms
    ApacheLic --> ApacheCond
    
    Model --> ModelLic
    ModelLic --> ModelPerms
    ModelLic --> ModelRestr
```
**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:1-59]()

---

## License Application to Components

The following table shows which license applies to each component of the Chandra system:

| Component | License | File Reference | Commercial Use |
|-----------|---------|----------------|----------------|
| Python source code (`chandra/*.py`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| CLI and Scripts (`chandra/scripts/`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| Web applications (`screenshot_app.py`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| CI/CD Workflows (`.github/workflows/`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| Model weights (Checkpoints) | Modified OpenRAIL-M | [MODEL_LICENSE:1-59]() | ✗ Restricted |
| Model outputs (Generated Content) | Modified OpenRAIL-M | [MODEL_LICENSE:22]() | ✗ Restricted |

**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:1-59](), [.github/workflows/integration.yml:1-30]()

---

## Code License: Apache 2.0

The Chandra codebase is licensed under the **Apache License 2.0**, a permissive license that allows broad commercial and non-commercial use. This applies to the `InferenceManager` logic, the `vLLM` and `HuggingFace` backends, and all utility scripts.

For details, see [Code License](#10.1).

### Key Permissions
- **Commercial Use**: You may use the code for commercial purposes without paying royalties [LICENSE:66-71]().
- **Modification**: You may modify the source code to suit your needs [LICENSE:69]().
- **Distribution**: You may redistribute the code or derivative works [LICENSE:89-92]().

**Sources**: [LICENSE:66-92]()

---

## Model License: Modified OpenRAIL-M

The trained model weights are licensed under a **Modified OpenRAIL-M License**. This license includes "RAIL" (Responsible AI License) nomenclature, meaning there are specific use-based restrictions to prevent misuse and protect the commercial interests of the developers.

For details, see [Model License](#10.2).

### Usage Restrictions
- **Revenue Threshold**: Use is restricted for entities with >$2M annual revenue [MODEL_LICENSE:56]().
- **Funding Threshold**: Use is restricted for entities with >$2M in total funding [MODEL_LICENSE:57]().
- **Non-Compete**: The model may not be used to create products that compete directly with Datalab [MODEL_LICENSE:58]().
- **Share-Alike**: Derivatives of the model must be distributed under the same license terms [MODEL_LICENSE:39]().

**Sources**: [MODEL_LICENSE:1-59]()

---

## Component-Level License Mapping

The following diagram bridges the "Natural Language Space" of licensing to the "Code Entity Space," showing how different parts of the system are governed.

```mermaid
graph TB
    subgraph "Apache 2.0 (Permissive)"
        BackendHF["chandra/model/hf.py<br/>HFModel class"]
        BackendVLLM["chandra/model/vllm.py<br/>generate_vllm function"]
        InfManager["chandra/model/__init__.py<br/>InferenceManager class"]
        Workflow["Integration Tests<br/>.github/workflows/integration.yml"]
    end
    
    subgraph "Modified OpenRAIL-M (Restricted)"
        Weights["Model Weights<br/>learnt weights, parameters"]
        Output["Model Output<br/>informational content"]
    end
    
    InfManager --> BackendHF
    InfManager --> BackendVLLM
    BackendHF -.->|Loads| Weights
    BackendVLLM -.->|Calls| Weights
    Weights -.->|Produces| Output
```

**Sources**: [chandra/model/hf.py:1-20](), [chandra/model/vllm.py:1-20](), [MODEL_LICENSE:21-22](), [.github/workflows/integration.yml:1-10]()

---

## Practical Implications

### Scenario Analysis

| Scenario | Code License | Model License | Permitted? |
|----------|--------------|---------------|------------|
| **Research/Academic Use** | Apache 2.0 ✓ | Research Exception ✓ | ✓ Yes |
| **Small Startup (<$2M Revenue)** | Apache 2.0 ✓ | Under Threshold ✓ | ✓ Yes |
| **Large Enterprise (>$2M Revenue)** | Apache 2.0 ✓ | Over Threshold ✗ | ✗ Needs License |
| **Building a Chandra Competitor** | Apache 2.0 ✓ | Non-Compete ✗ | ✗ Needs License |
| **Forking the CLI tool only** | Apache 2.0 ✓ | N/A | ✓ Yes |

### Using Alternative Models
Because the codebase is Apache 2.0, you are free to modify the `InferenceManager` [chandra/model/__init__.py]() or the `HFModel` [chandra/model/hf.py]() to load third-party weights (e.g., base Qwen models or Llama models). In such cases, the **Modified OpenRAIL-M** license would not apply to your deployment, as you are not using the restricted Chandra weights.

**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:49-59](), [chandra/model/hf.py:1-50]()

---

# Page: Code License

# Code License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)

</details>



This page documents the Apache License 2.0 that governs the Chandra OCR system codebase. For information about model weight licensing, see [Model License](#10.2).

## Purpose and Scope

The Chandra codebase is licensed under the Apache License, Version 2.0. This license applies to all source code, scripts, configuration files, and documentation in the repository, but does **not** apply to the trained model weights, which are covered under a separate Modified OpenRAIL-M license (see [Model License](#10.2)).

Sources: [LICENSE:1-201](), [README.md:162]()

---

## License Coverage

The Apache 2.0 license applies to the following components of the Chandra repository:

```mermaid
graph TB
    subgraph "Licensed Under Apache 2.0"
        SourceCode["Source Code<br/>chandra/*.py"]
        Scripts["Entry Point Scripts<br/>chandra/scripts/"]
        Config["Configuration Files<br/>pyproject.toml<br/>local.env.example"]
        WebApps["Web Applications<br/>screenshot_app.py<br/>chandra_app/"]
        Docs["Documentation<br/>README.md"]
        Tests["Test Suite<br/>tests/"]
        Workflows["CI/CD Workflows<br/>.github/workflows/"]
    end
    
    subgraph "NOT Licensed Under Apache 2.0"
        ModelWeights["Model Weights<br/>datalab-to/chandra<br/>on HuggingFace Hub"]
    end
    
    LicenseFile["LICENSE<br/>Apache 2.0 Full Text"]
    
    LicenseFile -.->|"Governs"| SourceCode
    LicenseFile -.->|"Governs"| Scripts
    LicenseFile -.->|"Governs"| Config
    LicenseFile -.->|"Governs"| WebApps
    LicenseFile -.->|"Governs"| Docs
    LicenseFile -.->|"Governs"| Tests
    LicenseFile -.->|"Governs"| Workflows
    
    ModelWeights -.->|"See Model License"| OtherLicense["Modified OpenRAIL-M"]
```

**License Coverage Diagram**: Shows which repository components are governed by the Apache 2.0 license versus other licenses.

Sources: [LICENSE:1-201](), [README.md:162-163]()

---

## Apache 2.0 License Overview

The Apache License 2.0 is a permissive open source license published by the Apache Software Foundation. The full license text is located at [LICENSE:1-201]().

### Copyright Notice

```
Copyright 2025 Endless Labs, Inc.
```

Sources: [LICENSE:189]()

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **License Type** | Permissive open source |
| **Version** | Apache License 2.0, January 2004 |
| **Copyright Holder** | Endless Labs, Inc. |
| **License URL** | http://www.apache.org/licenses/LICENSE-2.0 |

Sources: [LICENSE:1-4](), [LICENSE:189]()

---

## Key Permissions

The Apache 2.0 license grants the following permissions:

### Copyright License Grant

Under [LICENSE:66-71](), each contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license to:

- **Reproduce** the work
- **Prepare derivative works** based on the work
- **Publicly display** the work
- **Publicly perform** the work
- **Sublicense** the work
- **Distribute** the work and derivative works in Source or Object form

### Patent License Grant

Under [LICENSE:73-87](), each contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license to:

- **Make** the work
- **Have made** the work
- **Use** the work
- **Offer to sell** the work
- **Sell** the work
- **Import** the work
- **Otherwise transfer** the work

**Patent Termination Clause**: The patent license terminates if you initiate patent litigation alleging that the work constitutes patent infringement [LICENSE:81-87]().

Sources: [LICENSE:66-87]()

---

## Key Requirements

When redistributing the work or derivative works, you must comply with the following requirements:

### Attribution Requirements

```mermaid
graph LR
    Redistribution["Redistribution of<br/>Work or Derivative Works"]
    
    Redistribution --> Req1["Include a copy<br/>of the LICENSE"]
    Redistribution --> Req2["Mark modified files<br/>with prominent notices"]
    Redistribution --> Req3["Retain copyright,<br/>patent, trademark,<br/>attribution notices"]
    Redistribution --> Req4["Include NOTICE file<br/>contents if present"]
    
    Req1 --> Compliance["Compliant<br/>Redistribution"]
    Req2 --> Compliance
    Req3 --> Compliance
    Req4 --> Compliance
```

**Redistribution Requirements**: Mandatory conditions for distributing the work or derivative works.

Sources: [LICENSE:89-121]()

### Detailed Requirements Table

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| **License Copy** | Must provide recipients a copy of the Apache 2.0 license | [LICENSE:94-95]() |
| **Modification Notices** | Modified files must carry prominent notices stating the changes | [LICENSE:97-98]() |
| **Attribution Retention** | Must retain all copyright, patent, trademark, and attribution notices from the source | [LICENSE:100-104]() |
| **NOTICE File** | If the work includes a NOTICE file, derivative works must include its contents | [LICENSE:106-121]() |

Sources: [LICENSE:89-121]()

### Additional License Terms

You **may** add your own copyright statement to modifications and provide additional or different license terms for your modifications, provided your use complies with the Apache 2.0 license conditions [LICENSE:123-128]().

Sources: [LICENSE:123-128]()

---

## Limitations and Disclaimers

### No Trademark License

The license does **not** grant permission to use trade names, trademarks, service marks, or product names of Endless Labs, Inc., except as required for reasonable and customary use in describing the origin of the work [LICENSE:138-141]().

Sources: [LICENSE:138-141]()

### Warranty Disclaimer

The work is provided on an **"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND**, either express or implied, including but not limited to:

- Warranties of **TITLE**
- Warranties of **NON-INFRINGEMENT**
- Warranties of **MERCHANTABILITY**
- Warranties of **FITNESS FOR A PARTICULAR PURPOSE**

You are solely responsible for determining the appropriateness of using or redistributing the work and assume any risks associated with exercising permissions under the license [LICENSE:143-151]().

Sources: [LICENSE:143-151]()

### Limitation of Liability

Contributors shall **not be liable** for any damages, including:

- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages

This includes damages for loss of goodwill, work stoppage, computer failure, or any other commercial damages or losses [LICENSE:153-163]().

Sources: [LICENSE:153-163]()

---

## License Applicability in the Codebase

```mermaid
graph TB
    subgraph "Core Processing Layer"
        InferenceManager["InferenceManager<br/>chandra/model/__init__.py"]
        HFBackend["HuggingFace Backend<br/>chandra/model/hf.py"]
        VLLMBackend["vLLM Backend<br/>chandra/model/vllm.py"]
        InputProc["Input Processing<br/>chandra/input.py"]
        OutputProc["Output Processing<br/>chandra/output.py"]
        Utils["Utilities<br/>chandra/model/util.py"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Tool<br/>chandra/scripts/cli.py"]
        WebApp["Web Application<br/>screenshot_app.py"]
        StreamlitApp["Streamlit App<br/>chandra_app/"]
        VLLMScript["vLLM Launcher<br/>chandra/scripts/vllm.py"]
    end
    
    subgraph "Configuration & Infrastructure"
        Settings["Settings<br/>chandra/settings.py"]
        Prompts["Prompts<br/>chandra/prompts.py"]
        Schema["Schema<br/>chandra/model/schema.py"]
        PyProject["pyproject.toml"]
        GitHubActions[".github/workflows/"]
    end
    
    Apache["Apache 2.0 License<br/>LICENSE"]
    
    Apache -.->|"Governs"| InferenceManager
    Apache -.->|"Governs"| HFBackend
    Apache -.->|"Governs"| VLLMBackend
    Apache -.->|"Governs"| InputProc
    Apache -.->|"Governs"| OutputProc
    Apache -.->|"Governs"| Utils
    Apache -.->|"Governs"| CLI
    Apache -.->|"Governs"| WebApp
    Apache -.->|"Governs"| StreamlitApp
    Apache -.->|"Governs"| VLLMScript
    Apache -.->|"Governs"| Settings
    Apache -.->|"Governs"| Prompts
    Apache -.->|"Governs"| Schema
    Apache -.->|"Governs"| PyProject
    Apache -.->|"Governs"| GitHubActions
```

**Code Coverage Diagram**: All Python modules, scripts, configuration files, and infrastructure code in the repository are licensed under Apache 2.0. This includes the CI/CD logic defined in `.github/workflows/integration.yml` [1-30]() and `.github/workflows/publish.yml` [1-43]().

Sources: [LICENSE:1-201](), [README.md:162](), [.github/workflows/integration.yml:1-30](), [.github/workflows/publish.yml:1-43]()

---

## Contributions

Any contribution intentionally submitted for inclusion in the work by you to the licensor shall be under the terms and conditions of the Apache 2.0 License, without any additional terms or conditions [LICENSE:130-136]().

Sources: [LICENSE:130-136]()

---

## How to Apply the License

To apply the Apache 2.0 license to your derivative work based on Chandra:

1. **Include the LICENSE file**: Provide a copy of [LICENSE:1-201]() with your distribution.
2. **Add copyright notice**: Include the following in your source files:

```
Copyright [year] [your name/organization]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

3. **Mark modifications**: Add prominent notices to modified files stating that you changed them [LICENSE:97-98]().
4. **Retain attributions**: Keep all copyright, patent, trademark, and attribution notices from the original source [LICENSE:100-104]().

Sources: [LICENSE:178-201](), [LICENSE:89-128]()

---

## Relationship to Model License

```mermaid
graph LR
    Chandra["Chandra System"]
    
    Chandra --> CodeComponents["Code Components<br/>Python source, scripts, configs"]
    Chandra --> ModelComponents["Model Weights<br/>HuggingFace Hub"]
    
    CodeComponents --> Apache["Apache 2.0<br/>LICENSE file"]
    ModelComponents --> OpenRAIL["Modified OpenRAIL-M<br/>See Model License page"]
    
    Apache --> Permissive["Permissive for all uses"]
    OpenRAIL --> Restricted["Restrictions apply:<br/>Research, personal use,<br/>startups under $2M"]
```

**Dual License Structure**: The codebase and model weights are governed by separate licenses with different terms.

**Important**: While the **code** is permissively licensed under Apache 2.0 and can be used freely, the **model weights** required to run Chandra are subject to different restrictions. See [Model License](#10.2) for details on model weight licensing.

Sources: [README.md:162-163]()

---

## Commercial Usage

The Apache 2.0 license places **no restrictions** on commercial use of the codebase. You may:

- Use the code in commercial products
- Sell products based on the code
- Offer commercial services using the code
- Create proprietary derivative works

However, note that using Chandra in production typically requires the model weights, which have separate licensing restrictions. See [Model License](#10.2) for information about commercial use of the complete system.

Sources: [README.md:161-163](), [LICENSE:66-71]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **License** | Apache License 2.0 |
| **Copyright Holder** | Endless Labs, Inc. (2025) |
| **What It Covers** | All source code, scripts, configuration, documentation, tests, workflows |
| **What It Excludes** | Model weights (separate license) |
| **Permissions** | Use, modify, distribute, sublicense, commercial use |
| **Requirements** | Include license, mark modifications, retain attributions |
| **Limitations** | No warranty, no liability, no trademark rights |
| **Patent Grant** | Yes, with termination clause for patent litigation |
| **License File** | [LICENSE:1-201]() |

Sources: [LICENSE:1-201](), [README.md:162-163]()

---

# Page: Model License

# Model License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [MODEL_LICENSE](MODEL_LICENSE)
- [README.md](README.md)

</details>



This page documents the license terms governing the Chandra model weights and parameters. The model weights are distributed under a modified **OpenRAIL-M** license with specific use restrictions, particularly around commercial revenue thresholds and competitive products. For information about the code license (Apache 2.0), see the Code License page.

## Scope and Coverage

The model license applies exclusively to the trained model weights, parameters, and checkpoints distributed via HuggingFace Hub. This license does **not** cover the Chandra source code, which is licensed under Apache 2.0.

- **Applies to**: Model weights, parameters (including optimizer states), checkpoints, and "Derivatives of the Model" [MODEL_LICENSE:21-22]().
- **Does NOT apply to**: "Complementary Material" (source code, scripts, documentation) or "Data" (training datasets) [MODEL_LICENSE:12-15]().

**Sources:** [MODEL_LICENSE:11-24](), [README.md:9-10]()

---

## License Coverage Diagram

This diagram illustrates the separation between the Apache 2.0 licensed codebase and the OpenRAIL-M licensed model weights.

```mermaid
graph TB
    subgraph "Codebase (Apache 2.0)"
        [chandra_src] --> [chandra_cli]
        [chandra_src] --> [chandra_model_hf]
        [chandra_src] --> [chandra_model_vllm]
    end
    
    subgraph "Model Weights (OpenRAIL-M Modified)"
        [chandra_weights] --> [checkpoints]
        [chandra_weights] --> [parameters]
    end
    
    subgraph "Usage Contexts"
        [hf_backend] -- "loads" --> [chandra_weights]
        [vllm_server] -- "serves" --> [chandra_weights]
    end
    
    [chandra_model_hf] -- "references" --> [hf_backend]
    [chandra_model_vllm] -- "references" --> [vllm_server]
```

**Sources:** [MODEL_LICENSE:12-21](), [README.md:9-10](), [README.md:130-135]()

---

## Key Definitions

The license defines several important terms that govern usage:

| Term | Definition | Importance |
|------|------------|------------|
| **Model** | Machine-learning assemblies including checkpoints and learnt weights corresponding to the architecture [MODEL_LICENSE:21](). | What you download from HuggingFace. |
| **Derivatives of the Model** | Modifications, fine-tuned versions, or models created via distillation/synthetic data generation [MODEL_LICENSE:16](). | Applies share-alike requirements to new models. |
| **Distribution** | Sharing the Model or Derivatives with third parties, including via hosted APIs or web access [MODEL_LICENSE:17](). | Triggers attribution and restriction requirements. |
| **Output** | Informational content resulting from operating the Model [MODEL_LICENSE:22](). | Your content, but subject to use-based restrictions. |

**Sources:** [MODEL_LICENSE:11-24]()

---

## Intellectual Property Rights

The license grants both copyright and patent rights, subject to specific conditions:

### Copyright Grant
A perpetual, worldwide, non-exclusive, royalty-free copyright license to reproduce, prepare derivatives, publicly display, and distribute the Model [MODEL_LICENSE:27]().

### Patent Grant
A patent license to make, use, and sell the Model. This grant **terminates automatically** if you institute patent litigation against the Licensor alleging infringement by the Model [MODEL_LICENSE:28]().

---

## Use Restrictions

The license imposes two categories of restrictions to prevent misuse and protect the commercial interests of Datalab.

### Legal and Ethical Restrictions
You cannot use the model to:
- Violate any applicable law or regulation [MODEL_LICENSE:52]().
- Infringe third-party intellectual property rights [MODEL_LICENSE:54]().
- Generate or disseminate information to be used for harm [MODEL_LICENSE:18]().

### Commercial Restrictions
Commercial use is **prohibited** without a separate agreement if:

1.  **Revenue threshold exceeded**: Your organization generated more than **$2,000,000 USD** in gross revenue in the prior year [MODEL_LICENSE:55]().
2.  **Funding threshold exceeded**: Your organization raised more than **$2,000,000 USD** in total equity or debt funding [MODEL_LICENSE:56]().
3.  **Competitive use**: Your product or service competes with any offering from Datalab or its affiliates [MODEL_LICENSE:57]().

**Exceptions**: Personal use and research purposes are exempt from the revenue and funding thresholds [MODEL_LICENSE:58]().

**Sources:** [MODEL_LICENSE:52-58](), [README.md:180-182]()

---

## Commercial Use Decision Tree

This diagram maps the natural language restrictions in `MODEL_LICENSE` to the logic used to determine if a commercial license is required.

```mermaid
graph TD
    [Start] --> [Is_Personal_or_Research?]
    [Is_Personal_or_Research?] -- "Yes" --> [Is_Competitive?]
    [Is_Personal_or_Research?] -- "No" --> [Revenue_GT_2M?]
    
    [Revenue_GT_2M?] -- "Yes" --> [Contact_Datalab]
    [Revenue_GT_2M?] -- "No" --> [Funding_GT_2M?]
    
    [Funding_GT_2M?] -- "Yes" --> [Contact_Datalab]
    [Funding_GT_2M?] -- "No" --> [Is_Competitive?]
    
    [Is_Competitive?] -- "Yes" --> [Contact_Datalab]
    [Is_Competitive?] -- "No" --> [Allowed_Under_OpenRAIL]
    
    [Contact_Datalab] -- "Visit" --> [datalab_to_pricing]
```

**Sources:** [MODEL_LICENSE:55-59](), [README.md:182]()

---

## Distribution Requirements

When distributing the model or its derivatives, you must comply with several requirements:

1.  **Include Use Restrictions**: You must include the restrictions from paragraph 5 of the license in any legal agreement governing the model's use [MODEL_LICENSE:31]().
2.  **Attribution**: You must credit the Licensor, provide a link to the original model, and identify any changes made [MODEL_LICENSE:38]().
3.  **Share-Alike**: You must apply this license (and no other) to all copies, derivatives, and **the output** of the model [MODEL_LICENSE:39]().

**Sources:** [MODEL_LICENSE:30-39]()

---

## Model Access in Codebase

The Chandra codebase interacts with the licensed model weights through specific configuration settings and backend classes.

| Code Entity | File Path | Role |
|:---|:---|:---|
| `MODEL_CHECKPOINT` | [chandra/settings.py:12-14]() | The default HuggingFace identifier for the licensed weights. |
| `load_model` | [chandra/model/hf.py:20-25]() | Function that pulls weights into local memory for the HF backend. |
| `VLLM_MODEL_NAME` | [chandra/settings.py:16-18]() | The model identifier used by the vLLM server launcher. |
| `InferenceManager` | [chandra/model/manager.py:15-20]() | Orchestrates calls to the backends that utilize the licensed weights. |

**Sources:** [README.md:130-135](), [README.md:160-167]()

---

## Obtaining Commercial Licenses

For usage that exceeds the free tier thresholds ($2M revenue/funding) or for competitive products, a commercial license is required.

- **URL**: [https://www.datalab.to/pricing](https://www.datalab.to/pricing)
- **Hosted API**: Datalab offers a hosted API that is more accurate and faster than the open-source version, which may be a preferred alternative for commercial entities [README.md:38-41]().

**Sources:** [README.md:182](), [MODEL_LICENSE:59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/model/__init__.py](chandra/model/__init__.py)
- [chandra/model/schema.py](chandra/model/schema.py)
- [chandra/model/util.py](chandra/model/util.py)
- [chandra/output.py](chandra/output.py)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)
- [chandra/settings.py](chandra/settings.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Chandra OCR system. It serves as a reference for onboarding engineers to understand the mapping between conceptual terminology and the underlying implementation.

## Core Concepts & Terminology

### Inference Methods
Chandra supports two primary modes of execution for the Vision Language Model (VLM).

*   **HF (HuggingFace):** Local inference mode using the `transformers` library. This mode loads the model weights directly into local GPU/CPU memory. It is orchestrated via `generate_hf` [chandra/model/hf.py:3-3]().
*   **vLLM:** Remote or optimized local inference using a high-throughput serving engine. This mode communicates with a server via an OpenAI-compatible API. It is orchestrated via `generate_vllm` [chandra/model/vllm.py:5-5]().

### Bounding Box (BBox) Scaling
The model predicts spatial coordinates for layout blocks.
*   **Normalized BBox:** The model outputs coordinates in a normalized range (typically 0-1000) regardless of the input image's actual resolution [chandra/prompts.py:73-73]().
*   **BBOX_SCALE:** A configuration setting (default: 1000) used to define the upper bound of this normalization [chandra/settings.py:16-16]().
*   **Denormalization:** The process of converting these 0-1000 coordinates back into actual pixel values based on the source image dimensions [chandra/output.py:203-227]().

### Layout Blocks
A structured representation of a document region. Each block is represented as a `LayoutBlock` dataclass [chandra/output.py:193-197]().
*   **Labels:** Semantic identifiers for blocks, such as `Equation-Block`, `Table`, or `Section-Header` [chandra/prompts.py:76-94]().
*   **Chunks:** The intermediate list of dictionaries containing the label, content, and bbox for every detected element on a page [chandra/model/schema.py:25-25]().

### Visual Preprocessing
*   **LANCZOS Resampling:** The high-quality interpolation method used when resizing images to fit model constraints [chandra/model/util.py:12-12]().
*   **Grid Scaling:** An algorithm in `scale_to_fit` that adjusts image dimensions to multiples of a `grid_size` (28 pixels) while maintaining aspect ratio and staying within pixel limits [chandra/model/util.py:6-65]().

**Sources:** [chandra/model/hf.py](), [chandra/model/vllm.py](), [chandra/settings.py](), [chandra/output.py](), [chandra/prompts.py](), [chandra/model/util.py]()

---

## Technical Component Mapping

The following diagram illustrates the relationship between high-level concepts and specific code entities.

### Conceptual to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OCR Process"]
        B["Inference Request"]
        C["Layout Analysis"]
        D["Output Formatting"]
    end

    subgraph "Code Entity Space"
        A --> E["InferenceManager.generate()"]
        E --> F["BatchInputItem"]
        F --> G["generate_vllm() / generate_hf()"]
        G --> H["GenerationResult"]
        H --> I["parse_chunks()"]
        I --> J["LayoutBlock"]
        J --> K["parse_markdown() / parse_html()"]
        K --> L["BatchOutputItem"]
    end

    style E font-weight:bold
    style G font-weight:bold
    style L font-weight:bold
```
**Sources:** [chandra/model/__init__.py:10-65](), [chandra/model/schema.py:15-31](), [chandra/output.py:193-197]()

---

## Data Flow & Processing

### Inference Orchestration
The `InferenceManager` acts as the central router. It accepts a list of `BatchInputItem` and produces a list of `BatchOutputItem`.

```mermaid
graph LR
    subgraph "Input"
        Input["BatchInputItem (PIL Image + Prompt)"]
    end

    subgraph "Inference Logic (InferenceManager)"
        direction TB
        Route{"Method?"}
        HF["generate_hf"]
        VLLM["generate_vllm"]
        Route -- "hf" --> HF
        Route -- "vllm" --> VLLM
    end

    subgraph "Post-Processing"
        Raw["GenerationResult.raw"]
        PChunks["parse_chunks"]
        PHtml["parse_html"]
        PMd["parse_markdown"]
        ImgExt["extract_images"]
    end

    Input --> Route
    HF --> Raw
    VLLM --> Raw
    Raw --> PChunks
    PChunks --> PHtml
    PHtml --> PMd
    PChunks --> ImgExt
    PMd --> Output["BatchOutputItem"]
```
**Sources:** [chandra/model/__init__.py:10-65](), [chandra/model/schema.py:8-31](), [chandra/output.py:44-97](), [chandra/output.py:167-189]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BatchInputItem** | Dataclass containing the image and prompt for a single page. | [chandra/model/schema.py:15-19]() |
| **BatchOutputItem** | The final result containing Markdown, HTML, and extracted image assets. | [chandra/model/schema.py:22-31]() |
| **detect_repeat_token** | Logic to identify if the model has entered an infinite loop of repeating text. | [chandra/model/util.py:68-101]() |
| **Markdownify** | A custom subclass of `MarkdownConverter` used to handle LaTeX math and tables. | [chandra/output.py:100-165]() |
| **OCR_LAYOUT_PROMPT** | The system prompt that instructs the model to include `data-bbox` and `data-label`. | [chandra/prompts.py:72-97]() |
| **scale_to_fit** | Function that resizes images to fit within the VLM's context window (max 3072x2048). | [chandra/model/util.py:6-65]() |
| **VLLM_API_BASE** | Environment variable defining the URL of the remote inference server. | [chandra/settings.py:20-20]() |
| **BASELINE_VRAM_GB** | Constant (80GB) used to scale vLLM batching parameters based on available hardware. | [chandra/scripts/vllm.py:11-13]() |

**Sources:** [chandra/model/schema.py](), [chandra/model/util.py](), [chandra/output.py](), [chandra/prompts.py](), [chandra/settings.py](), [chandra/scripts/vllm.py]()