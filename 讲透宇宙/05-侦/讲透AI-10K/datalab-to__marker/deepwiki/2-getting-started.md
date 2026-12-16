<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 2 Getting Started · fetched 2026-11-19 -->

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

