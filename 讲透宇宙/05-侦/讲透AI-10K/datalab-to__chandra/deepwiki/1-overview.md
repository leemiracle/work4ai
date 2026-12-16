<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 1 Overview · fetched 2026-11-19 -->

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

