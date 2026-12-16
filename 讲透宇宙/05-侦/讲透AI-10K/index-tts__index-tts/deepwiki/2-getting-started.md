<!-- source: DeepWiki mcp.deepwiki.com · repo index-tts/index-tts · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v2.py](tests/test_v2.py)
- [uv.lock](uv.lock)

</details>



This page guides you through the installation, environment setup, and initial execution of IndexTTS. It provides a high-level overview of the requirements and the process to get your first synthesis running.

For deep dives into specific areas, refer to the child pages:
*   **[Installation and Environment Setup](#2.1)**: Detailed steps for `uv`, virtual environments, and platform-specific drivers.
*   **[Model Download and Checkpoints](#2.2)**: How to acquire the weights for GPT, S2Mel, and the Vocoder.
*   **[Configuration Files](#2.3)**: Understanding `config.yaml` parameters and CLI `config.toml`.
*   **[Build System and Dependencies](#2.4)**: Technical details on `pyproject.toml` and CUDA compilation.

## Quick Start Overview

The setup process is centered around the `uv` package manager to ensure reproducible environments and high-speed dependency resolution.

### System Requirements & Platform Support

IndexTTS supports Linux, Windows, and macOS. The build system dynamically selects dependencies based on the host platform.

| Feature | Linux | Windows | macOS |
| :--- | :--- | :--- | :--- |
| **Acceleration** | CUDA 12.8+ | CUDA 12.8+ | MPS / CPU |
| **Text Processing** | `WeTextProcessing` | `wetext` | `wetext` |
| **Optimization** | `deepspeed`, `flash-attn` | `flash-attn` (via triton-windows) | Standard |
| **PyTorch Index** | `pytorch-cuda` | `pytorch-cuda` | Default PyPI |

Sources: [pyproject.toml:65-68](), [pyproject.toml:75-86](), [pyproject.toml:127-142]()

### Setup Workflow

The following diagram maps the setup process to the primary code entities and tools involved.

```mermaid
graph TD
    subgraph "Preparation"
        Git["git clone"]
        UV["Install uv"]
    end

    subgraph "Environment [pyproject.toml]"
        Sync["uv sync --all-extras"]
        Venv[".venv created"]
    end

    subgraph "Models [indextts/utils/model_download.py]"
        Ensure["ensure_models_available()"]
        HF["HuggingFace Hub"]
        MS["ModelScope Hub"]
    end

    subgraph "Execution [Entry Points]"
        WebUI["uv run webui.py"]
        CLI["indextts2 (cli_v2.py)"]
        API["indextts.infer_v2_5.IndexTTS2"]
    end

    Git --> UV
    UV --> Sync
    Sync --> Venv
    Venv --> Ensure
    Ensure -- "Network Detect" --> HF
    Ensure -- "Proxy Needed" --> MS
    HF --> WebUI
    MS --> CLI
    HF --> API
```
Sources: [pyproject.toml:107-108](), [indextts/utils/model_download.py:154-170](), [indextts/utils/network_detection.py:1-10]()

## Installation and Environment Setup

We strictly recommend using the `uv` package manager. It handles complex CUDA-specific dependency resolution automatically via `tool.uv.sources` [pyproject.toml:123-135]().

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/index-tts/index-tts.git && cd index-tts
    ```
2.  **Sync Dependencies**:
    ```bash
    uv sync --all-extras
    ```
    This command reads `pyproject.toml` and creates a `.venv` with all necessary packages, including optional extras like `webui`, `deepspeed`, and `accel` [pyproject.toml:70-91]().

For detailed troubleshooting on Windows or Linux CUDA toolkit requirements, see [Installation and Environment Setup](#2.1).

Sources: [pyproject.toml:26-68](), [pyproject.toml:70-91]()

## Model Download and Checkpoints

IndexTTS requires several pre-trained components. The system includes an automated download utility `ensure_models_available()` that manages auxiliary models like `w2v-bert-2.0`, `campplus`, and `BigVGAN` [indextts/utils/model_download.py:154-169]().

### Automated Model Management
The system detects your network environment and automatically switches between HuggingFace and ModelScope [indextts/utils/model_download.py:20-24]().
*   **Auxiliary Models**: Downloaded to `{model_dir}/hf_cache/` [indextts/utils/model_download.py:170]().
*   **Main Checkpoints**: `gpt.pth`, `s2mel.pth`, and `config.yaml` should be placed in the `checkpoints/` (v2) or `checkpoints_25/` (v2.5) directories.

For manual download links and checkpoint verification, see [Model Download and Checkpoints](#2.2).

Sources: [indextts/utils/model_download.py:27-33](), [indextts/utils/model_download.py:83-86](), [tests/test_v2.py:17-21]()

## Running Your First Synthesis

Once the environment is set up and models are downloaded, you can run the system through three primary interfaces.

### 1. Web Interface (Recommended for Testing)
Launch the Gradio-based UI to experiment with emotion controls:
```bash
uv run webui.py
```
Sources: [pyproject.toml:72-74]()

### 2. Command Line Interface
Use the `indextts2` entry point for the latest version:
```bash
uv run indextts2 --text "Hello, this is IndexTTS." --spk_audio examples/voice_01.wav --out output.wav
```
Sources: [pyproject.toml:108]()

### 3. Python API
Integrate the system programmatically using the `IndexTTS2` class from `infer_v2_5.py` for version 2.5.

```python
from indextts.infer_v2_5 import IndexTTS2

# Initialize the engine (automatically handles auxiliary models)
tts = IndexTTS2(cfg_path="checkpoints_25/config.yaml", model_dir="checkpoints_25")

# Synthesize audio with emotion control
tts.infer(
    spk_audio_prompt='examples/voice_01.wav', 
    text="Hello world!", 
    output_path="output.wav",
    emo_mode=3  # Auto-emotion from text
)
```
Sources: [indextts/infer_v2_5.py:53-60](), [tests/test_v2.py:48-58]()

## Configuration Overview

The system behavior is governed by `config.yaml`. This file defines the architecture of the neural components and the inference pipeline.

| Section | Key Responsibilities |
| :--- | :--- |
| `gpt` | Defines Transformer layers, heads, and conditioning modules [indextts/utils/checkpoint.py:22-35](). |
| `s2mel` | Configures the Diffusion Transformer (DiT) and WaveNet final layers. |
| `semantic_codec` | Manages the codebook and ResidualVQ parameters. |
| `vocoder` | Points to the BigVGAN v2 configuration and weights. |

For a full parameter reference, see [Configuration Files](#2.3).

Sources: [indextts/utils/checkpoint.py:22-35](), [indextts/utils/model_download.py:89-104]()

---

