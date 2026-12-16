<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 2 Getting Started · fetched 2026-11-19 -->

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

