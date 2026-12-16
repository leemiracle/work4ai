<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [docs/README.md](docs/README.md)
- [docs/installation/docker.md](docs/installation/docker.md)
- [docs/installation/docker_zh.md](docs/installation/docker_zh.md)
- [docs/installation/installation.md](docs/installation/installation.md)
- [docs/installation/installation_zh.md](docs/installation/installation_zh.md)
- [docs/reference/FQA.md](docs/reference/FQA.md)
- [docs/reference/application.md](docs/reference/application.md)
- [docs/reference/build_task.md](docs/reference/build_task.md)
- [docs/reference/papers.md](docs/reference/papers.md)
- [funasr/version.txt](funasr/version.txt)
- [setup.py](setup.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)

</details>



This page provides an overview of the initial steps required to begin using FunASR, including understanding installation options, system requirements, and the basic workflow from setup to first inference. For detailed installation procedures, see [Installation and Setup](#2.1). For hands-on examples and inference patterns, see [Quick Start Guide](#2.2).

## Purpose and Scope

FunASR is an end-to-end speech recognition toolkit that bridges academic research and industrial deployment. It offers high-performance models like `SenseVoice` (170x faster than real-time) and `Paraformer`, supporting over 50 languages, speaker diarization, emotion detection, and punctuation restoration [README.md:8-10](). This document guides users through the first steps, including installation paths, core interfaces, and basic usage workflows.

For a deeper understanding of architecture and components, see [Core Architecture](#3). To explore production-ready deployment solutions including OpenAI-compatible serving, see [Runtime and Deployment](#4).

## System Requirements

FunASR supports major operating systems and hardware setups. The core requirements focus on appropriate Python and PyTorch versions, with optional GPU support via CUDA.

| Component          | Requirement                                  |
|--------------------|----------------------------------------------|
| Operating System   | Linux, Windows, macOS                         |
| Python Version     | ≥ 3.8                                        |
| PyTorch Version    | ≥ 1.13.0                                     |
| CUDA              | Optional, recommended for GPU acceleration    |
| Memory             | Minimum 4GB RAM; 8GB+ recommended             |

Ensuring CUDA drivers and PyTorch CUDA version are compatible is essential for GPU usage [README.md:148](), [README_zh.md:146](), [README_ja.md:107]().

## Installation Pathways

FunASR can be installed in multiple ways depending on your environment and goals:

```mermaid
flowchart TD
    User["User Needs"]

    subgraph "Installation Methods"
        PIP["pip install funasr<br/>Standard Python package"]
        CONDA["conda environment + pip<br/>Isolated environment"]
        DOCKER["Docker Container<br/>Pre-built runtime container"]
        SOURCE["git clone + pip install -e ./<br/>Development mode"]
    end

    subgraph "Post-Installation"
        FUNASR["funasr package installed"]
        MODELSCOPE["Optional: modelscope & huggingface_hub<br/>For pre-trained industrial models"]
        VERIFY["Verify Installation<br/>funasr-server --version"]
    end

    subgraph "Ready for Use"
        AUTOMODEL["Python AutoModel API<br/>funasr.auto.auto_model"]
        CLI["Command-line Server<br/>funasr-server CLI"]
        TRAIN["Training CLI<br/>funasr-train"]
    end

    User --> PIP
    User --> CONDA
    User --> DOCKER
    User --> SOURCE

    PIP --> FUNASR
    CONDA --> FUNASR
    DOCKER --> FUNASR
    SOURCE --> FUNASR

    FUNASR --> MODELSCOPE
    MODELSCOPE --> VERIFY
    FUNASR --> VERIFY

    VERIFY --> AUTOMODEL
    VERIFY --> CLI
    VERIFY --> TRAIN
```

### Installation Methods Comparison

| Method     | Typical Use Case          | Installation Command                  | Supports Dev Mode |
|------------|--------------------------|-------------------------------------|-------------------|
| pip        | Quick start, production  | `pip install funasr`                 | No                |
| conda + pip| Environment isolation    | create conda env + `pip install`    | No                |
| docker     | Containerized deployment | `docker compose up --build`          | No                |
| source     | Development, customization| `git clone ... && pip install -e ./`| Yes               |

For full install instructions, including optional ModelScope installation and troubleshooting, see [Installation and Setup](#2.1).

## Core Entry Points

FunASR exposes two main user-facing interfaces to operate the toolkit:

```mermaid
graph TB
    subgraph "User Interfaces"
        Python["Python API: from funasr import AutoModel"]
        CLI["CLI Server: funasr-server (FastAPI)"]
    end

    subgraph "Core Logic"
        AutoModel["AutoModel Class<br/>funasr/auto/auto_model.py"]
        Server["funasr-server entry point<br/>funasr.bin.server:main"]
    end

    subgraph "Model Hub Integration"
        ModelScopeHub["ModelScope Hub Client<br/>modelscope package"]
        HFHub["HuggingFace Hub Client<br/>huggingface_hub package"]
        OpenAIHub["OpenAI Hub (Whisper)"]
    end

    subgraph "Registry & Mapping"
        Registry["Model Registry<br/>funasr.register.table.py"]
        NameMapping["Model Name Mappings<br/>Industrial Model Zoo"]
    end

    Python --> AutoModel
    CLI --> Server
    Server --> AutoModel

    AutoModel --> ModelScopeHub
    AutoModel --> HFHub
    AutoModel --> OpenAIHub

    ModelScopeHub --> Registry
    HFHub --> Registry
    Registry --> NameMapping
```

### AutoModel API

`AutoModel` provides unified loading and inference for ASR, VAD, punctuation, and speaker models, supporting pipeline composition for diarization and emotion recognition. It resolves model aliases to specific checkpoints on supported hubs [README.md:54]().

Example:

```python
from funasr import AutoModel

model = AutoModel(
    model="iic/SenseVoiceSmall", 
    vad_model="fsmn-vad", 
    spk_model="cam++", 
    device="cuda"
)

result = model.generate(input="meeting.wav")
```

This single call encompasses voice activity detection (VAD), ASR, punctuation restoration, and speaker diarization using CAM++ embeddings [README.md:81-91]().

### OpenAI-Compatible API Server

`funasr-server` is a CLI tool that launches an OpenAI-compatible inference server implementing endpoints similar to OpenAI’s audio transcription API. It supports GPU acceleration, multiple models, and is suitable for cloud or on-prem deployment [examples/openai_api/README.md:9-12]().

Example startup:

```bash
pip install funasr fastapi uvicorn python-multipart
funasr-server --model sensevoice --device cuda --port 8000
```

Clients can then interact via HTTP POST calls for transcription requests [README.md:113]().

## Basic Workflow: First Inference

The typical user workflow from installation through first audio transcription is summarized below:

```mermaid
sequenceDiagram
    participant User
    participant Shell as "Shell / Python"
    participant AutoModel as "AutoModel API"
    participant Hub as "ModelScope / HuggingFace"
    participant ModelInstance as "Model Instance"

    User->>Shell: pip install funasr
    Shell-->>User: Installation complete

    User->>Shell: from funasr import AutoModel
    Shell->>AutoModel: Import AutoModel class

    User->>AutoModel: model = AutoModel(model="model_id")
    AutoModel->>Hub: Download model files
    Hub-->>AutoModel: Provide model and config

    AutoModel->>ModelInstance: Instantiate model by registry
    ModelInstance-->>AutoModel: Model loaded

    User->>AutoModel: model.generate(input="audio.wav")
    AutoModel->>ModelInstance: Forward audio through pipeline (VAD→ASR→Punc→SPK)
    ModelInstance-->>AutoModel: Raw output

    AutoModel-->>User: Structured transcription results
```

### Step Details

1. **Installation:** Install FunASR and dependencies, optionally with GPU support [README.md:39-45]().

2. **Model Loading:** Instantiate `AutoModel` with model ID, optionally specifying VAD, speaker, and punctuation models. The system transparently downloads and caches necessary files from supported hubs [README.md:59-64]().

3. **Inference Call:** Provide an audio path, URL, or bytes to `model.generate()`, which returns decoded text plus rich metadata like speaker labels and timestamps when configured [README.md:79-91]().

For LLM-based models (like Fun-ASR-Nano), consider the accelerated batch inference using `AutoModelVLLM` [README.md:106-111]().

## Deployment Options and Next Steps

FunASR offers multiple deployment and usage patterns, tailored to rapid evaluation, real-time streaming, batch processing, and production serving:

| Scenario             | Approach                                  | Reference                     |
|----------------------|-------------------------------------------|-------------------------------|
| Browser-based testing | Colab notebooks for easy trial             | [Colab Quickstart](./examples/colab/) |
| Local inference      | Python `AutoModel` API                      | [Quick Start Guide](#2.2)       |
| OpenAI-compatible API| `funasr-server` HTTP API server            | [OpenAI API example](examples/openai_api/) |
| High throughput batch | `AutoModelVLLM` accelerated inference       | [vLLM guide](docs/vllm_guide.md) |
| Containerized deployment| Docker containers with GPU/CPU variants  | [Installation and Setup](#2.1)    |

### Recommended Immediate Next Steps

- Detailed setup instructions and troubleshooting: see [Installation and Setup](#2.1)
- Hands-on inference examples and first model runs: see [Quick Start Guide](#2.2)
- Selecting the appropriate model for your target language and use case: consult [Model selection guide](./docs/model_selection.md)

---

**Sources:**  
[README.md:3-145](), [README_zh.md:30-125](), [docs/installation/installation.md:3-75](), [docs/installation/docker.md:3-73](), [examples/openai_api/README.md:5-26](), [README.md:59-92]()

---

