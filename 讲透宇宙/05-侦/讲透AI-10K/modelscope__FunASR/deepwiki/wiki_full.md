# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [funasr/__init__.py](funasr/__init__.py)
- [funasr/models/campplus/__init__.py](funasr/models/campplus/__init__.py)
- [funasr/models/campplus/cluster_backend.py](funasr/models/campplus/cluster_backend.py)
- [funasr/models/campplus/components.py](funasr/models/campplus/components.py)
- [funasr/models/campplus/model.py](funasr/models/campplus/model.py)
- [funasr/models/campplus/template.yaml](funasr/models/campplus/template.yaml)
- [funasr/models/campplus/utils.py](funasr/models/campplus/utils.py)
- [funasr/version.txt](funasr/version.txt)
- [setup.py](setup.py)
- [tests/test_auto_model.py](tests/test_auto_model.py)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)
- [tests/test_top_level_import.py](tests/test_top_level_import.py)

</details>



## Purpose and Scope

FunASR is a fundamental end-to-end speech recognition toolkit designed to bridge academic research and industrial applications. It offers a comprehensive framework for developing, training, and deploying speech recognition models, covering the entire lifecycle from audio data preparation to scalable production.

Key design goals include:

- Industrial-grade performance with **up to 170x realtime** speed on GPU and **17x realtime** on CPU, far exceeding the speed of models like Whisper.
- Multilingual automatic speech recognition (ASR) with extensive language and dialect support.
- Advanced integration of voice activity detection (VAD), punctuation, speaker diarization, emotion recognition, and audio event detection within unified pipelines.
- Flexible deployment choices including Python APIs, WebSocket streaming servers, OpenAI-compatible API servers, vLLM-accelerated LLM-based ASR, and lightweight C++ runtimes for edge devices.

These capabilities facilitate researchers and developers to conveniently transition from experimental model training to smooth industrial production.

Current stable version: **v1.4.1** ([funasr/version.txt:1](), [funasr/__init__.py:9-12]()), with continuous updates and enhancements reflected in the active development branch.

Sources: [README.md:1-112](), [README_zh.md:1-112](), [funasr/__init__.py:9-12]()

---

## System Architecture Overview

FunASR is architected in modular layers segregating interface, core logic, model implementations, and infrastructure to simplify development and maintenance.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Interface Layer"
        AutoModel["AutoModel / AutoModelVLLM<br/>funasr/auto/"]
        CLI["funasr-server / funasr-train<br/>setup.py Entry Points"]
        OpenAI_API["OpenAI-Compatible API Server<br/>examples/openai_api/"]
    end
    
    subgraph "Core Logic"
        Task["Abstract Task (AbsTask) / ASRTask<br/>funasr/tasks/"]
        Trainer["Trainer / Distributed TrainerDS<br/>funasr/train/"]
        Export["Model Export Utilities<br/>funasr/export/"]
    end
    
    subgraph "Model Zoo"
        SenseVoice["SenseVoiceSmall Model<br/>funasr/models/sense_voice/"]
        Paraformer["Paraformer Models<br/>funasr/models/paraformer/"]
        LLM_ASR["LLM-based ASR: Fun-ASR-Nano (Qwen3)<br/>funasr/models/llm_asr/"]
        Diarization["Speaker Diarization: CAM++ / ERes2Net<br/>funasr/models/campplus/"]
    end
    
    subgraph "Infrastructure"
        Frontend["Audio Frontend (WavFrontend, Fbank)<br/>funasr/frontend/"]
        Dataset["Datasets and Samplers<br/>funasr/datasets/"]
        ModelHub["Model Download & Registry (ModelScope, HF)<br/>funasr/download/"]
    end

    AutoModel --> ModelHub
    AutoModel --> Task
    Task --> SenseVoice
    Task --> Paraformer
    Task --> LLM_ASR
    Task --> Diarization
    Trainer --> Task
    Task --> Dataset
    Dataset --> Frontend
    OpenAI_API --> AutoModel
```

### Description of Layers

| Layer           | Role                                            | Key Code Entities                          |
|-----------------|-------------------------------------------------|-------------------------------------------|
| **Interface**   | User-facing model loading, inference APIs and CLI utilities | `AutoModel` ([funasr/auto/auto_model.py]()), `AutoModelVLLM` ([funasr/auto/auto_model_vllm.py]()), `funasr-server` ([examples/openai_api/]()) |
| **Core Logic**  | Defining tasks, training loops, distributed training, and model export | `AbsTask` ([funasr/tasks/abs_task.py]()), `Trainer` ([funasr/train/trainer.py]()), `export` ([funasr/export/]) |
| **Model Zoo**   | Neural network implementations for ASR, VAD, diarization, punctuation, emotion | SenseVoice ([funasr/models/sense_voice/]), Paraformer ([funasr/models/paraformer/]), Fun-ASR-Nano ([funasr/models/llm_asr/]), CAM++ ([funasr/models/campplus/]) |
| **Infrastructure** | Audio input pipeline, dataset abstractions, and hub integration for model downloading | Frontend ([funasr/frontend/]), datasets ([funasr/datasets/]), model hub ([funasr/download/]) |

Sources: [setup.py:141-152](), [README.md:41-78](), [funasr/__init__.py:76-77]()

---

## Core Components

### AutoModel System

`AutoModel` is the primary Python interface for end users and developers. It encapsulates the complexities of model checkpoint downloading, device placement, preprocessing, and multi-model orchestration (such as VAD and speaker diarization).

#### Usage Example

```python
from funasr import AutoModel

model = AutoModel(
    model="iic/SenseVoiceSmall", 
    vad_model="fsmn-vad", 
    spk_model="cam++", 
    device="cuda"
)
result = model.generate(input="audio.wav")
```

- Takes inputs like raw audio file paths or URLs.
- Performs VAD segmentation, speech transcription, optional speaker diarization.
- Outputs structured results including text, timestamps, speaker labels, and optionally punctuation and emotion tags.

This pipeline abstracts the internal sequencing of multiple models, allowing a single user call to produce rich multi-modal output suitable for production needs.

Sources: [README.md:81-92](), [funasr/__init__.py:76-77]()

---

### Deployment Matrix

FunASR supports multiple deployment modes to balance ease, latency, throughput, and integration goals.

#### Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Deployment Modes"
        PythonAPI["Python API (AutoModel.generate())"]
        OpenAIAPI["OpenAI-Compatible API Server"]
        VLLM["vLLM Acceleration for LLM-ASR"]
        WebSocket["Runtime WebSocket Streaming Server"]
        EdgeRuntime["Edge Runtime (llama.cpp/GGUF)"]
    end

    subgraph "Code Components"
        AutoModelCode["funasr.auto.auto_model.AutoModel"]
        OpenAI_Server["examples/openai_api/server.py"]
        AutoModelVLLM["funasr.auto.auto_model_vllm.AutoModelVLLM"]
        WsServer["runtime/websocket/funasr-wss-server"]
        LlamaCppRuntime["runtime/llamacpp/"]
    end

    PythonAPI --> AutoModelCode
    OpenAIAPI --> OpenAI_Server
    VLLM --> AutoModelVLLM
    WebSocket --> WsServer
    EdgeRuntime --> LlamaCppRuntime
```

| Deployment Mode                   | Implementation                                  | Use Case Description                             |
|---------------------------------|------------------------------------------------|-------------------------------------------------|
| **Python API**                  | `AutoModel.generate()`                          | For batch scripts, research experiments, and minimal setup [docs/deployment_matrix.md:10]() |
| **OpenAI-Compatible API Server** | `funasr-server` (FastAPI)                      | Production-ready API for private speech services, AI/voice agents, SDK integrations [examples/openai_api/README.md:5-12]() |
| **vLLM Acceleration**           | `AutoModelVLLM`                                | High throughput LLM-based ASR decoding using tensor parallelism [docs/vllm_guide.md]() |
| **Runtime WebSocket Server**    | `funasr-wss-server`                            | Real-time streaming transcription, live captions [runtime/readme.md]() |
| **Edge Runtime (llama.cpp)**    | `llama.cpp` based GGUF quantized model runtime | CPU/GPU/Vulkan embedded scenarios without Python dependencies |

Sources: [docs/deployment_matrix.md:5-20](), [examples/openai_api/README.md:5-12]()

---

## Model Ecosystem

FunASR integrates diverse model architectures tailored for different tasks related to speech recognition and beyond.

| Model Family              | Capabilities                                        | Source Directory                              |
|---------------------------|---------------------------------------------------|-----------------------------------------------|
| **SenseVoiceSmall**       | Multilingual ASR with built-in emotion and audio event recognition support | `funasr/models/sense_voice/`                    |
| **Paraformer**            | Non-autoregressive efficient ASR with punctuation restoration and streaming support | `funasr/models/paraformer/`                      |
| **Fun-ASR-Nano (LLM-ASR)** | Large Language Model powered ASR (Qwen3-based), multilingual including dialects | `funasr/models/llm_asr/`                         |
| **FSMN-VAD**              | Voice Activity Detection                            | `funasr/models/fsmn_vad/`                        |
| **CAM++ / ERes2Net**      | Speaker diarization and verification               | `funasr/models/campplus/`                        |
| **CT-Transformer**        | Punctuation Restoration                             | `funasr/models/punc/`                            |
| **Emotion2Vec**           | Speech emotion embedding and self-supervised training | `funasr/models/emotion2vec/`                      |

These models provide pipelines supporting tasks from raw speech recognition to complex audio event tagging, speaker labeling, and punctuation generation.

Sources: [README.md:156-170](), [README_zh.md:156-170]()

---

## Code Structure and Entry Points

The repository is structured to support both academic research and industry-scale applications.

### Repository Map

```mermaid
graph LR
    Root["FunASR/ (Root)"]
    Root --> CorePkg["funasr/ (Core Python Package)"]
    Root --> Runtime["runtime/ (C++ / ONNX runtimes)"]
    Root --> Examples["examples/ (Example Apps and Notebooks)"]
    
    CorePkg --> Auto["auto/ (AutoModel interfaces)"]
    CorePkg --> Models["models/ (Model implementations)"]
    CorePkg --> Train["train/ (Training code)"]
    CorePkg --> Tasks["tasks/ (Task abstractions)"]
    CorePkg --> Datasets["datasets/ (Audio datasets and samplers)"]
    CorePkg --> Frontend["frontend/ (Audio feature extraction)"]
    CorePkg --> Download["download/ (Model Hub integration)"]

    Examples --> OpenAIAPI["openai_api/ (OpenAI-Compatible API server)"]
    Examples --> MCPServer["mcp_server/ (Agent integration server)"]
```

### Command Line Interface (CLI) Brief

- `funasr-server` — Launches the OpenAI-compatible FastAPI speech API server [examples/openai_api/README.md:11]().
- `funasr-train` — Entrypoint for training and fine-tuning models [setup.py:178-184]().
- `funasr-export` — Convert PyTorch models to ONNX or TorchScript for optimized deployment [setup.py:185]().

These CLI entry points invoke modules in `funasr` core to load models, run training loops, serve real-time or batch transcription services.

Sources: [setup.py:141-154](), [funasr/__init__.py:1-80]()

---

## Getting Started Summary

Minimal installation and quickstart:

```bash
pip install funasr
```

Basic inference program:

```python
from funasr import AutoModel

model = AutoModel(model="FunAudioLLM/Fun-ASR-Nano-2512", device="cuda")
result = model.generate(input="https://isv-data.oss-cn-hangzhou.aliyuncs.com/ics/MaaS/ASR/test_audio/asr_example_zh.wav")
print(result[0]["text"])
```

Users can then explore related tutorial pages:

- **[Getting Started](2)**: Installation, setup, and first runs.
- **[Core Architecture](3)**: Design details of AutoModel, training, inference, and model hub integration.
- **[Runtime and Deployment](4)**: Details on deployment modes including API server, WebSocket streaming, C++ runtimes, Docker, and OpenAI-compatible services.
- **[Model Architectures](5)**: Deep dives into SenseVoice, Paraformer, LLM-ASR, VAD, emotion, and diarization models.
- **[Data Processing Pipeline](6)**: Audio loading, feature extraction, dataset samplers, and postprocessing.

This page serves as the technical compass for navigating the FunASR codebase, helping users bridge from research concepts to robust production deployment.

Sources: [README.md:35-45](), [README.md:136-140]()

---

# End of Overview

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/installation/docker.md](docs/installation/docker.md)
- [docs/installation/docker_zh.md](docs/installation/docker_zh.md)
- [docs/installation/installation.md](docs/installation/installation.md)
- [docs/installation/installation_zh.md](docs/installation/installation_zh.md)
- [docs/reference/FQA.md](docs/reference/FQA.md)
- [docs/reference/application.md](docs/reference/application.md)
- [docs/reference/build_task.md](docs/reference/build_task.md)
- [docs/reference/papers.md](docs/reference/papers.md)
- [funasr/utils/version_checker.py](funasr/utils/version_checker.py)

</details>



This page covers the installation and setup procedures for FunASR. It details various installation methods, system requirements, dependency management, and how to verify the installation. For runtime deployment options including Docker containers and servers, see [Runtime and Deployment](#4). For quick start examples after installation, see [Quick Start Guide](#2.2).

## Overview

FunASR is designed to be flexible for a variety of user needs and environments. Supported installation methods include:

- **pip installation**: Quick setup suitable for inference and fine-tuning.
- **Source installation**: For users who want to customize or contribute.
- **Docker deployment**: Containerized environment for consistent production deployment.
- **OpenAI-Compatible Server installation**: For deploying the server with standard API integration.
- **Colab/Cloud**: Zero-configuration browser-based environment.

## System Requirements

FunASR depends on specific system components to function correctly and efficiently.

### Minimum Software Requirements

| Component       | Requirement           | Notes                                       |
|-----------------|-----------------------|---------------------------------------------|
| **Python**      | >= 3.7.0              | Specified in [setup.py:133]()              |
| **PyTorch**     | Matching CUDA version* | Core dependency; install from official site or per environment [docs/reference/FQA.md:29]() |
| **Operating System** | Linux, macOS, Windows | Tested across these platforms [setup.py:145-147]() |

> *The PyTorch version must match the CUDA toolkit if GPU support is required. For CPU-only usage, install CPU versions of PyTorch.

### Hardware Recommendations

| Use Case           | CPU Cores  | Memory       | GPU Requirements         | Notes                                      |
|--------------------|------------|--------------|-------------------------|--------------------------------------------|
| **Inference (CPU)** | 4+ cores   | 8GB          | None                    | Suitable for basic speech recognition [docs/reference/FQA.md:32]() |
| **Inference (GPU)** | 8+ cores   | 16GB+        | NVIDIA GPU with CUDA    | Required for large or LLM-based ASR models [funasr/bin/_server_app.py:63-71]() |
| **Training**       | 16+ cores  | 64GB+        | Multiple GPUs preferred | For model training and fine-tuning workloads |

Sources: [setup.py:133-152](), [docs/reference/FQA.md:27-40](), [funasr/bin/_server_app.py:63-71]()

## Installation Methods Overview

This diagram summarizes how the user goals map to installation methods and code entities within the FunASR codebase.

**Installation Logic Flow**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        USER["User_Goal"]
        GOAL_INF["Inference"]
        GOAL_TRAIN["Training"]
        GOAL_PROD["Production_Deployment"]
    end

    subgraph "Code_Entity_Space"
        PIP["pip_install_funasr"]
        SOURCE["git_clone_plus_pip_e"]
        DOCKER["docker_run_funasr_image"]
        SETUP["setup.py"]
        INF_BIN["funasr.bin.inference:main_hydra"]
        TRAIN_BIN["funasr.bin.train:main_hydra"]
        SERVER_BIN["funasr.bin.server:main"]
    end

    USER --> PIP
    USER --> SOURCE
    USER --> DOCKER

    PIP --> SETUP
    SOURCE --> SETUP
    
    SETUP --> INF_BIN
    SETUP --> TRAIN_BIN
    SETUP --> SERVER_BIN

    INF_BIN --> GOAL_INF
    TRAIN_BIN --> GOAL_TRAIN
    SERVER_BIN --> GOAL_PROD
    DOCKER --> GOAL_PROD
```

Sources: [setup.py:153-167](), [docs/reference/FQA.md:5-25]()

## Core Installation

### Method 1: Install from PyPI

The easiest way to install FunASR for general use is via pip. This installs the stable release along with core dependencies.

```bash
pip3 install -U funasr
```

This installs dependencies specified in the package metadata, including:

- `scipy>=1.4.1` for numerical processing [setup.py:14]()
- `librosa` for audio processing [setup.py:15]()
- `soundfile>=0.12.1` for audio I/O [setup.py:16]()
- `PyYAML>=5.1.2` for configuration parsing [setup.py:18]()
- `modelscope` and `huggingface_hub` for model hub integrations [setup.py:24-25]()
- `kaldiio>=2.17.0` for Kaldi format support [setup.py:31]()
- `sentencepiece` for text tokenization [setup.py:30]()

Sources: [docs/reference/FQA.md:9-11](), [setup.py:11-44]()

### Method 2: Install from Source

For advanced users who want the latest code or want to customize FunASR, clone the repository and install in editable mode.

```bash
git clone https://github.com/modelscope/FunASR.git
cd FunASR
pip3 install -e ./
```

Loading entry points for command line utilities is defined in [setup.py:111-168](), enabling these commands:

| Command        | Description                            | Code Reference                 |
|----------------|------------------------------------|-------------------------------|
| `funasr`       | Run inference using Hydra configs   | `funasr.bin.inference:main_hydra` |
| `funasr-server`| Launch OpenAI-compatible API server | `funasr.bin.server:main`       |
| `funasr-train` | Train or fine-tune models            | `funasr.bin.train:main_hydra`  |
| `funasr-export`| Model export tooling                 | `funasr.bin.export:main_hydra` |
| `scp2jsonl`    | Data conversion utility              | `funasr.datasets.audio_datasets.scp2jsonl:main_hydra` |

Sources: [docs/reference/FQA.md:13-19](), [setup.py:153-167]()

## Optional Dependencies and Feature Groups

FunASR leverages a modular dependency setup allowing the user to install only necessary features:

| Feature Group  | Contents/Key Packages                          | Purpose/Use Case                    | Setup.py Lines              |
|----------------|-----------------------------------------------|-----------------------------------|----------------------------|
| `train`        | `editdistance`                                | Evaluation during training         | [setup.py:46-48]()         |
| `llm`          | `transformers>=4.32.0`, `accelerate`, `einops`, `tiktoken` | LLM-backed ASR models               | [setup.py:86-96]()         |
| `test`         | `pytest`, `mock`, `black`, `flake8`          | Testing and linting                | [setup.py:62-74]()         |
| `all`          | `openai-whisper`, `fairscale`, `torch_optimizer` | Full set of extended dependencies  | [setup.py:51-57]()         |

Example install commands:

```bash
# For training support
pip3 install -U "funasr[train]"

# For LLM-based model support like Fun-ASR-Nano
pip3 install -U "funasr[llm]"

# For OpenAI server dependencies
pip3 install funasr fastapi uvicorn python-multipart
```

Sources: [setup.py:46-105](), [docs/reference/FQA.md:21-25]()

## Docker Installation

Docker allows running FunASR inside fully-configured containers, making deployment easier and consistent across environments.

### Docker Installation and Setup

- Follow the platform-specific instructions to install Docker:

  - Ubuntu:
    ```shell
    curl -fsSL https://test.docker.com -o test-docker.sh
    sudo sh test-docker.sh
    ```
  - Debian:
    ```shell
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    ```
  - CentOS:
    ```shell
    curl -fsSL https://get.docker.com | bash -s docker --mirror Aliyun
    ```
  - MacOS:
    ```shell
    brew install --cask --appdir=/Applications docker
    ```
  - Windows: Refer to official Docker docs.

- Start Docker service:

```shell
sudo systemctl start docker
```

Sources: [docs/installation/docker.md:7-34]()

### Docker Images and Usage

| Variant | Docker Image Registry Path                                                                                 |
|---------|-----------------------------------------------------------------------------------------------------------|
| CPU     | `registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.1`                       |
| GPU     | `registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-py38-torch1.11.0-tf1.15.5-1.8.1`|

Pull the image:

```shell
sudo docker pull <image-name>:<tag>
```

Run container:

- CPU:
```shell
sudo docker run -itd --name funasr -v <local_dir:dir_in_docker> <image-name>:<tag> /bin/bash
```

- GPU (with NVIDIA support):
```shell
sudo docker run -itd --gpus all --name funasr -v <local_dir:dir_in_docker> <image-name>:<tag> /bin/bash
```

Attach to running container:

```shell
sudo docker exec -it funasr /bin/bash
```

Stop container:

```shell
sudo docker stop funasr
```

Sources: [docs/installation/docker.md:35-71]()

## Verification and Troubleshooting

### Version Check

FunASR provides a utility to check if the installed version is up to date compared to the PyPI release. The helper function compares the semantic version string of the current package with the latest artifact on PyPI using the `requests` library.

```python
from funasr.utils.version_checker import check_for_update
check_for_update()
```

It displays output regarding current version and notifies if an update is available.

Sources: [funasr/utils/version_checker.py:1-43]()

### Common Troubleshooting Tips

- If model downloads are slow or fail, switch between ModelScope and Hugging Face hubs based on your network environment.
- Ensure your Python and PyTorch versions are compatible (Python >=3.8 recommended; PyTorch matching your CUDA version if GPU is used).
- If running the OpenAI-compatible API server, install `fastapi`, `uvicorn`, and `python-multipart`.
- Address port conflicts by specifying the `--port` option on server start.
- For CUDA errors, check GPU driver versions, CUDA compatibility, and PyTorch CUDA availability.
- On Mac M1, some packages (like `cffi`) need forced architecture compilation; uninstall and reinstall with architecture flags.
- Before using Docker GPU containers, verify NVIDIA drivers and NVIDIA Container Toolkit installation on your host.

Sources: [docs/reference/FQA.md:41-81](), [funasr/bin/server.py:32-42]()

---

# Additional Diagrams

## Installation Methods and Commands in Code Entity Space

```mermaid
graph LR
  PIP[("pip install funasr")]
  SOURCE[("git clone + pip install -e")]
  DOCKER[("docker run funasr image")]
  SETUP[("setup.py")]

  INF_BIN[("funasr.bin.inference:main_hydra")]
  TRAIN_BIN[("funasr.bin.train:main_hydra")]
  SERVER_BIN[("funasr.bin.server:main")]

  PIP --> SETUP
  SOURCE --> SETUP
  SETUP --> INF_BIN
  SETUP --> TRAIN_BIN
  SETUP --> SERVER_BIN

  DOCKER --> SERVER_BIN
```

## Dependency and Version Checking Flow

```mermaid
graph LR
  FUNASR_CORE[("funasr package")]
  VERSION_TXT[("funasr/version.txt")]
  UTILS_VER_CHECK[("funasr.utils.version_checker")]
  PYPI[("PyPI Repository")]

  FUNASR_CORE --> VERSION_TXT
  FUNASR_CORE --> UTILS_VER_CHECK
  UTILS_VER_CHECK --> PYPI
```

Sources: [funasr/utils/version_checker.py:1-43](), [setup.py:11-44]()

---

This completes the Installation and Setup guide for FunASR, detailing installation pathways, dependency management, and verification tools to get started smoothly with the toolkit.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [docs/cli.md](docs/cli.md)
- [docs/model_selection_ja.md](docs/model_selection_ja.md)
- [docs/model_selection_ko.md](docs/model_selection_ko.md)
- [examples/colab/README.md](examples/colab/README.md)
- [examples/colab/README_ja.md](examples/colab/README_ja.md)
- [examples/colab/README_ko.md](examples/colab/README_ko.md)
- [examples/colab/README_zh.md](examples/colab/README_zh.md)
- [examples/dify/README.md](examples/dify/README.md)
- [funasr/cli.py](funasr/cli.py)
- [funasr/version.txt](funasr/version.txt)
- [setup.py](setup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)

</details>



This guide provides minimal working examples to get you started with FunASR quickly. It covers basic inference and training workflows using pre-trained models with minimal configuration. For installation, please refer to [Installation and Setup (2.1)](../2.1/). For production deployment options, see [Runtime and Deployment (4)]. For detailed model architectures, see [Model Architectures (5)].

---

## Prerequisites

- **Python**: version 3.8 or above is required.  
- **PyTorch**: version 1.13 or above recommended.  
- **FunASR installation**: installable via pip or source.  

```bash
pip install torch torchaudio
pip install funasr
```

> **Note**: For GPU usage, install PyTorch using the official [pytorch.org](https://pytorch.org/get-started/locally/) instructions matching your CUDA driver. Verify GPU availability by running:

```bash
python -c "import torch; print(torch.cuda.is_available())"
```

Only specify `device="cuda"` if that prints `True`. Otherwise use `device="cpu"` or reinstall correct PyTorch CUDA wheels.

Sources: [README.md:36-54](), [funasr/auto/auto_model.py:148](), [README_zh.md:146]()

---

## Inference Quick Start

FunASR offers two main inference methods: via a command-line interface (CLI) or Python API.

### 1. Command-Line Interface (CLI)

The `funasr` CLI provides an easy way to run inference on audio files, using default or user-chosen models.

```bash
funasr audio.wav --model paraformer --vad_model fsmn-vad --punc_model ct-punc
```

**What happens internally?**

- The CLI parses your input arguments and selects model configuration [funasr/cli.py:10-15]()  
- Loads the requested ASR model plus optional VAD and punctuation models using the `AutoModel` class [funasr/auto/auto_model.py:182-193]()  
- Runs inference on the supplied audio files and outputs transcription results [funasr/auto/auto_model.py:219]()  

#### CLI Inference Execution Flow Diagram

```mermaid
graph LR
    CLI["funasr CLI"]
    AutoModel["AutoModel class (funasr/auto/auto_model.py)"]
    ModelRegistry["tables.model_classes registry"]
    ModelHub["ModelScope / HuggingFace Hubs"]
    LoadedModels["Loaded ASR, VAD, Punc models"]
    Generate["model.generate() Method"]
    Output["Transcription Output"]
    
    CLI --> AutoModel
    AutoModel --> ModelRegistry
    AutoModel --> ModelHub
    ModelHub --> LoadedModels
    LoadedModels --> AutoModel
    AutoModel --> Generate
    Generate --> Output
```

Sources: [funasr/cli.py:9-180](), [funasr/auto/auto_model.py:182-219]()

---

### 2. Python API Interface

For programmatic usage or integration, use the `AutoModel` Python class:

```python
from funasr import AutoModel

# Initialize the pipeline with ASR + VAD + Speaker + Punc models
model = AutoModel(
    model="iic/SenseVoiceSmall",
    vad_model="fsmn-vad",
    spk_model="cam++",
    device="cuda"
)

# Run inference on an audio file or URL
results = model.generate(input="https://isv-data.oss-cn-hangzhou.aliyuncs.com/ics/MaaS/ASR/test_audio/asr_example_zh.wav")

print(results[0]["text"])
```

**Pipeline explanation:**

- `AutoModel` acts as a unified interface wrapping a configurable set of models: ASR, VAD (Voice Activity Detection), speaker diarization, and punctuation restoration [funasr/auto/auto_model.py:182-219]()  
- The `generate()` method accepts various input types (`wav` path, URL, raw waveform ndarray, bytes) and handles audio loading and batching internally [funasr/auto/auto_model.py:102-137]()  
- The pipeline returns structured results including transcription text, speaker labels (when enabled), timestamps, and punctuation [README.md:80-92]()

Sources: [README.md:79-92](), [funasr/auto/auto_model.py:102-219]()

---

## Common Model Quick Examples

### A. SenseVoiceSmall: Multilingual + Emotion + Speaker

Best CPU-friendly model for 5 languages, with multi-task output including speaker diarization [README.md:69-90]().

```python
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

model = AutoModel(
    model="iic/SenseVoiceSmall",
    vad_model="fsmn-vad",
    spk_model="cam++",
    device="cuda"
)

result = model.generate(input="asr_example_zh.wav")

for segment in result[0]["sentence_info"]:
    print(f"[{segment['start']/1000:.1f}s] Speaker {segment['spk']}: {rich_transcription_postprocess(segment['sentence'])}")
```

Output example with speaker IDs and timestamps:

```
[0.6s] Speaker 0: 欢迎大家来体验达摩院推出的语音识别模型
```

Sources: [README.md:79-95](), [funasr/utils/postprocess_utils.py:1-20]()

---

### B. Fun-ASR-Nano: LLM-based Multilingual ASR (GPU recommended)

High accuracy and speed for Chinese, English, Japanese, and Chinese dialects using an LLM ASR architecture [README.md:56-67]().

```python
from funasr import AutoModel

model = AutoModel(model="FunAudioLLM/Fun-ASR-Nano-2512", device="cuda")
result = model.generate(input="asr_example_zh.wav")

print(result[0]["text"])
```

---

### C. vLLM-Accelerated Batch Inference for Fun-ASR-Nano

For high-throughput batch transcription use the vLLM wrapper to accelerate encoding & decoding [README.md:102-111]().

```python
from funasr.auto.auto_model_vllm import AutoModelVLLM

model = AutoModelVLLM(model="FunAudioLLM/Fun-ASR-Nano-2512", tensor_parallel_size=1)
results = model.generate(["audio1.wav", "audio2.wav"], language="auto")
```

Sources: [README.md:56-111]()

---

### D. Streaming Recognition with Paraformer (Online Audio)

Streaming ASR example with chunk-wise audio feeding and cache management for low-latency transcription [README_zh.md:102-127]():

```python
from funasr import AutoModel
import soundfile

model = AutoModel(model="paraformer-zh-streaming")
speech, rate = soundfile.read("asr_example.wav")
chunk_stride = 960  # e.g., 600ms strides @16kHz

cache = {}
for idx in range(0, len(speech), chunk_stride):
    chunk = speech[idx:idx+chunk_stride]
    is_final = (idx + chunk_stride >= len(speech))
    result = model.generate(input=chunk, cache=cache, is_final=is_final, chunk_size=[0, 10, 5])
    print(result)
```

Sources: [README_zh.md:161-175]()

---

## AutoModel Initialization and Parameters

`AutoModel` wraps the entire speech processing pipeline, managing model loading and pipeline flow.

```mermaid
graph TD
    UserInput["User kwargs (model, vad_model, spk_model, etc.)"]
    HubChoice["Select hub: 'ms' (ModelScope) or 'hf' (HuggingFace)"]
    Download["download_model() (checks local cache or fetches)"]
    ModelRegistry["Look up model classes in tables.model_classes"]
    LoadModel["load_pretrained_model() instance creation"]
    AutoModelInstance["Returns AutoModel instance"]
    GenerateCall["Call generate() with input"]
    Pipeline["Inference pipeline: ASR -> VAD -> Speaker -> Punctuation"]
    FinalOutput["Transcription + Metadata"]
    
    UserInput --> HubChoice
    HubChoice --> Download
    Download --> ModelRegistry
    ModelRegistry --> LoadModel
    LoadModel --> AutoModelInstance
    AutoModelInstance --> GenerateCall
    GenerateCall --> Pipeline
    Pipeline --> FinalOutput
```

### Important `AutoModel` parameters:

| Parameter         | Type    | Default       | Description                                           |
|-------------------|---------|---------------|-----------------------------------------------------|
| `model`           | string  | *required*    | Model name, alias, or local path                     |
| `device`          | string  | `"cuda:0"` or auto detect | Device: `"cuda:0"`, `"cpu"`, `"mps"`, `"npu:0"`    |
| `hub`             | string  | `"ms"`        | Model hub: `"ms"` (ModelScope) or `"hf"` (HuggingFace) |
| `vad_model`       | string  | `None`        | VAD model for speech segmentation                    |
| `spk_model`       | string  | `None`        | Speaker verification or diarization model            |
| `punc_model`      | string  | `None`        | Punctuation restoration model                         |
| `ncpu`            | int     | 4             | Number of CPU threads for audio decoding             |

Detailed parameter usage is in [funasr/auto/auto_model.py:182-219]().

Sources: [funasr/auto/auto_model.py:182-219](), [README.md:36-92]()

---

## Deployment Quick Start

### OpenAI-Compatible API Server

Run FunASR as an OpenAI Whisper API-compatible server for easy integration with existing LLM workflows [examples/openai_api/README.md]().

```bash
pip install funasr fastapi uvicorn python-multipart
funasr-server --model sensevoice --device cuda --port 8000
```

Test the API endpoint:

```bash
curl -X POST http://localhost:8000/v1/audio/transcriptions \
  -F file=@sample.wav \
  -F model=sensevoice
```

This server wraps `AutoModel` inference and supports concurrent requests with OpenAI-compatible JSON responses including speaker and timestamp info when enabled.

Sources: [examples/openai_api/README.md:9-15](), [README.md:113-117]()

---

## Training and Fine-tuning Quick Start

To fine-tune models on your own datasets, follow these steps:

### 1. Prepare Data in JSONL Format

FunASR expects training data as JSON lines with source audio and target transcriptions. Use `scp2jsonl` tool to convert Kaldi-style `wav.scp` + `text` files:

```bash
scp2jsonl ++scp_file_list='["wav.scp", "text.txt"]' ++data_type_list='["source", "target"]' ++jsonl_file_out="train.jsonl"
```

### 2. Run Training Command

Invoke training using CLI provided by FunASR:

```bash
funasr-train ++model=paraformer-zh \
  ++train_data_set_list=train.jsonl \
  ++valid_data_set_list=val.jsonl \
  ++output_dir=./outputs
```
This command loads the model, data, and training configuration automatically, starting model optimization.

Sources: [funasr/auto/auto_model.py:131-134](), [docs/deployment_matrix_zh.md:10-18]()

---

## Summary and Next Steps

- **Try inference** first with `funasr` CLI or Python `AutoModel` examples.  
- **Experiment with models** like SenseVoiceSmall for multilingual CPU inference or Fun-ASR-Nano for cutting-edge LLM ASR on GPU.  
- **Explore the streaming mode** for real-time transcription with Paraformer models.  
- For deployment, **run the OpenAI-compatible server** for easy integration with AI agents and workflows.  
- When ready to train or fine-tune, use provided CLI tools after converting data to JSONL format.

This guide should help you get running quickly and build confidence for advanced use cases. For more details, consult related wiki sections on installation, model architectures, training, and deployment.

---

# Appendix: Key Files & Classes Associated With Quick Start

```mermaid
graph TD
    README["README.md (Quick Start snippets)"]
    CLI["funasr/cli.py (lines 1-180)"]
    AutoModel["funasr/auto/auto_model.py (lines 100-220)"]
    AutoModelVLLM["funasr/auto/auto_model_vllm.py"]
    Postprocess["funasr/utils/postprocess_utils.py"]
    TrainingCLI["funasr/bin/train.py"]
    S2J["funasr/datasets/audio_datasets/scp2jsonl.py"]

    README --> CLI
    CLI --> AutoModel
    AutoModel --> AutoModelVLLM
    AutoModel --> Postprocess
    TrainingCLI --> S2J
```

Sources: [README.md:30-100](), [funasr/cli.py:1-180](), [funasr/auto/auto_model.py:100-220](), [funasr/auto/auto_model_vllm.py](), [funasr/utils/postprocess_utils.py](), [funasr/bin/train.py](), [funasr/datasets/audio_datasets/scp2jsonl.py]()

---

This completes the quick start guide for FunASR, enabling you to perform speech recognition inference and begin model fine-tuning with minimal setup. For further exploration, see the detailed sections linked above for complete architecture and deployment flexibility. Happy transcribing!

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/register.py](funasr/register.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the core architectural components and design principles underlying FunASR. The page introduces the major subsystems—such as the registry system, model building mechanism, training infrastructure, and inference pipeline—and how they interrelate within the toolkit. Deep technical details and usage specifics belong to the child pages, which cover:

- Model loading and unified interface: see [AutoModel System](#3.1)
- Training loop, distributed training, and checkpointing: see [Training Infrastructure](#3.2)
- End-to-end inference with VAD and punctuation: see [Inference Pipeline](#3.3)
- Integration with external model hubs and version handling: see [Model Repository Integration](#3.4)

## Architectural Overview

FunASR adopts a modular design with a centralized registry pattern, enabling flexible model and component management. This approach facilitates seamless integration of various models, data pipelines, and utility modules, supporting both training and inference workflows efficiently.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "User Interface"
        AutoModel["AutoModel<br/>funasr/auto/auto_model.py"]
        TrainEntry["trainer.py<br/>funasr/train_utils/trainer.py"]
    end
    
    subgraph "Component Registry"
        Tables["tables (RegisterTables)<br/>funasr/register.py"]
        ModelRegistry["model_classes"]
        DatasetRegistry["dataset_classes"]
        SamplerRegistry["batch_sampler_classes"]
        FrontendRegistry["frontend_classes"]
        TokenizerRegistry["tokenizer_classes"]
    end
    
    subgraph "Core Components"
        ModelBuilder["AutoModel.build_model()"]
        Trainer["Trainer<br/>funasr/train_utils/trainer.py"]
        Dataset["Dataset Classes<br/>funasr/register.py"]
        Frontend["AutoFrontend<br/>funasr/auto/auto_frontend.py"]
    end
    
    subgraph "Model Layer"
        Models["Model Implementations<br/>CAMPPlus, Paraformer, etc."]
        Encoder["encoder_classes"]
        Decoder["decoder_classes"]
        Predictor["predictor_classes"]
    end
    
    subgraph "Utilities"
        LoadPretrained["load_pretrained_model<br/>funasr/train_utils/load_pretrained_model.py"]
        TSUtils["timestamp_tools<br/>funasr/utils/timestamp_tools.py"]
    end
    
    AutoModel --> ModelBuilder
    AutoModel --> Tables
    
    ModelBuilder --> Tables
    ModelBuilder --> Models
    
    Tables --> ModelRegistry
    Tables --> DatasetRegistry
    Tables --> SamplerRegistry
    Tables --> FrontendRegistry
    Tables --> TokenizerRegistry
    
    ModelRegistry --> Models
    DatasetRegistry --> Dataset
    
    Models --> Encoder
    Models --> Decoder
    Models --> Predictor
    
    ModelBuilder --> LoadPretrained
    AutoModel --> TSUtils
```

This diagram illustrates how the user-facing classes (`AutoModel` for model loading/inference, `trainer.py` for training) rely on the central `tables` registry to discover and instantiate models, datasets, samplers, frontends, and tokenizers. Core components like datasets and frontends integrate closely with model classes. Utility modules handle loading of pretrained weights and time-stamping functions.

**Sources:** [funasr/auto/auto_model.py:182-194](), [funasr/register.py:1-92](), [funasr/train_utils/load_pretrained_model.py:1-104]()

### Component Instantiation Flow

FunASR employs a registry-based factory pattern for component creation:

```mermaid
graph LR
    subgraph "Configuration"
        Config["Config Dict/YAML<br/>{model: 'CAMPPlus',<br/>model_conf: {...}}"]
    end
    
    subgraph "Registration Phase"
        Decorator["@tables.register<br/>('model_classes', 'CAMPPlus')"]
        ClassDef["class CAMPPlus(nn.Module)"]
        Registry["tables.model_classes<br/>{'CAMPPlus': ClassRef}"]
    end
    
    subgraph "Instantiation Phase"
        Lookup["tables.model_classes.get<br/>('CAMPPlus')"]
        Factory["ModelClass(**model_conf)"]
        Instance["Model Instance"]
    end
    
    Config --> Lookup
    Decorator --> ClassDef
    ClassDef --> Registry
    Registry --> Lookup
    Lookup --> Factory
    Factory --> Instance
```

Models and other components register themselves with string keys via decorators. At runtime, configuration specifies the component name, leading to a lookup in the corresponding registry followed by instantiation with the provided configuration.

**Sources:** [funasr/register.py:49-89](), [funasr/models/campplus/model.py:42-43](), [funasr/auto/auto_model.py:182-200]()

## Component Registry System

The `tables` object (from `funasr/register.py`) is the core registry that maintains mappings of string keys to component classes such as models and data pipelines.

### Primary Registry Categories

| Registry Name            | Purpose                                  | Code Reference                        |
|-------------------------|------------------------------------------|-------------------------------------|
| `model_classes`          | ASR, VAD, Punctuation, Speaker models   | `tables.model_classes`               |
| `frontend_classes`       | Feature extraction (e.g., Fbank)         | `tables.frontend_classes`            |
| `tokenizer_classes`      | Text tokenization                        | `tables.tokenizer_classes`           |
| `dataset_classes`        | Dataset implementations                  | `tables.dataset_classes`             |
| `batch_sampler_classes`  | Sampling strategies for dataloaders     | `tables.batch_sampler_classes`       |
| `encoder_classes`        | Encoder modules                          | `tables.encoder_classes`              |
| `decoder_classes`        | Decoder modules                          | `tables.decoder_classes`              |

This registry pattern enables flexible extension and decouples component implementation from their usage.

**Sources:** [funasr/register.py:1-24](), [funasr/register.py:49-89]()

## Model Building Pipeline

The `AutoModel` class is the primary entry point for loading and composing models. It handles model configuration, downloading from different hubs, setup, and weight loading.

### Build Sequence in `AutoModel`

- **Configuration Resolution:** Loads model configs and downloads model files if they are not locally available, through `download_model` utility [funasr/auto/auto_model.py:182-200]().
- **Lookup and Instantiation:** Uses the registry to find the correct model class and initializes it with the resolved config.
- **Weight Loading:** Calls `load_pretrained_model` to load weights from checkpoint files with support for key renaming and layer exclusions [funasr/train_utils/load_pretrained_model.py:14-104]().
- **Multi-model Composition:** Integrates optional sub-models such as VAD, punctuation, and speaker models into a unified inference pipeline.

This design allows flexible combination of specialized model components for complex ASR scenarios.

**Sources:** [funasr/auto/auto_model.py:182-200](), [funasr/train_utils/load_pretrained_model.py:14-104](), [funasr/models/campplus/model.py:42-50]()

## Data Pipeline Architecture

FunASR supports a versatile data pipeline handling multiple input formats and data types, ensuring compatibility between training and inference.

### Data Flow Handling in `AutoModel`

- **Input Parsing:** The function `prepare_data_iterator` accepts audio data as raw bytes, file paths (local or URL), or lists, producing paired lists of keys and waveform tensors for inference iterations [funasr/auto/auto_model.py:111-179]().
- **Loading:** Audio samples are loaded via `load_audio_text_image_video`, supporting diverse formats and remote sources [funasr/auto/auto_model.py:27]().
- **Feature Extraction:** At the model level, frontends (e.g., Fbank extractor in CAMPPlus) convert raw audio samples into features used for recognition [funasr/models/campplus/model.py:181-195]().

This modular pipeline supports streamed or batch audio input, preprocessing, and model consumption seamlessly.

**Sources:** [funasr/auto/auto_model.py:111-179](), [funasr/models/campplus/model.py:181-195]()

## Multi-Model Composition in Inference

A key architectural feature is FunASR's ability to compose multiple specialized models into a unified pipeline within `AutoModel`, enabling complex processing such as segmented VAD, speech recognition, punctuation, and speaker embedding extraction.

```mermaid
graph LR
    Audio["Audio Input"] --> VAD["VAD Model<br/>(e.g., FSMN-VAD)"]
    VAD --> Segments["Audio Segments"]
    Segments --> ASR["ASR Model<br/>(e.g., Paraformer)"]
    ASR --> Text["Raw Text"]
    Text --> Punc["Punc Model<br/>(e.g., CT-Transformer)"]
    Punc --> Final["Final Transcription"]
```

The constructor of `AutoModel` can accept multiple models such as `vad_model`, `punc_model`, and `spk_model`, enabling sequential or parallel invocation. This supports features like voice activity detection for segmenting speech, ASR on segments, punctuation restoration for readable text output, and speaker embedding extraction with specialized speaker models like CAMPPlus.

This composability simplifies building complex ASR inference workflows in a single interface.

**Sources:** [funasr/auto/auto_model.py:182-200](), [funasr/models/campplus/model.py:42-50]()

---

**Page Sources:**  
[funasr/auto/auto_model.py:1-200](),  
[funasr/register.py:1-92](),  
[funasr/train_utils/load_pretrained_model.py:1-104](),  
[funasr/models/campplus/model.py:42-196](),  
[funasr/utils/timestamp_tools.py:125-161]()

---

# Page: AutoModel System

# AutoModel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/industrial_data_pretraining/fsmn_kws_mt/convert.py](examples/industrial_data_pretraining/fsmn_kws_mt/convert.py)
- [examples/industrial_data_pretraining/fsmn_kws_mt/convert.sh](examples/industrial_data_pretraining/fsmn_kws_mt/convert.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/finetune.sh](examples/industrial_data_pretraining/fsmn_kws_mt/finetune.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/infer.sh](examples/industrial_data_pretraining/fsmn_kws_mt/infer.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/infer_from_local.sh](examples/industrial_data_pretraining/fsmn_kws_mt/infer_from_local.sh)
- [funasr/__init__.py](funasr/__init__.py)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/download/download_model_from_hub.py](funasr/download/download_model_from_hub.py)
- [funasr/models/campplus/__init__.py](funasr/models/campplus/__init__.py)
- [funasr/models/campplus/cluster_backend.py](funasr/models/campplus/cluster_backend.py)
- [funasr/models/campplus/components.py](funasr/models/campplus/components.py)
- [funasr/models/campplus/model.py](funasr/models/campplus/model.py)
- [funasr/models/campplus/template.yaml](funasr/models/campplus/template.yaml)
- [funasr/models/campplus/utils.py](funasr/models/campplus/utils.py)
- [funasr/models/e_paraformer/model.py](funasr/models/e_paraformer/model.py)
- [funasr/models/fsmn_kws_mt/model.py](funasr/models/fsmn_kws_mt/model.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/register.py](funasr/register.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_auto_model.py](tests/test_auto_model.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_top_level_import.py](tests/test_top_level_import.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

The AutoModel system is FunASR's unified interface for loading, initializing, and executing speech recognition models from various sources. It provides a simplified API that abstracts away the complexities of model downloading, configuration, registration, and inference execution. The `AutoModel` class serves as the primary entry point for both inference and training workflows.

For in-depth understanding of the model registration and building mechanisms, refer to [Model Registration System](#9.1). For more details on specific model architectures, consult [Model Architectures](#5). For deployment considerations, see [Runtime and Deployment](#4).

---

## Core Architecture

The `AutoModel` system integrates multiple subsystems to offer a seamless model loading and inference experience, supporting model acquisition from various hubs, version and configuration management, and registry-based model construction.

### System Overview Diagram

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code<br/>(demo.py or train.py)"]
        CLICommand["CLI Command<br/>funasr/bin/inference.py"]
        CLITrain["CLI Train Command<br/>funasr/bin/train.py"]
    end
    
    subgraph "AutoModel Class [funasr/auto/auto_model.py]"
        AutoModelInit["AutoModel.__init__"]
        BuildModel["AutoModel.build_model<br/>(Static Method)"]
        Generate["AutoModel.generate"]
        Inference["AutoModel.inference<br/>(Standard)"]
        InferenceWithVAD["AutoModel.inference_with_vad<br/>(VAD Integrated)"]
        Export["AutoModel.export"]
    end
    
    subgraph "Model Acquisition"
        DownloadModel["download_model()<br/>funasr/download/download_model_from_hub.py"]
        NameMaps["name_maps_ms/hf/openai<br/>funasr/download/name_maps_from_hub.py"]
        LocalCache["Local Cache<br/>(~/.cache/modelscope)"]
    end
    
    subgraph "Model Construction"
        Registry["tables model registry<br/>funasr/register.py"]
        LoadPretrained["load_pretrained_model()<br/>funasr/train_utils/load_pretrained_model.py"]
    end
    
    subgraph "Auxiliary Models"
        VADModel["VAD Model (FSMN-VAD)"]
        PuncModel["Punctuation Model (CT-Transformer)"]
        SpkModel["Speaker Model (CAMPPlus)"]
    end
    
    User --> AutoModelInit
    CLICommand --> AutoModelInit
    CLITrain --> AutoModelInit
    
    AutoModelInit --> BuildModel
    BuildModel --> DownloadModel
    DownloadModel --> NameMaps
    DownloadModel --> LocalCache
    
    BuildModel --> Registry
    BuildModel --> LoadPretrained
    
    AutoModelInit --> VADModel
    AutoModelInit --> PuncModel
    AutoModelInit --> SpkModel
    
    Generate --> Inference
    Generate --> InferenceWithVAD
    AutoModelInit --> Export
```

**Figure 1: AutoModel System Architecture**

_Sources: [funasr/auto/auto_model.py:182-184](), [funasr/register.py:8-24](), [funasr/download/download_model_from_hub.py:9-41]()_

---

## Model Loading Flow

The `AutoModel` initialization process incorporates model download, configuration loading, and registry-based instantiation, with support for auxiliary models (VAD, punctuation, speaker diarization).

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant AutoModel
    participant DownloadModel
    participant Registry
    participant ModelClass
    
    User->>AutoModel: instantiate AutoModel(model="paraformer-zh", hub="ms")
    
    alt model_conf not provided
        AutoModel->>DownloadModel: download_model(**kwargs)
        DownloadModel-->>AutoModel: returns local_model_path, model_conf_dict
    end
    
    AutoModel->>AutoModel: build_model(**kwargs)
    
    AutoModel->>Registry: tables.tokenizer_classes.get(tokenizer_name)
    AutoModel->>Registry: tables.frontend_classes.get(frontend_name)
    AutoModel->>Registry: tables.model_classes.get(model_name)
    
    AutoModel->>ModelClass: instantiate model with configs
    
    opt init_param present
        AutoModel->>AutoModel: load_pretrained_model(pretrained_weights)
    end
    
    opt auxiliary models (VAD/punc/spk) enabled
        AutoModel->>AutoModel: build_model(auxiliary_model_specs)
    end
    
    AutoModel-->>User: returns initialized AutoModel instance
```

**Figure 2: Model Loading and Initialization Sequence**

_Sources: [funasr/auto/auto_model.py:194-222](), [funasr/auto/auto_model.py:237-268](), [funasr/download/download_model_from_hub.py:9-41]()_

---

## Model Building and Registry

The `AutoModel.build_model()` static method is the central factory function responsible for constructing model instances along with tokenizer, frontend, and auxiliary model components using a global registry pattern.

### Registry Pattern and Component Lookup

`funasr/register.py` defines `tables`, a collection of registries indexed by component type:

- `tables.model_classes` for model architectures
- `tables.frontend_classes` for audio frontend feature extractors
- `tables.tokenizer_classes` for tokenization modules
- `tables.dataset_classes` for dataset loaders
- `tables.vad_classes`, `tables.punc_classes`, and `tables.speaker_classes` for auxiliary models

`AutoModel` queries these dictionaries based on the `model_conf` or override kwargs to find the match.

### Component Mapping Table

| Component Type | Registry Table | AutoModel Usage Location |
|----------------|----------------|-------------------------|
| Model          | `tables.model_classes`       | [funasr/auto/auto_model.py:262-268]()          |
| Frontend       | `tables.frontend_classes`    | [funasr/auto/auto_model.py:252-261]()          |
| Tokenizer      | `tables.tokenizer_classes`   | [funasr/auto/auto_model.py:237-250]()          |
| Dataset        | `tables.dataset_classes`     | [funasr/register.py:23]()                       |

### Robust Error Reporting for Missing Components

If a requested component is not registered, `AutoModel` raises detailed errors showing:

- The model and configuration used
- The missing interface (e.g., tokenizer, frontend)
- Recorded import failure messages from the dynamic import system

This aids developers in diagnosing registration or dependency issues.

---

## Inference Execution

`AutoModel` provides multiple inference methods to support usage scenarios:

### Standard Inference (`inference()`)

- **Input Flexibility:** Accepts various input types: URLs, local file paths, raw bytes, or numpy arrays.
- **Data Normalization:** The static method `prepare_data_iterator()` standardizes inputs into iterables of `(audio_data, metadata)` tuples.
- **Batch Processing:** Inputs are grouped according to the configured `batch_size` for efficient processing.
- **Feature Extraction:** Uses the frontend module (`tables.frontend_classes`) to extract features like Fbank.
- **Model Forward:** Invokes the model’s `inference()` method which produces transcription outputs.
- **Post-Processing:** Optionally applies punctuation and hotword correction.

### VAD-Integrated Inference (`inference_with_vad()`)

- Designed for long audio containing multiple utterances.
- Uses a Voice Activity Detection (VAD) model (e.g., FSMN-VAD) to segment audio.
- Segments are optionally merged based on minimum length or signal-level criteria using `merge_vad()` and `merge_length_s()` from `vad_utils.py`.
- Optionally incorporates speaker diarization if a speaker model is configured.
- Segmented audio is passed through ASR and further processed with auxiliary models.
- Final results merge transcripts with timestamps and speaker IDs.

---

## Speaker Diarization Integration

If equipped with a speaker model (notably CAMPPlus), `inference_with_vad()` performs speaker diarization with the following flow:

```mermaid
graph LR
    VADSegments["VAD Segments"]
    SVChunk["sv_chunk() - preprocess audio segments"]
    SVPreprocess["sv_preprocess() - feature extraction"]
    SpkModel["Speaker Model inference"]
    Cluster["ClusterBackend (clustering embeddings)"]
    PostProcess["postprocess() - output formatting"]
    FinalResult["ASR Transcript + Speaker Labels"]
    
    VADSegments --> SVChunk --> SVPreprocess --> SpkModel --> Cluster --> PostProcess --> FinalResult
```

The diarization pipeline involves:

- Cut VAD segments into speaker chunks (`sv_chunk`)
- Feature extraction on these chunks (`sv_preprocess`)
- Embedding extraction from speaker model (`spk_model.inference`)
- Clustering speakers (`ClusterBackend`)
- Postprocessing outputs to align segments with speaker IDs

_Sources: [funasr/auto/auto_model.py:488-510](), [funasr/models/campplus/cluster_backend.py:10-60](), [funasr/utils/vad_utils.py:54-89]()_

---

## Export System

`AutoModel.export()` prepares models for production environments by exporting to standard formats such as ONNX.

- Moves the model to CPU and sets it to evaluation mode.
- Wraps the model and configuration, and calls `export_utils.export()` for the actual export.
- Supports various export types via the `type` argument (e.g., ONNX).
- Exported models can be deployed efficiently without loading training-specific components.

---

## Key Classes and Functions

| Name                  | Location                         | Purpose                                                      |
|-----------------------|---------------------------------|--------------------------------------------------------------|
| `AutoModel`           | [funasr/auto/auto_model.py:182]() | Central class for model loading, inference, and export       |
| `prepare_data_iterator`| [funasr/auto/auto_model.py:111]() | Converts input formats to an iterable of audio + metadata    |
| `tables`              | [funasr/register.py:8-24]()       | Global registries for component discovery and instantiation  |
| `load_pretrained_model`| [funasr/train_utils/load_pretrained_model.py:14]() | Loads model checkpoints with name mapping and exclusions      |
| `AutoFrontend`        | [funasr/auto/auto_frontend.py]()  | Unified frontend interface for audio feature extraction      |

---

## Summary

The AutoModel system in FunASR abstracts all details of model acquisition, configuration, and execution into a single flexible interface. It supports automatic downloading and caching from hubs like ModelScope and HuggingFace, handles version and configuration management with smart defaults, leverages a global registry for extensible architecture components, provides multi-modal inference with auxiliary models including VAD, punctuation, and speaker diarization, and enables easy export for production deployment.

This design encourages modularity, reuse, and easy extension by users and developers within the FunASR ecosystem.

---

_Sources:_

- [funasr/auto/auto_model.py:1-743]()
- [funasr/register.py:1-24]()
- [funasr/train_utils/load_pretrained_model.py:1-115]()
- [funasr/download/download_model_from_hub.py:9-41]()
- [funasr/utils/vad_utils.py:54-89]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/aishell/branchformer/run.sh](examples/aishell/branchformer/run.sh)
- [examples/aishell/conformer/run.sh](examples/aishell/conformer/run.sh)
- [examples/aishell/e_branchformer/run.sh](examples/aishell/e_branchformer/run.sh)
- [examples/aishell/paraformer/run.sh](examples/aishell/paraformer/run.sh)
- [examples/aishell/transformer/run.sh](examples/aishell/transformer/run.sh)
- [examples/industrial_data_pretraining/bicif_paraformer/finetune.sh](examples/industrial_data_pretraining/bicif_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/contextual_paraformer/finetune.sh](examples/industrial_data_pretraining/contextual_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_vicuna_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_vicuna_linear.yaml)
- [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune.sh](examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune.sh)
- [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh](examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/finetune.sh](examples/industrial_data_pretraining/paraformer_streaming/finetune.sh)
- [examples/industrial_data_pretraining/seaco_paraformer/finetune.sh](examples/industrial_data_pretraining/seaco_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/sense_voice/finetune.sh](examples/industrial_data_pretraining/sense_voice/finetune.sh)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/preprocessor.py](funasr/datasets/audio_datasets/preprocessor.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/datasets/llm_datasets_vicuna/__init__.py](funasr/datasets/llm_datasets_vicuna/__init__.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/optimizers/__init__.py](funasr/optimizers/__init__.py)
- [funasr/schedulers/__init__.py](funasr/schedulers/__init__.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



The training infrastructure in FunASR provides the core components for training ASR models, supporting diverse distributed training strategies (DDP, FSDP, DeepSpeed), mixed precision modes (FP16, BF16), gradient accumulation and clipping, flexible checkpointing, and validation.

This page details the key `Trainer` classes managing training workflows, distributed training support, checkpoint handling, and validation mechanisms. It links closely with data loading via samplers and dataset classes (see Data Processing Pipeline) and model handling via the AutoModel system.

---

## Trainer Infrastructure Overview

Training in FunASR is orchestrated primarily by two `Trainer` classes optimized for different distributed environments:

- `Trainer` supports standard DistributedDataParallel (DDP) and FullyShardedDataParallel (FSDP) setups.
- `Trainer` in `trainer_ds.py` extends support to incorporate DeepSpeed, a large-scale training optimization framework.

The diagram below illustrates relationships between the major training components and code artifacts:

```mermaid
graph TB
    subgraph "Entry Points"
        train_py["train.py"]
        train_ds_py["train_ds.py"]
    end
    
    subgraph "Trainer Classes"
        Trainer["Trainer<br/>funasr/train_utils/trainer.py<br/>Standard DDP/FSDP"]
        TrainerDS["Trainer<br/>funasr/train_utils/trainer_ds.py<br/>DeepSpeed Support"]
    end
    
    subgraph "Distributed Backends"
        DDP["DistributedDataParallel<br/>torch.nn.parallel.DDP"]
        FSDP["FullyShardedDataParallel<br/>torch.distributed.fsdp.FSDP"]
        DeepSpeed["DeepSpeed<br/>deepspeed.initialize()"]
    end
    
    subgraph "Training Components"
        GradScaler["GradScaler / ShardedGradScaler<br/>Mixed Precision"]
        Optimizer["torch.optim.Optimizer<br/>optim_classes registry"]
        Scheduler["LR Scheduler<br/>scheduler_classes registry"]
        DataLoader["DataLoader<br/>Batch iteration"]
    end
    
    subgraph "Checkpoint System"
        save_checkpoint["save_checkpoint()<br/>Model state + optimizer state"]
        resume_checkpoint["resume_checkpoint()<br/>Load checkpoint"]
        average_checkpoints["average_checkpoints()<br/>N-best averaging"]
    end
    
    subgraph "Training Loop"
        train_epoch["train_epoch()<br/>Forward + backward + optim"]
        validate_epoch["validate_epoch()<br/>Validation loop"]
        log["log()<br/>TensorBoard + wandb"]
    end
    
    train_py --> Trainer
    train_ds_py --> TrainerDS
    
    Trainer --> DDP
    Trainer --> FSDP
    TrainerDS --> DDP
    TrainerDS --> FSDP
    TrainerDS --> DeepSpeed
    
    Trainer --> GradScaler
    Trainer --> Optimizer
    Trainer --> Scheduler
    Trainer --> DataLoader
    
    TrainerDS --> GradScaler
    TrainerDS --> Optimizer
    TrainerDS --> Scheduler
    TrainerDS --> DataLoader
    
    Trainer --> train_epoch
    Trainer --> validate_epoch
    Trainer --> save_checkpoint
    Trainer --> resume_checkpoint
    
    TrainerDS --> train_epoch
    TrainerDS --> validate_epoch
    TrainerDS --> save_checkpoint
    TrainerDS --> resume_checkpoint
    
    save_checkpoint --> average_checkpoints
    
    train_epoch --> log
    validate_epoch --> log
```

**Sources:**  
[funasr/bin/train.py:1-266](), [funasr/bin/train_ds.py:1-245](), [funasr/train_utils/trainer.py:38-731](), [funasr/train_utils/trainer_ds.py:45-900]()

---

## Training Entry Points

FunASR provides two main training entry points, each setting up distributed training environments and initializing the model, optimizer, scheduler, and trainer.

### `train.py` — Standard Distributed Training

The standard training script [funasr/bin/train.py:61-266]():

- Parses configuration using Hydra decorators.
- Determines whether to use DistributedDataParallel (DDP) or FullyShardedDataParallel (FSDP) based on environment variables and config flags:

```python
use_ddp = "WORLD_SIZE" in os.environ and int(os.environ["WORLD_SIZE"]) > 1
use_fsdp = kwargs.get("use_fsdp", False)
if use_ddp or use_fsdp:
    dist.init_process_group(backend=kwargs.get("backend", "nccl"), init_method="env://")
    torch.cuda.set_device(local_rank)
```

- Instantiates the ASR model via `AutoModel` [line 90].
- Applies parameter freezing or LoRA-only training if configured.
- Wraps the model with DDP or FSDP accordingly.
- Constructs optimizer and learning rate scheduler from registries.
- Initializes the `Trainer` class.
- Starts the training loop.

### `train_ds.py` — DeepSpeed-Enabled Training

The DeepSpeed training script [funasr/bin/train_ds.py:64-245]() extends the standard approach:

- Resolves distributed settings including DeepSpeed usage.
- Initializes DeepSpeed distributed backend:

```python
use_deepspeed = kwargs.get("use_deepspeed", False)
if use_deepspeed:
    logging.info(f"use_deepspeed: {use_deepspeed}")
    deepspeed.init_distributed(dist_backend=kwargs.get("backend", "nccl"))
```

- Starts distributed training via either DeepSpeed, DDP, or FSDP.
- Creates an ASR model with `AutoModel`.
- Uses `Trainer` from `trainer_ds.py` tailored for DeepSpeed.
- Wraps model with DeepSpeed engine or standard wrapper.
- Wraps optimizer and scheduler with DeepSpeed support.
- Runs the training loop with integrated checkpointing.

**Sources:**  
[funasr/bin/train.py:40-266](), [funasr/bin/train_ds.py:44-245]()

---

## Trainer Classes

Two `Trainer` classes underpin training workflows, differing primarily in distributed backend support:

### `Trainer` (Standard DDP/FSDP)

Defined in [funasr/train_utils/trainer.py:38-731](), this class supports:

- DDP and FSDP for distributed training.
- Mixed precision training via FP16 (and optionally BF16).
- Gradient accumulation and clipping.
- Checkpoint saving and loading (including best model tracking).
- Validation execution and logging with TensorBoard and Weights & Biases.

**Constructor highlights:**

| Parameter                 | Description                             |
|---------------------------|---------------------------------------|
| `local_rank` (int)         | Local GPU rank                        |
| `use_ddp` (bool)           | Use DDP distributed training         |
| `use_fsdp` (bool)          | Use FSDP distributed training        |
| `use_fp16` (bool)          | Enable FP16 mixed precision           |
| `output_dir` (str)         | Directory for checkpoint saving       |
| `accum_grad` (int)         | Gradient accumulation steps           |
| `grad_clip` (float)        | Norm clipping threshold               |
| `save_checkpoint_interval` (int) | Interval for checkpoint saving   |
| `validate_interval` (int)  | Interval for running validation       |

**Distributed info:**  
`rank` and `world_size` retrieved from `torch.distributed` or default to single process [lines 112-119].

**Mixed Precision:**  
Uses `torch.cuda.amp.GradScaler` for FP16 scaling; disables if FP16 not enabled.

### `Trainer` with DeepSpeed

Located at [funasr/train_utils/trainer_ds.py:45-900](), this trainer extends standard features to:

- Support DeepSpeed integration with ZeRO optimizations.
- Accept BF16 mixed precision mode.
- Expose checkpoint exclusion patterns for saving/loading.
- Employ DeepSpeed's API for checkpoint I/O, optimizer, and scheduler.

**Key constructor additions:**

| Parameter                 | Description                             |
|---------------------------|---------------------------------------|
| `use_deepspeed` (bool)     | Enable DeepSpeed training             |
| `deepspeed_config` (str)   | DeepSpeed config JSON                  |
| `use_bf16` (bool)          | Support BF16 mixed precision           |
| `excludes` (str or list)   | Parameters to exclude from checkpoint loading |
| `effective_save_name_excludes` (str or list) | Params excluded from checkpoint saving |

**Model wrapping:**  
`warp_model()` wraps model with DeepSpeed engine, or falls back to DDP/FSDP [lines 681-706].

**Optimizer and scheduler wrapping:**  
`warp_optim_scheduler()` integrates optimizer and scheduler with DeepSpeed [lines 708-770].

---

## Validation Infrastructure

Both `Trainer` classes implement a validation mechanism integrated during training.

- Validation runs can be scheduled per epoch or at intervals of training steps.
- Validation loops execute model in `eval()` mode under `torch.no_grad()`.
- Distributed synchronization aggregates validation metrics across ranks.
- Validation accuracy and loss are tracked for checkpoint best-model decisions.

The validation method (`validate_epoch()`) performs:

- Batch-wise forward processing on validation data.
- Aggregation of losses and metrics across distributed nodes.
- Updates best model indexes and saves best checkpoints accordingly.

Validation is typically triggered at the end of epochs or every N steps defined by `validate_interval`.

---

## Distributed Training Support

FunASR training supports several distributed training strategies:

### DistributedDataParallel (DDP)

- Standard parallelization with gradient synchronization.
- Initialized via `torch.distributed.init_process_group()`.
- Models wrapped by `torch.nn.parallel.DistributedDataParallel`.
- Cross-process synchronization with `dist.all_reduce()` on losses.

### FullyShardedDataParallel (FSDP)

- Parameter sharding with memory efficiency.
- Wraps large modules selectively by custom auto-wrap policy.
- Uses `torch.distributed.fsdp.FullyShardedDataParallel`.
- Supports gradient scaling via `ShardedGradScaler`.

### DeepSpeed

- Enterprise-grade large-scale distributed training.
- Initialization by `deepspeed.init_distributed()`.
- Model, optimizer, and scheduler wrapped with `deepspeed.initialize()`.
- Handles ZeRO optimizer stages, offloading, and checkpointing.
- Checkpoints saved through `model.save_checkpoint()`.

Distributed initialization is controlled at training entry points through environment variables and config flags.

---

## Mixed Precision Training

FunASR supports mixed precision to speed training and reduce memory usage:

### FP16 Mixed Precision

- Uses `torch.cuda.amp.autocast` context for automatic mixed precision.
- Employs `GradScaler` to scale loss and prevent underflow.
- Gradients unscaled before clipping to avoid exploding gradients.

### BF16 Support

- Supported in DeepSpeed-enabled training.
- `maybe_autocast()` detects dtype and toggles appropriate autocast context.

### Gradient Scaling and Clipping

- Scaling in `Trainer` ensures stable training using `GradScaler`.
- Gradient norm clipping avoids numeric spikes, configurable with type and threshold.

---

## Checkpoint Management

FunASR defines comprehensive checkpoint management for fault tolerance and best-model selection:

### Saving Checkpoints

- Triggered at configurable intervals (`save_checkpoint_interval`).
- Saves model state dictionary, optimizer state, scheduler state, scaler (if applicable), and meta info.
- Supports saving best N checkpoints ranked by accuracy or loss metrics.
- Checkpoint files organized in output directory.

### Resuming Checkpoints

- Supports loading from saved checkpoints.
- Handles state dict key mappings (e.g., stripping or adding `module.` prefixes for DDP).
- Optionally excludes selected parameters during loading.
- Resets training progress metrics if requested.

### Best Model Averaging

- Uses `average_checkpoints()` to average top-N best-performing checkpoints to smooth model weights.
- This improves final model generalization and stability.

---

## Training Workflow

This flowchart associates major training workflow stages with code entities to clarify control flow:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        ConfigLoad["Load Hydra Configuration<br/>funasr/bin/train.py:41"]
        ModelBuild["AutoModel() Instance<br/>funasr/bin/train.py:90"]
        DistInit["dist.init_process_group()<br/>funasr/bin/train.py:84"]
        DatasetLoad["dataloader_class()<br/>funasr/bin/train.py:195"]
    end
    
    subgraph "Training Loop"
        EpochStart["Epoch Loop<br/>funasr/bin/train.py:221"]
        BatchLoop["Trainer.train_epoch()<br/>funasr/train_utils/trainer.py:335"]
        ForwardPass["model(**batch)<br/>funasr/train_utils/trainer.py:385"]
        Backward["loss.backward()<br/>funasr/train_utils/trainer.py:417"]
        OptimStep["optim.step()<br/>funasr/train_utils/trainer.py:452"]
    end
    
    subgraph "Maintenance"
        ValidationStep["Trainer.validate_epoch()<br/>funasr/train_utils/trainer.py:532"]
        CheckpointSave["Trainer.save_checkpoint()<br/>funasr/train_utils/trainer.py:143"]
        ModelAveraging["average_checkpoints()<br/>funasr/train_utils/average_nbest_models.py:60"]
    end
    
    ConfigLoad --> ModelBuild
    ModelBuild --> DistInit
    DistInit --> DatasetLoad
    DatasetLoad --> EpochStart
    
    EpochStart --> BatchLoop
    BatchLoop --> ForwardPass
    ForwardPass --> Backward
    Backward --> OptimStep
    OptimStep --> ValidationStep
    ValidationStep --> CheckpointSave
    CheckpointSave --> ModelAveraging
```

---

# Summary

FunASR's training infrastructure is designed for flexibility and scalability:

- Supports multiple distributed backends: DDP, FSDP, and DeepSpeed.
- Implements robust checkpoint and validation systems to maintain training progress and discover best models.
- Offers mixed precision and gradient management for efficient resource utilization.
- Training is driven via Hydra-configured entry points `train.py` and `train_ds.py`.

Together these components make the training pipeline extensible and production-ready for end-to-end speech recognition model training.

---

**Sources:**  
[funasr/bin/train.py:1-266](), [funasr/bin/train_ds.py:1-245](), [funasr/train_utils/trainer.py:38-731](), [funasr/train_utils/trainer_ds.py:45-900](), [funasr/train_utils/average_nbest_models.py:1-98]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/industrial_data_pretraining/bicif_paraformer/demo.py](examples/industrial_data_pretraining/bicif_paraformer/demo.py)
- [examples/industrial_data_pretraining/contextual_paraformer/demo.py](examples/industrial_data_pretraining/contextual_paraformer/demo.py)
- [examples/industrial_data_pretraining/ct_transformer/demo.py](examples/industrial_data_pretraining/ct_transformer/demo.py)
- [examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py](examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py)
- [examples/industrial_data_pretraining/monotonic_aligner/demo.py](examples/industrial_data_pretraining/monotonic_aligner/demo.py)
- [examples/industrial_data_pretraining/paraformer-zh-spk/demo.py](examples/industrial_data_pretraining/paraformer-zh-spk/demo.py)
- [examples/industrial_data_pretraining/paraformer/demo.py](examples/industrial_data_pretraining/paraformer/demo.py)
- [examples/industrial_data_pretraining/paraformer/infer.sh](examples/industrial_data_pretraining/paraformer/infer.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/demo.py](examples/industrial_data_pretraining/paraformer_streaming/demo.py)
- [examples/industrial_data_pretraining/seaco_paraformer/demo.py](examples/industrial_data_pretraining/seaco_paraformer/demo.py)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/inference.py](funasr/bin/inference.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/lcbnet/model.py](funasr/models/lcbnet/model.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/load_utils.py](funasr/utils/load_utils.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [funasr/utils/timestamp_tools.py](funasr/utils/timestamp_tools.py)
- [tests/test_asr_inference_pipeline.py](tests/test_asr_inference_pipeline.py)
- [tests/test_asr_vad_punc_inference_pipeline.py](tests/test_asr_vad_punc_inference_pipeline.py)
- [tests/test_lm_pipeline.py](tests/test_lm_pipeline.py)
- [tests/test_load_audio_bytes.py](tests/test_load_audio_bytes.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

This document describes the end-to-end inference pipeline in FunASR, detailing how audio input is processed through various models to produce transcribed text with punctuation and timestamps. The inference pipeline covers the flow from raw audio input to final transcription output, including integration of Voice Activity Detection (VAD) when applicable.

This page focuses on the functional flow, major involved components, key functions and classes, and how the data flows through the system internally during inference.

---

## Inference Pipeline Overview

FunASR inference pipeline is a modular multi-stage system that handles:
- Audio input loading and preprocessing  
- Feature extraction (e.g., filter banks)  
- Optional Voice Activity Detection (VAD) to segment long audios  
- Acoustic model inference (e.g., ASR models like Paraformer)  
- Post-processing including punctuation restoration, text normalization, and timestamp generation  
- Output formatting for final transcription results with metadata  

The pipeline is flexible such that specific stages (like VAD or punctuation) can be enabled or disabled.

### High-Level Diagram of Inference Pipeline

```mermaid
graph TB
    subgraph "Input Stage"
        AudioInput["Audio Input<br/>(file, URL, bytes, numpy)"]
        LoadAudio["load_audio_text_image_video()<br/>funasr/utils/load_utils.py"]
    end
    
    subgraph "Preprocessing Stage"
        ExtractFbank["extract_fbank()<br/>Feature Extraction"]
        Normalize["Normalization<br/>(CMVN, SpecAug)"]
    end
    
    subgraph "VAD Stage (Optional)"
        VADModel["VAD Model<br/>FsmnVad / E2EVadModel"]
        SegmentAudio["Segment Audio<br/>Split by speech segments"]
    end
    
    subgraph "ASR Stage"
        ASRModel["ASR Model<br/>(Paraformer, SenseVoice, etc)"]
        Encoder["encode()"]
        Predictor["calc_predictor()"]
        Decoder["cal_decoder_with_predictor()"]
    end
    
    subgraph "Post-Processing Stage"
        PuncModel["Punctuation Model<br/>(CT-Transformer)"]
        ITNModel["Inverse Text Normalization"]
        Timestamp["Timestamp Generation<br/>(CIF-based)"]
    end
    
    subgraph "Output Stage"
        FormatOutput["Format Results<br/>(JSON with metadata)"]
        FinalOutput["Final Output<br/>(text, timestamps, metadata)"]
    end
    
    AudioInput --> LoadAudio
    LoadAudio --> ExtractFbank
    ExtractFbank --> Normalize
    
    Normalize --> VADModel
    Normalize -.no VAD.-> ASRModel
    VADModel --> SegmentAudio
    SegmentAudio --> ASRModel
    
    ASRModel --> Encoder
    Encoder --> Predictor
    Predictor --> Decoder
    
    Decoder --> PuncModel
    PuncModel --> ITNModel
    ITNModel --> Timestamp
    
    Timestamp --> FormatOutput
    FormatOutput --> FinalOutput
```

**Sources:**  
[funasr/utils/load_utils.py:48-162](), [funasr/models/paraformer/model.py:168-285](), [funasr/auto/auto_model.py:182-240]()

---

## Pipeline Stages

### Stage 1: Audio Input and Loading

The pipeline starts with raw audio input that can come in various formats:
- Local or remote file paths (including URLs)
- Numpy arrays, torch tensors containing raw audio samples
- Raw audio bytes or BytesIO streams
- Video files (audio is extracted)

The main function handling this is `load_audio_text_image_video()` in `funasr/utils/load_utils.py`. It automatically detects input type and loads audio data into a standard tensor format with expected sample rate.

#### Input Formats and Handling

| Input Format       | Handling Method                                      | File Reference                          |
|--------------------|-----------------------------------------------------|---------------------------------------|
| File path (local)   | `torchaudio.load()` or FFMPEG fallback              | [funasr/utils/load_utils.py:114-129]()|
| URL (http/https)   | Download via `download_from_url()` then load        | [funasr/utils/load_utils.py:95-98]()  |
| NumPy array        | Converted using `torch.from_numpy()`                 | [funasr/utils/load_utils.py:158-159]()|
| Audio bytes/stream | Loaded similarly via format detection                | [funasr/utils/load_utils.py:113-125]()|
| Kaldi ark format   | Loaded via `kaldiio.load_mat()`                       | [funasr/utils/load_utils.py:160-170]()|

After loading, if the audio sampling rate differs from the desired sampling rate (default 16kHz), `torchaudio.transforms.Resample` is applied automatically for resampling.

#### Audio Loading Data Flow

```mermaid
graph LR
    subgraph "Input Types"
        FileInput["File Path (local or URL)"]
        NumpyInput["NumPy Array"]
        BytesInput["Bytes / BytesIO"]
        VideoInput["Video File (MP4, etc)"]
    end
    
    subgraph "Load Processing"
        CheckType["Check Input Type (isinstance checks)"]
        DownloadURL["Download from URL (optional)"]
        TorchaudioLoad["torchaudio.load()"]
        FFmpegLoad["_load_audio_ffmpeg() fallback"]
        NumpyToTensor["Convert numpy to torch.Tensor"]
    end
    
    subgraph "Output"
        AudioTensor["Audio Tensor (torch.Tensor)"]
        SampleRate["Sample Rate (int)"]
    end
    
    FileInput --> CheckType
    NumpyInput --> CheckType
    BytesInput --> CheckType
    VideoInput --> CheckType
    
    CheckType --> DownloadURL
    CheckType --> TorchaudioLoad
    CheckType --> NumpyToTensor
    TorchaudioLoad -.fallback.-> FFmpegLoad
    
    DownloadURL --> TorchaudioLoad
    TorchaudioLoad --> AudioTensor
    FFmpegLoad --> AudioTensor
    NumpyToTensor --> AudioTensor
    
    AudioTensor --> SampleRate
```

**Sources:**  
[funasr/utils/load_utils.py:48-162](), [funasr/auto/auto_model.py:111-179]()

---

### Stage 2: Feature Extraction

Once the raw audio tensor is available, acoustic features are extracted prior to model inference.

The features mainly use 80-dimensional filter banks (FBANK), computed via the `extract_fbank()` utility, which applies the following transformations:

- Filter Bank extraction configured by model-specific settings
- Optionally Low Frame Rate (LFR) downsampling (e.g., 6:1 ratio in Paraformer)
- Cepstral Mean Variance Normalization (CMVN)

Features are passed as input to the acoustic encoder.

**Sources:**  
[funasr/utils/load_utils.py:48-162](), [funasr/models/paraformer/model.py:239-266]()

---

### Stage 3: Voice Activity Detection (VAD) Integration (Optional)

For long audio inputs, VAD is used to segment the audio into speech regions, which reduces model load and improves accuracy.

FunASR currently supports two VAD models:

- FsmnVad: 
  - non-streaming VAD used in offline mode for segmenting lengthy audios  
- E2EVadModel: 
  - streaming VAD suited for online processing

#### VAD Pipeline Flow

```mermaid
graph TB
    InputAudio["Long Audio Input"]
    
    subgraph "VAD Model"
        FsmnVad["FsmnVad (Non-streaming)"]
        E2EVad["E2EVadModel (Streaming)"]
    end
    
    VADInference["Invoke generate() on VAD Model"]
    DetectSegments["Detect Speech Segments<br/>[[beg1,end1],...]]"]
    SplitAudio["Split Audio into Speech Chunks"]
    
    InputAudio --> VADInference
    VADInference --> DetectSegments
    DetectSegments --> SplitAudio
```

#### VAD Status States

- `kVadInStateStartPointNotDetected`: Waiting for speech start  
- `kVadInStateInSpeechSegment`: Within speech  
- `kVadInStateEndPointDetected`: Speech endpoint detected  

These states drive speech segment detection logic.

#### VAD Configuration Parameters

- `max_single_segment_time` (default 60000 ms): Maximum duration for a speech segment  
- `max_end_silence_time` (default 800 ms): Max allowed silence at end to consider end point  
- `speech_noise_thres` (default 0.6): Threshold to classify speech vs noise

These control segment length and end detection behavior.

**Sources:**  
[funasr/models/fsmn_vad_streaming/model.py:44-173](), [funasr/auto/auto_model.py:25-26]()

---

### Stage 4: ASR Model Inference

The core ASR inference follows a three-step flow typically inside models like Paraformer, SenseVoice, etc.:

| Step                | Core Method                      | Role                                               |
|---------------------|---------------------------------|----------------------------------------------------|
| Encoder             | `encode()`                      | Encode acoustic features to hidden states          |
| Acoustic Predictor   | `calc_predictor()`              | Predict acoustic embeddings, token boundaries (CIF)|
| Decoder + Predictor  | `cal_decoder_with_predictor()` | Decode encoder + predictor embeddings to text output|

#### Description:

- The encoder transforms features to latent representations capturing acoustic context.  
- The predictor, often CIF (Continuous Integrate-and-Fire) based, computes acoustic embeddings and aligns timing for tokens.  
- The decoder uses acoustic embeddings combined with encoder states to produce token posteriors or probabilities.

This modular design supports non-autoregressive and streaming decoding extensions.

**Sources:**  
[funasr/models/paraformer/model.py:168-285](), [funasr/models/seaco_paraformer/model.py:158-173]()

---

### Stage 5: Post-Processing

Post-processing applies punctuation restoration, inverse text normalization (ITN), and timestamp generation for generating user-friendly transcriptions.

#### Punctuation Restoration

Using a CT-Transformer model (`funasr/models/ct_transformer/model.py`), punctuation tokens (comma, period, question mark) are predicted and inserted:

- Punctuation ID mapping: 1=none, 2=comma(，), 3=period(。), 4=question(？)

#### Timestamp Generation

Timestamps aligning tokens with input audio are generated via CIF-based methods:

- `ts_prediction_lfr6_standard` aligns predicted alphas and peaks with token sequences  
- Sentence segmentation uses punctuation and timestamps to split the transcription into properly timed sentences

**Sources:**  
[funasr/models/ct_transformer/model.py:39-125](), [funasr/utils/timestamp_tools.py:37-161]()

---

## Inference Modes

### 1. Non-Streaming (Offline) Mode

Processes entire audio data at once to generate transcription with full context. Suitable for batch processing.

Typical usage example:

```python
res = model.generate(input="https://some.url/example.wav")
```

**Sources:**  
[examples/industrial_data_pretraining/seaco_paraformer/demo.py:17-23]()

---

### 2. Streaming (Online) Mode

Processes incoming audio in chunks, maintaining a cache of states for continuous inference with low latency. The cache stores intermediate encoder states between chunks.

- Completion of input marked by `is_final=True` triggers cache flush and results emission.  
- Designed for real-time transcription.

**Sources:**  
[funasr/models/paraformer_streaming/model.py:42-181](), [examples/industrial_data_pretraining/seaco_paraformer/demo.py:35-35]()

---

## Implementation Details: AutoModel Interface

The `AutoModel` class serves as the unified interface to instantiate and run inference on various models, including ASR, VAD, punctuation, and combined pipelines.

It:
- Downloads and loads model files as needed
- Loads tokenizer, frontend and model components
- Implements the main inference entrypoint `generate()` which orchestrates:
  - Input preprocessing and feature extraction  
  - VAD segmentation (optional)  
  - ASR inference  
  - Post-processing  

### AutoModel Inference Data Flow Diagram

```mermaid
graph TB
    UserCode["User Program"]
    AutoModelClass["AutoModel class<br/>funasr/auto/auto_model.py"]
    Registry["Model Registry<br/>tables.model_classes"]
    DownloadHub["Download Model From Hub"]
    InstantiateModel["Instantiate model_class(**config)"]
    PreProcess["Preprocess Input (load audio, feats)"]
    ModelInference["Model Inference<br/>model.inference()"]
    PostProcess["Post-process Output<br/>format results"]
    Output["Final Transcription Output"]

    UserCode --> AutoModelClass
    AutoModelClass --> Registry
    AutoModelClass --> DownloadHub
    Registry --> InstantiateModel
    DownloadHub --> InstantiateModel
    UserCode --> AutoModelClass : call `generate()`
    AutoModelClass --> PreProcess
    PreProcess --> ModelInference
    ModelInference --> PostProcess
    PostProcess --> Output
```

The main inference engine lives in `funasr/auto/auto_model.py` with key methods:

- `__init__()` initializes and loads the model, tokenizer and frontend [funasr/auto/auto_model.py:182-230]()  
- `generate()` accepts raw input and executes full forward pass with optional VAD segmentation [funasr/auto/auto_model.py:231-240]()

**Sources:**  
[funasr/auto/auto_model.py:182-240](), [funasr/bin/inference.py:8-36]()

---

# Summary

The FunASR inference pipeline is a comprehensive, modular framework enabling flexible and efficient speech recognition. It integrates robust audio loading, optional VAD for long audio, state-of-the-art ASR models with encoder-predictor-decoder stages, and powerful post-processing with punctuation and timestamping, all unified under `AutoModel` for streamlined user interaction.

This design achieves a clear separation of concerns and supports both offline and streaming inference scenarios, providing high-quality transcriptions augmented with timing metadata.

---

# References and Sources

- `funasr/auto/auto_model.py:25-68,182-240`  
- `funasr/utils/load_utils.py:48-162`  
- `funasr/models/paraformer/model.py:148-285`  
- `funasr/models/fsmn_vad_streaming/model.py:44-173`  
- `funasr/models/ct_transformer/model.py:39-125`  
- `funasr/utils/timestamp_tools.py:37-161`  
- `funasr/bin/inference.py:8-36`  
- `examples/industrial_data_pretraining/seaco_paraformer/demo.py:17-35`

---

# Page: Model Repository Integration

# Model Repository Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/fsmn_kws_mt/convert.py](examples/industrial_data_pretraining/fsmn_kws_mt/convert.py)
- [examples/industrial_data_pretraining/fsmn_kws_mt/convert.sh](examples/industrial_data_pretraining/fsmn_kws_mt/convert.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/finetune.sh](examples/industrial_data_pretraining/fsmn_kws_mt/finetune.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/infer.sh](examples/industrial_data_pretraining/fsmn_kws_mt/infer.sh)
- [examples/industrial_data_pretraining/fsmn_kws_mt/infer_from_local.sh](examples/industrial_data_pretraining/fsmn_kws_mt/infer_from_local.sh)
- [examples/industrial_data_pretraining/whisper/README.md](examples/industrial_data_pretraining/whisper/README.md)
- [examples/industrial_data_pretraining/whisper/demo.py](examples/industrial_data_pretraining/whisper/demo.py)
- [examples/industrial_data_pretraining/whisper/demo_from_openai.py](examples/industrial_data_pretraining/whisper/demo_from_openai.py)
- [examples/industrial_data_pretraining/whisper/finetune.sh](examples/industrial_data_pretraining/whisper/finetune.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_local.sh](examples/industrial_data_pretraining/whisper/infer_from_local.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_openai.sh](examples/industrial_data_pretraining/whisper/infer_from_openai.sh)
- [funasr/download/download_model_from_hub.py](funasr/download/download_model_from_hub.py)
- [funasr/download/name_maps_from_hub.py](funasr/download/name_maps_from_hub.py)
- [funasr/models/e_paraformer/model.py](funasr/models/e_paraformer/model.py)
- [funasr/models/fsmn_kws_mt/model.py](funasr/models/fsmn_kws_mt/model.py)
- [funasr/models/whisper/model.py](funasr/models/whisper/model.py)
- [model_zoo/modelscope_models.md](model_zoo/modelscope_models.md)
- [model_zoo/modelscope_models_zh.md](model_zoo/modelscope_models_zh.md)
- [model_zoo/readme.md](model_zoo/readme.md)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh)
- [runtime/docs/SDK_tutorial.md](runtime/docs/SDK_tutorial.md)
- [runtime/docs/SDK_tutorial_en.md](runtime/docs/SDK_tutorial_en.md)
- [runtime/docs/SDK_tutorial_en_zh.md](runtime/docs/SDK_tutorial_en_zh.md)
- [runtime/docs/SDK_tutorial_online.md](runtime/docs/SDK_tutorial_online.md)
- [runtime/docs/SDK_tutorial_online_zh.md](runtime/docs/SDK_tutorial_online_zh.md)
- [runtime/docs/SDK_tutorial_zh.md](runtime/docs/SDK_tutorial_zh.md)
- [tests/test_hf_model_aliases.py](tests/test_hf_model_aliases.py)

</details>



This document explains how FunASR integrates with multiple model repositories to provide unified access to pre-trained models. The system supports downloading models from ModelScope, HuggingFace, and OpenAI hubs through a consistent interface using user-friendly model names and automatic configuration parsing.

## Overview

FunASR's model repository integration provides three key capabilities:

1. **Multi-Hub Support**: Unified access to ModelScope, HuggingFace, and OpenAI model repositories.

2. **Name Mapping**: Translation of user-friendly model names (aliases) to hub-specific identifiers.

3. **Automatic Configuration Parsing**: Reading `config.yaml` and `configuration.json` from downloaded model repositories to automatically configure model parameters, tokenizers, and frontends.

This allows developers and users to load models with simple, consistent names, regardless of which model hub the models are hosted on, improving usability and portability.

---

## Architecture and Data Flow

The integration center is the module `funasr/download/download_model_from_hub.py`. It acts as a mediator between FunASR's high-level `AutoModel` API and specific repository APIs, resolving names and downloading models.

### Model Loading Sequence

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        USER_INPUT["AutoModel(model='paraformer-zh', hub='ms')"]
    end
    
    subgraph "Code Entity Space (Resolution Logic)"
        ENTRY["download_model() @ download_model_from_hub.py"]
        MAP_LOOKUP["name_maps_from_hub.py"]
        MS_DL["download_from_ms()"]
        HF_DL["download_from_hf()"]
        OPENAI_DL["OpenAI branch in download_model()"]
    end
    
    subgraph "Remote Hubs"
        MS_HUB["ModelScope Hub"]
        HF_HUB["HuggingFace Hub"]
        OA_HUB["OpenAI Whisper Hub"]
    end

    USER_INPUT --> ENTRY
    ENTRY --> MAP_LOOKUP
    MAP_LOOKUP --> MS_DL
    MAP_LOOKUP --> HF_DL
    MAP_LOOKUP --> OPENAI_DL
    
    MS_DL --> MS_HUB
    HF_DL --> HF_HUB
    OPENAI_DL --> OA_HUB
    
    MS_HUB --> CFG_LOAD["OmegaConf.load(config.yaml or configuration.json)"]
    HF_HUB --> CFG_LOAD
    CFG_LOAD --> INSTANTIATE["Model Registry Lookup"]
```

This flow illustrates how a user-friendly model name and hub choice input (e.g., `"paraformer-zh"` on ModelScope) are mapped to a repository identifier, which is then downloaded and configured before model class instantiation.

**Sources:** [funasr/download/download_model_from_hub.py:9-41](), [funasr/download/name_maps_from_hub.py:1-58]()

---

## Key Integration Functions

The main entrypoint is `download_model()` [funasr/download/download_model_from_hub.py:9-23](), which accepts parameters like `model` (a user-friendly shortcut or full name) and `hub` (one of `"ms"`, `"hf"`, or `"openai"`).

- For **ModelScope** (`hub="ms"`), it calls:

  - `download_from_ms()`, which maps aliases via `name_maps_ms` dictionary

  - Downloads model files using repository APIs (e.g., `get_or_download_model_dir()`)

  - Parses `configuration.json` or `config.yaml` and merges runtime kwargs

  - Installs dependencies if `requirements.txt` exists and `trust_remote_code=True`

  - Dynamically imports remote code for custom model logic

- For **HuggingFace** (`hub="hf"`), it calls:

  - `download_from_hf()`, which similarly maps aliases via `name_maps_hf`

  - Handles downloading, config parsing, and code importing

- For **OpenAI Whisper** (`hub="openai"`), it either loads from a local directory or maps the simple model name alias to an OpenAI Whisper variant string via `name_maps_openai`. It sets the model class to `WhisperWarp`.

**Sources:** [funasr/download/download_model_from_hub.py:9-119](), [funasr/download/download_model_from_hub.py:122-165](), [funasr/download/name_maps_from_hub.py:1-58]()

---

## Name Mapping System

To shield users from complex repository names, FunASR maintains mapping dictionaries that translate simple model aliases to full hub-specific identifiers.

| Hub           | Dictionary Name  | Examples                                                                             |
|---------------|------------------|--------------------------------------------------------------------------------------|
| ModelScope    | `name_maps_ms`   | `"paraformer-zh": "iic/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"`  |
| HuggingFace   | `name_maps_hf`   | `"fsmn-vad": "funasr/fsmn-vad"`                                                     |
| OpenAI Whisper| `name_maps_openai` | `"Whisper-large-v3-turbo": "turbo"`                                               |

These mappings allow users to specify `"paraformer-zh"` instead of the full `"iic/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"` ModelScope path.

### Mapping Logic Flow

```mermaid
graph LR
    subgraph "Input Alias"
        A["'paraformer'"]
    end
    
    subgraph "Name Mapping Dictionaries"
        direction TB
        MS_DICT["name_maps_ms"]
        HF_DICT["name_maps_hf"]
    end
    
    subgraph "Resolved Hub ID"
        RES_MS["'iic/speech_paraformer-large_...'"]
        RES_HF["'funasr/paraformer-zh'"]
    end

    A -->|"hub='ms'"| MS_DICT
    A -->|"hub='hf'"| HF_DICT
    MS_DICT --> RES_MS
    HF_DICT --> RES_HF
```

**Sources:** [funasr/download/name_maps_from_hub.py:1-41]()

---

## Configuration and Metadata Parsing

After downloading the model repository, FunASR automatically reads configuration files to finalize the model setup.

### 1. `configuration.json`

- Primarily contains metadata and file path mappings.

- The function `add_file_root_path` is invoked on `file_path_metas` entries in `configuration.json` to resolve relative paths against the local model directory.

- This ensures that all model assets are correctly located locally after download.

### 2. `config.yaml`

- Contains main model configuration such as model architecture name, tokenizer settings, and frontend parameters.

- Loaded via `OmegaConf.load()` and merged with runtime arguments passed by the user.

- This YAML config drives the initialization of the exact model class and its hyperparameters.

### 3. Dependency Management

- If a `requirements.txt` file is found and the user opts in by setting `trust_remote_code=True`, FunASR installs the model-specific dependencies automatically.

- This supports custom or experimental models that may have additional Python libraries not bundled in FunASR.

### 4. Remote Code Execution

- If remote model code files exist (e.g., `model.py` in the downloaded repo) and `trust_remote_code=True`, FunASR dynamically imports the remote code path.

- This enables on-demand registration of new model classes without core code modification.

**Sources:** [funasr/download/download_model_from_hub.py:67-115]()

---

## Integration with Whisper and Qwen-Audio Models

FunASR wraps external large-scale audio-language frameworks into its AutoModel system for seamless integration.

### OpenAI Whisper Integration

- The class `WhisperWarp` in `funasr/models/whisper/model.py` wraps OpenAI Whisper models.

- It supports variants like `Whisper-tiny`, `Whisper-base`, up to `Whisper-large-v3-turbo`, registered under multiple aliases to match `name_maps_openai` [funasr/models/whisper/model.py:20-62]().

- For OpenAI hub models, `download_model()` sets the model class to `WhisperWarp` and loads Whisper models via the `whisper` library API.

- This enables transparent inference through FunASR’s pipeline interfaces, whether loading from local or remote.

### Qwen-Audio Integration

- `QwenAudioWarp` and `QwenAudioChatWarp` classes in `funasr/models/qwen_audio/model.py` provide wrappers for Qwen-Audio — a universal audio-language model from Transformers.

- These classes load pretrained weights from ModelScope or HuggingFace hubs by their respective aliases.

- Registered in the `model_classes` table, they can be instantiated via `AutoModel` when specifying Qwen-Audio model names [funasr/models/qwen_audio/model.py:17-48]().

---

## Summary of Key Integration Entities

| Code Entity           | File Path                           | Role                                                                                  |
|----------------------|------------------------------------|---------------------------------------------------------------------------------------|
| `download_model`     | `funasr/download/download_model_from_hub.py` | Entry point resolving model aliases and downloading from different hubs.              |
| `download_from_ms`   | `funasr/download/download_model_from_hub.py` | ModelScope-specific download & config parsing.                                       |
| `download_from_hf`   | `funasr/download/download_model_from_hub.py` | HuggingFace-specific download & config parsing.                                     |
| `name_maps_ms`       | `funasr/download/name_maps_from_hub.py`       | Alias dictionary for ModelScope hub model identifiers.                               |
| `name_maps_hf`       | `funasr/download/name_maps_from_hub.py`       | Alias dictionary for HuggingFace hub model identifiers.                             |
| `name_maps_openai`   | `funasr/download/name_maps_from_hub.py`       | Alias dictionary for OpenAI Whisper model variants.                                  |
| `WhisperWarp`        | `funasr/models/whisper/model.py`               | Wrapper class integrating OpenAI Whisper models under FunASR’s API.                   |
| `QwenAudioWarp`      | `funasr/models/qwen_audio/model.py`            | Wrapper class for Qwen-Audio universal audio-language models.                         |
| `tables.register`    | `funasr/register/tables.py`                     | Registry decorator mapping string model names to Python classes.                      |

---

This integration design abstracts away the differences between model hubs and enables users to load models via simple aliases, efficiently managing dependencies and configurations behind the scenes. It makes expanding the suite with new models and hubs straightforward.

**Sources:**  
- [funasr/download/download_model_from_hub.py:9-119]()  
- [funasr/download/download_model_from_hub.py:122-165]()  
- [funasr/download/name_maps_from_hub.py:1-58]()  
- [funasr/models/whisper/model.py:20-62]()  
- [funasr/models/qwen_audio/model.py:17-48]()

---

# Page: Runtime and Deployment

# Runtime and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [runtime/docs/SDK_advanced_guide_offline.md](runtime/docs/SDK_advanced_guide_offline.md)
- [runtime/docs/SDK_advanced_guide_offline_en.md](runtime/docs/SDK_advanced_guide_offline_en.md)
- [runtime/docs/SDK_advanced_guide_offline_en_zh.md](runtime/docs/SDK_advanced_guide_offline_en_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu.md](runtime/docs/SDK_advanced_guide_offline_gpu.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu_zh.md](runtime/docs/SDK_advanced_guide_offline_gpu_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_zh.md](runtime/docs/SDK_advanced_guide_offline_zh.md)
- [runtime/docs/SDK_advanced_guide_online.md](runtime/docs/SDK_advanced_guide_online.md)
- [runtime/docs/SDK_advanced_guide_online_zh.md](runtime/docs/SDK_advanced_guide_online_zh.md)
- [runtime/readme.md](runtime/readme.md)
- [runtime/readme_cn.md](runtime/readme_cn.md)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)

</details>



**Purpose**: This page provides a high-level overview of FunASR’s production deployment options, including runtimes, server modes, containerization, and APIs. It acts as a parent guide linking to detailed child pages for each deployment mode, helping technical users choose and understand deployment paths best suited for their use cases.

---

## Overview

FunASR’s runtime architecture supports diverse deployment scenarios covering offline file transcription, real-time streaming, and hybrid 2-pass modes. The runtime layer is independent of the training framework, focusing on efficient, production-grade inference using multiple runtime technologies:

| Runtime Type          | Format           | Typical Use Cases                    | Reference for Details                         |
|-----------------------|------------------|------------------------------------|-----------------------------------------------|
| **C++ Runtime (ONNX)** | ONNX models      | High-concurrency CPU deployment    | [C++ Runtime (ONNX/LibTorch)](#4.2)        |
| **C++ Runtime (LibTorch)** | TorchScript  | GPU batch deployment                | [C++ Runtime (ONNX/LibTorch)](#4.2)        |
| **Python Runtime**     | ONNX/PyTorch     | Prototyping or quick deployments   | [Python Runtime](#4.3)                      |
| **OpenAI-Compatible API** | FastAPI backend | Private API service, large-scale LLM-based ASR | [OpenAI-Compatible API Server and vLLM](#4.5) |
| **vLLM Runtime**       | vLLM Engine      | High-throughput LLM ASR decoding   | [OpenAI-Compatible API Server and vLLM](#4.5) |
| **Edge Runtime**       | llama.cpp/GGUF   | CPU/Vulkan/CUDA edge inference     | [Edge Runtime (llama.cpp/GGUF)](#4.6)       |
| **Triton Runtime**    | Triton Inference | Specialized GPU serving             | [Triton GPU and Additional Runtimes](#4.7) |

Deployment modes supported by these runtimes include:

- **Offline mode:** Non-real-time file transcription for long audio/video files with features like punctuation, timestamps, ITN, and hotwords.
- **Online mode:** Real-time streaming speech recognition delivering incremental results with endpoint detection.
- **2pass mode:** Hybrid real-time and non-real-time workflow combining latency-sensitive streaming with subsequent accurate reprocessing.

Users choose runtimes and deployment modes based on latency, throughput, programming language preferences, model compatibility, and integration needs.

Sources: [runtime/docs/SDK_advanced_guide_offline.md:1-30](), [runtime/docs/SDK_advanced_guide_online.md:1-25](), [docs/deployment_matrix_zh.md:1-20]()

---

## WebSocket Server Architecture

FunASR’s WebSocket server wraps the C++ runtime to provide a high-concurrency, production-ready streaming ASR service supporting thousands of simultaneous clients. 

Key features:

- Separate IO and decoder thread pools avoid blocking during heavy inference load.
- SSL/TLS encryption and hotword integration supported.
- Multi-language client support (Python, C++, Java, C#, HTML5).
- Supports all service modes: offline, online, and 2pass (hybrid streaming + reprocess final results).

The interaction layers:

```mermaid
graph TB
    subgraph "Clients"
        PythonClient["Python Client<br/>funasr_wss_client.py"]
        CPPClient["Cpp Client<br/>funasr-wss-client"]
        WebClient["HTML5/Java/C# Clients"]
    end

    subgraph "WebSocket Server"
        SSL["SSL/TLS Layer<br/>certfile/keyfile"]
        IOThreads["I/O Thread Pool<br/>io-thread-num"]
        DecodeThreads["Decoder Thread Pool<br/>decoder-thread-num"]
        ONNX["ONNX Runtime<br/>model-thread-num"]
        VAD["FSMN-VAD Model"]
        ASR["Paraformer / SenseVoice"]
        PUNC["CT-Transformer"]
    end

    PythonClient & CPPClient & WebClient --> SSL
    SSL --> IOThreads
    IOThreads --> DecodeThreads
    DecodeThreads --> VAD
    VAD --> ASR
    ASR --> ONNX
    ONNX --> PUNC
```

For complete protocol specifications and multi-client connection management, see the detailed WebSocket server documentation [WebSocket Server Architecture](#4.1).

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:186-195](), [runtime/docs/SDK_advanced_guide_online_zh.md:118-137]()

---

## C++ Runtime (ONNX / LibTorch)

The C++ runtime is the core production engine delivering high-performance inference:

- ONNX Runtime is used for CPU-based deployment offering extremely high concurrency and low latency.
- LibTorch runtime supports GPU accelerated batch processing.
- Implements a complete pipeline including audio decoding (using FFmpeg), VAD-based segmentation, ASR decoding, punctuation restoration, and output formatting.
- Threading parameters allow tuning concurrency:
  - `decoder-thread-num`: Number of concurrent decoding threads.
  - `io-thread-num`: Threads dedicated to network IO.
  - `model-thread-num`: ONNX runtime internal parallelism per request.

These parameters enable tuning throughput and latency according to server resources.

For full implementation details and usage, see the [C++ Runtime (ONNX/LibTorch)](#4.2) child page.

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:24-31](), [runtime/docs/SDK_advanced_guide_online_zh.md:127-137]()

---

## Python Runtime and OpenAI-Compatible API Server

FunASR provides a flexible Python runtime with packages like `funasr_onnx` and `funasr_torch` for easier prototyping or lightweight deployment. Built on FastAPI, the `funasr-server` CLI launches an OpenAI-compatible API server exposing the standard `/v1/audio/transcriptions` endpoint for drop-in replacement of cloud ASR APIs.

Features:

- Supports integration with widely used AI agent frameworks (LangChain, Dify, AutoGen).
- Enables audio transcription with multiple models (sensevoice, paraformer variants, fun-asr-nano).
- Supports verbose JSON output with timestamps and segments.
- Allows usage of vLLM acceleration backend for LLM-based ASR models.

Simplified architecture:

```mermaid
graph LR
    subgraph "AI Agent / SDK"
        Agent["AI Agent / SDK (LangChain, Dify)"]
    end

    subgraph "FunASR API Server"
        API["FastAPI Application<br/>_server_app.py"]
        Route["/v1/audio/transcriptions"]
        ModelLoader["AutoModel / AutoModelVLLM"]
    end

    Agent --> |POST Audio| Route
    Route --> ModelLoader
    ModelLoader --> |Transcription JSON| Agent
```

Detailed Python runtime usage and OpenAI API server deployment are covered in [Python Runtime](#4.3) and [OpenAI-Compatible API Server and vLLM](#4.5).

Sources: [funasr/bin/server.py:156-156](), [funasr/bin/_server_app.py:1-50](), [examples/openai_api/README.md:3-71]()

---

## Docker Deployment

Prebuilt Docker images provide easy setup for FunASR runtimes on various hardware configurations (x86, ARM64), and support both CPU and GPU deployments.

Example quick start for offline CPU deployment:

```shell
# Pull the latest CPU offline transcription image
sudo docker pull registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7

# Run the container mapping models directory and port
sudo docker run -p 10095:10095 -it --privileged=true \
  -v $PWD/models:/workspace/models \
  registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7
```

Inside the container, the server is launched with scripts such as `run_server.sh`, specifying model directories and runtime options.

GPU-enabled images and detailed configuration options are documented in [Docker Deployment](#4.4).

Sources: [runtime/docs/SDK_advanced_guide_offline.md:36-42](), [runtime/docs/SDK_advanced_guide_online.md:32-38]()

---

## Hardware and Performance Guidance

FunASR scales well with available CPU cores and memory. Recommended server configurations that balance cost and throughput:

| Configuration  | CPU Cores | Memory | Typical Concurrent Streams Supported |
|----------------|-----------|--------|-------------------------------------|
| Entry          | 4 vCPU    | 8 GB   | ~32                                |
| Standard       | 16 vCPU   | 32 GB  | ~64                                |
| High Performance | 64 vCPU | 128 GB | ~200                               |

These capacity estimates reflect CPU-based ONNX runtime throughput with multi-threading. GPU runtime throughput and latencies vary with model and batch size.

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:24-29](), [runtime/readme.md:31-50]()

---

## Further Reading and Child Pages

For detailed technical documentation on each deployment mode and runtime environment, please refer to the dedicated child pages:

- [WebSocket Server Architecture](#4.1) — Protocols, connection management, concurrency, and multi-mode service patterns.
- [C++ Runtime (ONNX/LibTorch)](#4.2) — Core inference engine, model loading, and thread pool design.
- [Python Runtime](#4.3) — Using funasr_onnx and funasr_torch packages for deployment.
- [Docker Deployment](#4.4) — Running FunASR with Docker across CPUs, GPUs, and ARM platforms.
- [OpenAI-Compatible API Server and vLLM](#4.5) — FastAPI server, OpenAI audio endpoint, vLLM acceleration, MCP server integration.
- [Edge Runtime (llama.cpp/GGUF)](#4.6) — Lightweight edge deployment for CPU, Vulkan, CUDA backends without Python.
- [Triton GPU and Additional Runtimes](#4.7) — NVIDIA Triton serving, gRPC runtime, HTML5 client, and multi-language SDKs.

These detailed guides cover installation, configuration, usage scenarios, and advanced customization for production environments.

---

# Summary

FunASR’s runtime and deployment architecture offers flexible, scalable options for production speech recognition. From lightweight Python runtimes and platform-agnostic Docker containers to performant C++ ONNX runtimes and cloud-ready OpenAI-compatible API servers, FunASR covers diverse needs from edge to cloud at varying workload scales. This page serves as the hub to navigate deployment documentation and select the right runtime approach.

---

**Sources:**  
- [runtime/docs/SDK_advanced_guide_offline.md:1-30]()  
- [runtime/docs/SDK_advanced_guide_online.md:1-25]()  
- [runtime/docs/SDK_advanced_guide_offline_zh.md:24-83]()  
- [runtime/docs/SDK_advanced_guide_online_zh.md:118-137]()  
- [examples/openai_api/README.md:3-71]()  
- [docs/deployment_matrix.md:1-90]()  
- [runtime/readme.md:1-50]()  
- [runtime/docs/SDK_advanced_guide_offline_en.md:1-110]()

---

# Page: WebSocket Server Architecture

# WebSocket Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/ct_transformer_streaming/demo.py](examples/industrial_data_pretraining/ct_transformer_streaming/demo.py)
- [runtime/docs/SDK_advanced_guide_offline.md](runtime/docs/SDK_advanced_guide_offline.md)
- [runtime/docs/SDK_advanced_guide_offline_en.md](runtime/docs/SDK_advanced_guide_offline_en.md)
- [runtime/docs/SDK_advanced_guide_offline_en_zh.md](runtime/docs/SDK_advanced_guide_offline_en_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu.md](runtime/docs/SDK_advanced_guide_offline_gpu.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu_zh.md](runtime/docs/SDK_advanced_guide_offline_gpu_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_zh.md](runtime/docs/SDK_advanced_guide_offline_zh.md)
- [runtime/docs/SDK_advanced_guide_online.md](runtime/docs/SDK_advanced_guide_online.md)
- [runtime/docs/SDK_advanced_guide_online_zh.md](runtime/docs/SDK_advanced_guide_online_zh.md)
- [runtime/python/websocket/README.md](runtime/python/websocket/README.md)
- [runtime/python/websocket/funasr_client_api.py](runtime/python/websocket/funasr_client_api.py)
- [runtime/python/websocket/funasr_wss_client.py](runtime/python/websocket/funasr_wss_client.py)
- [runtime/python/websocket/funasr_wss_server.py](runtime/python/websocket/funasr_wss_server.py)
- [runtime/readme.md](runtime/readme.md)
- [runtime/readme_cn.md](runtime/readme_cn.md)
- [runtime/run_server.sh](runtime/run_server.sh)
- [runtime/run_server_2pass.sh](runtime/run_server_2pass.sh)
- [runtime/websocket/bin/funasr-wss-client-2pass.cpp](runtime/websocket/bin/funasr-wss-client-2pass.cpp)
- [runtime/websocket/bin/funasr-wss-client.cpp](runtime/websocket/bin/funasr-wss-client.cpp)
- [runtime/websocket/bin/funasr-wss-server-2pass.cpp](runtime/websocket/bin/funasr-wss-server-2pass.cpp)
- [runtime/websocket/bin/funasr-wss-server.cpp](runtime/websocket/bin/funasr-wss-server.cpp)
- [runtime/websocket/bin/websocket-server-2pass.cpp](runtime/websocket/bin/websocket-server-2pass.cpp)
- [runtime/websocket/bin/websocket-server-2pass.h](runtime/websocket/bin/websocket-server-2pass.h)
- [runtime/websocket/bin/websocket-server.cpp](runtime/websocket/bin/websocket-server.cpp)
- [runtime/websocket/bin/websocket-server.h](runtime/websocket/bin/websocket-server.h)
- [tests/test_websocket_file_finalization.py](tests/test_websocket_file_finalization.py)

</details>



The WebSocket Server is the core runtime component in FunASR, providing high-performance speech recognition services over WebSocket/WSS protocols. It supports multi-client concurrency and various service modes suited for offline transcription and real-time streaming scenarios. The implementation offers production-grade C++ server binaries alongside Python reference implementations for rapid development and prototyping.

This page presents a comprehensive architecture overview, including the underlying protocol, connection lifecycle management, concurrency and threading model, as well as service modes (offline, online, and 2pass), supported models, and client-server data flows.

---

## 1. Service Modes

The WebSocket Server operates in multiple modes to fit distinct application requirements:

| Mode           | Server Binary              | Description                                                                        | Usage Scenario                         |
|----------------|----------------------------|------------------------------------------------------------------------------------|--------------------------------------|
| **Offline**    | `funasr-wss-server`        | Complete offline audio file transcription using VAD segmentation.                  | Batch processing, transcription jobs |
| **2pass-online** | `funasr-wss-server-2pass`  | Real-time streaming recognition with immediate partial results.                    | Live captioning, interactive ASR     |
| **2pass-offline**| `funasr-wss-server-2pass`  | Streaming recognition that leverages offline model refinement at utterance end.    | Balanced latency and accuracy use cases|

The server can handle 100+ concurrent connections by utilizing separate IO and decoder thread pools, configurable for different hardware capabilities.

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:5-31](), [runtime/docs/SDK_advanced_guide_online_zh.md:6-25]()

---

## 2. Server Architecture Overview

The architecture is layered into client interfaces, a network layer, server process, threading pools, and the model inference pipeline.

### Component Diagram: WebSocket Server Component Architecture

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        PythonClient["funasr_wss_client.py<br/>Python Client"]
        CppClient["funasr-wss-client.cpp<br/>C++ Client"]
        WebClient["html/static/index.html<br/>Web Client"]
    end

    subgraph NetworkLayer["Network Layer"]
        WSEndpoint["websocketpp::endpoint<br/>Connection Management"]
        TLSContext["asio::ssl::context<br/>SSL/TLS Handler"]
    end

    subgraph ServerProcess["Server Process"]
        FunasrWss["funasr-wss-server.cpp<br/>Offline Server Entry"]
        FunasrWss2Pass["funasr-wss-server-2pass.cpp<br/>2-Pass Server Entry"]
        WebSocketServer["WebSocketServer class<br/>Message Processing"]
    end

    subgraph ThreadingPools["Thread Pools"]
        IoServer["io_server<br/>aio::io_context with --io-thread-num threads"]
        IoDecoder["io_decoder_<br/>aio::io_context with --decoder-thread-num threads"]
    end

    subgraph ModelPipeline["Model Pipeline"]
        FunOfflineInit["FunOfflineInit()<br/>Initialize ASR Handle"]
        FunTpassInit["FunTpassInit()<br/>Initialize 2Pass Handle"]
        FunOfflineInferBuffer["FunOfflineInferBuffer()<br/>Offline Audio Processing"]
        FunTpassInferBuffer["FunTpassInferBuffer()<br/>2Pass Streaming Processing"]
    end

    PythonClient --> WSEndpoint
    CppClient --> WSEndpoint
    WebClient --> WSEndpoint

    WSEndpoint --> TLSContext
    TLSContext --> WebSocketServer

    WebSocketServer --> FunasrWss
    WebSocketServer --> FunasrWss2Pass

    FunasrWss --> IoServer
    FunasrWss2Pass --> IoServer
    IoServer --> IoDecoder

    IoDecoder --> FunOfflineInferBuffer
    IoDecoder --> FunTpassInferBuffer

    FunOfflineInferBuffer --> FunOfflineInit
    FunTpassInferBuffer --> FunTpassInit
```

The clients connect via WebSocket or Secure WebSocket (WSS) endpoints managed by the `websocketpp` library. SSL/TLS is configured during server initialization via the `asio::ssl::context`. The server routes messages through the `WebSocketServer` class which manages connection state and dispatches audio buffers for decoding asynchronously via dedicated model inference functions.

Sources: [runtime/websocket/bin/funasr-wss-server.cpp:28-163](), [runtime/websocket/bin/funasr-wss-server-2pass.cpp:28-179](), [runtime/websocket/bin/websocket-server.cpp:13-72]()

---

## 3. C++ WebSocket Server Implementation

### 3.1 WebSocketServer Class Design

The main server class, `WebSocketServer`, manages WebSocket connection events, message receipt, audio buffering, and requesting ASR decoding services. Key responsibilities:

- **Connection management:** Creating and destroying per-connection data (`FUNASR_MESSAGE` objects) on `on_open` and `on_close` events.
- **Thread safety:** Uses mutexes (`thread_lock`) for safe concurrent access.
- **Audio buffering:** Accumulates incoming audio bytes in memory buffers before sending to ASR inference.
- **Asynchronous decoding:** Offloads decoding tasks to a separate ASIO thread pool (`io_decoder_`) to avoid blocking the network IO operations.
- **Result transmission:** Sends JSON-formatted ASR results back to clients over WebSocket (text frames).
- **SSL support:** The `on_tls_init` callback sets up TLS contexts for WSS connections.

### Diagram: WebSocketServer Class Responsibilities and Data Flow

```mermaid
graph TB
    subgraph ServerLifecycle["WebSocketServer Lifecycle"]
        OnOpen["on_open(connection_hdl)<br/>Create FUNASR_MESSAGE"]
        OnMessage["on_message(connection_hdl, msg_ptr)<br/>Handle text/audio data"]
        DoDecoder["do_decoder(buffer, hdl, params)<br/>Post to io_decoder_"]
        OnClose["on_close(connection_hdl)<br/>Mark connection closed"]
    end

    subgraph ConnectionState["Connection State"]
        FUNASRMessage["FUNASR_MESSAGE struct<br/>audio buffer samples<br/>decoder_handle<br/>access_num counter"]
        DataMap["data_map<connection_hdl, FUNASR_MESSAGE*>"]
    end

    subgraph Threads["Thread Contexts"]
        IoServer["asio::io_context io_server_<br/>IO thread pool"]
        IoDecoder["asio::io_context io_decoder_<br/>Decoder thread pool"]
    end

    OnOpen --> FUNASRMessage
    FUNASRMessage --> DataMap
    OnMessage --> DoDecoder
    DoDecoder --> IoDecoder

    IoServer -.-> OnMessage
    IoDecoder -.-> DoDecoder
    OnClose --> DataMap
```

In this design, each client connection is isolated via its `FUNASR_MESSAGE`, managing the buffered audio and decoder state. The `access_num` counter tracks active decoding jobs per connection to delay cleanup until all ongoing ASR tasks complete.

Sources: [runtime/websocket/bin/websocket-server.cpp:154-175](), [runtime/websocket/bin/websocket-server.cpp:177-192]()

---

## 4. Python WebSocket Server Implementation

For quick prototyping and customization, `runtime/python/websocket/funasr_wss_server.py` provides a Python asyncio-based WebSocket server using the `websockets` library.

### Key Features

- **Asyncio event-driven**: Supports asynchronous client handling.
- **ThreadPoolExecutor**: Offloads blocking ASR model inference calls to a thread pool to avoid event loop blocking.
- **Fine-grained concurrency**: Parameters control maximum concurrent calls for VAD, online ASR, offline ASR, punctuation, and speaker verification models.
- **Segment saving**: Optional saving of offline 2pass audio segments for offline debugging of VAD splits.
- **Speaker database caching:** File-based speaker info is cached and periodically reloaded to avoid excessive disk IO.

Sources: [runtime/python/websocket/funasr_wss_server.py:109-120](), [runtime/python/websocket/funasr_wss_server.py:190-223]()

---

## 5. Docker Deployment and Server Configuration

### 5.1 Official Docker Images

FunASR offers pre-built docker images for different runtime modes and hardware platforms:

| Service Type            | Docker Image                       | Version     | Description                          |
|------------------------|---------------------------------|-------------|------------------------------------|
| Mandarin Offline CPU    | `funasr-runtime-sdk-cpu`         | 0.4.7       | Offline file transcription         |
| 2-Pass Offline + Online | `funasr-runtime-sdk-online-cpu`  | 0.1.13      | Real-time + offline streaming       |
| English Offline CPU     | `funasr-runtime-sdk-en-cpu`      | 0.1.8       | Offline English transcription       |
| Mandarin Offline GPU    | `funasr-runtime-sdk-gpu`         | 0.2.0       | GPU accelerated offline recognition|

**Example usage (offline server):**
```bash
sudo docker pull registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7
sudo docker run -p 10095:10095 -it --privileged=true -v $PWD/models:/workspace/models registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.7
```

### 5.2 Server Capacity Recommendations

| Configuration | vCPU     | Memory | Approximate Supported Connections |
| ------------- | -------- | -------| --------------------------------- |
| Small         | 4 cores  | 8GB    | ~32                              |
| Medium        | 16 cores | 32GB   | ~64                              |
| Large         | 64 cores | 128GB  | ~200                             |

Sources: [runtime/docs/SDK_advanced_guide_offline_zh.md:24-31](), [runtime/docs/SDK_advanced_guide_online_zh.md:40-49](), [runtime/readme_cn.md:22-24]()

---

## 6. Model Integration and Initialization

The server supports models downloaded automatically from ModelScope or local paths, including ASR, VAD, punctuation, ITN, and language models.

At startup, command line arguments specify model locations:

- `--download-model-dir`: Local directory to cache downloaded models.
- `--model-dir`, `--vad-dir`, `--punc-dir`, `--itn-dir`, `--lm-dir`: Paths or ModelScope IDs.
- Additional args control revision versions and quantization.

### Model Initialization Workflow

```mermaid
graph TD
    ServerStart["funasr-wss-server.cpp main()"]
    CmdParse["TCLAP parsing command line args"]
    Download["Download models from ModelScope (if needed)"]
    FunOfflineInit["FunOfflineInit() to create ASR handle"]
    FunTpassInit["FunTpassInit() to create 2Pass handle"]
    WebsocketInit["WebSocketServer.init_asr(asr_handle)"]

    ServerStart --> CmdParse
    CmdParse --> Download
    Download --> FunOfflineInit
    Download --> FunTpassInit
    FunOfflineInit --> WebsocketInit
```

Sources: [runtime/websocket/bin/funasr-wss-server.cpp:42-163](), [runtime/websocket/bin/funasr-wss-server-2pass.cpp:41-179]()

---

## 7. Server Configuration and Command Line Parameters

The server binaries use `TCLAP` to define configurable parameters:

| Parameter           | Type       | Default                            | Description                        |
|---------------------|------------|----------------------------------|----------------------------------|
| `--download-model-dir` | string   | `/workspace/models`               | Directory to cache/download models|
| `--model-dir`         | string   | `/workspace/models/asr`           | ASR model path or ModelScope ID   |
| `--vad-dir`           | string   | `/workspace/models/vad`           | VAD model location                |
| `--punc-dir`          | string   | `/workspace/models/punc`          | Punctuation model location       |
| `--itn-dir`           | string   | `thuduj12/fst_itn_zh`            | ITN model location               |
| `--lm-dir`            | string   | `damo/speech_ngram_lm_zh-cn-ai-wesp-fst` | Language model path           |
| `--port`              | int      | 10095                            | WebSocket listen port            |
| `--decoder-thread-num`| int      | CPU core count                   | Number of decoder threads        |
| `--io-thread-num`     | int      | 2                               | Number of IO threads             |
| `--model-thread-num`  | int      | 1                               | Threads per ASR stream           |
| `--certfile`          | string   | `../../../ssl_key/server.crt`    | SSL certificate file path        |
| `--keyfile`           | string   | `../../../ssl_key/server.key`    | SSL key file path                |
| `--hotword`           | string   | `/workspace/resources/hotwords.txt` | Hotword bias file               |

Sources: [runtime/websocket/bin/funasr-wss-server.cpp:98-113](), [runtime/docs/SDK_advanced_guide_online_zh.md:118-137](), [runtime/run_server.sh:13-15]()

### SSL/TLS Configuration

The server supports SSL via TLS context initialization:

```cpp
// runtime/websocket/bin/websocket-server.cpp:34-53
context_ptr ctx = websocketpp::lib::make_shared<asio::ssl::context>(asio::ssl::context::sslv23);
ctx->set_options(asio::ssl::context::default_workarounds | asio::ssl::context::no_sslv2 | asio::ssl::context::no_sslv3);
ctx->use_certificate_chain_file(s_certfile);
ctx->use_private_key_file(s_keyfile, asio::ssl::context::pem);
```

You can disable SSL by passing the parameter `--certfile 0`.

Sources: [runtime/websocket/bin/websocket-server.cpp:23-58]()

---

## 8. Client-Server Protocol

### 8.1 Message Types

- **JSON messages (text frames):** Configuration and control messages such as mode (offline, online, 2pass), hotword lists, punctuation flags.
- **Binary messages (binary frames):** PCM16 audio data chunks streamed to server.

### 8.2 Protocol Flow Diagram

```mermaid
graph TD
    Client["funasr_wss_client.py / funasr-wss-client.cpp"]
    JSONSend["Send JSON Config<br/>mode, hotwords, itn, chunk params"]
    AudioSend["Send Audio Binary<br/>PCM16 audio chunks"]
    
    ServerRecvJSON["WebSocketServer::on_message()<br/>Parse JSON config"]
    AppendBuffer["Append audio to FUNASR_MESSAGE.samples"]
    DecoderTrigger["WebSocketServer::do_decoder()<br/>Post decode task"]
    ASRInfer["FunOfflineInferBuffer() / FunTpassInferBuffer()"]
    SendResult["Send JSON transcription result to client"]

    Client --> JSONSend
    Client --> AudioSend
    JSONSend --> ServerRecvJSON
    AudioSend --> AppendBuffer
    AppendBuffer --> DecoderTrigger
    DecoderTrigger --> ASRInfer
    ASRInfer --> SendResult
    SendResult --> Client
```

**Example JSON Configuration Message (Python Client):**

```python
message = json.dumps({
    "mode": args.mode,
    "chunk_size": args.chunk_size,
    "chunk_interval": args.chunk_interval,
    "encoder_chunk_look_back": args.encoder_chunk_look_back,
    "decoder_chunk_look_back": args.decoder_chunk_look_back,
    "wav_name": "microphone",
    "is_speaking": True,
    "hotwords": hotword_msg,
    "itn": use_itn,
})
```

Sources: [runtime/python/websocket/funasr_wss_client.py:167-181](), [runtime/websocket/bin/websocket-server.cpp:61-152]()

---

## 9. Hotword Support

- **Server-side hotwords:** Loaded globally on server start from a file specified via the `--hotword` parameter (format: one hotword per line with weight), affecting all clients.
- **Client-side hotwords:** Can be sent during session initialization for per-session biasing.
- **Format Example:**

```
阿里巴巴 20
腾讯 15
```

Hotwords are embedded and used to bias the ASR decoding process improving recognition accuracy for custom vocabularies.

Sources: [runtime/websocket/bin/funasr-wss-server.cpp:123-125](), [runtime/docs/SDK_advanced_guide_offline_zh.md:138-140]()

---

## 10. Performance and Thread Management

### 10.1 Dual Thread Pool Architecture

To maximize concurrency and throughput, the server employs two thread pools with ASIO:

- **IO Thread Pool (io_thread_num):** Handles WebSocket network communication, connection management, and dispatching messages.
- **Decoder Thread Pool (decoder_thread_num):** Processes intensive ASR decoding tasks asynchronously, preventing blocking of IO.

This separation allows the server to efficiently handle 100+ concurrent client sessions.

Sources: [runtime/websocket/bin/funasr-wss-server.cpp:101-104](), [runtime/websocket/bin/websocket-server.cpp:9-11]()

### 10.2 Multi-Client Connection Management

Each WebSocket client connection is mapped to a unique `FUNASR_MESSAGE` instance holding audio buffers and decoder handles. On `on_open`, a new message struct is created; on `on_close`, the server waits for all outstanding decoder tasks (tracked by `access_num`) to finish before cleanup.

This careful management prevents race conditions and ensures memory safety with multiple concurrent clients.

Sources: [runtime/websocket/bin/websocket-server.cpp:154-175](), [runtime/websocket/bin/websocket-server.cpp:177-192]()

---

# Summary

The FunASR WebSocket Server architecture is designed for scalable, concurrent speech recognition services supporting offline batch transcription, real-time streaming, and hybrid 2pass modes. Implementation includes C++ servers with sophisticated threading and SSL support and Python servers for development flexibility. Model resources are integrated seamlessly from ModelScope with configurable hotword biasing and inference parameters.

The communication protocol uses JSON for control and binary audio streams for input, allowing various client implementations in Python, C++, HTML, Java, and C#.

This design enables stable deployment in production environments with high resource utilization and multiple concurrent client connections.

---

# References and Sources

- [runtime/docs/SDK_advanced_guide_offline_zh.md:5-31]()
- [runtime/docs/SDK_advanced_guide_online_zh.md:6-25]()
- [runtime/websocket/bin/funasr-wss-server.cpp:28-163]()
- [runtime/websocket/bin/funasr-wss-server-2pass.cpp:28-179]()
- [runtime/websocket/bin/websocket-server.cpp:13-192]()
- [runtime/python/websocket/funasr_wss_server.py:109-120]()
- [runtime/python/websocket/funasr_wss_server.py:190-223]()
- [runtime/docs/SDK_advanced_guide_offline_zh.md:49-58]()
- [runtime/docs/SDK_advanced_guide_online_zh.md:40-49]()
- [runtime/readme_cn.md:22-24]()
- [runtime/websocket/bin/funasr-wss-server.cpp:123-125]()
- [runtime/docs/SDK_advanced_guide_offline_zh.md:138-140]()
- [runtime/websocket/bin/funasr-wss-server.cpp:98-113]()
- [runtime/docs/SDK_advanced_guide_online_zh.md:118-137]()
- [runtime/run_server.sh:13-15]()
- [runtime/websocket/bin/websocket-server.cpp:23-58]()
- [runtime/python/websocket/funasr_wss_client.py:167-181]()

---

# Page: C++ Runtime (ONNX/LibTorch)

# C++ Runtime (ONNX/LibTorch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-08-03-funasr-binary-json-timestamps.md](docs/superpowers/plans/2026-08-03-funasr-binary-json-timestamps.md)
- [docs/superpowers/specs/2026-08-03-funasr-binary-json-timestamps-design.md](docs/superpowers/specs/2026-08-03-funasr-binary-json-timestamps-design.md)
- [runtime/docs/onnxruntime_binary_output.md](runtime/docs/onnxruntime_binary_output.md)
- [runtime/docs/onnxruntime_binary_output_zh.md](runtime/docs/onnxruntime_binary_output_zh.md)
- [runtime/docs/websocket_protocol.md](runtime/docs/websocket_protocol.md)
- [runtime/docs/websocket_protocol_zh.md](runtime/docs/websocket_protocol_zh.md)
- [runtime/onnxruntime/CMakeLists.txt](runtime/onnxruntime/CMakeLists.txt)
- [runtime/onnxruntime/bin/CMakeLists.txt](runtime/onnxruntime/bin/CMakeLists.txt)
- [runtime/onnxruntime/bin/funasr-onnx-2pass-rtf.cpp](runtime/onnxruntime/bin/funasr-onnx-2pass-rtf.cpp)
- [runtime/onnxruntime/bin/funasr-onnx-2pass.cpp](runtime/onnxruntime/bin/funasr-onnx-2pass.cpp)
- [runtime/onnxruntime/bin/funasr-onnx-offline-rtf.cpp](runtime/onnxruntime/bin/funasr-onnx-offline-rtf.cpp)
- [runtime/onnxruntime/bin/funasr-onnx-offline.cpp](runtime/onnxruntime/bin/funasr-onnx-offline.cpp)
- [runtime/onnxruntime/bin/result-json.cpp](runtime/onnxruntime/bin/result-json.cpp)
- [runtime/onnxruntime/include/audio.h](runtime/onnxruntime/include/audio.h)
- [runtime/onnxruntime/include/com-define.h](runtime/onnxruntime/include/com-define.h)
- [runtime/onnxruntime/include/funasrruntime.h](runtime/onnxruntime/include/funasrruntime.h)
- [runtime/onnxruntime/include/model.h](runtime/onnxruntime/include/model.h)
- [runtime/onnxruntime/include/offline-stream.h](runtime/onnxruntime/include/offline-stream.h)
- [runtime/onnxruntime/include/vad-model.h](runtime/onnxruntime/include/vad-model.h)
- [runtime/onnxruntime/src/CMakeLists.txt](runtime/onnxruntime/src/CMakeLists.txt)
- [runtime/onnxruntime/src/audio.cpp](runtime/onnxruntime/src/audio.cpp)
- [runtime/onnxruntime/src/commonfunc.h](runtime/onnxruntime/src/commonfunc.h)
- [runtime/onnxruntime/src/ct-transformer-online.cpp](runtime/onnxruntime/src/ct-transformer-online.cpp)
- [runtime/onnxruntime/src/ct-transformer.cpp](runtime/onnxruntime/src/ct-transformer.cpp)
- [runtime/onnxruntime/src/fsmn-vad-online.cpp](runtime/onnxruntime/src/fsmn-vad-online.cpp)
- [runtime/onnxruntime/src/fsmn-vad-online.h](runtime/onnxruntime/src/fsmn-vad-online.h)
- [runtime/onnxruntime/src/fsmn-vad.cpp](runtime/onnxruntime/src/fsmn-vad.cpp)
- [runtime/onnxruntime/src/fsmn-vad.h](runtime/onnxruntime/src/fsmn-vad.h)
- [runtime/onnxruntime/src/funasrruntime.cpp](runtime/onnxruntime/src/funasrruntime.cpp)
- [runtime/onnxruntime/src/offline-stream.cpp](runtime/onnxruntime/src/offline-stream.cpp)
- [runtime/onnxruntime/src/paraformer-torch.cpp](runtime/onnxruntime/src/paraformer-torch.cpp)
- [runtime/onnxruntime/src/paraformer-torch.h](runtime/onnxruntime/src/paraformer-torch.h)
- [runtime/onnxruntime/src/paraformer.cpp](runtime/onnxruntime/src/paraformer.cpp)
- [runtime/onnxruntime/src/paraformer.h](runtime/onnxruntime/src/paraformer.h)
- [runtime/onnxruntime/src/precomp.h](runtime/onnxruntime/src/precomp.h)
- [runtime/onnxruntime/src/tpass-stream.cpp](runtime/onnxruntime/src/tpass-stream.cpp)
- [runtime/onnxruntime/src/util.cpp](runtime/onnxruntime/src/util.cpp)
- [runtime/onnxruntime/src/util.h](runtime/onnxruntime/src/util.h)
- [runtime/onnxruntime/src/vocab.cpp](runtime/onnxruntime/src/vocab.cpp)
- [runtime/onnxruntime/src/vocab.h](runtime/onnxruntime/src/vocab.h)
- [runtime/onnxruntime/third_party/kaldi/base/kaldi-types.h](runtime/onnxruntime/third_party/kaldi/base/kaldi-types.h)
- [runtime/onnxruntime/third_party/openfst/src/include/fst/types.h](runtime/onnxruntime/third_party/openfst/src/include/fst/types.h)
- [runtime/onnxruntime/third_party/yaml-cpp/CMakeLists.txt](runtime/onnxruntime/third_party/yaml-cpp/CMakeLists.txt)

</details>



## Purpose and Scope

The C++ Runtime provides a high-performance, production-ready implementation of FunASR's speech recognition functionalities. It supports efficient inference engines powered by ONNX Runtime and LibTorch backends, optimized for low-latency and batch processing scenarios. This runtime targets deployment environments ranging from standalone batch transcription applications to real-time streaming servers, with enhanced flexibility through unified C-style APIs.

This documentation details the underlying architecture, model initialization, inference workflows, and the core classes/functions involved in the C++ runtime, including handling ONNX and LibTorch models and integration of auxiliary modules like VAD and punctuation models.

## Architecture Overview

The C++ Runtime is architected as layered components abstracted behind unified interfaces, enabling modularity and extensibility.

```mermaid
graph TB
    subgraph Application_Layer
        CAPI["C API Functions<br/>funasrruntime.cpp<br/>FunASRInit, FunASRInfer"]
        WSServer["WebSocket Server<br/>funasr-wss-server"]
        CLITools["CLI Tools<br/>funasr-onnx-offline.cpp"]
    end
    
    subgraph Runtime_Core
        ModelFactory["funasr::CreateModel() Factory<br/>Model instantiation"]
        OfflineStream["OfflineStream<br/>offline-stream.cpp"]
        TpassStream["TpassStream<br/>tpass-stream.cpp"]
    end
    
    subgraph Model_Implementations
        Paraformer["Paraformer Class<br/>ONNX backend<br/>paraformer.cpp"]
        ParaformerTorch["ParaformerTorch Class<br/>LibTorch backend<br/>paraformer-torch.cpp"]
        SenseVoiceSmall["SenseVoiceSmall Class<br/>ONNX<br/>sense-voice-small.cpp"]
    end
    
    subgraph Processing_Pipeline
        Audio["Audio Class<br/>audio.cpp"]
        VadModel["VadModel Class<br/>fsmn-vad.cpp"]
        PuncModel["PuncModel Class<br/>ct-transformer.cpp"]
    end
    
    subgraph Inference_Backends
        ONNX["ONNX Runtime<br/>Ort::Session"]
        LibTorch["LibTorch Backend<br/>torch::jit::script::Module"]
    end
    
    CAPI --> ModelFactory
    WSServer --> CAPI
    CLITools --> CAPI
    
    ModelFactory --> OfflineStream
    ModelFactory --> TpassStream
    
    OfflineStream --> Paraformer
    OfflineStream --> ParaformerTorch
    OfflineStream --> SenseVoiceSmall
    
    Paraformer --> ONNX
    ParaformerTorch --> LibTorch
    SenseVoiceSmall --> ONNX
    
    OfflineStream --> Audio
    OfflineStream --> VadModel
    OfflineStream --> PuncModel
```

**Sources:** [runtime/onnxruntime/src/funasrruntime.cpp:6-51](), [runtime/onnxruntime/src/offline-stream.cpp:4-151](), [runtime/onnxruntime/include/model.h:13-46]()

---

## Core Components

### Model Abstraction Layer

All ASR models implement a common abstract interface class `Model` to unify interaction and simplify runtime orchestration.

```mermaid
classDiagram
    class Model {
        <<interface>>
        +StartUtterance()*
        +EndUtterance()*
        +Reset()*
        +Forward(float* din, int len, bool finished)*
        +GetAsrSampleRate()*
        +InitAsr()
        +InitLm()
    }
    
    class Paraformer {
        -env_: Ort::Env
        -session_options_: Ort::SessionOptions
        -m_session_: unique_ptr~Ort::Session~
        +InitAsr(am_model, am_cmvn, am_config, token_file, thread_num)
        +Forward(din, len, input_finished, hw_emb, decoder_handle)
    }
    
    class ParaformerTorch {
        -model_: shared_ptr~TorchModule~
        -hw_model_: shared_ptr~TorchModule~
        -use_hotword: bool
        +InitAsr(am_model, am_cmvn, am_config, token_file, thread_num)
        +InitHwCompiler(hw_model, thread_num)
        +WarmUp()
    }
    
    Model <|-- Paraformer
    Model <|-- ParaformerTorch
```

- The **`Model`** interface defines lifecycle methods (`StartUtterance`, `EndUtterance`, `Reset`), core inference `Forward`, and initialization routines for acoustic and language models.
- **`Paraformer`** is the ONNX Runtime CPU backend model, managing an `Ort::Session` for ASR inference.
- **`ParaformerTorch`** is the LibTorch backend supporting GPU acceleration and advanced optimizations like BladeDisc.

**Sources:** [runtime/onnxruntime/include/model.h:13-42](), [runtime/onnxruntime/src/paraformer.cpp:14-18](), [runtime/onnxruntime/src/paraformer-torch.cpp:14-17](), [runtime/onnxruntime/src/offline-stream.cpp:50-57]()

---

### Stream Processing Components

Stream processors orchestrate audio data flow, model invocation, and integration of auxiliary models.

| Component         | Source File             | Role                                                  |
|-------------------|-------------------------|-------------------------------------------------------|
| `OfflineStream`   | `offline-stream.cpp`    | Manages batch offline ASR inference, VAD, punctuation integration, and language model rescoring. |
| `TpassStream`     | `tpass-stream.cpp`      | Implements two-pass streaming ASR: online streaming decoding followed by offline correction. |
| `Audio`           | `audio.cpp`             | Audio input handling: load from WAV/PCM/various formats, resampling, chunking, and buffering. |
| `VadModel`        | `fsmn-vad.cpp`          | Voice Activity Detection model interface and inference. |
| `PuncModel`       | `ct-transformer.cpp`    | Punctuation restoration model interface and execution. |

**Sources:** [runtime/onnxruntime/src/offline-stream.cpp:4-151](), [runtime/onnxruntime/include/offline-stream.h:1-50](), [runtime/onnxruntime/src/audio.cpp:38-115]()

---

### Model Factory and Configuration

Model instantiation is controlled via a factory pattern, centralizing configuration management and backend selection.

- The `CreateModel()` function accepts a key-value map for model path configuration, thread count, and ASR type.
- The `OfflineStream` constructor selects ONNX or LibTorch backends based on GPU availability and model presence.
- Model components (ASR, VAD, LM, Punctuation, ITN) are initialized conditionally based on directory presence in configuration.

| Config Key  | Description                               | Possible Values / Notes                 |
|-------------|-------------------------------------------|---------------------------------------|
| `MODEL_DIR` | Path to acoustic model directory           | Contains model files: `model.onnx`, `am.mvn`, `config.yaml` |
| `VAD_DIR`   | Path to VAD model directory                 | Optional VAD model files               |
| `PUNC_DIR`  | Path to punctuation model directory        | Optional                               |
| `LM_DIR`    | Language model directory                     | For FST-based decoding support        |
| `QUANTIZE`  | Use quantized ONNX model                     | `"true"` or `"false"`                  |
| `BLADEDISC` | Use BladeDisc optimization (TorchScript)    | `"true"` or `"false"`                  |

**Sources:** [runtime/onnxruntime/src/offline-stream.cpp:40-57](), [runtime/onnxruntime/include/com-define.h:15-87]()

---

## Runtime Backends

### ONNX Runtime Backend

The ONNX backend relies on the ONNX Runtime to execute exported model graphs on CPU.

- Uses `Ort::Env` and `Ort::SessionOptions` to configure the session for multi-threading and optimizations (disables CPU memory arena for efficiency).
- Model and associated files loaded during `InitAsr` include acoustic model `.onnx`, CMVN statistics, config YAML, and tokens.
- Input and output tensor names are dynamically queried from the session for flexible model graph changes.

Initialization snippet:
```cpp
session_options_.SetIntraOpNumThreads(thread_num);
session_options_.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
session_options_.DisableCpuMemArena();

m_session_ = std::make_unique<Ort::Session>(env_, ORTSTRING(am_model).c_str(), session_options_);
```

**Sources:** [runtime/onnxruntime/src/paraformer.cpp:21-54]()

### LibTorch Backend

The LibTorch backend supports GPU execution of TorchScript models.

- During initialization, verifies CUDA availability and selects device accordingly.
- Loads `torch::jit::script::Module` model artifacts.
- Supports advanced inference features like hotword embedding compilation via dedicated sub-models.
- Performs warm-up inference passes to preload CUDA kernels.

Initialization key points:
```cpp
torch::DeviceType device = at::kCPU;
#ifdef USE_GPU
  if (torch::cuda::is_available())
      device = at::kCUDA;
#endif

torch::jit::script::Module model = torch::jit::load(am_model, device);
model_ = std::make_shared<TorchModule>(std::move(model));
model_->eval();
```

**Sources:** [runtime/onnxruntime/src/paraformer-torch.cpp:14-65](), [runtime/onnxruntime/src/paraformer-torch.cpp:109-133]()

---

## API Structure

### C-Style API Functions

The runtime exposes a C-compatible API via `funasrruntime.cpp` for integration with other languages and systems.

| API Name                 | Description                                 | Return Type                     |
|--------------------------|---------------------------------------------|--------------------------------|
| `FunASRInit()`           | Initialize ASR model with model paths       | `FUNASR_HANDLE` (model pointer)  |
| `FunOfflineInit()`       | Initialize offline streaming ASR             | `FUNASR_HANDLE` (stream)         |
| `FunOfflineInfer()`      | Perform offline inference on audio file      | `FUNASR_RESULT` (result pointer) |
| `FunOfflineInferBuffer()`| Perform offline inference on audio buffer    | `FUNASR_RESULT`                  |
| `FunASRWfstDecoderInit()`| Initialize WFST decoder handle                | `FUNASR_DEC_HANDLE`              |
| `FunASRGetResult()`      | Extract recognized text from result pointer | `char*`                         |
| `FunASRFreeResult()`     | Release memory of result pointer              | `void`                         |

**Invocation and Result Flow:**
```mermaid
graph TD
    subgraph Initialization [funasrruntime.cpp]
        FunOfflineInit["FunOfflineInit() -> FUNASR_HANDLE"]
        WfstDecoderInit["FunASRWfstDecoderInit() -> FUNASR_DEC_HANDLE"]
    end
    
    subgraph Inference [funasrruntime.cpp]
        FunOfflineInfer["FunOfflineInfer()"]
        FunOfflineInferBuffer["FunOfflineInferBuffer()"]
    end
    
    subgraph ResultHandling
        GetResult["FunASRGetResult()"]
        FreeResult["FunASRFreeResult()"]
    end
    
    FunOfflineInit --> WfstDecoderInit
    WfstDecoderInit --> FunOfflineInfer
    FunOfflineInfer --> GetResult
    GetResult --> FreeResult
```

- Handles such as `FUNASR_HANDLE` encapsulate opaque pointers to model instances or streams.
- The API supports multiple inference modes: file-based, buffer-based, online streaming.

**Sources:** [runtime/onnxruntime/src/funasrruntime.cpp:6-83](), [runtime/onnxruntime/src/funasrruntime.cpp:207-232](), [runtime/onnxruntime/bin/funasr-onnx-offline.cpp:113-117]()

---

## Audio Processing Pipeline

The `Audio` class manages audio decoding, resampling, buffering, and chunking for both streaming and batch ASR.

- Supports loading WAV, PCM, and various other audio formats (via FFmpeg integration).
- Validates wave headers, enforces sample rates, converts formats to 16kHz float arrays.
- Provides segmented frames or chunks suitable for feeding into ASR models.
- Integrates with VAD model instances for speech/non-speech segment detection, enabling efficient audio splitting.

Key methods and behaviors in audio processing:

| Method | Description |
|--------|-------------|
| `LoadWav()` | Loads a wave file, verifies format, extracts samples |
| `LoadPcmwav()` | Loads raw PCM waveform with provided sampling rate |
| `FfmpegLoad()` | Uses FFmpeg libraries to load varied audio formats |
| `Fetch()` | Returns audio frames from internal buffers in sequence |
| `Split(VadModel*)` | Split audio into speech segments based on VAD output |
| `WavResample()` | Resamples audio waveform to model-required sampling rate |

```mermaid
graph LR
    AudioFile["Audio Input File / Buffer"] -->|LoadWav()/LoadPcmwav()/FfmpegLoad()| AudioObj[Audio]
    AudioObj -->|Resample if needed| ResampledAudio[Aligned Float Data]
    ResampledAudio -->|Fetch()/Split()| Chunks[Audio Chunks]
    Chunks -->|Forward| ASRModel[(Model::Forward())]
```

**Sources:** [runtime/onnxruntime/src/audio.cpp:48-115](), [runtime/onnxruntime/include/audio.h:53-116]()

---

## Performance Benchmarking

The runtime provides `funasr-onnx-offline-rtf` CLI tool (in `funasr-onnx-offline-rtf.cpp`) to benchmark Real-Time Factor (RTF) performance.

- Spawns multiple threads for concurrent inference using `std::thread`.
- Uses atomic counters (`std::atomic<int> wav_index`) to safely share and distribute workload across threads.
- Measures processing duration and audio length to compute throughput.
- Supports loading hotword files and loading FST decoder resources for realistic decoding scenarios.

Threaded inference flow:

```mermaid
flowchart TD
    wav_files["WAV file list"]
    wav_index["std::atomic<int> wav_index = 0"]
    ThreadPool["Multiple threads"]
    EachThread["Each thread fetches index i from wav_index"]
    Inference["Calls FunOfflineInfer() per audio"]
    ResultProcess["Processes and prints results, updates total time and length"]

    wav_files -->|shared| wav_index
    ThreadPool --> EachThread
    EachThread --> Inference --> ResultProcess
```

**Sources:** [runtime/onnxruntime/bin/funasr-onnx-offline-rtf.cpp:23-105]()

---

# Summary

The C++ Runtime of FunASR provides a robust and extensible foundation for speech recognition using ONNX Runtime and LibTorch backends. It features modular model interface abstraction, flexible stream processing with offline and two-pass streaming modes, and a comprehensive C API for easy integration. Audio ingestion is handled seamlessly with resampling and segmentation support, facilitating robust inference pipelines optimized for production use cases.

---

# References

- Model Factory, Streams, and API: `runtime/onnxruntime/src/funasrruntime.cpp:6-83`  
- OfflineStream orchestration: `runtime/onnxruntime/src/offline-stream.cpp:4-151`  
- Paraformer ONNX backend model: `runtime/onnxruntime/src/paraformer.cpp:14-150`  
- ParaformerTorch LibTorch backend: `runtime/onnxruntime/src/paraformer-torch.cpp:14-137`  
- Audio processing implementation: `runtime/onnxruntime/src/audio.cpp:38-115`  
- Core Model interface: `runtime/onnxruntime/include/model.h:13-42`  
- Performance benchmarking tool: `runtime/onnxruntime/bin/funasr-onnx-offline-rtf.cpp:23-105`

---

# Page: Python Runtime

# Python Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-funasr-onnx-package.yml](.github/workflows/test-funasr-onnx-package.yml)
- [examples/industrial_data_pretraining/sense_voice/export.py](examples/industrial_data_pretraining/sense_voice/export.py)
- [funasr/models/sense_voice/export_meta.py](funasr/models/sense_voice/export_meta.py)
- [runtime/python/libtorch/demo_contextual_paraformer.py](runtime/python/libtorch/demo_contextual_paraformer.py)
- [runtime/python/libtorch/demo_paraformer.py](runtime/python/libtorch/demo_paraformer.py)
- [runtime/python/libtorch/demo_seaco_paraformer.py](runtime/python/libtorch/demo_seaco_paraformer.py)
- [runtime/python/libtorch/demo_sensevoice_small.py](runtime/python/libtorch/demo_sensevoice_small.py)
- [runtime/python/libtorch/funasr_torch/__init__.py](runtime/python/libtorch/funasr_torch/__init__.py)
- [runtime/python/libtorch/funasr_torch/paraformer_bin.py](runtime/python/libtorch/funasr_torch/paraformer_bin.py)
- [runtime/python/libtorch/funasr_torch/sensevoice_bin.py](runtime/python/libtorch/funasr_torch/sensevoice_bin.py)
- [runtime/python/libtorch/funasr_torch/utils/postprocess_utils.py](runtime/python/libtorch/funasr_torch/utils/postprocess_utils.py)
- [runtime/python/libtorch/funasr_torch/utils/sentencepiece_tokenizer.py](runtime/python/libtorch/funasr_torch/utils/sentencepiece_tokenizer.py)
- [runtime/python/libtorch/setup.py](runtime/python/libtorch/setup.py)
- [runtime/python/onnxruntime/demo_contextual_paraformer.py](runtime/python/onnxruntime/demo_contextual_paraformer.py)
- [runtime/python/onnxruntime/demo_paraformer_online.py](runtime/python/onnxruntime/demo_paraformer_online.py)
- [runtime/python/onnxruntime/demo_sencevoice_small.py](runtime/python/onnxruntime/demo_sencevoice_small.py)
- [runtime/python/onnxruntime/funasr_onnx/__init__.py](runtime/python/onnxruntime/funasr_onnx/__init__.py)
- [runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py](runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py)
- [runtime/python/onnxruntime/funasr_onnx/paraformer_online_bin.py](runtime/python/onnxruntime/funasr_onnx/paraformer_online_bin.py)
- [runtime/python/onnxruntime/funasr_onnx/punc_bin.py](runtime/python/onnxruntime/funasr_onnx/punc_bin.py)
- [runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py](runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py)
- [runtime/python/onnxruntime/funasr_onnx/utils/frontend.py](runtime/python/onnxruntime/funasr_onnx/utils/frontend.py)
- [runtime/python/onnxruntime/funasr_onnx/utils/postprocess_utils.py](runtime/python/onnxruntime/funasr_onnx/utils/postprocess_utils.py)
- [runtime/python/onnxruntime/funasr_onnx/utils/sentencepiece_tokenizer.py](runtime/python/onnxruntime/funasr_onnx/utils/sentencepiece_tokenizer.py)
- [runtime/python/onnxruntime/funasr_onnx/utils/utils.py](runtime/python/onnxruntime/funasr_onnx/utils/utils.py)
- [runtime/python/onnxruntime/funasr_onnx/vad_bin.py](runtime/python/onnxruntime/funasr_onnx/vad_bin.py)
- [runtime/python/onnxruntime/setup.py](runtime/python/onnxruntime/setup.py)
- [tests/test_funasr_onnx_release.py](tests/test_funasr_onnx_release.py)

</details>



## Purpose and Scope

The Python Runtime provides lightweight, production-ready Python packages for deploying FunASR models, enabling inference using exported models without the full training framework. It consists of two parallel runtime implementations:

- **funasr_onnx**: Uses ONNX Runtime backend for model inference. Suitable for CPU/GPU environments with ONNX models.
- **funasr_torch**: Uses LibTorch (PyTorch TorchScript) backend for model inference. Suitable for PyTorch-friendly environments.

Both runtimes support a variety of ASR models with consistent APIs and facilitate deployment in Python environments requiring fast, efficient ASR inference.

For model exporting details, see the [Model Export and Optimization](#7) section. For C++ runtime, see [C++ Runtime (ONNX/LibTorch)](#4.2). Containerized deployment is covered in [Docker Deployment](#4.4).

---

## Runtime Architecture Overview

The Python Runtime packages are structured with modular components reflecting core ASR stages: audio frontend, tokenizer, model inference, and post-processing. They provide model-specific classes that wrap the inference and preprocessing/post-processing pipelines.

### System to Code Entity Mapping

This diagram shows how natural language system components of the Python runtime map to concrete code components:

```mermaid
graph TB
    subgraph "User Application"
        UserCode["User Python Code (script/notebook)"]
    end

    subgraph "Python Runtime Layer"
        subgraph "funasr_onnx Package"
            ONNX_PF["Paraformer (paraformer_bin.py)"]
            ONNX_PF_Online["Paraformer Online (paraformer_online_bin.py)"]
            ONNX_SenseVoice["SenseVoiceSmall (sensevoice_bin.py)"]
            ONNX_VAD["Fsmn_vad (vad_bin.py)"]
            ONNX_PUNC["CT_Transformer (punc_bin.py)"]
            OrtInferSession["OrtInferSession (utils/utils.py)"]
        end

        subgraph "funasr_torch Package"
            Torch_PF["Paraformer (paraformer_bin.py)"]
            Torch_SenseVoice["SenseVoiceSmall (sensevoice_bin.py)"]
            TorchJIT["torch.jit.load (TorchScript loader)"]
        end

        subgraph "Shared Components"
            WavFrontend["WavFrontend / WavFrontendOnline (utils/frontend.py)"]
            Tokenizer["SentencepiecesTokenizer (utils/sentencepiece_tokenizer.py)"]
            PostProcess["postprocess_utils (utils/postprocess_utils.py)"]
        end
    end

    subgraph "Inference Backends"
        ONNXRuntime["onnxruntime CPU/GPU Execution"]
        LibTorch["PyTorch LibTorch TorchScript Execution"]
    end

    subgraph "Model Hub and Storage"
        ModelDir["Model Directory: model.onnx / model.torchscript, config.yaml, am.mvn, tokens.json"]
        ModelScopeHub["ModelScope Snapshot Download"]
    end

    UserCode --> ONNX_PF
    UserCode --> ONNX_PF_Online
    UserCode --> ONNX_SenseVoice
    UserCode --> ONNX_VAD
    UserCode --> ONNX_PUNC
    UserCode --> Torch_PF
    UserCode --> Torch_SenseVoice

    ONNX_PF --> OrtInferSession
    ONNX_PF_Online --> OrtInferSession
    ONNX_SenseVoice --> OrtInferSession
    ONNX_VAD --> OrtInferSession
    ONNX_PUNC --> OrtInferSession

    Torch_PF --> TorchJIT
    Torch_SenseVoice --> TorchJIT

    ONNX_PF --> WavFrontend
    ONNX_PF_Online --> WavFrontend
    ONNX_SenseVoice --> WavFrontend
    Torch_PF --> WavFrontend
    Torch_SenseVoice --> WavFrontend

    ONNX_PF --> Tokenizer
    ONNX_SenseVoice --> Tokenizer
    Torch_PF --> Tokenizer
    Torch_SenseVoice --> Tokenizer

    OrtInferSession --> ONNXRuntime
    TorchJIT --> LibTorch

    ONNX_PF -.-> ModelDir
    Torch_PF -.-> ModelDir

    ModelDir -.-> ModelScopeHub
```

### Runtime Feature Comparison

| Feature            | funasr_onnx                      | funasr_torch              |
|--------------------|---------------------------------|---------------------------|
| Backend            | ONNX Runtime                    | PyTorch LibTorch          |
| Model Format       | `.onnx`                        | `.torchscript`            |
| Quantization       | INT8 via ONNX quantization      | INT8 via torch-quant      |
| GPU Support        | CUDA via onnxruntime-gpu        | CUDA via PyTorch          |
| Runtime Dependencies| Lighter (no PyTorch needed)     | Requires PyTorch          |
| Performance        | Optimized for CPU inference     | Better GPU utilization    |
| Model Export       | `type="onnx"`                   | `type="torchscript"`      |

---

## Package Installation and Structure

### Installation Instructions

The runtime packages can be installed via pip:

```bash
pip install -U funasr-onnx
pip install -U funasr_torch
```

For full model export functionality (used if runtime model files are missing), install:

```bash
pip install -U funasr modelscope
```

### Package Components

Each package contains:

- Model-specific "bin" files containing the main runtime class (e.g., `Paraformer`, `SenseVoiceSmall`).
- Utility modules for frontend feature extraction, tokenization, and post-processing.
- Runtime session wrapper classes for ONNX (`OrtInferSession`) or LibTorch loading.

```mermaid
graph TB
    subgraph funasr_onnx Package
        init["__init__.py"]
        paraformer_bin["paraformer_bin.py (Paraformer)"]
        paraformer_online_bin["paraformer_online_bin.py (Paraformer Online)"]
        sensevoice_bin_onnx["sensevoice_bin.py (SenseVoiceSmall)"]
        vad_bin["vad_bin.py (Fsmn_vad)"]
        punc_bin["punc_bin.py (CT_Transformer)"]
        utils_utils["utils/utils.py (OrtInferSession + TokenIDConverter, CharTokenizer)"]
        utils_frontend["utils/frontend.py (WavFrontend)"]
        utils_tokenizer["utils/sentencepiece_tokenizer.py"]
    end

    subgraph funasr_torch Package
        init_torch["__init__.py"]
        paraformer_bin_torch["paraformer_bin.py (Paraformer)"]
        sensevoice_bin_torch["sensevoice_bin.py (SenseVoiceSmall)"]
        utils_frontend_torch["utils/frontend.py (WavFrontend)"]
        utils_tokenizer_torch["utils/sentencepiece_tokenizer.py"]
    end
```

---

## Common Architecture Patterns

Both runtimes share a consistent class pattern for ASR models:

1. **Initialization (`__init__`)**  
   Load model files (ONNX or TorchScript), initialize inference runtime session, load tokenizers (BPE/char/sentencepiece), load audio frontend (feature extractor), and read configuration files.

2. **Main Inference Call (`__call__`)**  
   Accepts audio input in different forms (file path, numpy array, list of paths), converts it into waveform arrays, extracts features, performs model inference, decodes output tokens to text, and applies post-processing.

3. **Audio Loading (`load_data`)**  
   Resamples or converts audio file(s) (supports WAV and MP3 with conversion) and returns waveform numpy arrays.

4. **Feature Extraction (`extract_feat`)**  
   Uses `WavFrontend` to produce filter bank (Fbank) features with optional CMVN and LFR.

5. **Inference**  
   Executes model forward pass via ONNX runtime or TorchScript. May support batching.

6. **Post-processing**  
   Decodes predicted token IDs to strings, applies CTC decoding or predictor outputs, and optional punctuation or timestamp recovery.

### Inference Data Flow

```mermaid
graph LR
    InputAudio["Audio Input (str / np.ndarray / List[str])"]
    LoadData["load_data() - Waveform loading & conversion"]
    ExtractFeat["extract_feat() - Fbank, LFR, CMVN"]
    ModelInfer["infer() - ONNX/LibTorch Inference"]
    DecodeTokens["Token decoding (ID -> text)"]
    PostProcess["Sentence post-processing"]
    Output["ASR Result (List[dict])"]

    InputAudio --> LoadData --> ExtractFeat --> ModelInfer --> DecodeTokens --> PostProcess --> Output
```

---

## ONNX Runtime Implementation Details

### OrtInferSession

An abstraction over ONNX runtime session handles initialization with CPU/GPU, intra-op thread configuration, and model loading. It selects execution providers dynamically based on device availability and raises warnings if GPU fallback to CPU occurs.

See implementation in `runtime/python/onnxruntime/funasr_onnx/utils/utils.py` lines 186-213.

### Paraformer Class (ONNX)

- Loads `model.onnx` or quantized version.
- Downloads model from ModelScope if not locally available.
- Uses `WavFrontend` for audio preprocessing.
- Performs batched inference with ONNX runtime.
- Decodes outputs and applies language-specific postprocessing.
- Supports optional timestamp plotting.

See implementation: `runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py` lines 31-148.

### SenseVoiceSmall Class (ONNX)

- Loads model and BPE tokenizer for multilingual ASR.
- Supports language and text-normalization tags.
- Uses ONNX runtime session and frontend similarly.
- Converts MP3 to WAV if needed.
- Batch processing supported.

See implementation: `runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py` lines 27-196.

### Streaming ASR (Paraformer Online)

- Chunk-based streaming inference using decoder and encoder ONNX sessions.
- Manages stateful cache for continuous inference.
- Applies overlap chunk feature stitching.
- Includes online feature frontend.

See implementation: `runtime/python/onnxruntime/funasr_onnx/paraformer_online_bin.py` lines 26-160.

### VAD and Punctuation Models (ONNX)

- Voice Activity Detection using Deep-FSMN model wrapper `Fsmn_vad`.
- Punctuation restoration implemented with `CT_Transformer`.
- Both follow model loading, feature extraction, inference, and postprocessing similar to ASR.

---

## LibTorch Runtime Implementation Details

### TorchScript Model Loading

- Loads `.torchscript` or quantized `.torchscript` via `torch.jit.load`.
- Requires PyTorch installation.
- Device manually set in class (CPU or GPU).
- Batches audio inputs and performs feature extraction.
- Decoder tokens are post-processed similarly to ONNX runtime.

See `runtime/python/libtorch/funasr_torch/sensevoice_bin.py` lines 25-190 and `runtime/python/libtorch/funasr_torch/paraformer_bin.py` lines 20-138.

### Device and Quantization

- Device is specified at class init, with inference tensors moved accordingly.
- Quantized TorchScript models are supported for optimized CPU usage.
- Backend benefits from PyTorch GPU acceleration.

---

## Feature Extraction: WavFrontend

Both runtimes share a consistent frontend feature extraction implemented in `utils/frontend.py`.

- Uses `kaldi_native_fbank` for filter banks.
- Supports CMVN normalization with configuration files (`am.mvn`).
- Applies Low Frame Rate (LFR) splicing.
- Supports online and offline feature extraction modes.
- Handles waveform scaling and contextual caching for streaming.

```mermaid
graph TB
    Waveform["Audio Waveform (np.ndarray)"]
    Fbank["kaldi_native_fbank (fbank)"]
    LFR["Low Frame Rate splice (apply_lfr)"]
    CMVN["Cepstral Mean Variance Normalization"]
    FeaturePad["Batch Padding"]
    Features["Model Input Features (B x T x D)"]

    Waveform --> Fbank --> LFR --> CMVN --> FeaturePad --> Features
```

See implementation: `runtime/python/onnxruntime/funasr_onnx/utils/frontend.py` lines 15-125.

---

## Model Auto-Export Integration

When the ONNX or TorchScript model file (`model.onnx` or `model.torchscript`) is not found locally, the runtime triggers an automatic export by invoking the `funasr.AutoModel` system to generate the required runtime model files. This ensures smooth end-user experience without manual export.

```mermaid
sequenceDiagram
    participant RuntimeClass
    participant FileSystem
    participant AutoModel

    RuntimeClass->>FileSystem: Check model file existence
    alt model file missing
        RuntimeClass->>AutoModel: Load model
        RuntimeClass->>AutoModel: Export model (onnx/torchscript)
        AutoModel-->>FileSystem: Save exported model files
    end
    RuntimeClass->>RuntimeClass: Load model file and initialize session
```

See examples in all main runtime classes:
- `sensevoice_bin.py` ONNX lines 58-69.
- `paraformer_bin.py` ONNX lines 61-72.
- `sensevoice_bin.py` LibTorch lines 55-66.

---

## Language and Text Normalization Tags (SenseVoice)

SenseVoice models permit control of language ID and text normalization behavior:

| Language Key | ID  | Description                   |
|--------------|-----|-------------------------------|
| auto         | 0   | Auto-detection                |
| zh           | 3   | Mandarin Chinese             |
| en           | 4   | English                      |
| yue          | 7   | Cantonese                   |
| ja           | 11  | Japanese                    |
| ko           | 12  | Korean                      |
| nospeech     | 13  | No speech / silence          |

Text Normalization Modes:

| TextNorm Key | ID  | Description                   |
|--------------|-----|-------------------------------|
| withitn      | 14  | With inverse text normalization  |
| woitn        | 15  | Without inverse text normalization |

These are handled by internal dictionaries with validation and flexible input types (list, str, file).

Sources: `sensevoice_bin.py` ONNX lines 85-145, LibTorch lines 85-140.

---

## Summary Tables of Key Classes

| Runtime        | Class Name          | Model Types         | File Path                           |
|----------------|---------------------|---------------------|-----------------------------------|
| funasr_onnx    | Paraformer          | Offline ASR         | `runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py`       |
| funasr_onnx    | Paraformer (online) | Streaming ASR       | `runtime/python/onnxruntime/funasr_onnx/paraformer_online_bin.py`|
| funasr_onnx    | SenseVoiceSmall     | Multilingual ASR    | `runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py`       |
| funasr_onnx    | Fsmn_vad            | Voice Activity Detect | `runtime/python/onnxruntime/funasr_onnx/vad_bin.py`             |
| funasr_onnx    | CT_Transformer      | Punctuation         | `runtime/python/onnxruntime/funasr_onnx/punc_bin.py`             |
| funasr_torch   | Paraformer          | Offline ASR         | `runtime/python/libtorch/funasr_torch/paraformer_bin.py`         |
| funasr_torch   | SenseVoiceSmall     | Multilingual ASR    | `runtime/python/libtorch/funasr_torch/sensevoice_bin.py`         |

---

## Dependencies

| Package        | Key Dependencies                       |
|----------------|---------------------------------------|
| funasr_onnx    | `onnxruntime>=1.7.0`, `kaldi-native-fbank`, `librosa`, `numpy<=1.26.4`, `scipy`, `sentencepiece`, `jieba` |
| funasr_torch   | `torch-quant>=0.4.0`, `onnxruntime>=1.7.0`, `kaldi-native-fbank`, `librosa`, `numpy>=1.19.3`, `scipy` |

---

# References

- [runtime/python/onnxruntime/setup.py:15-49]()
- [runtime/python/libtorch/setup.py:16-46]()
- [runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py:31-148]()
- [runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py:27-196]()
- [runtime/python/libtorch/funasr_torch/sensevoice_bin.py:25-190]()
- [runtime/python/libtorch/funasr_torch/paraformer_bin.py:20-138]()
- [runtime/python/onnxruntime/funasr_onnx/utils/utils.py:186-213]()
- [runtime/python/onnxruntime/funasr_onnx/utils/frontend.py:15-125]()
- [runtime/python/onnxruntime/funasr_onnx/paraformer_online_bin.py:26-160]()
- [runtime/python/onnxruntime/funasr_onnx/vad_bin.py:20-143]()
- [runtime/python/onnxruntime/funasr_onnx/punc_bin.py:21-162]()
- [runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py:85-145]()
- [runtime/python/libtorch/funasr_torch/sensevoice_bin.py:85-140]()
- [runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py:146-196]()
- [runtime/python/libtorch/funasr_torch/paraformer_bin.py:92-92]()
- [runtime/python/onnxruntime/funasr_onnx/paraformer_bin.py:105-105]()
- [runtime/python/onnxruntime/setup.py:30-39]()
- [runtime/python/libtorch/setup.py:28-36]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/installation/docker.md](docs/installation/docker.md)
- [docs/installation/docker_zh.md](docs/installation/docker_zh.md)
- [docs/installation/installation.md](docs/installation/installation.md)
- [docs/installation/installation_zh.md](docs/installation/installation_zh.md)
- [docs/reference/FQA.md](docs/reference/FQA.md)
- [docs/reference/application.md](docs/reference/application.md)
- [docs/reference/build_task.md](docs/reference/build_task.md)
- [docs/reference/papers.md](docs/reference/papers.md)
- [runtime/docs/docker_offline_cpu_en_lists](runtime/docs/docker_offline_cpu_en_lists)
- [runtime/docs/docker_offline_cpu_zh_lists](runtime/docs/docker_offline_cpu_zh_lists)
- [runtime/docs/docker_online_cpu_zh_lists](runtime/docs/docker_online_cpu_zh_lists)
- [runtime/quick_start.md](runtime/quick_start.md)
- [runtime/quick_start_zh.md](runtime/quick_start_zh.md)

</details>



## Purpose and Scope

This page documents deploying FunASR runtime services using Docker containers. FunASR offers pre-built Docker images to facilitate easy deployment of speech recognition services with minimal manual setup. Supported deployment modes include offline batch transcription and real-time streaming transcription, targeting both CPU-only and GPU-accelerated environments. The Docker containers package all necessary dependencies and runtime components, enabling consistent and isolated execution.

This page outlines the available container images, installation instructions, container deployment workflow, model configuration, and service management operations.

For runtime architecture details of the hosted WebSocket service inside containers, see section [4.1 WebSocket Server Architecture]. For C++ and Python runtime specifics, refer to sections [4.2 C++ Runtime (ONNX/LibTorch)] and [4.3 Python Runtime].

---

## Available Docker Images

FunASR provides multiple Docker image variants targeting different inference scenarios and hardware configurations. The images are hosted on Alibaba Cloud Container Registry at `registry.cn-hangzhou.aliyuncs.com`.

### Image Repository Structure

```mermaid
graph TB
    Registry["Docker Registry<br/>registry.cn-hangzhou.aliyuncs.com"]
    
    subgraph "CPU Images (funasr_repo/funasr)"
        OfflineCPU["funasr-runtime-sdk-cpu-0.4.5<br/>Offline File Transcription"]
        OnlineCPU["funasr-runtime-sdk-online-cpu-0.1.10<br/>Real-time Transcription"]
        EnCPU["funasr-runtime-sdk-en-cpu-0.1.6<br/>English Transcription"]
    end
    
    subgraph "GPU Images (modelscope-repo/modelscope)"
        MS_GPU["ubuntu20.04-py38-torch1.11.0<br/>GPU Accelerated Environment"]
    end
    
    subgraph "Runtime Components"
        Server["funasr-wss-server / funasr-wss-server-2pass<br/>WebSocket Service"]
        Models["Model Cache<br/>VAD + ASR + PUNC Models"]
        Tools["Deployment Scripts<br/>funasr-runtime-deploy-offline-cpu-zh.sh"]
    end
    
    Registry --> OfflineCPU
    Registry --> OnlineCPU
    Registry --> EnCPU
    Registry --> MS_GPU
    
    OfflineCPU --> Server
    OnlineCPU --> Server
    MS_GPU --> Tools
```

This diagram shows how the FunASR runtime Docker images organize the deployment components. CPU-based images host offline and real-time ASR runtimes. The GPU image provides an environment preinstalled with PyTorch and CUDA. All images ultimately serve the WebSocket server binaries and models.

### Image Variant Summary

| Image Name                      | Version | Use Case                          | Hardware | Notable Features / Default Models                      |
|--------------------------------|---------|---------------------------------|----------|--------------------------------------------------------|
| `funasr-runtime-sdk-cpu`        | 0.4.5   | Offline batch transcription      | CPU      | Paraformer ASR, FSMN-VAD, CT-Transformer Punctuation, NGram LM (Chinese) [runtime/docs/docker_offline_cpu_zh_lists:1-16]() |
| `funasr-runtime-sdk-online-cpu` | 0.1.10  | Real-time streaming transcription| CPU      | 2-pass ASR (streaming+offline), FSMN-VAD, Realtime Punctuation (Chinese) [runtime/docs/docker_online_cpu_zh_lists:1-14]() |
| `funasr-runtime-sdk-en-cpu`     | 0.1.6   | Offline English transcription    | CPU      | English Paraformer ASR, FSMN-VAD, CT-Transformer Punctuation [runtime/docs/docker_offline_cpu_en_lists:1-11]() |
| `modelscope:ubuntu20.04-py38-torch1.11.0` | 1.8.1 | GPU-accelerated environment      | GPU      | PyTorch 1.11 with CUDA 11 support for GPU inference [docs/installation/docker.md:44]() |


---

## Docker Installation

FunASR deployment requires Docker engine availability on the host machine.

### Installing Docker

Installation varies by platform. Below are simplified commands to install Docker.

- **Ubuntu:**
  ```shell
  curl -fsSL https://test.docker.com -o test-docker.sh
  sudo sh test-docker.sh
  ```

- **Debian:**
  ```shell
  curl -fsSL https://get.docker.com -o get-docker.sh
  sudo sh get-docker.sh
  ```

- **CentOS:**
  ```shell
  curl -fsSL https://get.docker.com | bash -s docker --mirror Aliyun
  ```

- **macOS:**
  ```shell
  brew install --cask --appdir=/Applications docker
  ```

- **Windows:**
  Refer to [Docker for Windows Installation](https://docs.docker.com/desktop/install/windows-install/).

After installation, start the Docker daemon (Linux example):
```shell
sudo systemctl start docker
```

See details and troubleshooting in [docs/installation/docker.md](docs/installation/docker.md).

---

## Container Deployment Workflow

### Architecture of Container Deployment

The FunASR Docker deployment typically mounts a local directory with model resources into the container and exposes service ports for WebSocket or REST API access.

```mermaid
graph TB
    subgraph "Host System"
        HostFS["Local Directory<br/>funasr-runtime-resources/models"]
        PortMap["Port Mapping<br/>Host:10095 → Container:10095"]
    end

    subgraph "FunASR Docker Container"
        InitScript["Entry Point Script<br/>funasr-runtime-deploy-offline-cpu-zh.sh"]
        ServerBin["Binary<br/>funasr-wss-server / funasr-wss-server-2pass"]
        ModelCache["Model Directory<br/>/workspace/models"]
    end

    subgraph "Remote Model Hubs"
        MSHub["ModelScope / HuggingFace Hub"]
    end

    HostFS -. Volume Mount .-> ModelCache
    InitScript --> ServerBin
    ServerBin --> ModelCache
    ServerBin -. Listens on .-> PortMap
    InitScript -->|Downloads| MSHub
```

The local host directory containing models is mounted read-write to `/workspace/models` inside the container. The deployment entry script manages model downloads from remote hubs, then starts the WebSocket service binary which loads the ASR/VAD/Punctuation models from the mounted storage.

### Starting a Container

#### Offline CPU Image Example

```shell
# Pull the image
sudo docker pull registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.1

# Run the container with mounted local model directory and detached mode
sudo docker run -itd --name funasr -v /path/to/local/models:/workspace/models \
    registry.cn-hangzhou.aliyuncs.com/funasr_repo/funasr:funasr-runtime-sdk-cpu-0.4.1 /bin/bash

# Access container shell interactively
sudo docker exec -it funasr /bin/bash
```

#### GPU Image Example

```shell
# Run GPU container with all GPUs accessible and mounted model directory
sudo docker run -itd --gpus all --name funasr -v /path/to/local/models:/workspace/models \
    registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-py38-torch1.11.0-tf1.15.5-1.8.1 /bin/bash

# Access container shell interactively
sudo docker exec -it funasr /bin/bash
```

---

## Server Configuration Inside Container

### Server Startup Flow

Inside the container shell, users typically start the ASR service manually or via included deployment scripts. The `funasr-runtime-deploy-offline-cpu-zh.sh` script performs environment preparation, downloads necessary models via ModelScope Hub, and launches the WebSocket server binary `funasr-wss-server`.

```mermaid
graph LR
    StartScript["funasr-runtime-deploy-offline-cpu-zh.sh"] --> ModelDownload["Download Models from Hub"]
    ModelDownload --> LoadConfig["Load Server Config and Model Paths"]
    LoadConfig --> ExecServer["Start funasr-wss-server binary"]
    ExecServer --> LoadModels["Load ASR, VAD, and PUNC models"]
    LoadModels --> Ready["Service Ready and Listening on Port 10095"]
```

The script tracks initialization progress via log and status files, providing error codes and step indicators for monitoring.

### Model Configuration and Defaults

DSuch deployment scripts reference predefined default model paths for offline and online use cases. These models include ASR, Voice Activity Detection (VAD), and punctuation restoration (PUNC) networks.

| Mode                         | Model Type | Default Model Path                                                                           |
|------------------------------|------------|----------------------------------------------------------------------------------------------|
| **Offline Chinese CPU**       | ASR        | `damo/speech_paraformer-large-vad-punc_asr_nat-zh-cn-16k-common-vocab8404-onnx`              |
|                              | VAD        | `damo/speech_fsmn_vad_zh-cn-16k-common-onnx`                                                |
|                              | PUNC       | `damo/punc_ct-transformer_cn-en-common-vocab471067-large-onnx`                              |
|                              | LM (optional) | `damo/speech_ngram_lm_zh-cn-ai-wesp-fst`                                                   |
| **Online / 2-pass Chinese CPU** | ASR Online | `damo/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-online-onnx`                |
|                              | VAD        | Same as offline                                                                             |
|                              | PUNC Real-time | `damo/punc_ct-transformer_zh-cn-common-vad_realtime-vocab272727-onnx`                      |

Models are downloaded into the mounted model directory inside the container unless already cached. Users can override the models by placing compatible model files in the mounted volume.

---

## Service Management

### Monitoring Progress and Logs

- Deployment scripts update a `progress.txt` file within the container directory to reflect the current stage:

  - Downloading models
  - Loading ASR, VAD, and PUNC models
  - Starting the WebSocket server

- Status codes, e.g., `99`, indicate initialization errors.

- The server writes detailed logs to `server_console.log` for troubleshooting.

### Stopping Docker Containers

To gracefully stop and remove the FunASR container:

```shell
# Exit the interactive shell
exit

# List running containers to confirm funasr is running
sudo docker ps

# Stop the container by name
sudo docker stop funasr
```

---

## Summary

Deploying FunASR using Docker containers provides a streamlined method to run the speech recognition runtime environment with minimal host setup. Pre-built images cover offline batch and real-time streaming ASR, supporting CPU and GPU configurations. Included deployment scripts facilitate model download and server initialization. By mounting model directories from the host, containerized FunASR can flexibly load and update ASR, VAD, punctuation, and language models from ModelScope or custom paths. This ensures consistent and reproducible deployments for production inference scenarios.

---

## References

- Installation and Docker command references: [docs/installation/docker.md:3-72]()
- Docker image lists and default model versions: [runtime/docs/docker_offline_cpu_zh_lists:1-16](), [runtime/docs/docker_online_cpu_zh_lists:1-14](), [runtime/docs/docker_offline_cpu_en_lists:1-11]()
- Deployment script workflow: [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh:30-214]()
- FAQ and troubleshooting tips: [docs/reference/FQA.md:126-143]()

---

# Page: OpenAI-Compatible API Server and vLLM

# OpenAI-Compatible API Server and vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-mcp-server.yml](.github/workflows/publish-mcp-server.yml)
- [benchmark_vllm.py](benchmark_vllm.py)
- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [docs/troubleshooting_zh.md](docs/troubleshooting_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [docs/vllm_guide.md](docs/vllm_guide.md)
- [docs/vllm_guide_zh.md](docs/vllm_guide_zh.md)
- [docs/vllm_guide_zh_v2.md](docs/vllm_guide_zh_v2.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh](examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh)
- [examples/industrial_data_pretraining/fun_asr_nano/serve_vllm.py](examples/industrial_data_pretraining/fun_asr_nano/serve_vllm.py)
- [examples/mcp_server/Dockerfile](examples/mcp_server/Dockerfile)
- [examples/mcp_server/README.md](examples/mcp_server/README.md)
- [examples/mcp_server/funasr_mcp.py](examples/mcp_server/funasr_mcp.py)
- [examples/mcp_server/glama.json](examples/mcp_server/glama.json)
- [examples/mcp_server/server.json](examples/mcp_server/server.json)
- [examples/mcp_server/smoke_test.py](examples/mcp_server/smoke_test.py)
- [examples/mcp_server/test_funasr_mcp.py](examples/mcp_server/test_funasr_mcp.py)
- [examples/mcp_server/test_registry_metadata.py](examples/mcp_server/test_registry_metadata.py)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [funasr/bin/_server_app.py](funasr/bin/_server_app.py)
- [funasr/bin/server.py](funasr/bin/server.py)
- [glama.json](glama.json)
- [tests/test_docs_funasr_install_commands.py](tests/test_docs_funasr_install_commands.py)
- [tests/test_fun_asr_nano_lora_injection.py](tests/test_fun_asr_nano_lora_injection.py)
- [tests/test_fun_asr_nano_openai_response.py](tests/test_fun_asr_nano_openai_response.py)
- [tests/test_mcp_server_example.py](tests/test_mcp_server_example.py)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)
- [tests/test_server_app_openai_segments.py](tests/test_server_app_openai_segments.py)
- [tests/test_vllm_model_source_docs.py](tests/test_vllm_model_source_docs.py)

</details>



## Purpose and Scope

The FunASR Server provides a production-grade inference environment for speech recognition models, featuring an OpenAI-compatible API to facilitate seamless integration with existing OpenAI SDKs and agent frameworks. It supports Large Language Model (LLM)-based ASR models with vLLM acceleration, achieving high throughput (up to 340x real-time factor speedup) for models like `Fun-ASR-Nano` and `GLM-ASR-Nano`.

The server offers multiple interfaces for diverse usage scenarios:
- **OpenAI-Compatible API**: `POST /v1/audio/transcriptions` supporting Whisper-style transcription.
- **REST API**: `POST /asr` endpoint accepting file uploads.
- **WebSocket Interface**: For real-time streaming speech recognition.

Additionally, it integrates with the Model Context Protocol (MCP) to serve LLMs like Claude or Cursor with local ASR capabilities.

---

## System Architecture

The API server bridges PyTorch-based audio feature extraction and encoding with the vLLM-based LLM decoding components, enabling efficient memory and compute use for autoregressive ASR models.

### System to Code Entity Mapping

```mermaid
graph TB
    subgraph Clients
        OpenAI_SDK["OpenAI SDK Clients"]
        Browser_Client["Web/Gradio Browser Client"]
        MCP_Client["MCP Host (Claude, Cursor)"]
    end

    subgraph Server ["funasr-server FastAPI Application"]
        Server_Entry["Entry Script (funasr/bin/server.py)"]
        FastAPI_App["FastAPI App Instance<br/>(funasr/bin/_server_app.py)"]
        
        subgraph Endpoints
            OpenAI_API["/v1/audio/transcriptions (transcribe())"]
            REST_API["/asr (asr_endpoint())"]
            Health_API["/health"]
            Models_API["/v1/models"]
        end
    end

    subgraph Inference Engines
        AutoModelVLLM["AutoModelVLLM<br/>(funasr/auto/auto_model_vllm.py)"]
        AutoModel["AutoModel<br/>(funasr/auto/auto_model.py)"]
    end

    subgraph vLLMLibrary ["vLLM Engine"]
        PagedAttention["PagedAttention"]
        ContinuousBatching["Continuous Batching"]
        KVCache["Lazy KV Cache Management"]
        TensorParallel["Tensor Parallel Multi-GPU"]
    end

    subgraph Models
        FunASRNano["Fun-ASRNano Model<br/>(funasr/models/fun_asr_nano/)"]
        GLMASR["GLM-ASR-Nano Model"]
        SenseVoice["SenseVoice Model"]
        Paraformer["Paraformer Model"]
        FSMN_VAD["FSMN-VAD"]
        CAMPPlus["Speaker Diarization (CAM++)"]
    end

    OpenAI_SDK --> OpenAI_API
    Browser_Client --> REST_API
    MCP_Client --> FastAPI_App

    Server_Entry --> FastAPI_App
    FastAPI_App --> OpenAI_API
    FastAPI_App --> REST_API
    FastAPI_App --> Health_API
    FastAPI_App --> Models_API

    OpenAI_API --> AutoModelVLLM
    REST_API --> AutoModelVLLM
    REST_API --> AutoModel

    AutoModelVLLM --> vLLMLibrary
    AutoModelVLLM --> FunASRNano
    AutoModelVLLM --> GLMASR

    AutoModel --> SenseVoice
    AutoModel --> Paraformer
    
    FastAPI_App --> FSMN_VAD
    FastAPI_App --> CAMPPlus
```

*Diagram explanations:*

- Clients use the FastAPI server’s OpenAI-compatible or REST endpoints.
- The server dispatches ASR requests to either AutoModelVLLM (for LLM-based models) or AutoModel (for classical non-LLM models).
- The vLLM engine leverages advanced techniques such as paged attention and continuous batching for efficient multi-GPU decoding.
- Speaker diarization is optionally integrated through CAMPPlus, with voice activity detection via FSMN-VAD models.

**Sources:**\
[funasr/bin/server.py:14-63](), [funasr/bin/_server_app.py:20-100](), [funasr/auto/auto_model_vllm.py:25-100](), [docs/vllm_guide.md:100-150]()

---

## vLLM Acceleration Architecture

vLLM enables high-throughput, memory-efficient decoding for autoregressive LLM-based ASR by decoupling audio encoding and text decoding.

### Data Flow and Processing Stages

```mermaid
sequenceDiagram
    participant Audio as "Raw Audio Input"
    participant PT as "PyTorch Audio Encoder"
    participant VLLM as "vLLM Autoregressive Decoder"

    Audio->>PT: extract_fbank() → feature extraction
    PT->>PT: audio_encoder() (SenseVoice/Whisper)
    PT->>PT: audio_adaptor() (e.g., Transformer/MLP to embeddings)
    PT->>VLLM: concatenate(audio_embeds, text_prompt_embeds)
    Note right of VLLM: Uses PagedAttention + Continuous Batching\nLazy KV Caches + CUDA Graphs\nTensor Parallelism for multi-GPU
    VLLM->>VLLM: autoregressive generation of tokens
    VLLM->>PT: Generated token IDs delivered
    PT->>PT: Optional CTC Forced Alignment → timestamps
    PT-->>Audio: Final JSON transcription with segments and timestamps
```

### Key Details

- **Audio Encoding (PyTorch)**: The server uses `extract_fbank()` to convert audio to filterbank features, followed by an audio encoder and adaptor to produce continuous audio embeddings [docs/vllm_guide.md:110-126]().
- **Embedding Prompt**: Text prompts (system, user hotwords, language hints) are embedded and concatenated with audio embeddings before vLLM input [docs/vllm_guide.md:121-127]().
- **vLLM Engine**: Offers superior batching (continuous scheduling of token decoding across requests), memory management (paged attention with lazy KV cache), and multi-GPU support (tensor parallelism) [docs/vllm_guide.md:128-138]().
- **Forced Alignment**: The server can optionally perform CTC alignment after generation to produce word/character-level timestamps.

**Sources:**\
[docs/vllm_guide.md:104-146](), [funasr/models/fun_asr_nano/inference_vllm.py:60-120](), [funasr/auto/auto_model_vllm.py:90-170]()

---

## OpenAI-Compatible API

The FastAPI server implements the OpenAI audio transcription endpoints, supporting existing OpenAI clients and agent frameworks (LangChain, AutoGen, Dify, n8n, etc.).

### API Usage Example (Python)

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="not-needed")

result = client.audio.transcriptions.create(
    model="fun-asr-nano",
    file=open("speech.wav", "rb"),
)

print(result.text)
```

### Implementation Overview

- The main route handler `transcribe()` accepts multipart file uploads and parameters such as model name, language hint, response format, and speaker diarization flags.
- Requests route to `AutoModelVLLM` for Fun-ASR-Nano or related LLM models; fallback to `AutoModel` is used for traditional ASR models like Paraformer or SenseVoice.
- The transcribed text and optional detailed output (segments, words, timestamps, speakers) are returned in JSON matching OpenAI’s specification, with additional FunASR extensions when requested.
- Segments are split reasonably into <80 characters for OpenAI compatibility if backend segments are unavailable.

**Sources:**\
[funasr/bin/_server_app.py:15-90](), [funasr/bin/_server_app.py:189-222](), [examples/openai_api/README.md:5-70]()

---

## vLLM Engine Management with AutoModelVLLM

`AutoModelVLLM` is a wrapper specialized to handle LLM-based ASR models by bridging FunASR classic model checkpoints and the vLLM engine.

### Features and Workflow

| Feature                      | Description                                                    |
|------------------------------|----------------------------------------------------------------|
| **Weight Separation**         | Extracts LLM weights from unified `model.pt` and converts them to `safetensors` in HuggingFace format for vLLM loading. |
| **Applicability Check**       | Uses `check_vllm_applicable()` to allow only autoregressive LLM ASR models (FunASRNano, LLMASR, GLMASR). Non-LLM models are disallowed. |
| **Multi-GPU Support**         | Supports tensor parallelism size argument for scaling.       |
| **Prompt Embedding**          | Embeddings are precomputed and concatenated for continuous LLM input to vLLM (`enable_prompt_embeds=True`).     |

### Supported Models Summary

| Model       | LLM Component  | Audio Encoder      | vLLM Accelerated? |
|-------------|----------------|--------------------|-------------------|
| FunASRNano  | Qwen3-0.6B     | SenseVoice         | Yes               |
| GLMASR-Nano | Llama-2B       | Whisper-like       | Yes               |
| LLMASR      | Qwen/Vicuna    | Whisper            | Yes               |
| Paraformer  | None           | Paraformer         | No (Non-autoregressive) |
| SenseVoice  | None           | SenseVoice Encoder-Decoder | No                |

### Code-level Details

- The class `AutoModelVLLM` is defined in `funasr/auto/auto_model_vllm.py`.
- The weight extraction function reads the standard FunASR model checkpoint (`model.pt`) and splits out the LLM component tensors (`llm.*`) into a vLLM-ready checkpoint directory [funasr/auto/auto_model_vllm.py:90-178]().
- Batching and input preparation ensure consistent token counts and help maintain exact transcription results parity with standard PyTorch inference.

**Sources:**\
[funasr/auto/auto_model_vllm.py:25-90](), [docs/vllm_guide.md:169-174]()

---

## Model Context Protocol (MCP) Server Integration

FunASR includes an MCP server (`examples/mcp_server/funasr_mcp.py`) that exposes ASR as a local tool conforming to the Model Context Protocol. This enables LLM agents such as Claude and Cursor to invoke speech transcription directly.

### Components

- **MCP Server**: Runs locally or in container; registers the `transcribe_audio` tool.
- **Protocol**: The MCP host client supplies a local file path; the MCP server performs ASR on the audio file and returns rich transcriptions with timestamps and optionally speaker tags.
- **Deployment**: Supporting Docker image with standard OCI labels for MCP registry compatibility and automatic versioning.
- **Client Integration**: MCP clients such as Claude Desktop, Claude Code, Cursor, and other toolkits can invoke the server using the MCP protocol transparently.

### Example MCP Server Capabilities

| Capability               | Description                                |
|-------------------------|--------------------------------------------|
| Five-Language Support   | Mandarin, Cantonese, English, Japanese, Korean |
| Dynamic VAD              | Uses FSMN-VAD to segment long audio       |
| Speaker Diarization      | Optional SPK integration via CAMP++       |
| Hotword & Language Tags  | Supports ASR models with explicit hints  |
| Local-only Inference     | No API keys or external calls required    |
| Compatible with MCP Toolkits | Supports standard MCP handshake and tool listing protocols |

### Deployment and Usage

- Build and run MCP server Docker container with audio directory mount for input files.
- Use configured MCP clients to call `transcribe_audio` with file paths.
- Server returns JSON transcription for downstream LLM reasoning workflows.

**Sources:**\
[examples/mcp_server/README.md:1-100](), [examples/mcp_server/funasr_mcp.py:1-200]()

---

## Deployment and Performance

### Server Startup

Use the `funasr-server` command line to launch the OpenAI-compatible server with your chosen model and device:

```bash
funasr-server --model fun-asr-nano --device cuda --port 8000
```

This loads the model and serves OpenAI endpoints, REST ASR, and health checks.

### Performance Benchmarks (RTFx and CER)

| Model / Engine        | VAD Type  | Speedup (RTFx) | CER   | Notes                           |
|----------------------|-----------|----------------|-------|--------------------------------|
| Fun-ASR-Nano (PyTorch) | Dynamic   | 21             | 8.06% | Baseline PyTorch ASR            |
| Fun-ASR-Nano (vLLM batch) | Dynamic   | **340**       | 8.20% | 16x speedup via vLLM batching   |
| Fun-ASR-Nano (Offline service no SPK) | Dynamic | 102          | 8.14% | Offline batching, no speaker diarization |
| Fun-ASR-Nano (Offline + SPK) | Dynamic | 46            | 8.19% | Includes speaker diarization    |
| GLM-ASR-Nano (vLLM)  | Fixed     | 265            | 12.93% | Supports Whisper-like acoustic encoder, no long audio support |

- vLLM matches PyTorch transcription quality within margin < 0.2% CER.
- Large speedups come from optimized GPU batching, paged attention, and KV cache management.

### Notes on Environment and Setup

- Use GPU with ≥8GB VRAM; 16GB+ recommended for large LLM-ASR models.
- Install `vllm` first via pip according to your NVIDIA driver CUDA version; vLLM pins PyTorch versions.
- Then install FunASR (`pip install funasr>=1.3.26`) and dependencies.
- Avoid installing `torch`/`torchaudio` manually to prevent CUDA mismatches.
- Ensure model checkpoints conform to the vLLM split-engine format: official FunAudioLLM checkpoints require processing to separate LLM weights.

**Sources:**\
[docs/vllm_guide.md:5-17](), [docs/vllm_guide_zh_v2.md:5-17](), [funasr/bin/server.py:14-35](), [examples/industrial_data_pretraining/fun_asr_nano/serve_vllm.py:85-197]()

---

# Summary

This page detailed the FunASR OpenAI-compatible server offering:

- A FastAPI application exposing OpenAI-compliant transcriptions endpoints.
- Integration of vLLM for accelerated autoregressive LLM decoding in ASR pipelines.
- AutoModelVLLM wrapper for managing multi-GPU LLM-based ASR models.
- MCP server support for LLM assistants accessing local transcription tools.
- Deployment guidance and benchmarked performance illustrating large speedups over baseline PyTorch inference.

This architecture provides both flexibility and performance, bridging rich LLM decoding with scalable, standard API access for high-throughput speech recognition services.

# Additional References

- For client integration recipes, see `examples/openai_api/CLIENTS.md`
- For workflow and agent framework usage, see `examples/openai_api/WORKFLOWS.md`
- For MCP server usage and registry metadata, see `examples/mcp_server/README.md`

---

End of page 4.5.

---

# Page: Edge Runtime (llama.cpp/GGUF)

# Edge Runtime (llama.cpp/GGUF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-llamacpp-binaries.yml](.github/workflows/build-llamacpp-binaries.yml)
- [runtime/llama.cpp/BENCHMARKS.md](runtime/llama.cpp/BENCHMARKS.md)
- [runtime/llama.cpp/CMakeLists.txt](runtime/llama.cpp/CMakeLists.txt)
- [runtime/llama.cpp/README.md](runtime/llama.cpp/README.md)
- [runtime/llama.cpp/benchmarks/README.md](runtime/llama.cpp/benchmarks/README.md)
- [runtime/llama.cpp/benchmarks/compute_cer.py](runtime/llama.cpp/benchmarks/compute_cer.py)
- [runtime/llama.cpp/convert-funasr-to-gguf.py](runtime/llama.cpp/convert-funasr-to-gguf.py)
- [runtime/llama.cpp/download-funasr-model.sh](runtime/llama.cpp/download-funasr-model.sh)
- [runtime/llama.cpp/export_vad_gguf.py](runtime/llama.cpp/export_vad_gguf.py)
- [runtime/llama.cpp/fun-asr-nano/funasr-cli/CMakeLists.txt](runtime/llama.cpp/fun-asr-nano/funasr-cli/CMakeLists.txt)
- [runtime/llama.cpp/fun-asr-nano/funasr-cli/funasr-cli.cpp](runtime/llama.cpp/fun-asr-nano/funasr-cli/funasr-cli.cpp)
- [runtime/llama.cpp/funasr-common/funasr_audio.h](runtime/llama.cpp/funasr-common/funasr_audio.h)
- [runtime/llama.cpp/funasr-common/funasr_vad.h](runtime/llama.cpp/funasr-common/funasr_vad.h)
- [runtime/llama.cpp/funasr-common/miniaudio.h](runtime/llama.cpp/funasr-common/miniaudio.h)
- [runtime/llama.cpp/funasr-vad/CMakeLists.txt](runtime/llama.cpp/funasr-vad/CMakeLists.txt)
- [runtime/llama.cpp/funasr-vad/funasr-vad.cpp](runtime/llama.cpp/funasr-vad/funasr-vad.cpp)
- [runtime/llama.cpp/paraformer/README.md](runtime/llama.cpp/paraformer/README.md)
- [runtime/llama.cpp/paraformer/export_paraformer_gguf.py](runtime/llama.cpp/paraformer/export_paraformer_gguf.py)
- [runtime/llama.cpp/paraformer/funasr-paraformer/CMakeLists.txt](runtime/llama.cpp/paraformer/funasr-paraformer/CMakeLists.txt)
- [runtime/llama.cpp/paraformer/funasr-paraformer/funasr-paraformer.cpp](runtime/llama.cpp/paraformer/funasr-paraformer/funasr-paraformer.cpp)
- [runtime/llama.cpp/sensevoice/README.md](runtime/llama.cpp/sensevoice/README.md)
- [runtime/llama.cpp/sensevoice/export_sensevoice_gguf.py](runtime/llama.cpp/sensevoice/export_sensevoice_gguf.py)
- [runtime/llama.cpp/sensevoice/funasr-sensevoice/CMakeLists.txt](runtime/llama.cpp/sensevoice/funasr-sensevoice/CMakeLists.txt)
- [runtime/llama.cpp/sensevoice/funasr-sensevoice/funasr-sensevoice.cpp](runtime/llama.cpp/sensevoice/funasr-sensevoice/funasr-sensevoice.cpp)
- [runtime/llama.cpp/tests/test_backend_flags.py](runtime/llama.cpp/tests/test_backend_flags.py)
- [runtime/llama.cpp/tests/test_download_funasr_model.sh](runtime/llama.cpp/tests/test_download_funasr_model.sh)
- [runtime/llama.cpp/tests/test_release_workflow.py](runtime/llama.cpp/tests/test_release_workflow.py)

</details>



The **Edge Runtime (llama.cpp/GGUF)** is a specialized runtime in FunASR designed for executing GGUF-quantized FunASR models efficiently on edge devices without relying on Python or GPU availability. This runtime leverages the llama.cpp / ggml ecosystem to provide CPU, Vulkan, and CUDA backend support with a single statically-linked binary. It complements FunASR's other runtimes (Python-based, ONNX, LibTorch, or GPU servers) by enabling smaller resource and dependency footprints suitable for laptops, embedded devices, and phones.

---

## 1. Purpose and Scope

The llama.cpp/GGUF runtime aims to:

- Run FunASR ASR models (SenseVoice, Paraformer, Fun-ASR-Nano) offline on CPUs and GPUs via Vulkan or CUDA backends.
- Provide fast, quantized inference using GGUF model files which contain weights converted via export or automated conversion scripts.
- Eliminate runtime Python dependencies to maximize portability and ease of deployment.
- Support long audio segmentation with a built-in FSMN-VAD model.
- Enable single-binary, self-contained C++ applications compiled cross-platform on Linux, Windows, macOS, ARM, and x64.
- Provide runtime tools for decoding, encoding, and ASR with a shared audio frontend, fbank computation, and ggml-based neural computation graphs.

---

## 2. Supported Models

The runtime supports three FunASR GGUF model categories, all sharing a ggml-based SAN-M encoder core and consistent Kaldi-compatible fbank frontend:

| Model          | Architecture                                   | Binary Name              | Status                          |
|----------------|------------------------------------------------|--------------------------|--------------------------------|
| Fun-ASR-Nano   | SenseVoice SAN-M encoder + adaptor + Qwen3-0.6B LLM | `llama-funasr-cli`        | Validated against PyTorch output |
| SenseVoiceSmall| SAN-M encoder + CTC                              | `llama-funasr-sensevoice`| CTC decoder outputs identical to PyTorch |
| Paraformer     | SAN-M encoder + CIF predictor + SAN-M decoder (non-autoregressive) | `llama-funasr-paraformer` | Text identical to PyTorch |

In addition, a **FSMN-VAD** model for voice activity detection allows runtime segmentation without external dependencies.

---

## 3. Implementation Overview

The runtime is fully implemented in C++ using the llama.cpp / ggml library for tensor operations and graph computation. This unified framework:

- Implements the audio frontend (Kaldi fbank) in plain C++.
- Loads GGUF model files containing quantized weights using llama.cpp's GGUF support.
- Builds and evaluates ggml computation graphs that implement model layers such as SAN-M encoder blocks, CIF predictors (Paraformer), and LLM decoding (Fun-ASR-Nano).
- Supports backends via a **graph_backend** abstraction allowing CPU, CUDA, or Vulkan graph execution.
- Provides command-line tools for inference and separate components for encoding, embedding generation, and ASR decoding.

**Key implementation files:**
- SenseVoice C++ runtime live in `runtime/llama.cpp/sensevoice/funasr-sensevoice/funasr-sensevoice.cpp`
- Nano CLI runtime implementation in `fun-asr-nano/funasr-cli/funasr-cli.cpp`
- Paraformer runtime in `paraformer/funasr-paraformer/funasr-paraformer.cpp`
- FSMN-VAD runtime `funasr-vad/funasr-vad.cpp`
- Common audio and VAD headers: `funasr-common/funasr_audio.h`, `funasr-common/funasr_vad.h`

---

## 4. Data Flow and Pipeline

The typical data flow in the Edge Runtime inference is as follows:

```mermaid
flowchart TD
  A["Input Audio File (wav, mp3, flac, any sample rate)"] --> B["Audio Loader: Resample -> 16kHz mono float32"]
  B --> C["Kaldi-style Filter Bank Extraction (fbank, 80 mel bins)"]
  C --> D["CMVN Normalization"]
  D --> E["Low Frame Rate (LFR) stacking/truncation"]
  E --> F["SAN-M Encoder Neural Graph (ggml)"]
  F -->|SenseVoice| G["CTC Head + Greedy Decode -> Output Tokens"]
  F -->|Paraformer| H["CIF Predictor (host side) -> SAN-M Decoder -> Tokens"]
  F -->|Fun-ASR-Nano| I["Adaptor + Prefix Tokens Injection -> Qwen3 LLM Decoding -> Output"]
  G --> J["Output Text"]
  H --> J
  I --> J
```

### Explanation:

1. **Audio Loader**: `funasr_audio.h` provides universal audio reading and conversion to 16kHz mono float32 arrays.
2. **Feature Extraction**: Mel filterbank computed with windowing, FFT, mel scaling, log energy, plus Low Frame Rate stacking (LFR) builds input features.
3. **Encoder**: The SAN-M encoder uses multi-head attention and FSMN blocks in ggml tensor-based graphs.
4. **Decoder**:
   - SenseVoice uses a simple CTC head on top of encoder outputs with greedy decoding.
   - Paraformer uses CIF (Continuous Integrate-and-Fire) mechanism on the host to segment encoder frames, then a SAN-M decoder with cross-attention to decode tokens.
   - Fun-ASR-Nano injects audio embeddings and prefix tokens to guide a Qwen3 LLM decoder running in llama.cpp.
5. **Output**: Token IDs are output; detokenization (e.g., BPE decoding) is handled externally at this time.

**Note:** FSMN-VAD model (`fsmn-vad.gguf`) is used optionally for audio segmentation during runtime (--vad flag).

---

## 5. Key Classes and Functions

### 5.1 Backend Initialization

- `graph_backend make_graph_backend(const std::string &name)`  
  Initializes and returns a graph backend structure supporting CPU, CUDA, or Vulkan devices with proper error reporting when unavailable.  
  Backend is chosen by runtime argument "--backend cpu|cuda|vulkan". 

### 5.2 Audio Feature Extraction

- Function `compute_fbank(std::vector<float> wav, int &T_out)`  
  Implements Kaldi-style mel-filterbank extraction with pre-emphasis, windowing, FFT, mel scaling, log energy, and Low Frame Rate stacking. Returns feature matrix [Time x FeatureDim].

### 5.3 SAN-M Encoder

- Functions such as:
  - `lin()`, `lnorm()`: linear layer and layer normalization graph elements.
  - `sanm_attn()`: performs SAN-M multi-head self-attention with FSMN adaptation via ggml tensor graph ops.
  - `sanm_layer()`: full SAN-M transformer layer with residual connections.
- The model weights are loaded into a `model` struct storing `ggml_tensor*` indexed by parameter names.
- `load_enc()` loads and parses GGUF encoder weights into `model`.

### 5.4 Inference Entry Point (example: funasr-cli.cpp)

- Parses command line flags for model files: encoder GGUF, LLM GGUF (for nano), VAD GGUF.
- Loads audio file, computes fbank features.
- Runs encoder ggml graph to get audio embeddings.
- Runs decoder (LLM or CTC or CIF decoder) producing token IDs.
- Outputs recognized tokens to stdout.

### 5.5 Model Conversion and Export

- Python scripts `export_sensevoice_gguf.py`, `export_paraformer_gguf.py`, `export_encoder_gguf.py`, etc. convert PyTorch trained checkpoint weights plus Kaldi MVN to GGUF format.
- `convert-funasr-to-gguf.py` is a command line helper that downloads checkpoints and runs export scripts automatically.
- The GGUF files store quantized weights (e.g., q8_0, f16, f32) supported by llama.cpp for efficient inference.

---

## 6. Backends and Compilation

The runtime supports three hardware backends for graph execution:

| Backend | Description                                   | Compilation Flag       | Notes                                                     |
|---------|-----------------------------------------------|-----------------------|-----------------------------------------------------------|
| CPU     | Multi-threaded CPU execution using ggml CPU  | default               | Default backend, portable across OS and CPU architectures |
| CUDA    | NVIDIA GPU backend via CUDA                   | `-DGGML_CUDA=ON`       | Requires CUDA SDK, supported on Windows and Linux         |
| Vulkan  | Cross-vendor GPU backend via Vulkan           | `-DGGML_VULKAN=ON`     | Supports AMD, Intel, NVIDIA GPUs on Linux, Windows (with Vulkan drivers) |

### Building

- Use CMake with appropriate flags to build the runtime for your desired backend.
- Prebuilt binaries are provided for Linux, Windows with Vulkan and CUDA variants.
- Example to build CPU runtime:

```
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

- To build CUDA backend:

```
cmake -B build-cuda -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86
cmake --build build-cuda -j --target llama-funasr-sensevoice
```

- To build Vulkan backend:

```
cmake -B build-vulkan -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON
cmake --build build-vulkan -j --target llama-funasr-sensevoice
```

Compilation links against a pinned commit of llama.cpp provided as a fetchcontent dependency in `CMakeLists.txt`.

---

## 7. Model Download and Usage

FunASR provides a helper shell script `download-funasr-model.sh` to download pre-quantized GGUF models from Hugging Face for all supported models and variants.

Example usage:

```bash
./download-funasr-model.sh sensevoice           # Download default q8 model + FSMN-VAD
./download-funasr-model.sh paraformer funasr-gguf f16  # Download f16 quantized Paraformer
./download-funasr-model.sh nano funasr-gguf q4km        # Download FunASR-Nano q4km variant
```

These models can then be used with the runtime CLI binaries, e.g.,

```bash
./llama-funasr-sensevoice -m sensevoice-small-q8.gguf --vad fsmn-vad.gguf -a sample.wav --backend cpu
```

The `--backend` option selects CPU, CUDA, or Vulkan graph backend at runtime.

---

## 8. System Architecture Diagrams

### 8.1 Natural Language to Code Entity Mapping

```mermaid
flowchart TD
  NL_Audio["Input Audio (wav, mp3, flac, any rate)"]
  AudioLoader["funasr_audio.h (function funasr_audio_load)"]
  Fbank["Fbank Compute (compute_fbank in sensevoice.cpp / funasr-cli.cpp)"]
  VNORM["CMVN Normalize (stored in GGUF tensors cmvn.shift & cmvn.scale)"]
  SANM_Encoder["SAN-M Encoder (sanm_attn(), sanm_layer() in encoder code)"]
  Decoder["Decoder Type"]
  CTC_Head["CTC Head (SenseVoice decoding, CTC greedy decode)"]
  CIF_Predictor["CIF Predictor (Paraformer CIF predictor on host)"]
  Decoder_SANM["SAN-M Decoder (Paraformer decoder layer)"]
  LLM_Decoder["Qwen3 LLM Decoder (Fun-ASR-Nano via llama.cpp llama_decode)"]
  OutputTokens["Output Token IDs (stdout)"]

  NL_Audio --> AudioLoader --> Fbank --> VNORM --> SANM_Encoder
  SANM_Encoder -->|SenseVoice| CTC_Head --> OutputTokens
  SANM_Encoder -->|Paraformer| CIF_Predictor --> Decoder_SANM --> OutputTokens
  SANM_Encoder -->|Fun-ASR-Nano| LLM_Decoder --> OutputTokens

  classDef code fill:#f9f,stroke:#333,stroke-width:1px;
  class AudioLoader,Fbank,VNORM,SANM_Encoder,CTC_Head,CIF_Predictor,Decoder_SANM,LLM_Decoder code
```

---

### 8.2 Runtime Components and Backend Selection

```mermaid
flowchart TD
  CLI["llama-funasr-* binaries (sensevoice, paraformer, nano, vad)"]
  BackendSelector["Parse --backend flag"]
  BackendCPU["ggml_backend_cpu_init() - CPU Backend"]
  BackendCUDA["ggml_backend_dev_init(cuda device) - CUDA Backend"]
  BackendVulkan["ggml_backend_dev_init(vulkan device) - Vulkan Backend"]
  LoadGGUF["Load GGUF weights (gguf_init_from_file)"]
  AudioFE["Audio Feature Extraction (funasr_audio.h, compute_fbank)"]
  GraphRun["Run ggml graph in backend (encoder, decoder, vad)"]
  Output["Transcription Output (stdout)"]

  CLI --> BackendSelector
  BackendSelector -->|cpu| BackendCPU
  BackendSelector -->|cuda| BackendCUDA
  BackendSelector -->|vulkan| BackendVulkan
  CLI --> LoadGGUF
  CLI --> AudioFE
  LoadGGUF --> GraphRun
  AudioFE --> GraphRun
  GraphRun --> Output
```

---

## 9. Summary

The **Edge Runtime (llama.cpp/GGUF)** enables FunASR models to run efficiently on edge devices with minimal dependencies using a unified C++ codebase interfacing with the llama.cpp/ggml stack. Through GPU-agnostic backends (CPU, Vulkan, CUDA) and GGUF quantized model formats, it provides a lightweight, portable solution for speech recognition inference, especially where Python or powerful GPUs are unavailable.

---

## 10. References and Sources

- `runtime/llama.cpp/README.md` (lines 1-180) — Overview, model list, build instructions, backends, CLI usage.
- `runtime/llama.cpp/sensevoice/funasr-sensevoice/funasr-sensevoice.cpp` (lines 1-150) — SenseVoice runtime implementation with graph backend selection.
- `runtime/llama.cpp/fun-asr-nano/funasr-cli/funasr-cli.cpp` (lines 1-150) — Fun-ASR-Nano runtime and audio frontend, SAN-M encoder, CLI.
- `runtime/llama.cpp/paraformer/funasr-paraformer/funasr-paraformer.cpp` (lines 1-150) — Paraformer runtime with encoder, CIF predictor, decoder.
- `runtime/llama.cpp/download-funasr-model.sh` (lines 1-80) — Model download helper.
- `runtime/llama.cpp/CMakeLists.txt` (lines 1-60) — Build configuration and llama.cpp integration.
- `runtime/llama.cpp/convert-funasr-to-gguf.py` (lines 1-100) — Automated model conversion pipeline.

Sources:  
`runtime/llama.cpp/README.md`,  
`runtime/llama.cpp/sensevoice/funasr-sensevoice/funasr-sensevoice.cpp`,  
`runtime/llama.cpp/fun-asr-nano/funasr-cli/funasr-cli.cpp`,  
`runtime/llama.cpp/paraformer/funasr-paraformer/funasr-paraformer.cpp`,  
`runtime/llama.cpp/download-funasr-model.sh`,  
`runtime/llama.cpp/CMakeLists.txt`,  
`runtime/llama.cpp/convert-funasr-to-gguf.py`

---

# Page: Triton GPU and Additional Runtimes

# 4.7 Triton GPU and Additional Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/golang/websocket/go.mod](runtime/golang/websocket/go.mod)
- [runtime/golang/websocket/go.sum](runtime/golang/websocket/go.sum)
- [runtime/golang/websocket/go_ws_client.go](runtime/golang/websocket/go_ws_client.go)
- [runtime/golang/websocket/readme.assets/image-20240814151836940.png](runtime/golang/websocket/readme.assets/image-20240814151836940.png)
- [runtime/golang/websocket/readme.assets/image-20240814152105574.png](runtime/golang/websocket/readme.assets/image-20240814152105574.png)
- [runtime/golang/websocket/readme.assets/image-20240814155214256.png](runtime/golang/websocket/readme.assets/image-20240814155214256.png)
- [runtime/golang/websocket/readme.md](runtime/golang/websocket/readme.md)
- [runtime/html5/static/index.html](runtime/html5/static/index.html)
- [runtime/html5/static/main.js](runtime/html5/static/main.js)
- [runtime/html5/static/wsconnecter.js](runtime/html5/static/wsconnecter.js)
- [runtime/java/FunasrWsClient.java](runtime/java/FunasrWsClient.java)
- [runtime/java/Makefile](runtime/java/Makefile)
- [runtime/java/readme.md](runtime/java/readme.md)
- [runtime/java/tests/FunasrWsClientTest.java](runtime/java/tests/FunasrWsClientTest.java)
- [runtime/onnxruntime/readme.md](runtime/onnxruntime/readme.md)
- [runtime/onnxruntime/src/bias-lm.cpp](runtime/onnxruntime/src/bias-lm.cpp)
- [runtime/onnxruntime/third_party/openfst/src/lib/CMakeLists.txt](runtime/onnxruntime/third_party/openfst/src/lib/CMakeLists.txt)
- [runtime/triton_gpu/Dockerfile/Dockerfile.sensevoice](runtime/triton_gpu/Dockerfile/Dockerfile.sensevoice)
- [runtime/triton_gpu/README.md](runtime/triton_gpu/README.md)
- [runtime/triton_gpu/README_paraformer_online.md](runtime/triton_gpu/README_paraformer_online.md)
- [runtime/triton_gpu/docker-compose.yml](runtime/triton_gpu/docker-compose.yml)
- [runtime/triton_gpu/model_repo_paraformer_large_offline/encoder/config.pbtxt](runtime/triton_gpu/model_repo_paraformer_large_offline/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_paraformer_large_online/encoder/config.pbtxt](runtime/triton_gpu/model_repo_paraformer_large_online/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/1/.gitkeep](runtime/triton_gpu/model_repo_sense_voice_small/encoder/1/.gitkeep)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt](runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt.tensorrt](runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt.tensorrt)
- [runtime/triton_gpu/model_repo_sense_voice_small/feature_extractor/1/model.py](runtime/triton_gpu/model_repo_sense_voice_small/feature_extractor/1/model.py)
- [runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py](runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py)
- [runtime/websocket/CMakeLists.txt](runtime/websocket/CMakeLists.txt)
- [runtime/websocket/bin/CMakeLists.txt](runtime/websocket/bin/CMakeLists.txt)
- [runtime/websocket/readme.md](runtime/websocket/readme.md)
- [runtime/websocket/readme_zh.md](runtime/websocket/readme_zh.md)
- [tests/test_sensevoice_tensorrt_builder.py](tests/test_sensevoice_tensorrt_builder.py)
- [web-pages/public/static/offline/index.html](web-pages/public/static/offline/index.html)
- [web-pages/public/static/online/index.html](web-pages/public/static/online/index.html)

</details>



This section documents deployment and runtime options for FunASR using NVIDIA Triton Inference Server on GPU, gRPC runtime services, the HTML5 client interface, and additional client runtime integrations in Java, Go, and C#. It provides detailed guides on implementation, data flow, key code entities, and build steps to facilitate production-ready ASR deployments and client interactions.

---

## 4.7.1 NVIDIA Triton Inference Server Deployment

FunASR supports deployment of speech recognition models on NVIDIA's Triton Inference Server, enabling GPU-accelerated inference with multi-model serving, dynamic batching, and optimized backends such as TensorRT.

### Quick Start

- Launch the Triton ASR service for SenseVoice using Docker Compose:

  ```sh
  docker compose up --build
  ```

- Alternatively, build the Docker image from scratch:

  ```sh
  docker build . -f Dockerfile/Dockerfile.sensevoice -t soar97/triton-sensevoice:24.05
  ```

- Run the container with GPU access and host networking:

  ```sh
  your_mount_dir=/mnt:/mnt
  docker run -it --name "sensevoice-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-sensevoice:24.05
  ```

### Model Export to ONNX

- Export the SenseVoice model to ONNX with no quantization to allow native TensorRT engine building:

  ```python
  from funasr import AutoModel

  model = AutoModel(model="iic/SenseVoiceSmall", device="cuda:0")
  model.export(
      type="onnx",
      quantize=False,
      device="cuda:0",
      output_dir="./sensevoice_onnx",
      max_seq_len=4096,
  )
  ```

- Using quantized models (dynamic ONNX quantization) is not supported by TensorRT native builds due to unsupported operators like `DynamicQuantizeLinear` and `MatMulInteger`.

### Building TensorRT Engine for SenseVoice

- Inside the Triton environment, install `onnx` and run the builder script:

  ```sh
  pip install "onnx>=1.16"

  python runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py \
      ./sensevoice_onnx/model.onnx \
      runtime/triton_gpu/model_repo_sense_voice_small/encoder/1/model.plan \
      --precision fp16 \
      --min-batch 1 --opt-batch 8 --max-batch 16 \
      --min-frames 1 --opt-frames 512 --max-frames 4096 \
      --workspace-gb 8
  ```

- This script validates the ONNX model, rejects unsupported quantized ops, and builds an optimized TensorRT plan suitable for the target GPU.

- After building, replace the `config.pbtxt` with the provided optimized version for TensorRT usage.

- Run the Triton server with the model repository mounted:

  ```sh
  tritonserver --model-repository /workspace/model_repo_sensevoice_small \
               --pinned-memory-pool-byte-size=512000000 \
               --cuda-memory-pool-byte-size=0:1024000000
  ```

### Triton Model Repository Structure

The SenseVoice model repository contains these directories/files:

```
model_repo_sense_voice_small/
├── encoder/
│   ├── 1/
│   │   └── model.onnx (or model.plan for TensorRT)
│   └── config.pbtxt
├── feature_extractor/
│   ├── 1/
│   │   └── model.py
│   ├── am.mvn
│   └── config.pbtxt
├── scoring/
│   ├── 1/
│   │   └── model.py
│   ├── chn_jpn_yue_eng_ko_spectok.bpe.model
│   └── config.pbtxt
└── sensevoice/
    ├── 1/
    └── config.pbtxt
```

---

### Technical Details of the TensorRT Build Script (`build_sensevoice_tensorrt.py`)

- The script defines the `ShapeProfile` class to specify dynamic input shapes for the TensorRT engine, including batch size and feature frame counts.

- It rejects ONNX models with unsupported quantized operators to avoid TensorRT parse failures.

- Validates the input/output tensor contracts to ensure correct data formats for the SenseVoice model.

- Creates TensorRT builder configurations with workspace and precision (FP16/FP32).

- Saves the serialized engine plan atomically to prevent incomplete writes.

- Checks GPU capabilities and TensorRT parser errors for robust engine building.

---

## 4.7.2 gRPC Runtime and WebSocket Server

FunASR provides a C++ WebSocket server runtime for ASR inference using ONNX Runtime or LibTorch as backend. This runtime supports online streaming or offline file transcription modes through WebSocket connections.

### Build System and Dependencies

- The runtime is configured via CMake (`runtime/websocket/CMakeLists.txt`), supporting options for GPU, ports audio, glog logging, and openfst for ITN.

- Dependencies include ONNX Runtime, FFmpeg, OpenSSL, websocketpp, asio, nlohmann JSON, and optional PortAudio.

- It supports both Linux and Windows builds with instructions for dependency downloads and compilation steps.

### Key Executables

- `funasr-wss-server`: WebSocket server for ASR.

- `funasr-wss-server-2pass`: Server supporting 2-pass decoding.

- `funasr-wss-client`: CLI WebSocket client for testing.

- `funasr-wss-client-2pass`: Streaming client with audio capture.

---

### WebSocket Server Data Flow

```mermaid
flowchart TD
    A[Client WebSocket Connect] --> B[Server Receives JSON Config]
    B --> C[Initialize ASR Pipeline]
    C --> D[Receive Audio Data Blobs (Binary)]
    D --> E[Preprocessing & Feature Extraction]
    E --> F[Run ONNX Runtime / Torch Inference]
    F --> G[Decode ASR Outputs (Text + Timestamps)]
    G --> H[Send JSON Transcript Back to Client]
    H --> D
    D -->|is_speaking=false| I[Close Connection]
```

### Client Integration

- The runtime client supports sending JSON config frames followed by binary audio data chunks.

- Clients handle server responses asynchronously to update UI or save text.

- Both offline batch and online streaming modes are supported with flexible chunk sizes and intervals.

---

## 4.7.3 HTML5 Client Interface

An in-browser HTML5 client enables live microphone or file audio capture and streaming using WebSocket to communicate with FunASR server runtimes.

### Key Files

- `index.html`: Frontend UI for connection, mode selection (mic/file), ASR mode, ITN toggles, hotword editing, and transcription display.

- `main.js`: Core logic for button control, recording, file reading, reading WAV headers, chunked send, and playback.

- `wsconnecter.js`: WebSocket connection manager handling open, close, error, and message events.

---

### Data Flow on the Client Side

```mermaid
sequenceDiagram
    participant User
    participant HTML5Client
    participant FunASRWebSocketServer

    User->>HTML5Client: Open page and set ASR server URL
    User->>HTML5Client: Select Mic or File mode
    User->>HTML5Client: Click Connect => WebSocket Open
    HTML5Client->>FunASRWebSocketServer: Send JSON config (mode, chunk sizes, hotwords)
    User->>HTML5Client: Start Recording or select audio file
    HTML5Client->>FunASRWebSocketServer: Send binary audio chunks
    FunASRWebSocketServer->>HTML5Client: Send JSON transcript messages
    HTML5Client->>User: Update transcription display
    User->>HTML5Client: Stop Recording
    HTML5Client->>FunASRWebSocketServer: Send "is_speaking=false" JSON message
    FunASRWebSocketServer->>HTML5Client: Final transcript
    HTML5Client->>User: Show results, enable playback
```

---

## 4.7.4 Additional Runtime Client Integrations

FunASR supports multi-language and multi-platform client runtimes that communicate with the ASR servers using WebSocket or gRPC protocols.

### Go Language Client (`runtime/golang/websocket/go_ws_client.go`)

- This client reads WAV files using the `go-audio/wav` package.

- It mimics Python wave library functionality: reads WAV header, converts samples to little-endian byte array, and encodes audio bytes to base64.

- Calculates chunk stride and chunk count based on chunk size and interval parameters to emulate Python client chunking.

- Sends JSON initialization message plus chunked audio over WebSocket.

- Handles incoming transcription messages from the server.

### Java Client (`runtime/java/FunasrWsClient.java`)

- Implements WebSocket client using Java standard libraries.

- Supports interaction with FunASR WebSocket server for audio data streaming and receiving transcriptions.

- Contains unit tests in `runtime/java/tests/FunasrWsClientTest.java`.

---

### Client Runtime Design Overview

```mermaid
classDiagram
    class WebSocketServer {
      +start()
      +onMessage()
      +sendTranscription()
    }

    class GoWsClient {
      +readWAVFile()
      +connectWebSocket()
      +sendAudioChunks()
      +receiveMessages()
    }

    class JavaWsClient {
      +connectWebSocket()
      +sendAudio()
      +receiveTranscription()
      +close()
    }

    class HTML5Client {
      +startRecording()
      +sendAudioChunks()
      +handleServerResponse()
      +stop()
    }

    WebSocketServer <-down- GoWsClient : uses
    WebSocketServer <-down- JavaWsClient : uses
    WebSocketServer <-down- HTML5Client : uses
```

---

## Summary

- **Triton GPU Runtime**: Offers robust GPU-accelerated ASR deployment leveraging ONNX and TensorRT, with detailed export and build processes for production-ready serving.

- **WebSocket Runtime**: C++-based server for real-time or offline transcription, built on ONNX Runtime, serving multiple client types.

- **HTML5 Client**: Browser interface enabling microphone/file streaming for interactive demos and testing.

- **Multi-language Clients**: Go, Java and C# clients enable integration with FunASR services in diverse environments, reusing underlying WebSocket services.

This collection of runtimes and clients supports flexible deployment and use cases from edge devices to cloud servers, with production-grade performance and developer-friendly APIs.

---

# Sources

- `runtime/triton_gpu/README.md` (lines 1-119)
- `runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py` (lines 1-275)
- `tests/test_sensevoice_tensorrt_builder.py` (lines 1-121)
- `runtime/websocket/CMakeLists.txt` (lines 1-160)
- `runtime/websocket/readme.md` (lines 1-65)
- `runtime/html5/static/index.html` (lines 1-94)
- `runtime/html5/static/main.js` (lines 1-219)
- `runtime/html5/static/wsconnecter.js` (lines 1-119)
- `runtime/golang/websocket/go_ws_client.go` (lines 1-264)
- `runtime/java/FunasrWsClient.java` and tests (mentioned, partial context)

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)

</details>



## Purpose and Scope

This document provides an overview of the model architectures implemented in FunASR, covering their common structural patterns, registration system, and component-level organization. This page focuses on the architectural commonalities across models and the overall taxonomy.

For detailed information about specific model families, see:
- Paraformer variants (base, streaming, contextual, BiCif, SeACo): [Paraformer Family](#5.1)
- Multi-lingual ASR with emotion and event detection: [SenseVoice](#5.2)
- LLM-integrated speech recognition: [LLM-ASR Integration](#5.3)
- Voice activity detection and punctuation restoration: [VAD and Punctuation Models](#5.4)
- Speech emotion representation learning: [Emotion2Vec](#5.5)
- Additional architectures (Conformer, Transducer, Whisper): [Additional Model Architectures](#5.6)

For training and fine-tuning these models, see [Training and Fine-tuning](#8).

---

## Model Registration System

All models in FunASR use a decorator-based registration system that enables dynamic model instantiation via the `AutoModel` interface. This system maps short string keys to their corresponding model classes, thus facilitating modularity and ease of integration.

```mermaid
graph TB
    subgraph "Registration"
        A["@tables.register('model_classes', 'Paraformer')"]
        B["class Paraformer(torch.nn.Module)"]
        C["tables.model_classes"]
    end
    
    subgraph "Instantiation"
        D["AutoModel(model='paraformer-zh')"]
        E["name_maps_ms / name_maps_hf"]
        F["model_instance = Paraformer(**config)"]
    end
    
    A --> B
    B --> C
    
    D --> E
    E --> C
    C --> F
```

**Sources:** [funasr/models/paraformer/model.py:29-30](), [funasr/models/sense_voice/model.py:18](), [funasr/models/fsmn_vad_streaming/model.py:15](), [funasr/models/llm_asr/model.py:27-28]()

---

### Registered Model Classes

| Model Class          | Registration Name      | Primary Purpose                                              |
|----------------------|-----------------------|--------------------------------------------------------------|
| `Paraformer`         | `"Paraformer"`         | Non-autoregressive parallel ASR [funasr/models/paraformer/model.py:29]() |
| `ParaformerStreaming`| `"ParaformerStreaming"`| Real-time streaming ASR [funasr/models/paraformer_streaming/model.py:42]() |
| `SeacoParaformer`    | `"SeacoParaformer"`    | Semantic-aware hotword customization [funasr/models/seaco_paraformer/model.py:49]() |
| `ContextualParaformer`| `"ContextualParaformer"`| Paraformer with hotword/context biasing [funasr/models/contextual_paraformer/model.py:45]() |
| `BiCifParaformer`    | `"BiCifParaformer"`    | Paraformer with bidirectional CIF timestamping [funasr/models/bicif_paraformer/model.py:42]() |
| `SenseVoice`         | `"SenseVoice"`         | Multimodal ASR, LID, emotion and event recognition [funasr/models/sense_voice/model.py:21]() |
| `LLMASR`             | `"LLMASR"`             | Large Language Model based ASR [funasr/models/llm_asr/model.py:27]() |
| `CTTransformer`      | `"CTTransformer"`      | Punctuation restoration [funasr/models/ct_transformer/model.py:39]() |
| `FsmnVADStreaming`   | `"FsmnVADStreaming"`   | Voice activity detection (streaming) [funasr/models/fsmn_vad_streaming/model.py:280]() |

---

## Common Model Structure

FunASR ASR models generally follow a modular architecture pattern. Core components are assembled during initialization with flexible configuration injection. The forward pass implements the end-to-end computation including loss calculation.

```mermaid
graph TB
    subgraph "Model Lifecycle Methods"
        FM["__init__(...)"]
        FO["forward(...)"]
        EN["encode(...)"]
    end
    
    subgraph "Component Initialization"
        SPA["self.specaug = tables.specaug_classes.get(...)"]
        NRM["self.normalize = tables.normalize_classes.get(...)"]
        ENC["self.encoder = tables.encoder_classes.get(...)"]
        DEC["self.decoder = tables.decoder_classes.get(...)"]
        CTC["self.ctc = CTC(...)"]
    end
    
    FM --> SPA
    FM --> NRM
    FM --> ENC
    FM --> DEC
    FM --> CTC
    
    FO --> EN
```

**Sources:** [funasr/models/paraformer/model.py:91-187](), [funasr/models/llm_asr/model.py:104-187](), [funasr/models/sense_voice/model.py:109-146]()

---

### Core Methods

#### `__init__` - Component Initialization
Models instantiate key sub-components using the registry system `tables`. For instance, the `Paraformer` initializes encoders, decoders, CTC modules, normalization, and data augmentation modules dynamically based on provided configuration. This enables reusability and composability.

Example: `LLMASR` loads audio encoders that adapt speech features into embedding space suitable for Large Language Models, with user-selectable hubs such as ModelScope or HuggingFace.

**Sources:** [funasr/models/llm_asr/model.py:114-160](), [funasr/models/paraformer/model.py:125-150]()

#### `forward` - Training Forward Pass
The `forward` method integrates the full computation graph for training, typically combining:

- Acoustic encoding
- Attention decoder outputs
- CTC-based losses
- Optional predictor/CIF losses
- Auxiliary losses such as label smoothing

Losses and metrics are computed and returned for training and validation steps.

**Sources:** [funasr/models/paraformer/model.py:168-237](), [funasr/models/llm_asr/model.py:188-230](), [funasr/models/paraformer_streaming/model.py:83-163]()

#### `encode` - Feature Extraction and Encoding
The `encode` method preprocesses input features—applying feature normalization, data augmentation (SpecAugment), then passes through the encoder network. It often ensures deterministic precision by disabling automatic mixed precision (`autocast(False)`).

**Sources:** [funasr/models/paraformer/model.py:239-266](), [funasr/models/paraformer_streaming/model.py:188-200]()

---

## Model Categories and Components

The FunASR model suite is organized into several families tailored for different ASR and speech processing tasks. Each family encapsulates unique advances and architectural decisions.

---

### 5.1 Paraformer Family

The Paraformer family centers around non-autoregressive Transformer models designed for efficient parallel decoding. Key features include:

- Character-level timestamp prediction via CIF (Continuous Integrate-and-Fire) predictors
- Streaming and offline inference modes
- Customization with hotword/context biasing
- Integrated use of encoders, decoders, and CTC auxiliary branches

Variants extend this base with enhancements like bidirectional CIF (BiCifParaformer), semantic-aware biasing (SeacoParaformer), and contextual hotword integration (ContextualParaformer).

For in-depth details on this family, configurations, and usage, see the child page: [Paraformer Family](#5.1).

**Sources:** [funasr/models/paraformer/model.py:30-51](), [funasr/models/seaco_paraformer/model.py:49-58](), [funasr/models/bicif_paraformer/model.py:42-59](), [funasr/models/contextual_paraformer/model.py:45-177]()

---

### 5.2 SenseVoice

SenseVoice is a versatile multi-modal model that supports not only ASR but also:

- Language Identification (LID)
- Emotion Recognition (SER)
- Audio Event Detection (AED)

Its architecture includes specialized components like `MultiHeadedAttentionSANM` and `PositionwiseFeedForward` blocks for robust feature extraction and classification.

SenseVoice incorporates multi-modal inputs and supports advanced speech understanding beyond transcription, providing rich audio intelligence.

For a comprehensive explanation of SenseVoice's architecture and capabilities, refer to: [SenseVoice](#5.2).

**Sources:** [funasr/models/sense_voice/model.py:25-107](), [funasr/models/sense_voice/model.py:99-170]()

---

### 5.3 LLM-ASR Integration

The LLMASR models bridge speech recognition and large language models by using audio adaptors that map acoustic encoder outputs into the language model embedding space (e.g., Qwen or Vicuna models). This integration enables:

- Enhanced contextual understanding
- Language model-driven transcription
- Easy swapping of underlying LLM for different use cases

Variants like FunASRNano, Qwen3-ASR, and GLM-ASR demonstrate flexible LLM-ASR integration strategies.

More detailed design and usage can be found in: [LLM-ASR Integration](#5.3).

**Sources:** [funasr/models/llm_asr/model.py:27-33](), [funasr/models/llm_asr/model.py:162-166]()

---

### 5.4 VAD and Punctuation Models

Voice Activity Detection and punctuation restoration are key auxiliary models in the ASR pipeline:

- **FsmnVADStreaming**: Implements a streaming FSMN (Feedforward Sequential Memory Network) based Voice Activity Detector with clearly defined VAD states (`kVadInStateInSpeechSegment`, etc.). It handles speech segmentation for real-time scenarios with configurable thresholds.

- **CTTransformer**: A Transformer-based model for adding punctuation marks (commas, periods, question marks) to raw ASR output text. It supports both Chinese and English punctuation and enhances downstream readability.

These models are often used as pre- or post-processing modules in FunASR.

For further details, see: [VAD and Punctuation Models](#5.4).

**Sources:** [funasr/models/fsmn_vad_streaming/model.py:44-63, 71-172](), [funasr/models/ct_transformer/model.py:39-191]()

---

### 5.5 Emotion2Vec

Emotion2Vec is a model designed for speech emotion representation and self-supervised pre-training of emotional features from speech. It supports embedding extraction for downstream emotion recognition tasks, facilitating emotion-aware speech applications.

For full documentation, refer to: [Emotion2Vec](#5.5).

**Note:** Detailed sources not included here (refer to Emotion2Vec child page for specifics).

---

### 5.6 Additional Model Architectures

The FunASR toolkit also supports a variety of other model architectures including:

- **Conformer & Branchformer**: Advanced Transformer variants with convolutional modules for improved local feature modeling.
- **Transducer models**: Streaming-capable RNN-T architectures suitable for real-time ASR.
- **Whisper integration**: Leveraging OpenAI Whisper model weights and interfaces.
- **Keyword Spotting (KWS) models**
- **Speaker verification models**: Including CAM++ and ERes2Net architectures specialized for speaker identity verification.

These complementary architectures expand FunASR's coverage of speech processing use cases.

For more information, see: [Additional Model Architectures](#5.6).

**Sources:** General reference to multiple model classes per the project structure, e.g. [funasr/models/transformer/model.py:23-204]().

---

## Architectural Patterns and Model Relationships

### Streaming Models and State Caching

Models such as `ParaformerStreaming` and `FsmnVADStreaming` employ chunk-wise processing and internal caches to enable low-latency streaming inference:

```mermaid
graph TD
    PStreaming["ParaformerStreaming"]
    FSMNVAD["FsmnVADStreaming"]
    CACHE["Cache / State"]
    ENCODER["Encoder Chunk Processing"]
    INFERENCE["Streaming Inference Output"]

    PStreaming -->|uses| CACHE
    FSMNVAD -->|uses| CACHE
    CACHE --> ENCODER
    ENCODER --> INFERENCE
```

These models split input audio into manageable chunks, maintain context via caches, and emit partial transcription or VAD decisions in real-time.

**Sources:** [funasr/models/paraformer_streaming/model.py:43-99](), [funasr/models/fsmn_vad_streaming/model.py:23-30]()

---

### Hotword and Context Biasing

Paraformer variants like `SeacoParaformer` and `ContextualParaformer` incorporate bias encoders (e.g., LSTMs or mean pooling of hotword embeddings) to adapt predictions towards user-specified "hotwords" or contextual keywords.

```mermaid
graph LR
    HOTWORDS["User Hotwords"]
    BIAS_ENCODER["Bias Encoder (LSTM/Embedding)"]
    PARAFORMER["Base Paraformer Model"]
    OUTPUT["ASR Output with Contextual Bias"]

    HOTWORDS --> BIAS_ENCODER
    BIAS_ENCODER --> PARAFORMER
    PARAFORMER --> OUTPUT
```

This pattern enhances recognition accuracy for domain-specific or rare terms.

**Sources:** [funasr/models/seaco_paraformer/model.py:73-89](), [funasr/models/contextual_paraformer/model.py:56-83]()

---

# Summary

FunASR offers a rich, modular collection of ASR model architectures spanning efficient non-autoregressive models (Paraformer family), multi-modal and emotion-aware models (SenseVoice), cutting-edge LLM-integrated solutions, and essential pre/post-processing models such as VAD and punctuation restoration.

All models share a consistent registration and instantiation mechanism, facilitating rapid experimentation and deployment.

For detailed technical specifications, model configurations, and usage instructions, refer to the linked child pages dedicated to each architecture family.

---

# References

- Paraformer base: [funasr/models/paraformer/model.py:29-266]()
- Paraformer streaming: [funasr/models/paraformer_streaming/model.py:42-263]()
- SeacoParaformer: [funasr/models/seaco_paraformer/model.py:49-125]()
- ContextualParaformer: [funasr/models/contextual_paraformer/model.py:45-350]()
- BiCifParaformer: [funasr/models/bicif_paraformer/model.py:42-160]()
- SenseVoice: [funasr/models/sense_voice/model.py:18-180]()
- LLMASR: [funasr/models/llm_asr/model.py:27-230]()
- FSMN-VAD Streaming: [funasr/models/fsmn_vad_streaming/model.py:44-172, 280-430]()
- CT-Transformer Punctuation: [funasr/models/ct_transformer/model.py:39-191]()
- Transformer base: [funasr/models/transformer/model.py:23-197]()

---

# Anchor Links to Child Pages

- [Paraformer Family](#5.1)
- [SenseVoice](#5.2)
- [LLM-ASR Integration](#5.3)
- [VAD and Punctuation Models](#5.4)
- [Emotion2Vec](#5.5)
- [Additional Model Architectures](#5.6)

---

# Page: Paraformer Family

# Paraformer Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/demo.py](examples/industrial_data_pretraining/bicif_paraformer/demo.py)
- [examples/industrial_data_pretraining/contextual_paraformer/demo.py](examples/industrial_data_pretraining/contextual_paraformer/demo.py)
- [examples/industrial_data_pretraining/contextual_paraformer/demo2.sh](examples/industrial_data_pretraining/contextual_paraformer/demo2.sh)
- [examples/industrial_data_pretraining/contextual_paraformer/path.sh](examples/industrial_data_pretraining/contextual_paraformer/path.sh)
- [examples/industrial_data_pretraining/ct_transformer/demo.py](examples/industrial_data_pretraining/ct_transformer/demo.py)
- [examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py](examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py)
- [examples/industrial_data_pretraining/lcbnet/compute_wer_details.py](examples/industrial_data_pretraining/lcbnet/compute_wer_details.py)
- [examples/industrial_data_pretraining/lcbnet/demo.py](examples/industrial_data_pretraining/lcbnet/demo.py)
- [examples/industrial_data_pretraining/lcbnet/demo.sh](examples/industrial_data_pretraining/lcbnet/demo.sh)
- [examples/industrial_data_pretraining/lcbnet/run_bwer_recall.sh](examples/industrial_data_pretraining/lcbnet/run_bwer_recall.sh)
- [examples/industrial_data_pretraining/monotonic_aligner/demo.py](examples/industrial_data_pretraining/monotonic_aligner/demo.py)
- [examples/industrial_data_pretraining/paraformer-zh-spk/demo.py](examples/industrial_data_pretraining/paraformer-zh-spk/demo.py)
- [examples/industrial_data_pretraining/paraformer/demo.py](examples/industrial_data_pretraining/paraformer/demo.py)
- [examples/industrial_data_pretraining/paraformer/infer.sh](examples/industrial_data_pretraining/paraformer/infer.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/demo.py](examples/industrial_data_pretraining/paraformer_streaming/demo.py)
- [examples/industrial_data_pretraining/seaco_paraformer/demo.py](examples/industrial_data_pretraining/seaco_paraformer/demo.py)
- [funasr/bin/inference.py](funasr/bin/inference.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer/template.yaml](funasr/models/paraformer/template.yaml)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/sanm/decoder.py](funasr/models/sanm/decoder.py)
- [funasr/models/sanm/template.yaml](funasr/models/sanm/template.yaml)
- [funasr/models/scama/decoder.py](funasr/models/scama/decoder.py)
- [funasr/models/scama/encoder.py](funasr/models/scama/encoder.py)
- [funasr/models/scama/model.py](funasr/models/scama/model.py)
- [funasr/models/scama/template.yaml](funasr/models/scama/template.yaml)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/uniasr/model.py](funasr/models/uniasr/model.py)
- [funasr/models/uniasr/template.yaml](funasr/models/uniasr/template.yaml)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [funasr/utils/timestamp_tools.py](funasr/utils/timestamp_tools.py)

</details>



## Purpose and Scope

This document details the Paraformer family of end-to-end ASR models implemented in FunASR. Paraformer models are non-autoregressive architectures using the Continuous Integrate-and-Fire (CIF) predictor for parallel token decoding and fast inference with high accuracy. The family encompasses base Paraformer, BiCif for timestamp prediction, Contextual for hotword biasing, Seaco (semantic-aware contextual), and streaming variants enabling real-time transcription. These models support rich features such as character-level timestamps, hotword customization, and optional CTC auxiliary loss, forming a versatile toolkit for both research and production ASR use cases [funasr/models/paraformer/model.py:29-51](), [funasr/models/paraformer_streaming/model.py:42-51](), [funasr/models/contextual_paraformer/model.py:45-53](), [funasr/models/seaco_paraformer/model.py:49-58](), [funasr/models/bicif_paraformer/model.py:42-59]().

---

## Architecture Overview

The Paraformer family shares a common architecture consisting primarily of four components:

- Encoder: Typically SANM or Conformer encoders extracting acoustic features.
- CIF Predictor: Continuous Integrate-and-Fire mechanism to predict output token length and generate acoustic embeddings aligned with output tokens.
- Non-autoregressive Transformer Decoder: Produces token predictions from encoded and CIF-processed features.
- Optional CTC Branch: Provides auxiliary loss to improve training stability.

The model variants extend or modify these components to provide streaming, contextual biasing, or timestamp prediction capabilities.

```mermaid
graph TB
    subgraph "Paraformer Family Hierarchy"
        Base["Paraformer<br/>(Base Class)<br/>funasr/models/paraformer/model.py"]
        
        Stream["ParaformerStreaming<br/>Streaming ASR<br/>funasr/models/paraformer_streaming/model.py"]
        Context["ContextualParaformer<br/>Hotword Support<br/>funasr/models/contextual_paraformer/model.py"]
        BiCif["BiCifParaformer<br/>Timestamp Prediction<br/>funasr/models/bicif_paraformer/model.py"]
        Seaco["SeacoParaformer<br/>Advanced Hotword<br/>funasr/models/seaco_paraformer/model.py"]
        
        Base --> Stream
        Base --> Context
        Base --> BiCif
        BiCif --> Seaco
    end
    
    subgraph "Core Components"
        Encoder["Encoder<br/>SANM/Conformer"]
        Predictor["CIF Predictor<br/>Length Prediction"]
        Decoder["Transformer Decoder<br/>Non-autoregressive"]
        CTC["CTC Branch<br/>(Optional)"]
    end
    
    Base -.-> Encoder
    Base -.-> Predictor
    Base -.-> Decoder
    Base -.-> CTC
```

**Sources:**  
[funasr/models/paraformer/model.py:29-51](),  
[funasr/models/paraformer_streaming/model.py:42-51](),  
[funasr/models/contextual_paraformer/model.py:45-53](),  
[funasr/models/seaco_paraformer/model.py:49-58](),  
[funasr/models/bicif_paraformer/model.py:42-59]()

---

## Base Paraformer Architecture

### Class Structure and Registration

The base `Paraformer` class is the core non-autoregressive ASR model registered as `"Paraformer"` in the FunASR model registry [funasr/models/paraformer/model.py:29](). It encapsulates the full pipeline of audio frontend, encoding, CIF-based length prediction, decoding, and loss computation.

```mermaid
graph LR
    subgraph "Paraformer Class"
        Init["__init__()<br/>funasr/models/paraformer/model.py"]
        Forward["forward()<br/>funasr/models/paraformer/model.py"]
        Encode["encode()<br/>funasr/models/paraformer/model.py"]
        CalcPredictor["calc_predictor()<br/>funasr/models/paraformer/model.py"]
        CalcAttLoss["_calc_att_loss()<br/>funasr/models/paraformer/model.py"]
    end
    
    Init --> Forward
    Forward --> Encode
    Forward --> CalcPredictor
    Forward --> CalcAttLoss
```

### Component Initialization

Paraformer initializes modules dynamically using FunASR registries in its constructor:

| Component          | Registry Key       | Description                                      |
|--------------------|--------------------|-------------------------------------------------|
| Encoder            | `encoder_classes`  | Acoustic feature encoder (e.g., SANM or Conformer) [funasr/models/paraformer/model.py:131-133]() |
| Decoder            | `decoder_classes`  | Non-autoregressive Transformer decoder [funasr/models/paraformer/model.py:136-141]() |
| CIF Predictor      | `predictor_classes`| Predicts token length and acoustic embeddings with CIF mechanism [funasr/models/paraformer/model.py:149-150]() |
| CTC                | Class `CTC`        | CTC branch for auxiliary loss support [funasr/models/paraformer/model.py:142-147]() |

### Data Flow in Forward Pass

- Audio features are encoded into high-dimensional representations by the encoder.
- The CIF predictor estimates the number of output tokens and integrates acoustic features aligned with them.
- Parallel decoding predicts token distributions from CIF acoustic embeddings.
- CTC provides an auxiliary loss branch to assist training.
- Overall loss is a weighted sum of attention decoder loss, predictor length loss, and optional CTC loss.

**Sources:**  
[funasr/models/paraformer/model.py:29-123](),  
[funasr/models/paraformer/model.py:125-151](),  
[funasr/models/paraformer/model.py:168-180]()

---

## CIF Predictor Mechanism

The Continuous Integrate-and-Fire (CIF) predictor is a core innovation in Paraformer enabling non-autoregressive decoding by predicting the length of the output sequence and generating aligned acoustic embeddings.

```mermaid
graph TB
    EncOut["encoder_out<br/>Tensor[B, T, D]"]
    Predictor["predictor (registered)<br/>funasr/models/paraformer/model.py:149"]
    Alphas["alphas<br/>Integrated weights"]
    AcousEmbeds["pre_acoustic_embeds<br/>Aligned semantic features"]
    TokenLen["pre_token_length<br/>Predicted output length"]

    EncOut --> Predictor
    Predictor --> Alphas
    Predictor --> AcousEmbeds
    Predictor --> TokenLen
```

- The predictor outputs integration weights (`alphas`), integrated acoustic embeddings (`pre_acoustic_embeds`), and predicted token length (`pre_token_length`).
- These outputs enable parallel decoding of tokens from acoustic embeddings aligned by CIF events.
- The predictor loss is computed as a mean absolute error (MAE) between predicted and ground-truth sequence lengths.

**Sources:**  
[funasr/models/paraformer/model.py:268-276](),  
[funasr/models/paraformer/model.py:287-338](),  
[funasr/models/paraformer/cif_predictor.py:15-40]()

---

## Model Variants

### 1. ParaformerStreaming — Streaming (Online) ASR

The `ParaformerStreaming` class extends base Paraformer to process audio in a streaming fashion, chunk by chunk, enabling low-latency real-time transcription [funasr/models/paraformer_streaming/model.py:42-51]().

```mermaid
graph TB
    ParaformerStreaming["ParaformerStreaming<br/>funasr/models/paraformer_streaming/model.py"]
    ParaformerBase["Paraformer (Base)"]
    Cache["State Cache (Encoder & Decoder)"]
    SCAMA["SCAMA Masking<br/>Streaming Chunk-Aware Multihead Attention"]

    ParaformerStreaming --> ParaformerBase
    ParaformerStreaming --> Cache
    ParaformerStreaming --> SCAMA
```

**Key Features:**

- Method `encode_chunk()` encodes streaming chunks using cached states to maintain context [funasr/models/paraformer_streaming/model.py:165-179]().
- Incorporates SCAMA for chunk-wise cross-attention masks to improve attention in overlapping decoder windows [funasr/models/paraformer_streaming/model.py:74-82]().
- Supports partial result output per chunk, suitable for online applications.

**Sources:**  
[funasr/models/paraformer_streaming/model.py:42-182]()

---

### 2. BiCifParaformer — Bidirectional CIF and Timestamps

Provides character-level timestamp prediction with a bidirectional CIF predictor extending Paraformer [funasr/models/bicif_paraformer/model.py:42-59]().

- Uses dual predictors (`pre_token_length` and `pre_token_length2`) for bidirectional CIF integration [funasr/models/bicif_paraformer/model.py:95-97]().
- Timestamps aligned from CIF integration points are post-processed with utilities like `ts_prediction_lfr6_standard` for millisecond boundaries [funasr/models/seaco_paraformer/model.py:30](), [funasr/utils/timestamp_tools.py:37-122]().

```mermaid
graph TB
    BiCifParaformer["BiCifParaformer<br/>funasr/models/bicif_paraformer/model.py"]
    BaseParaformer["Paraformer (Base)"]
    DualCIF["Bidirectional CIF Predictor"]
    TimestampTool["Timestamp Utilities<br/>ts_prediction_lfr6_standard()"]

    BiCifParaformer --> BaseParaformer
    BiCifParaformer --> DualCIF
    BiCifParaformer --> TimestampTool
```

This variant enables more precise forced alignment and detailed timing output for tokens.

**Sources:**
[funasr/models/bicif_paraformer/model.py:42-102](),  
[funasr/models/bicif_paraformer/model.py:177-188](),  
[funasr/utils/timestamp_tools.py:37-122]()

---

### 3. ContextualParaformer — Hotword/Context Biasing

`ContextualParaformer` enhances Paraformer by incorporating a bias encoder that processes user-defined hotwords to boost detection of domain-specific terms [funasr/models/contextual_paraformer/model.py:46-53]().

```mermaid
graph TB
    ContextualParaformer["ContextualParaformer<br/>funasr/models/contextual_paraformer/model.py"]
    BaseParaformer["Paraformer (Base)"]
    BiasEncoder["Bias Encoder (LSTM or Mean)"]
    BiasEmbed["Bias Embedding Layer"]

    ContextualParaformer --> BaseParaformer
    ContextualParaformer --> BiasEncoder
    ContextualParaformer --> BiasEmbed
```

- Bias encoder is typically an LSTM or mean pooling encoder over hotword embeddings [funasr/models/contextual_paraformer/model.py:76-84]().
- Hotwords are passed during inference via `generate(hotword='...')` and represented as embedded vectors for attention bias.

This mechanism enables improved recognition accuracy on customized vocabularies or scenarios requiring domain adaptation.

**Sources:**  
[funasr/models/contextual_paraformer/model.py:45-84]()

---

### 4. SeacoParaformer — Semantic-Aware Contextual Paraformer

`SeacoParaformer` fuses BiCifParaformer with advanced semantic and hotword biasing, combining timestamp prediction and hotword adaptation [funasr/models/seaco_paraformer/model.py:49-58]().

- Inherits from both `BiCifParaformer` and `Paraformer` base classes for hybrid capabilities.
- Incorporates a bias encoder (LSTM or embedding) to embed hotword contexts [funasr/models/seaco_paraformer/model.py:81-93]().
- Integrates a semantic-aware SeACo decoder trained with label smoothing loss specialized for hotword optimization [funasr/models/seaco_paraformer/model.py:100-110]().
- Implements hotword loss computation `_calc_seaco_loss` to fine-tune recognition bias [funasr/models/seaco_paraformer/model.py:165-173]().

```mermaid
graph LR
    SeacoParaformer["SeacoParaformer<br/>funasr/models/seaco_paraformer/model.py"]
    BiCifParaformer["BiCifParaformer"]
    ParaformerBase["Paraformer (Base)"]
    BiasEncoder["Hotword Bias Encoder (LSTM/Embedding)"]
    SeacoDecoder["SeACo Decoder"]
    HotwordLoss["LabelSmoothingLoss (seaco_criterion)"]

    SeacoParaformer --> BiCifParaformer
    SeacoParaformer --> ParaformerBase
    SeacoParaformer --> BiasEncoder
    SeacoParaformer --> SeacoDecoder
    SeacoParaformer --> HotwordLoss
```

This model is recommended for Chinese ASR requiring strong hotword support with timestamps.

**Sources:**  
[funasr/models/seaco_paraformer/model.py:49-116]()

---

## Training and Loss Computation

Paraformer training optimizes a combined loss from three branches:

- **Attention decoder loss** with label smoothing (`criterion_att`) for sequence generation accuracy.
- **Length predictor loss** as MAE between predicted and true lengths (`mae_loss`).
- **CTC loss** as an auxiliary path improving alignment and training robustness.

Loss combination formula:

```
Total Loss = ctc_weight * loss_ctc + (1 - ctc_weight) * loss_att + predictor_weight * loss_pre
```

```mermaid
graph TB
    Forward["Paraformer.forward()"]
    AttLoss["criterion_att<br/>LabelSmoothingLoss"]
    PreLoss["mae_loss<br/>Length Prediction Error"]
    CtcLoss["CTC Loss"]
    
    Forward --> AttLoss
    Forward --> PreLoss
    Forward --> CtcLoss

    AttLoss -.-> TotalLoss["Total Loss"]
    PreLoss -.-> TotalLoss
    CtcLoss -.-> TotalLoss
```

This balanced loss formulation promotes stable convergence optimizing both token accuracy and length prediction.

**Sources:**  
[funasr/models/paraformer/model.py:182-187](),  
[funasr/models/paraformer/model.py:218-228](),  
[funasr/models/paraformer/cif_predictor.py:15-40]()

---

## Supporting Models in the Paraformer Pipeline

The Paraformer family typically integrates with other models for a complete ASR solution:

| Model            | Class                   | File                                     | Role                                          |
|------------------|-------------------------|------------------------------------------|-----------------------------------------------|
| VAD              | `FsmnVadStreaming`      | [funasr/models/fsmn_vad_streaming/model.py:22-151]() | Voice activity detection for audio segmentation |
| Punctuation Model | `CTTransformer`         | [funasr/models/ct_transformer/model.py:39-107]()      | Punctuation restoration post-processing        |
| Lightweight ASR  | `LCBNet`                | [funasr/models/lcbnet/model.py:27-35]()               | Light ASR model variant for resource constrained deployments |

**Sources:**  
[funasr/models/fsmn_vad_streaming/model.py:22-151](),  
[funasr/models/ct_transformer/model.py:39-107](),  
[funasr/models/lcbnet/model.py:27-35]()

---

## Summary of Paraformer Variants and Capabilities

| Model Name             | Registry Name       | Offline ASR | Streaming ASR | Hotword Support | Timestamp Support | Main Implementation File                       |
|-----------------------|---------------------|-------------|---------------|-----------------|-------------------|-----------------------------------------------|
| Paraformer            | `Paraformer`         | Yes         | No            | No              | No                | funasr/models/paraformer/model.py             |
| ParaformerStreaming   | `ParaformerStreaming`| Yes         | Yes           | No              | No                | funasr/models/paraformer_streaming/model.py   |
| ContextualParaformer  | `ContextualParaformer`| Yes        | No            | Yes             | No                | funasr/models/contextual_paraformer/model.py  |
| BiCifParaformer       | `BiCifParaformer`    | Yes         | No            | No              | Yes               | funasr/models/bicif_paraformer/model.py       |
| SeacoParaformer       | `SeacoParaformer`    | Yes         | No            | Yes             | Yes               | funasr/models/seaco_paraformer/model.py       |

---

## Conclusion

The Paraformer family provides a flexible and powerful set of ASR models spanning high-accuracy offline, timestamp-enhanced, hotword-contextualized, and streaming scenarios. Its core CIF mechanism enables fast parallel decoding and precise length prediction. FunASR's registry pattern promotes easy extension and integration of components such as encoders, decoders, and predictors. These models are production-ready for demanding real-time and customization ASR applications.

---

**Sources:**  
- funasr/models/paraformer/model.py:29-180  
- funasr/models/paraformer_streaming/model.py:42-182  
- funasr/models/contextual_paraformer/model.py:45-84  
- funasr/models/seaco_paraformer/model.py:49-116  
- funasr/models/bicif_paraformer/model.py:42-102, 177-188  
- funasr/models/paraformer/cif_predictor.py:15-40  
- funasr/utils/timestamp_tools.py:37-122  
- funasr/models/fsmn_vad_streaming/model.py:22-151  
- funasr/models/ct_transformer/model.py:39-107  
- funasr/models/lcbnet/model.py:27-35

---

# Page: SenseVoice

# SenseVoice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/m2met2/Baseline.md](docs/m2met2/Baseline.md)
- [examples/industrial_data_pretraining/monotonic_aligner/README_zh.md](examples/industrial_data_pretraining/monotonic_aligner/README_zh.md)
- [examples/industrial_data_pretraining/sense_voice/CONTINUAL_FINETUNING.md](examples/industrial_data_pretraining/sense_voice/CONTINUAL_FINETUNING.md)
- [examples/industrial_data_pretraining/sense_voice/CONTINUAL_FINETUNING_zh.md](examples/industrial_data_pretraining/sense_voice/CONTINUAL_FINETUNING_zh.md)
- [examples/industrial_data_pretraining/sense_voice/README.md](examples/industrial_data_pretraining/sense_voice/README.md)
- [examples/industrial_data_pretraining/sense_voice/README_ja.md](examples/industrial_data_pretraining/sense_voice/README_ja.md)
- [examples/industrial_data_pretraining/sense_voice/README_zh.md](examples/industrial_data_pretraining/sense_voice/README_zh.md)
- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/models/sense_voice/whisper_lib/__init__.py](funasr/models/sense_voice/whisper_lib/__init__.py)
- [funasr/models/sense_voice/whisper_lib/__main__.py](funasr/models/sense_voice/whisper_lib/__main__.py)
- [funasr/models/sense_voice/whisper_lib/audio.py](funasr/models/sense_voice/whisper_lib/audio.py)
- [funasr/models/sense_voice/whisper_lib/decoding.py](funasr/models/sense_voice/whisper_lib/decoding.py)
- [funasr/models/sense_voice/whisper_lib/model.py](funasr/models/sense_voice/whisper_lib/model.py)
- [funasr/models/sense_voice/whisper_lib/normalizers/__init__.py](funasr/models/sense_voice/whisper_lib/normalizers/__init__.py)
- [funasr/models/sense_voice/whisper_lib/normalizers/basic.py](funasr/models/sense_voice/whisper_lib/normalizers/basic.py)
- [funasr/models/sense_voice/whisper_lib/normalizers/english.json](funasr/models/sense_voice/whisper_lib/normalizers/english.json)
- [funasr/models/sense_voice/whisper_lib/normalizers/english.py](funasr/models/sense_voice/whisper_lib/normalizers/english.py)
- [funasr/models/sense_voice/whisper_lib/timing.py](funasr/models/sense_voice/whisper_lib/timing.py)
- [funasr/models/sense_voice/whisper_lib/tokenizer.py](funasr/models/sense_voice/whisper_lib/tokenizer.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)
- [funasr/utils/vad_utils.py](funasr/utils/vad_utils.py)
- [runtime/html5/readme.md](runtime/html5/readme.md)
- [runtime/html5/readme_zh.md](runtime/html5/readme_zh.md)
- [tests/test_sensevoice_continual_finetuning_docs.py](tests/test_sensevoice_continual_finetuning_docs.py)
- [tests/test_sensevoice_tokenizer_special_tokens.py](tests/test_sensevoice_tokenizer_special_tokens.py)

</details>



SenseVoice is a sophisticated multi-modal speech foundation model that integrates automatic speech recognition (ASR) with auxiliary speech understanding tasks, including spoken language identification (LID), speech emotion recognition (SER), advanced event recognition, and text normalization control. It is designed for high-accuracy, efficient multilingual speech processing and enriched semantic transcription.

This page provides a full technical overview of SenseVoice’s architecture, its multi-modal capabilities, training and inference workflow, key components, and code implementation pointers.

## Architecture Overview

SenseVoice adopts a non-autoregressive, CTC-based encoder architecture enhanced with several multi-modal prediction heads to jointly infer speech content, language ID, emotion categories, audio event tags, and text normalization states. The model processes raw audio input via a learnable feature frontend, augments features with special token embeddings for task control, and employs a SANM (Streaming Attention plus FSMN) encoder stack for robust temporal modeling.

At a high level, the architecture can be depicted as follows:

```mermaid
graph TB
    subgraph Input_Processing
        Audio["Raw Audio Input (Waveform)"]
        Frontend["Feature Extraction (WavFrontend / WhisperFrontend)"]
        Fbank["Filter Bank Features\nShape: (T, 80)"]
    end

    subgraph Task_Embedding
        LID["Language ID Embedding\n(lid_dict tokens)"]
        EMO["Emotion Embedding\n(emo_dict tokens)"]
        EVENT["Event Embedding\n(speech/music/etc tokens)"]
        ITN["Text Normalization Embedding\n(textnorm_dict tokens)"]
    end
    
    subgraph Encoder_SenseVoiceEncoderSmall
        PosEnc["SinusoidalPositionEncoder\nPosition-wise Encoding"]
        EncoderLayer0["EncoderLayerSANM - First Layer\n(input_size → output_size)"]
        EncoderLayerN["EncoderLayerSANM - Remaining Layers\n(output_size) × (num_blocks-1)"]
        TaskPooling["Task Pooling Encoder Layers\n(Task-Specific Layers)"]
    end
    
    subgraph Output_Heads
        CTC_Head["CTC Head\n(vocab_size classes)"]
        RichCELoss["Rich CE Loss\nCross-entropy on first 4 tokens: lid/emo/event/itn"]
    end
    
    subgraph Decoding_Process
        CTCDecode["CTC Greedy Decoding\n(argmax + unique_consecutive)"]
        PostProcess["Post-processing\nToken IDs → Text"]
    end

    Audio --> Frontend --> Fbank
    Fbank --> PosEnc
    LID --> PosEnc
    EMO --> PosEnc
    EVENT --> PosEnc
    ITN --> PosEnc
    PosEnc --> EncoderLayer0 --> EncoderLayerN --> TaskPooling
    TaskPooling --> CTC_Head
    TaskPooling --> RichCELoss
    CTC_Head --> CTCDecode --> PostProcess
```

This modular architecture supports multi-task learning that unifies transcription with auxiliary speech understanding tasks.

Sources: [funasr/models/sense_voice/model.py:444-586](), [funasr/models/sense_voice/model.py:588-663]()

---

## Model Registration and Instantiation

SenseVoice components are registered in FunASR’s dynamic model registry using `@tables.register` decorators enabling seamless model lookup and instantiation:

| Component         | Registry Key             | Class Name                 |
|-------------------|-------------------------|----------------------------|
| Model             | `"SenseVoiceSmall"`      | `SenseVoiceSmall`           |
| Encoder           | `"SenseVoiceEncoderSmall"` | `SenseVoiceEncoderSmall`   |
| Dataset           | `"SenseVoiceDataset"`    | `SenseVoiceDataset`         |

This facilitates usage of `AutoModel(model="SenseVoiceSmall")` to load the model.

Sources: [funasr/models/sense_voice/model.py:444](), [funasr/models/sense_voice/model.py:588](), [funasr/datasets/sense_voice_datasets/datasets.py:11-12]()

---

## Core Components

### SenseVoiceEncoderSmall

The core encoder uses SANM (Streaming Attention plus FSMN) layers, a hybrid attention mechanism combining multi-head self-attention with a feedforward sequential memory network (FSMN) to capture long-range dependencies efficiently.

**Encoder Layer SANM Block Structure**

```mermaid
graph LR
    Input["Input Tensor x\nShape: (B, T, D)"]
    LN1["LayerNorm (normalize_before=True)"]
    Attn["MultiHeadedAttentionSANM"]
    Residual1["Add & Residual Connection"]
    LN2["LayerNorm"]
    FFN["PositionwiseFeedForward (FFN)\n(hidden_units=2048)"]
    Residual2["Add & Residual Connection"]
    Output["Output Tensor\nShape: (B, T, D)"]
    
    subgraph MultiHeadedAttentionSANM_Details
        QKV["Linear Projection\nlinear_q_k_v → Q, K, V"]
        FSMNBlock["FSMN Block\ndepthwise Conv1d + Padding"]
        SelfAttn["Scaled Dot-Product Attention\nsoftmax(QK^T/√d)V"]
        Combine["Combine FSMN and Attention Outputs"]
    end

    Input --> LN1 --> Attn
    Attn --> Residual1
    Residual1 --> LN2 --> FFN --> Residual2 --> Output
    
    Attn --> QKV
    QKV --> FSMNBlock
    QKV --> SelfAttn
    FSMNBlock --> Combine --> Attn
    SelfAttn --> Combine --> Attn
```

- The SANM attention block applies a single linear projection to obtain concatenated Q, K, V tensors from input features.
- FSMN applies a depthwise 1D convolution with causal or shifted padding to model sequential context.
- Attention scores are computed with masking, softmaxed, and combined with FSMN outputs.
- Residual connections surround normalization, attention, and feed-forward layers.

Key parameters include:
- Number of heads: 4
- Feature/input dimensions: 80 input dim, 256 hidden dim
- Positionwise feed-forward 2-layer MLP with 2048 hidden units
- Kernel size for FSMN convolution: 11

Sources: [funasr/models/sense_voice/model.py:81-273](), [funasr/models/sense_voice/model.py:301-405]()

---

### Position Encoding

SenseVoice uses fixed sinusoidal positional encodings added to the input features for temporal positioning:

```mermaid
graph LR
    InputFeatures["Input Features\nShape: (B, T, D)"]
    Scale["Scale by √D"]
    PositionalEncoding["SinusoidalPositionEncoder\nSine/Cosine functions"]
    Add["Add positional encoding to features"]
    Output["Output Tensor\nShape: (B, T, D)"]
    
    InputFeatures --> Scale --> Add
    PositionalEncoding --> Add --> Output
```

The encoding employs a log timescale function to generate frequencies for sine and cosine embeddings across feature channels.

Sources: [funasr/models/sense_voice/model.py:25-74](), [funasr/models/sense_voice/model.py:562-564]()

---

## Multi-Modal Capabilities

SenseVoice integrates auxiliary tasks through special token embeddings and dedicated output sub-tasks:

### Task-Specific Embedding Dictionaries

The special tokens for task embeddings are defined as below:

| Dictionary          | Example Tokens (Token IDs)                     |
|---------------------|-----------------------------------------------|
| Language ID (lid)    | `"auto":0`, `"zh":3`, `"en":4`, `"yue":7`, `"ja":11`, `"ko":12`, `"nospeech":13` |
| Emotion (emo)        | `"unk":25009`, `"happy":25001`, `"sad":25002`, `"angry":25003`, `"neutral":25004` |
| Text Normalization (itn) | `"withitn":14`, `"woitn":15`                 |

These embeddings are converted to vectors and concatenated to the input features before encoding.

```mermaid
graph TB
    subgraph Embedding_Layer
        Embedding["torch.nn.Embedding\n7 + 6 + 2 tokens → input_size"]
    end

    LID[("lid_dict Tokens")]
    EMO[("emo_dict Tokens")]
    EVENT[("event_dict Tokens")]
    ITN[("textnorm_dict Tokens")]

    LID --> Embedding
    EMO --> Embedding
    EVENT --> Embedding
    ITN --> Embedding
```

During training, these prefixes are included in the target sequence to directly supervise multi-task prediction.

Sources: [funasr/models/sense_voice/model.py:642-655](), [funasr/models/sense_voice/model.py:744-779]()

---

### Output Token Structure and Losses

The target text sequence in training is structured as follows:

```
[lid_token, emo_token, event_token, itn_token, ...text_tokens...]
```

- The first four tokens correspond to language ID, emotion, event, and text normalization states.
- These tokens are supervised with a rich cross-entropy loss ("Rich CE Loss").
- The rest of the sequence is supervised via a CTC loss for transcription.

The joint loss is computed as:

```python
loss = loss_ctc + loss_rich
```

where `loss_ctc` is the standard CTC loss over text tokens and `loss_rich` is the cross-entropy over the first four multi-modal tokens.

Sources: [funasr/models/sense_voice/model.py:672-720]()

---

## Training

### Dataset Implementation

SenseVoice training uses a custom dataset `SenseVoiceDataset` which is designed to load multi-modal samples consisting of:

- Audio source files
- Target transcription text with special tokens
- Language and task prompts for conditioning

The dataset workflow includes:

```mermaid
graph TB
    subgraph Data_Loading
        JSONL["Indexed JSONL Dataset\n(IndexDSJsonlRankFull)"]
        Sample["Sample: {source, target, text_language, prompt}"]
    end

    subgraph Preprocessing
        AudioLoad["load_audio_text_image_video\nLoad wav at 16kHz"]
        SpeechPreproc["Optional Speech Preprocessor / Augmentation"]
        FeatureExtract["extract_fbank\nCompute filterbank features"]
    end

    subgraph Tokenization
        PromptBuild["Construct Prompt\n(sos + task + text_language)"]
        EncodeText["Tokenizer.encode\nTarget text → token IDs"]
        ConcatTokens["Concatenate IDs\n(prompt_ids + target_ids + eos)"]
    end

    subgraph Batch_Collation
        PadSequences["Dynamic Padding of batch\nspeech, text, target_mask"]
        FilterBatch["Batch filtering by speech length\n(speech_lengths ≤ batch_size)"]
        OutputBatch["Batch dictionary output for training"]
    end

    JSONL --> Sample --> AudioLoad
    AudioLoad --> SpeechPreproc --> FeatureExtract
    Sample --> PromptBuild --> EncodeText --> ConcatTokens
    FeatureExtract --> PadSequences
    ConcatTokens --> PadSequences --> FilterBatch --> OutputBatch
```

The dataset also supports retries for loading failures and special handling for Whisper frontend permutations.

Sources: [funasr/datasets/sense_voice_datasets/datasets.py:11-180]()

---

### Training Configuration

- **Label Smoothing Loss**: Rich CE loss over multi-modal tokens uses label smoothing implemented in `LabelSmoothingLoss`.
- **Batching**: Supports dynamic batching by speech length seconds.
- **Forward Pass**: Computes both CTC and Rich loss jointly; supervision includes special tokens and decoded text tokens.

Sources: [funasr/models/sense_voice/model.py:657-662](), [funasr/models/sense_voice/model.py:703-718]()

---

## Inference

### Python API Usage Example

Below is a minimal example of SenseVoice inference using `AutoModel`:

```python
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

model = AutoModel(
    model="iic/SenseVoiceSmall",
    vad_model="fsmn-vad",
    device="cuda:0",
)

res = model.generate(
    input="audio.wav",
    language="auto",  # Options: "zh", "en", "yue", "ja", "ko", "nospeech"
    use_itn=True,
    output_timestamp=True,
)

text = rich_transcription_postprocess(res[0]["text"])
print(text)
```

This shows loading the model with VAD and device parameters, running inference on a file, specifying language detection, enabling inverse text normalization (ITN), and requesting timestamps.

Sources: [examples/industrial_data_pretraining/sense_voice/demo.py:9-45]()

---

### Inference Pipeline

The detailed inference data flow is:

```mermaid
graph TB
    subgraph Input
        AudioIn["Raw Audio Input"]
        Config["Configuration\n(language, use_itn, output_timestamp, batch_size)"]
    end

    subgraph Optional_VAD
        VADModel["VAD Model\n(fsmn-vad)"]
        Segments["Speech Segments\n[(start, end), ...] by VAD"]
    end

    subgraph Feature_Extraction
        Frontend["Audio Frontend\nextract_fbank"]
        Fbank["Filter Bank Features\n(batch, T, 80)"]
    end

    subgraph Encoder_Processing
        EmbedTasks["Add Task Embeddings\nlid, emo, event, itn"]
        Encoder["SenseVoiceEncoderSmall\nSANM Encoding"]
        CTClogits["CTC Output Logits\n(batch, T, vocab_size)"]
    end

    subgraph Decoding_and_Post
        ArgMax["Greedy Argmax & Unique Consecutive\nRemove blanks & repeats"]
        TokenIDSeq["Token ID Sequence"]
        Decode["Tokenizer.decode\nIDs → Text"]
        PostProc["rich_transcription_postprocess\nFormat rich text output"]
    end

    AudioIn --> VADModel
    Config --> EmbedTasks
    VADModel --> Segments
    Segments --> Frontend --> Fbank
    Fbank --> EmbedTasks --> Encoder --> CTClogits
    CTClogits --> ArgMax --> TokenIDSeq --> Decode --> PostProc
```

Sources: [funasr/models/sense_voice/model.py:780-857](), [examples/industrial_data_pretraining/sense_voice/demo.py:12-28]()

---

### Inference Steps in `SenseVoiceSmall.inference`

1. **Feature Extraction**: Converts input audio or audio path to filterbank features using `extract_fbank` [funasr/models/sense_voice/model.py:786-795]()
2. **Task Embedding Addition**: Based on inference config (language, emotion, event, textnorm), embeds these tokens and appends to features [funasr/models/sense_voice/model.py:797-814]()
3. **Encode Features**: Pass through SANM encoder layers for contextual representation [funasr/models/sense_voice/model.py:815-821]()
4. **CTC Decoding**: Apply greedy CTC decoding, remove blanks and duplicate symbols, optionally align timestamps [funasr/models/sense_voice/model.py:823-841]()
5. **Post-processing**: Run rich transcription post-processing including punctuation, emotion tags, event tags, and ITN normalization [funasr/utils/postprocess_utils.py:165-222]()

---

## Multi-Modal Components Detail

### Spoken Language Identification (LID)

SenseVoice can detect spoken language automatically. The whispered-based language detector runs forward passes on audio features and produces probability distributions over all supported language tokens.

The detection leverages the function `detect_language()` in `funasr/models/sense_voice/whisper_lib/decoding.py`, which masks out non-language tokens and predicts the most probable spoken language token.

Sources: [funasr/models/sense_voice/whisper_lib/decoding.py:20-93]()

---

### Emotion Recognition (SER) and Audio Event Detection (AED)

SenseVoice also outputs:

- Emotions: HAPPY, SAD, ANGRY, NEUTRAL
- Events: Speech, Background Music (BGM), Laughter, Applause, etc.

These are encoded as special tokens and predicted jointly during decoding. The recognized emotions and audio events allow enrichment of transcriptions with semantic labels about speaker affect and environmental audio context.

Supported categories are defined in `funasr/models/sense_voice/whisper_lib/tokenizer.py` as:

```python
AUDIO_EVENT = {
    "ASR": "ASR",
    "AED": "AED",
    "SER": "SER",
    "Speech": "Speech",
    "/Speech": "/Speech",
    "BGM": "BGM",
    "/BGM": "/BGM",
    "Laughter": "Laughter",
    "/Laughter": "/Laughter",
    "Applause": "Applause",
    "/Applause": "/Applause",
}
EMOTION = {
    "HAPPY": "HAPPY",
    "SAD": "SAD",
    "ANGRY": "ANGRY",
    "NEUTRAL": "NEUTRAL",
}
```

Sources: [funasr/models/sense_voice/whisper_lib/tokenizer.py:137-156]()

---

### Forced Alignment for Timestamp Generation

For generating precise timestamps of recognized tokens, SenseVoice uses forced alignment of CTC predictions to input frames leveraging `ctc_forced_align` implemented in `funasr/models/sense_voice/utils/ctc_alignment.py`.

This utility maps discrete label predictions back to corresponding time frames in the acoustic representation, allowing accurate timestamp annotations for transcription tokens.

Sources: [funasr/models/sense_voice/utils/ctc_alignment.py:2-65]()

---

## Configuration and Parameters

### Key Parameters of `SenseVoiceSmall`

| Parameter          | Type   | Description                     | Default / Example |
|--------------------|--------|---------------------------------|-------------------|
| `input_size`       | int    | Dimension of input features      | 80                |
| `output_size`      | int    | Encoder embedding dimension      | 256               |
| `attention_heads`  | int    | Number of attention heads        | 4                 |
| `linear_units`     | int    | Dimension of feed-forward units  | 2048              |
| `num_blocks`       | int    | Number of encoder SANM layers    | 6                 |
| `kernel_size`      | int    | Kernel size for FSMN convolutions| 11                |

These parameters control the model dimensionalities and architectural scope.

Sources: [funasr/models/sense_voice/model.py:452-475]()

---

### Runtime Inference Parameters

The `generate()` interface supports important runtime options:

| Parameter           | Type    | Description                                         | Example Values           |
|---------------------|---------|-----------------------------------------------------|--------------------------|
| `language`          | str     | Target language; or `"auto"` for automatic LID      | `"auto"`, `"zh"`, `"en"` |
| `use_itn`           | bool    | Whether to apply inverse text normalization          | `True`, `False`           |
| `output_timestamp`  | bool    | Whether to output timestamps for tokens              | `True`, `False`           |
| `merge_vad`         | bool    | Whether to merge VAD segments for long utterances    | `True`, `False`           |
| `batch_size_s`      | int     | Batch size in seconds for batching small audio files | `60`                     |

These options enable flexible, multi-lingual, and multi-modal rich transcription behavior with timestamped outputs.

Sources: [examples/industrial_data_pretraining/sense_voice/demo.py:20-28](), [examples/industrial_data_pretraining/sense_voice/demo.py:41-42]()

---

# Summary Diagram: From Natural Language Concepts to Code Entities

```mermaid
flowchart LR
    NL_Input["Natural Language\nConcepts & Tasks"]
    Audio["Raw Audio Input"]
    MultiModal["Multi-modal Inputs:\nLanguage ID, Emotion, Event, ITN"]
    Features["Audio Feature Extraction\nextract_fbank()"]
    Embeddings["Special Token Embeddings\nlid_dict, emo_dict, textnorm_dict"]
    Encoder["SenseVoiceEncoderSmall\nSANM layers (funasr/models/sense_voice/model.py)"]
    CTC_Head["CTC Head + Rich Cross-Entropy Head"]
    Decoder["Greedy CTC Decoding\n(ctc_forced_align)"]
    PostProc["Post-processing\nrich_transcription_postprocess (postprocess_utils.py)"]
    Output["Text Transcription & Labels"]
    
    NL_Input --> MultiModal
    Audio --> Features
    Features -->|Concat Embeddings| Embeddings --> Encoder
    Encoder --> CTC_Head --> Decoder --> PostProc --> Output
```

This diagram bridges conceptual model components with their concrete code realizations in the SenseVoice implementation.

---

# Summary Diagram: Key Code Entities and Their Roles in SenseVoice

```mermaid
flowchart LR
    subgraph Dataset
        SenseVoiceDataset["SenseVoiceDataset\n(fun asr/datasets/sense_voice_datasets/datasets.py)"]
    end
    subgraph Model
        SenseVoiceSmall["SenseVoiceSmall\n(fun asr/models/sense_voice/model.py:444-663)"]
        SenseVoiceEncoderSmall["SenseVoiceEncoderSmall Encoder\n(fun asr/models/sense_voice/model.py:301-405)"]
        MultiHeadedAttentionSANM["MultiHeadedAttentionSANM\n(self-attention + FSMN)"]
        SinusoidalPositionEncoder["SinusoidalPositionEncoder\n(Positional Encoding)"]
        LabelSmoothingLoss["LabelSmoothingLoss\n(Multi-modal CE Loss)"]
        ctc_forced_align["ctc_forced_align()\n(Forced Alignment)"]
    end
    subgraph WhisperLib
        detect_language["detect_language()\n(Language ID prediction)"]
        Tokenizer["Tokenizer\n(Special Tokens & Decode)"]
        Decoding["PyTorchInference + Decoding\n(Whisper-style decoding)"]
    end
    subgraph Utils
        extract_fbank["extract_fbank()\n(Audio Feature Extraction)"]
        rich_transcription_postprocess["rich_transcription_postprocess()\n(Post-processing)"]
    end
    Dataset --> extract_fbank
    extract_fbank --> SenseVoiceSmall
    SenseVoiceSmall --> SenseVoiceEncoderSmall
    SenseVoiceEncoderSmall --> MultiHeadedAttentionSANM
    SenseVoiceEncoderSmall --> SinusoidalPositionEncoder
    SenseVoiceSmall --> LabelSmoothingLoss
    SenseVoiceSmall --> ctc_forced_align
    SenseVoiceSmall --> Tokenizer
    SenseVoiceSmall --> detect_language
    SenseVoiceSmall --> Decoding
    SenseVoiceSmall --> rich_transcription_postprocess
```

This diagram maps the major classes and functions with their file locations and specific roles within SenseVoice’s codebase.

---

# References and Sources

- Model and Encoder implementations: [funasr/models/sense_voice/model.py:1-663]()
- Dataset: [funasr/datasets/sense_voice_datasets/datasets.py:1-180]()
- Whisper decoding and language ID: [funasr/models/sense_voice/whisper_lib/decoding.py:1-93]()
- Tokenizer definitions for multi-modal tokens: [funasr/models/sense_voice/whisper_lib/tokenizer.py:1-160]()
- CTC forced alignment utility: [funasr/models/sense_voice/utils/ctc_alignment.py:1-65]()
- Post-processing utilities: [funasr/utils/postprocess_utils.py:1-222]()
- Inference examples: [examples/industrial_data_pretraining/sense_voice/demo.py:1-114]()

---

This completes the technical documentation for SenseVoice model in FunASR.

---

# Page: LLM-ASR Integration

# LLM-ASR Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/fun_asr_nano/README.md](examples/industrial_data_pretraining/fun_asr_nano/README.md)
- [examples/industrial_data_pretraining/fun_asr_nano/README_zh.md](examples/industrial_data_pretraining/fun_asr_nano/README_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/model.py](examples/industrial_data_pretraining/fun_asr_nano/model.py)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear2.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear2.yaml)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_transformer.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_transformer.yaml)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text.py](examples/industrial_data_pretraining/llm_asr/demo_speech2text.py)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text.sh](examples/industrial_data_pretraining/llm_asr/demo_speech2text.sh)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text_multi.py](examples/industrial_data_pretraining/llm_asr/demo_speech2text_multi.py)
- [examples/industrial_data_pretraining/llm_asr/infer_speech2text.sh](examples/industrial_data_pretraining/llm_asr/infer_speech2text.sh)
- [examples/industrial_data_pretraining/qwen3_asr/demo.py](examples/industrial_data_pretraining/qwen3_asr/demo.py)
- [examples/industrial_data_pretraining/qwen3_asr/demo_ms.py](examples/industrial_data_pretraining/qwen3_asr/demo_ms.py)
- [examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws.py](examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws.py)
- [examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws_notes.md](examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws_notes.md)
- [examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws_notes_en.md](examples/industrial_data_pretraining/qwen3_asr/serve_qwen3_asr_ws_notes_en.md)
- [funasr/auto/auto_model_vllm.py](funasr/auto/auto_model_vllm.py)
- [funasr/datasets/llm_datasets/__init__.py](funasr/datasets/llm_datasets/__init__.py)
- [funasr/datasets/llm_datasets/datasets.py](funasr/datasets/llm_datasets/datasets.py)
- [funasr/datasets/llm_datasets/preprocessor.py](funasr/datasets/llm_datasets/preprocessor.py)
- [funasr/datasets/llm_datasets_qwenaudio/datasets.py](funasr/datasets/llm_datasets_qwenaudio/datasets.py)
- [funasr/datasets/llm_datasets_vicuna/datasets.py](funasr/datasets/llm_datasets_vicuna/datasets.py)
- [funasr/datasets/openai_datasets/datasets.py](funasr/datasets/openai_datasets/datasets.py)
- [funasr/datasets/openai_datasets/index_ds.py](funasr/datasets/openai_datasets/index_ds.py)
- [funasr/download/runtime_sdk_download_tool.py](funasr/download/runtime_sdk_download_tool.py)
- [funasr/frontends/default.py](funasr/frontends/default.py)
- [funasr/metrics/compute_acc.py](funasr/metrics/compute_acc.py)
- [funasr/metrics/wer.py](funasr/metrics/wer.py)
- [funasr/models/bicif_paraformer/cif_predictor.py](funasr/models/bicif_paraformer/cif_predictor.py)
- [funasr/models/fun_asr_nano/checkpoint_utils.py](funasr/models/fun_asr_nano/checkpoint_utils.py)
- [funasr/models/fun_asr_nano/device_utils.py](funasr/models/fun_asr_nano/device_utils.py)
- [funasr/models/fun_asr_nano/model.py](funasr/models/fun_asr_nano/model.py)
- [funasr/models/glm_asr/inference_vllm.py](funasr/models/glm_asr/inference_vllm.py)
- [funasr/models/glm_asr/vllm_utils.py](funasr/models/glm_asr/vllm_utils.py)
- [funasr/models/llm_asr/__init__.py](funasr/models/llm_asr/__init__.py)
- [funasr/models/llm_asr/adaptor.py](funasr/models/llm_asr/adaptor.py)
- [funasr/models/llm_asr/model.py](funasr/models/llm_asr/model.py)
- [funasr/models/llm_asr_nar/model.py](funasr/models/llm_asr_nar/model.py)
- [funasr/models/qwen3_asr/__init__.py](funasr/models/qwen3_asr/__init__.py)
- [funasr/models/qwen3_asr/model.py](funasr/models/qwen3_asr/model.py)
- [funasr/models/transformer/encoder.py](funasr/models/transformer/encoder.py)
- [funasr/utils/dynamic_import.py](funasr/utils/dynamic_import.py)
- [tests/test_fun_asr_nano_autocast_device.py](tests/test_fun_asr_nano_autocast_device.py)
- [tests/test_fun_asr_nano_ctc_batch_fallback.py](tests/test_fun_asr_nano_ctc_batch_fallback.py)
- [tests/test_fun_asr_nano_missing_ctc_weights.py](tests/test_fun_asr_nano_missing_ctc_weights.py)
- [tests/test_glm_asr_vllm_dedup_keys.py](tests/test_glm_asr_vllm_dedup_keys.py)
- [tests/test_glm_asr_vllm_dtype.py](tests/test_glm_asr_vllm_dtype.py)
- [tests/test_glm_asr_vllm_sampling.py](tests/test_glm_asr_vllm_sampling.py)
- [tests/test_qwen3_asr_dependency_check.py](tests/test_qwen3_asr_dependency_check.py)
- [tests/test_qwen3_asr_ws_example.py](tests/test_qwen3_asr_ws_example.py)
- [tests_models/test_qwen3_asr.py](tests_models/test_qwen3_asr.py)

</details>



## Purpose and Scope

This document describes the LLM-ASR (Large Language Model based Automatic Speech Recognition) system in FunASR, which integrates audio encoders with large language models to enable speech-to-text transcription and multi-turn dialog capabilities. The system combines pre-trained audio encoders (Whisper, SenseVoice) with causal language models (Qwen, Vicuna, GLM) through learnable adaptor modules.

The integration allows the model to treat speech as a sequence of continuous embeddings that can be interleaved with text tokens, enabling the LLM to perform universal audio understanding tasks. This system includes support for autoregressive models (`LLMASR`), non-autoregressive variants (`LLMASRNAR`), and high-performance pre-trained models like `Qwen3-ASR`.

---

## Architecture Overview

The LLM-ASR system follows a three-stage architecture where audio features are encoded, adapted, and then processed by a language model for text generation.

```mermaid
graph TB
    subgraph "Input Processing"
        AudioInput["Audio Input<br/>WAV/PCM files"]
        Frontend["Frontend<br/>WhisperFrontend"]
        Fbank["Fbank Features<br/>[B, T, D]"]
    end
    
    subgraph "Audio Encoding"
        AudioEncoder["Audio Encoder<br/>Whisper/SenseVoice"]
        EncoderOut["Encoder Output<br/>[B, T', D_enc]"]
    end
    
    subgraph "Adaptor Layer"
        Adaptor["Audio Adaptor<br/>Linear/Transformer/QFormer"]
        AdaptedFeats["Adapted Features<br/>[B, T'', D_llm]"]
    end
    
    subgraph "LLM Processing"
        PromptTokens["Prompt Tokens<br/>USER: INSTRUCTION:"]
        EmbedTokens["Token Embeddings"]
        CombinedEmbed["Combined Embeddings<br/>[prompt, audio, input]"]
        LLM["LLM<br/>Qwen/Vicuna/GLM"]
        Generation["Text Generation<br/>Beam search/Sampling"]
    end
    
    subgraph "Output"
        TextOutput["Transcription Text"]
    end
    
    AudioInput --> Frontend
    Frontend --> Fbank
    Fbank --> AudioEncoder
    AudioEncoder --> EncoderOut
    EncoderOut --> Adaptor
    Adaptor --> AdaptedFeats
    
    PromptTokens --> EmbedTokens
    AdaptedFeats --> CombinedEmbed
    EmbedTokens --> CombinedEmbed
    CombinedEmbed --> LLM
    LLM --> Generation
    Generation --> TextOutput
    
    style AudioEncoder stroke-width:2px
    style Adaptor stroke-width:2px
    style LLM stroke-width:2px
```

**Diagram: LLM-ASR Architecture Pipeline**

Sources: [funasr/models/llm_asr/model.py:28-234](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear2.yaml:9-40]()

---

## Model Variants

FunASR provides several LLM-ASR model variants registered in the model registry, each optimized for different encoder-LLM combinations and decoding strategies.

### Variant Comparison

| Model Class | Registered Name | Key Features | Use Case |
|------------|-----------------|--------------|----------|
| `LLMASR` | `LLMASR` | Basic integration, single-turn | Initial experiments [funasr/models/llm_asr/model.py:27-28]() |
| `LLMASR2` | `LLMASR2` | Advanced masking, multi-turn dialogue | Production use [funasr/models/llm_asr/model.py:349-350]() |
| `LLMASRNAR` | `LLMASRNAR` | Non-autoregressive LLM integration | High-speed inference [funasr/models/llm_asr_nar/model.py:25-26]() |
| `Qwen3ASR` | `Qwen3ASR` | Native Qwen3 integration, 52 languages | Multilingual SOTA [funasr/models/qwen3_asr/model.py:97-100]() |
| `FunASRNano` | `FunASRNano` | Lightweight LLM-ASR with CTC branch | Mobile/Edge deployment [funasr/models/fun_asr_nano/model.py:32-33]() |

### Qwen3-ASR Integration

`Qwen3ASR` is a specialized wrapper for the `qwen-asr` package, allowing it to work within the FunASR `AutoModel` interface. It supports auto language detection and contextual recognition.

```mermaid
graph LR
    Input["Audio Input"] --> QwenModel["Qwen3ASRModel"]
    QwenModel --> FA["Forced Aligner<br/>(Optional)"]
    FA --> Timestamps["Character Timestamps"]
    QwenModel --> Text["Recognized Text"]
```

**Diagram: Qwen3-ASR Inference Flow**

Sources: [funasr/models/qwen3_asr/model.py:100-165](), [funasr/models/qwen3_asr/model.py:84-94]()

### FunASRNano

`FunASRNano` integrates a CTC decoder branch (`ctc_decoder`) alongside the LLM to improve alignment and provide an auxiliary loss for faster convergence. It supports character-level timestamps via CTC forced alignment.

Sources: [funasr/models/fun_asr_nano/model.py:33-53](), [funasr/models/fun_asr_nano/model.py:153-178]()

### GLM-ASR with vLLM

The `GLMASRVLLMEngine` provides high-throughput inference by offloading the language model component to vLLM while keeping the audio tower and projector in PyTorch.

Sources: [funasr/models/glm_asr/inference_vllm.py:1-13](), [funasr/models/glm_asr/inference_vllm.py:170-190]()

---

## Component Integration

### Audio Encoder Integration

The audio encoder can be loaded from ModelScope, HuggingFace, or initialized from the FunASR registry.

```mermaid
graph TB
    subgraph "Encoder Loading Strategy"
        HubConfig["audio_encoder_conf.hub"]
        
        MSPath["hub == 'ms'"]
        LocalPath["hub == None"]
        
        MSLoad["AutoModel.model.encoder<br/>from ModelScope"]
        LocalLoad["tables.encoder_classes<br/>Registry lookup"]
        
        Freeze["Freeze Logic<br/>param.requires_grad = False"]
        Output["self.audio_encoder"]
    end
    
    HubConfig --> MSPath
    HubConfig --> LocalPath
    
    MSPath --> MSLoad
    LocalPath --> LocalLoad
    
    MSLoad --> Freeze
    LocalLoad --> Freeze
    
    Freeze --> Output
```

**Diagram: Audio Encoder Loading Paths**

Sources: [funasr/models/llm_asr/model.py:114-138](), [funasr/models/fun_asr_nano/model.py:83-109]()

### Audio Adaptors

The adaptor bridges the dimension gap between audio encoders and LLMs.

| Adaptor Class | Implementation | Key Mechanism |
|---------------|----------------|---------------|
| `Linear` | [funasr/models/llm_asr/adaptor.py:10-46]() | Reshape + 2-layer MLP with ReLU |
| `EncoderProjectorQFormer` | [funasr/models/llm_asr/adaptor.py:50-123]() | BLIP-2 QFormer with learnable queries |
| `Transformer` | [funasr/models/llm_asr/adaptor.py:126-213]() | Downsampling + Transformer Encoder layers |

Sources: [funasr/models/llm_asr/adaptor.py:9-125](), [funasr/models/llm_asr/model.py:162-166]()

---

## Data Processing

### Dataset Architecture

The LLM-ASR system uses specialized dataset classes like `OpenAIDataset` to handle conversational JSONL data where audio is embedded as markers.

```mermaid
graph TB
    subgraph "Data Loading Space"
        JSONL["JSONL Entry<br/>{'messages': [...]}"]
        IndexDS["OpenAIIndexDSJsonl"]
        OpenAIDataset["OpenAIDataset"]
    end

    subgraph "Processing Logic"
        Regex["re.compile(r'(<|startofspeech|>...!|endofspeech|>)')"]
        LoadAudio["load_audio_text_image_video"]
        ExtractFbank["extract_fbank"]
        Tokenizer["tokenizer.encode"]
    end

    subgraph "Batch Construction"
        FbankBeg["fbank_beg<br/>Token position of audio"]
        FbankMask["fbank_mask<br/>Binary mask for audio tokens"]
        Collator["OpenAIDataset.collator"]
    end

    JSONL --> IndexDS
    IndexDS --> OpenAIDataset
    OpenAIDataset --> Regex
    Regex --> Tokenizer
    Regex --> LoadAudio
    LoadAudio --> ExtractFbank
    ExtractFbank --> FbankBeg
    Tokenizer --> FbankBeg
    FbankBeg --> Collator
```

**Diagram: Data Processing and Batching Flow**

Sources: [funasr/datasets/openai_datasets/datasets.py:11-180](), [funasr/datasets/openai_datasets/index_ds.py:14-50]()

### Non-Autoregressive Data Prep

`AudioLLMNARDataset` prepares data specifically for non-autoregressive LLM training by constructing a sequence: `[bos, prompt, input, pad, target]` where the input audio tokens are masked during loss calculation.

Sources: [funasr/datasets/llm_datasets/datasets.py:119-151]()

---

## Training and Inference

### Training Forward Pass

The `forward` method in `LLMASR` (and variants like `LLMASR2`) manages mixed-precision execution:
1. **Audio Path**: Runs in FP32 (or as configured) to extract and adapt features [funasr/models/llm_asr/model.py:499-511]().
2. **Text Path**: Token embeddings are retrieved from the LLM.
3. **Combination**: Audio features are inserted into text embeddings at `fbank_beg` positions [funasr/models/llm_asr/model.py:513-532]().
4. **LLM Forward**: The combined sequence is passed to the LLM within an `autocast` block [funasr/models/llm_asr/model.py:534-543]().

Sources: [funasr/models/llm_asr/model.py:474-565]()

### Inference Execution

The inference pipeline supports both single-turn and multi-turn generation.

| Step | Function/Logic | File:Line |
|------|----------------|-----------|
| Data Templating | `data_template` | [funasr/models/llm_asr/model.py:573-593]() |
| Audio Loading | `data_load_speech` | [funasr/models/llm_asr/model.py:595-711]() |
| LLM Generation | `self.llm.generate` | [funasr/models/llm_asr/model.py:794-811]() |
| Post-processing | Token decoding + regex cleaning | [funasr/models/llm_asr/model.py:813-826]() |

Sources: [funasr/models/llm_asr/model.py:568-830](), [funasr/models/qwen3_asr/model.py:116-148]()

---

# Page: VAD and Punctuation Models

# VAD and Punctuation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/fun_asr_nano/docs/realtime_demo.md](examples/industrial_data_pretraining/fun_asr_nano/docs/realtime_demo.md)
- [examples/industrial_data_pretraining/fun_asr_nano/serve_realtime_ws.py](examples/industrial_data_pretraining/fun_asr_nano/serve_realtime_ws.py)
- [funasr/bin/realtime_ws.py](funasr/bin/realtime_ws.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/ct_transformer_streaming/attention.py](funasr/models/ct_transformer_streaming/attention.py)
- [funasr/models/ct_transformer_streaming/encoder.py](funasr/models/ct_transformer_streaming/encoder.py)
- [funasr/models/ct_transformer_streaming/model.py](funasr/models/ct_transformer_streaming/model.py)
- [funasr/models/ct_transformer_streaming/template.yaml](funasr/models/ct_transformer_streaming/template.yaml)
- [funasr/models/fsmn_vad_streaming/dynamic_vad.py](funasr/models/fsmn_vad_streaming/dynamic_vad.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [tests/test_dynamic_streaming_vad.py](tests/test_dynamic_streaming_vad.py)
- [tests/test_realtime_ws_service.py](tests/test_realtime_ws_service.py)

</details>



This page documents the Voice Activity Detection (FSMN-VAD) and punctuation restoration (CT-Transformer) models in FunASR. These models are essential components in the speech processing pipeline that segment audio into speech regions and add punctuation to transcribed text.

## Overview

FunASR provides two auxiliary models that enhance ASR functionality:

-   **VAD (Voice Activity Detection)**: The `FsmnVADStreaming` model segments audio into speech and non-speech regions, enabling efficient processing of long audio files and triggering ASR decoding. It utilizes a dynamic silence threshold schedule to balance latency and accuracy. [funasr/models/fsmn_vad_streaming/model.py:21-41]()
-   **Punctuation Restoration**: The `CTTransformer` and `CTTransformerStreaming` models add punctuation marks (comma, period, question mark) to unpunctuated ASR transcriptions. [funasr/models/ct_transformer/model.py:40-55]()

These models are registered in the `tables` registry and can be used standalone or integrated into the full ASR pipeline via `AutoModel`. [funasr/models/fsmn_vad_streaming/model.py:15-15](), [funasr/models/ct_transformer/model.py:14-39]()

## FSMN-VAD: Voice Activity Detection

### Model Architecture

The FSMN-VAD (Feedforward Sequential Memory Network for VAD) is implemented in the `FsmnVADStreaming` class. It uses a deep FSMN architecture to classify audio frames as speech or silence.

**VAD Data Flow and Code Entities**
```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["Audio Input<br/>Waveform samples"]
        FBANK["Feature Extraction<br/>extract_fbank()"]
        DECIBEL["Decibel Computation<br/>ComputeDecibel()"]
    end
    
    subgraph "FsmnVADStreaming Model Entities"
        ENCODER["FSMN Encoder<br/>self.encoder"]
        SCORES["Score Computation<br/>ComputeScores()"]
        FRAMESTATE["Frame State Detection<br/>GetFrameState()"]
    end
    
    subgraph "Detection Logic"
        WINDOW["Window Detector<br/>WindowDetector class"]
        STATEMACHINE["VAD State Machine<br/>VadStateMachine Enum"]
        CALLBACKS["State Callbacks<br/>OnVoiceStart/End"]
    end
    
    subgraph "Output Management"
        BUFFER["Speech Buffer<br/>E2EVadSpeechBufWithDoa"]
        SEGMENTS["Segment Output<br/>[[beg, end], ...]"]
    end
    
    AUDIO --> FBANK
    AUDIO --> DECIBEL
    FBANK --> ENCODER
    ENCODER --> SCORES
    SCORES --> FRAMESTATE
    DECIBEL --> FRAMESTATE
    
    FRAMESTATE --> WINDOW
    WINDOW --> STATEMACHINE
    STATEMACHINE --> CALLBACKS
    CALLBACKS --> BUFFER
    BUFFER --> SEGMENTS
```
**Sources**: [funasr/models/fsmn_vad_streaming/model.py:71-200](), [funasr/models/fsmn_vad_streaming/model.py:326-607]()

### Core Components

The VAD system consists of several classes that manage detection logic and audio buffering:

| Component | Class | Purpose |
| :--- | :--- | :--- |
| Configuration | `VADXOptions` | Configures detection thresholds, window sizes, and timing parameters. [funasr/models/fsmn_vad_streaming/model.py:71-174]() |
| State Machine | `VadStateMachine` | Enum for detection states: `kVadInStateStartPointNotDetected`, `kVadInStateInSpeechSegment`, `kVadInStateEndPointDetected`. [funasr/models/fsmn_vad_streaming/model.py:44-49]() |
| Window Detector | `WindowDetector` | Implements sliding window detection with configurable speech/silence thresholds. [funasr/models/fsmn_vad_streaming/model.py:230-280]() |
| Speech Buffer | `E2EVadSpeechBufWithDoa` | Buffers detected speech segments with start/end timestamps. [funasr/models/fsmn_vad_streaming/model.py:176-200]() |
| Frame State | `FrameState` | Enum for frame classification: `kFrameStateSpeech`, `kFrameStateSil`. [funasr/models/fsmn_vad_streaming/model.py:50-54]() |

### VAD Processing Pipeline

The VAD model processes audio in the following sequence within the `forward` and `infer` methods:

1.  **ComputeDecibel**: Calculates frame-level energy for noise detection. [funasr/models/fsmn_vad_streaming/model.py:326-348]()
2.  **ComputeScores**: Runs the FSMN encoder to get speech/silence probability scores. [funasr/models/fsmn_vad_streaming/model.py:350-361]()
3.  **GetFrameState**: Classifies each frame as speech or silence by comparing speech probability vs noise probability and applying SNR thresholds. [funasr/models/fsmn_vad_streaming/model.py:493-546]()
4.  **DetectOneFrame**: Feeds the frame state into the `WindowDetector` to identify transitions (e.g., silence-to-speech). [funasr/models/fsmn_vad_streaming/model.py:205-238]()

**Sources**: [funasr/models/fsmn_vad_streaming/model.py:548-607]()

## CT-Transformer: Punctuation Restoration

The `CTTransformer` class implements a Controllable Time-delay Transformer for punctuation prediction.

### Model Logic and Flow

The punctuation model operates on text tokens and predicts a punctuation label for each token.

**Punctuation Restoration Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        INPUT_TEXT["Unpunctuated Text"]
        PUNC_TEXT["Punctuated Text"]
    end

    subgraph "Code Entity Space"
        MODEL_CLASS["CTTransformer class"]
        EMBED["self.embed<br/>Embedding Layer"]
        ENC["self.encoder<br/>Transformer Encoder"]
        DEC["self.decoder<br/>Linear Layer"]
        PUNC_FORWARD["punc_forward() function"]
        BATCH_SCORE["batch_score() function"]
    end

    INPUT_TEXT --> PUNC_FORWARD
    PUNC_FORWARD --> EMBED
    EMBED --> ENC
    ENC --> DEC
    DEC --> BATCH_SCORE
    BATCH_SCORE --> PUNC_TEXT

    MODEL_CLASS --- PUNC_FORWARD
    MODEL_CLASS --- BATCH_SCORE
```
**Sources**: [funasr/models/ct_transformer/model.py:39-107](), [funasr/models/ct_transformer/model.py:113-125](), [funasr/models/ct_transformer/model.py:153-190]()

### Implementation Details

-   **Punctuation Labels**: The model predicts labels like `none` (1), `comma` (2), `period` (3), and `question mark` (4). [funasr/models/ct_transformer/model.py:46-47]()
-   **Jieba Integration**: Supports custom dictionaries for Chinese word segmentation during preprocessing via `jieba.load_userdict`. [funasr/models/ct_transformer/model.py:108-111]()
-   **NLL Calculation**: Computes negative log likelihood for training and validation in `nll()`. [funasr/models/ct_transformer/model.py:192-208]()

**Sources**: [funasr/models/ct_transformer/model.py:40-107](), [funasr/models/ct_transformer/model.py:192-208]()

## Integration in ASR Models

Most ASR models in FunASR (like Paraformer) do not output punctuation natively and require the CT-Transformer as a post-processor.

-   **Paraformer Family**: Paraformer, SeacoParaformer, and BiCifParaformer all rely on the `punc_model="ct-punc"` configuration for punctuation. [funasr/models/paraformer/model.py:43-47]()
-   **SeacoParaformer**: Extends Paraformer with semantic-aware contextual biasing for hotwords, typically followed by punctuation restoration. [funasr/models/seaco_paraformer/model.py:51-58]()
-   **BiCifParaformer**: Integrates timestamp prediction via bidirectional CIF, where punctuation marks are restored in the final text output. [funasr/models/bicif_paraformer/model.py:44-59]()
-   **Real-time WebSocket Service**: Uses `DynamicStreamingVAD` to segment audio streams. It supports a `COMMIT` command for client-driven end-pointing that bypasses the server-side VAD. [funasr/bin/realtime_ws.py:186-202](), [examples/industrial_data_pretraining/fun_asr_nano/docs/realtime_demo.md:27-35]()

**Sources**: [funasr/models/paraformer/model.py:30-51](), [funasr/models/seaco_paraformer/model.py:49-58](), [funasr/models/bicif_paraformer/model.py:42-59](), [funasr/bin/realtime_ws.py:1-11]()

## Configuration and Options

### VAD Parameters (`VADXOptions`)

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `max_end_silence_time` | 800 | Silence duration to trigger endpoint (ms). |
| `max_start_silence_time` | 3000 | Max silence allowed before speech starts (ms). |
| `speech_noise_thres` | 0.6 | Threshold for classifying a frame as speech. |
| `lookback_time_start_point` | 200 | Buffer time added before the detected start. |
| `lookahead_time_end_point` | 100 | Buffer time added after the detected end. |

**Sources**: [funasr/models/fsmn_vad_streaming/model.py:78-109]()

### Punctuation Parameters (`CTTransformer`)

| Parameter | Purpose |
| :--- | :--- |
| `vocab_size` | Size of the vocabulary including text tokens and punctuation tokens. |
| `punc_list` | List of supported punctuation marks. |
| `punc_weight` | Loss weights for different punctuation types during training. |
| `sentence_end_id` | ID of the token representing a sentence boundary. |

**Sources**: [funasr/models/ct_transformer/model.py:57-72]()

---

# Page: Emotion2Vec

# Emotion2Vec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/industrial_data_pretraining/emotion2vec/demo.py](examples/industrial_data_pretraining/emotion2vec/demo.py)
- [funasr/models/emotion2vec/__init__.py](funasr/models/emotion2vec/__init__.py)
- [funasr/models/emotion2vec/audio.py](funasr/models/emotion2vec/audio.py)
- [funasr/models/emotion2vec/base.py](funasr/models/emotion2vec/base.py)
- [funasr/models/emotion2vec/export_meta.py](funasr/models/emotion2vec/export_meta.py)
- [funasr/models/emotion2vec/fairseq_modules.py](funasr/models/emotion2vec/fairseq_modules.py)
- [funasr/models/emotion2vec/model.py](funasr/models/emotion2vec/model.py)
- [funasr/models/emotion2vec/modules.py](funasr/models/emotion2vec/modules.py)
- [funasr/models/emotion2vec/template.yaml](funasr/models/emotion2vec/template.yaml)
- [funasr/models/emotion2vec/timm_modules.py](funasr/models/emotion2vec/timm_modules.py)

</details>



Emotion2Vec is a self-supervised pre-training model for speech emotion representation that extracts emotional embeddings from audio and performs downstream emotion classification tasks. The model is based on the paper "emotion2vec: Self-Supervised Pre-Training for Speech Emotion Representation" (Ziyang Ma et al., 2023).

This page documents the Emotion2Vec model architecture, inference pipeline, and usage within the FunASR framework.

## Model Overview

The `Emotion2vec` class is registered in the FunASR model registry and provides two primary capabilities:

1.  **Feature Extraction**: Extracting frame-level or utterance-level emotional embeddings from raw audio.
2.  **Emotion Classification**: Predicting discrete emotion labels with probability scores for fine-tuned models.

The model processes 16kHz mono audio and produces high-dimensional representations suitable for downstream emotion-related tasks.

**Sources:** [funasr/models/emotion2vec/model.py:39-45](), [funasr/models/emotion2vec/model.py:212-223]()

## Architecture Components

The Emotion2Vec architecture consists of three main components implemented in the `Emotion2vec` class:

### Natural Language to Code Entity Mapping: Architecture
| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Main Model Class | `Emotion2vec` | [funasr/models/emotion2vec/model.py:40]() |
| Audio Frontend | `AudioEncoder` | [funasr/models/emotion2vec/audio.py:23]() |
| Feature Extractor | `ConvFeatureExtractionModel` | [funasr/models/emotion2vec/fairseq_modules.py:118]() |
| Transformer Block | `AltBlock` | [funasr/models/emotion2vec/modules.py:247]() |
| Linear Projection | `self.proj` | [funasr/models/emotion2vec/model.py:119]() |

### Architecture Diagram
Title: Emotion2vec Component Flow
```mermaid
graph TB
    subgraph "Emotion2vec Class [model.py]"
        AudioEnc["AudioEncoder [audio.py]<br/>self.modality_encoders['AUDIO']"]
        Dropout["Dropout Layer<br/>self.dropout_input"]
        Blocks["Transformer Blocks<br/>self.blocks (ModuleList)"]
        Norm["Layer Normalization<br/>self.norm"]
        Proj["Classification Head<br/>self.proj (optional)"]
    end
    
    subgraph "AudioEncoder Components [audio.py]"
        FeatureExtractor["ConvFeatureExtractionModel<br/>[fairseq_modules.py]"]
        ContextEnc["BlockEncoder<br/>[modules.py]"]
    end
    
    subgraph "Block Components [modules.py]"
        AltBlock["AltBlock<br/>modules.AltBlock"]
        Attention["Multi-head Attention"]
        FFN["Feed-forward Network"]
    end
    
    RawAudio["Raw Audio<br/>16kHz waveform"] --> AudioEnc
    AudioEnc --> FeatureExtractor
    FeatureExtractor --> Dropout
    Dropout --> Blocks
    Blocks --> AltBlock
    AltBlock --> Attention
    AltBlock --> FFN
    Blocks --> Norm
    Norm --> Output["Embeddings<br/>(B, T, embed_dim)"]
    Norm --> Proj
    Proj --> Labels["Classification Scores<br/>(B, vocab_size)"]
```

### Core Components Detail

| Component | Type | Purpose | Configuration |
|-----------|------|---------|---------------|
| `modality_encoders` | `torch.nn.ModuleDict` | Contains the `AudioEncoder` for processing audio | [funasr/models/emotion2vec/model.py:86-96]() |
| `dropout_input` | `torch.nn.Dropout` | Input dropout regularization | [funasr/models/emotion2vec/model.py:104]() |
| `blocks` | `torch.nn.ModuleList` | Transformer encoder blocks with drop path | [funasr/models/emotion2vec/model.py:110]() |
| `norm` | `torch.nn.LayerNorm` | Final layer normalization (if `layer_norm_first` is true) | [funasr/models/emotion2vec/model.py:112-114]() |
| `proj` | `torch.nn.Linear` | Classification head for downstream tasks | [funasr/models/emotion2vec/model.py:117-119]() |

**Sources:** [funasr/models/emotion2vec/model.py:39-120](), [funasr/models/emotion2vec/audio.py:23-118]()

## Model Variants

Emotion2Vec is available in multiple variants through the ModelScope hub. These are instantiated via the `AutoModel` class.

Title: Model Hub Variants Mapping
```mermaid
graph LR
    subgraph "Model Hub [demo.py]"
        Base["iic/emotion2vec_base"]
        BaseFT["iic/emotion2vec_base_finetuned"]
        PlusSeed["iic/emotion2vec_plus_seed"]
        PlusBase["iic/emotion2vec_plus_base"]
        PlusLarge["iic/emotion2vec_plus_large"]
    end
    
    AutoModel["AutoModel(model=...)"] --> Base
    AutoModel --> BaseFT
    AutoModel --> PlusSeed
    AutoModel --> PlusBase
    AutoModel --> PlusLarge
    
    Base -.->|"Feature extraction"| Embeddings["Embedding Output"]
    BaseFT -.->|"Classification"| Scores["Emotion Scores"]
```

The model variants differ in size (depth, embedding dimension) and whether they include a classification head (`self.proj`) for specific emotion labels.

**Sources:** [examples/industrial_data_pretraining/emotion2vec/demo.py:8-12](), [funasr/models/emotion2vec/template.yaml:9-30]()

## Forward Pass Pipeline

The forward pass through Emotion2Vec involves feature extraction followed by transformer blocks.

Title: Emotion2vec Forward Flow
```mermaid
graph TB
    Input["Audio Input<br/>(B, sequence_length)"] --> FeatExt["AudioEncoder<br/>(audio.py:23)"]
    
    FeatExt --> ExtOut["extractor_out = {<br/>'x': features,<br/>'encoder_mask': mask,<br/>'padding_mask': mask<br/>}"]
    
    ExtOut --> DropIn["self.dropout_input<br/>(model.py:171-172)"]
    
    DropIn --> IterBlocks["Iterate self.blocks<br/>(model.py:175-190)"]
    
    subgraph "Per-Block Processing"
        BlkIn["Block Input x"] --> AlibiScale["Apply alibi_bias * scale<br/>(model.py:181-184)"]
        AlibiScale --> BlkForward["blk(x, padding_mask, alibi_bias)<br/>(model.py:186-190)"]
    end
    
    IterBlocks --> BlkIn
    
    BlkForward --> FinalNorm["self.norm<br/>(model.py:194-195)"]
    
    FinalNorm --> CheckMode{"features_only?"}
    CheckMode -->|Yes| RemoveTokens["Remove extra tokens<br/>(model.py:198-203)"]
    CheckMode -->|No| TrainMode["Return training outputs"]
```

### Key Methods

*   **`forward(source, ...)`**: Main forward pass method. It calls the `AudioEncoder` and iterates through transformer `blocks`. [funasr/models/emotion2vec/model.py:121-210]()
*   **`extract_features(source, ...)`**: A wrapper for `forward` with `features_only=True`. Used during inference to obtain representations. [funasr/models/emotion2vec/model.py:212-223]()

**Sources:** [funasr/models/emotion2vec/model.py:121-223]()

## Inference Implementation

The `inference` method provides the high-level interface for processing audio inputs within the FunASR framework.

Title: Inference Execution Logic
```mermaid
graph TB
    InferenceCall["inference(data_in, **kwargs)<br/>[model.py:225]"] --> LoadAudio["load_audio_text_image_video<br/>[load_utils.py]"]
    
    LoadAudio --> AudioList["audio_sample_list"]
    
    AudioList --> IterWav["Iterate over wavs<br/>[model.py:268]"]
    
    subgraph "Per-Audio Processing"
        WavIn["wav tensor"] --> OptNorm["Optional Normalize:<br/>F.layer_norm if cfg.normalize<br/>[model.py:270]"]
        OptNorm --> ExtFeat["self.extract_features<br/>[model.py:275]"]
        ExtFeat --> Feats["feats = x.squeeze(0).cpu().numpy()"]
        
        Feats --> GranCheck{"granularity?"}
        GranCheck -->|"utterance"| MeanPool["np.mean(feats, axis=0)<br/>[model.py:281]"]
        GranCheck -->|"frame"| KeepFrame["Keep all frames"]
        
        MeanPool --> CheckProj{"self.proj exists?"}
        CheckProj -->|Yes| Classify["Linear Projection + Softmax<br/>[model.py:288-294]"]
        CheckProj -->|No| ResultDict["Result dict with feats"]
    end
```

### Output Granularity
The model supports two granularity modes via the `granularity` parameter in `generate()`:
*   **`utterance`**: Features are averaged across the time dimension to provide a single vector/label for the audio. [funasr/models/emotion2vec/model.py:281]()
*   **`frame`**: Features are returned for every frame. [funasr/models/emotion2vec/model.py:275]()

**Sources:** [funasr/models/emotion2vec/model.py:225-305]()

## Audio Loading and Preprocessing

Emotion2Vec expects 16kHz audio. The preprocessing pipeline is handled by `load_audio_text_image_video`:

1.  **Loading**: Supports paths, bytes, or tensors. [funasr/utils/load_utils.py:48-144]()
2.  **Normalization**: If `cfg.normalize` is true, the audio waveform is normalized using `torch.mean` and `torch.var` or `F.layer_norm` before feature extraction. [funasr/models/emotion2vec/model.py:270-272](), [funasr/models/emotion2vec/export_meta.py:40-44]()
3.  **Feature Extraction**: The `ConvFeatureExtractionModel` uses a series of 1D convolutions (defined in `feature_encoder_spec`) to downsample the raw waveform. [funasr/models/emotion2vec/fairseq_modules.py:118-221]()

**Sources:** [funasr/utils/load_utils.py:48-144](), [funasr/models/emotion2vec/fairseq_modules.py:118-221](), [funasr/models/emotion2vec/template.yaml:107]()

## Model Export

The model supports export to ONNX through the `export_meta.py` utilities. The `export_rebuild_model` function modifies the model instance to include export-specific methods.

Title: Model Export Reconstruction
```mermaid
graph TB
    ExportCall["export_rebuild_model(model)<br/>[export_meta.py:11]"] --> ReplaceForward["Replace model.forward with<br/>export_forward<br/>[export_meta.py:23]"]
    
    subgraph "Export Forward Logic [export_meta.py]"
        ExpForward["export_forward(x)"] --> Norm["Input Normalization<br/>(if cfg.normalize)"]
        Norm --> OrigFwd["self._original_forward<br/>(features_only=True)"]
        OrigFwd --> Out["Return Embeddings"]
    end
    
    ReplaceForward --> AddMeta["Add Metadata Methods:<br/>export_dummy_inputs<br/>export_input_names<br/>export_output_names<br/>export_dynamic_axes"]
```

The export process simplifies the model for inference by fixing parameters like `features_only=True` and `remove_extra_tokens=True`. [funasr/models/emotion2vec/export_meta.py:48-50]()

**Sources:** [funasr/models/emotion2vec/export_meta.py:11-86](), [funasr/models/emotion2vec/model.py:307-311]()

## Configuration Parameters

Key parameters from `template.yaml` and `model_conf`:

| Parameter | Description | Code Location |
|-----------|-------------|---------------|
| `embed_dim` | Hidden dimension of the transformer (e.g., 768). | [funasr/models/emotion2vec/template.yaml:25]() |
| `depth` | Number of transformer blocks (e.g., 8). | [funasr/models/emotion2vec/template.yaml:13]() |
| `num_heads` | Number of attention heads. | [funasr/models/emotion2vec/template.yaml:16]() |
| `feature_encoder_spec` | Architecture of the convolutional feature extractor. | [funasr/models/emotion2vec/template.yaml:107]() |
| `num_extra_tokens` | Number of special tokens added to the sequence. | [funasr/models/emotion2vec/template.yaml:69]() |

**Sources:** [funasr/models/emotion2vec/template.yaml:9-111](), [funasr/models/emotion2vec/model.py:55-119]()

---

# Page: Additional Model Architectures

# Additional Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/ctc/demo.py](examples/industrial_data_pretraining/ctc/demo.py)
- [examples/industrial_data_pretraining/ctc/infer_from_local.sh](examples/industrial_data_pretraining/ctc/infer_from_local.sh)
- [examples/industrial_data_pretraining/eres2netv2_sv/demo.py](examples/industrial_data_pretraining/eres2netv2_sv/demo.py)
- [examples/industrial_data_pretraining/eres2netv2_sv/demo_sv.py](examples/industrial_data_pretraining/eres2netv2_sv/demo_sv.py)
- [examples/industrial_data_pretraining/transducer/demo.py](examples/industrial_data_pretraining/transducer/demo.py)
- [examples/industrial_data_pretraining/whisper/README.md](examples/industrial_data_pretraining/whisper/README.md)
- [examples/industrial_data_pretraining/whisper/demo.py](examples/industrial_data_pretraining/whisper/demo.py)
- [examples/industrial_data_pretraining/whisper/demo_from_openai.py](examples/industrial_data_pretraining/whisper/demo_from_openai.py)
- [examples/industrial_data_pretraining/whisper/finetune.sh](examples/industrial_data_pretraining/whisper/finetune.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_local.sh](examples/industrial_data_pretraining/whisper/infer_from_local.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_openai.sh](examples/industrial_data_pretraining/whisper/infer_from_openai.sh)
- [funasr/__init__.py](funasr/__init__.py)
- [funasr/download/name_maps_from_hub.py](funasr/download/name_maps_from_hub.py)
- [funasr/models/bat/model.py](funasr/models/bat/model.py)
- [funasr/models/branchformer/model.py](funasr/models/branchformer/model.py)
- [funasr/models/campplus/__init__.py](funasr/models/campplus/__init__.py)
- [funasr/models/campplus/cluster_backend.py](funasr/models/campplus/cluster_backend.py)
- [funasr/models/campplus/components.py](funasr/models/campplus/components.py)
- [funasr/models/campplus/model.py](funasr/models/campplus/model.py)
- [funasr/models/campplus/template.yaml](funasr/models/campplus/template.yaml)
- [funasr/models/campplus/utils.py](funasr/models/campplus/utils.py)
- [funasr/models/conformer/encoder.py](funasr/models/conformer/encoder.py)
- [funasr/models/conformer/model.py](funasr/models/conformer/model.py)
- [funasr/models/ctc/model.py](funasr/models/ctc/model.py)
- [funasr/models/e_branchformer/model.py](funasr/models/e_branchformer/model.py)
- [funasr/models/eres2net/eres2netv2.py](funasr/models/eres2net/eres2netv2.py)
- [funasr/models/eres2net/model.py](funasr/models/eres2net/model.py)
- [funasr/models/fsmn_kws/model.py](funasr/models/fsmn_kws/model.py)
- [funasr/models/lcbnet/attention.py](funasr/models/lcbnet/attention.py)
- [funasr/models/lcbnet/encoder.py](funasr/models/lcbnet/encoder.py)
- [funasr/models/sanm/encoder.py](funasr/models/sanm/encoder.py)
- [funasr/models/sanm/multihead_att.py](funasr/models/sanm/multihead_att.py)
- [funasr/models/sanm_kws/model.py](funasr/models/sanm_kws/model.py)
- [funasr/models/sond/attention.py](funasr/models/sond/attention.py)
- [funasr/models/transducer/beam_search_transducer.py](funasr/models/transducer/beam_search_transducer.py)
- [funasr/models/transducer/joint_network.py](funasr/models/transducer/joint_network.py)
- [funasr/models/transducer/rnn_decoder.py](funasr/models/transducer/rnn_decoder.py)
- [funasr/models/transducer/rnnt_decoder.py](funasr/models/transducer/rnnt_decoder.py)
- [funasr/models/transformer/attention.py](funasr/models/transformer/attention.py)
- [funasr/models/whisper/model.py](funasr/models/whisper/model.py)
- [tests/test_auto_model.py](tests/test_auto_model.py)
- [tests/test_hf_model_aliases.py](tests/test_hf_model_aliases.py)
- [tests/test_top_level_import.py](tests/test_top_level_import.py)
- [tests_models/run_all_tests.py](tests_models/run_all_tests.py)
- [tests_models/test_eres2netv2.py](tests_models/test_eres2netv2.py)

</details>



This section documents specialized model architectures supported by FunASR beyond the primary Paraformer and SenseVoice families. These include industry-standard backbones (Conformer, Branchformer), streaming-oriented Transducers, third-party integrations (Whisper, Qwen-Audio), and auxiliary tasks such as Keyword Spotting (KWS) and Speaker Verification (SV).

## 1. OpenAI Whisper Integration

FunASR provides a wrapper for OpenAI's Whisper models, allowing them to be used within the `AutoModel` framework. This integration supports multilingual ASR and translation tasks across all model sizes from `Whisper-tiny` to `Whisper-large-v3-turbo` [funasr/models/whisper/model.py:20-41]().

### Architecture and Data Flow
The `WhisperWarp` class acts as a bridge between FunASR's `AutoModel` and the `whisper` library. It handles model loading from either ModelScope or OpenAI hubs via `whisper.load_model` or `whisper.model.Whisper` [funasr/models/whisper/model.py:51-62]().

| Feature | Implementation |
| :--- | :--- |
| **Encoder** | Transformer-based processing of 80-channel Mel-spectrograms [funasr/models/whisper/model.py:88](). |
| **Decoder** | Autoregressive Transformer with teacher forcing during training [funasr/models/whisper/model.py:92-96](). |
| **Inference** | Supports `whisper.decode` for greedy or beam search [funasr/models/whisper/model.py:182](). |

### Whisper Inference Pipeline
```mermaid
graph TD
    A["Input Audio/Path"] --> B["load_audio_text_image_video"]
    B --> C["extract_fbank (WhisperFrontend)"]
    C --> D["WhisperWarp.inference()"]
    D --> E["whisper.load_model / whisper.model.Whisper"]
    E --> F["whisper.decode()"]
    F --> G["Result Dict (key, text)"]
```
**Sources:** [funasr/models/whisper/model.py:111-190](), [funasr/download/name_maps_from_hub.py:43-57](), [examples/industrial_data_pretraining/whisper/demo.py:10-28]()

---

## 2. Transducer (RNN-T) and BAT Architecture

The `Transducer` model is designed for low-latency streaming ASR. It utilizes an encoder-predictor-joint architecture. FunASR also includes the `BAT` (Boundary-Aware Transducer) which inherits from `Transducer` and is designed for streaming with explicit token boundary detection [funasr/models/bat/model.py:40-48]().

### Key Components
*   **Encoder:** Typically a Conformer or Transformer backbone.
*   **Predictor (Decoder):** An RNN or Transformer that models the label history [funasr/models/transducer/rnnt_decoder.py:1-20]().
*   **Joint Network:** Combines encoder and predictor outputs via a joint network [funasr/models/transducer/joint_network.py:1-15]().

### Data Flow Logic
The model supports multi-task learning through auxiliary losses including Transducer loss, auxiliary CTC, and auxiliary LM losses [funasr/models/bat/model.py:16-23]().

**Sources:** [funasr/models/bat/model.py:40-49](), [funasr/models/transducer/beam_search_transducer.py:1-24]()

---

## 3. Speaker Verification (SV) and Diarization

FunASR integrates high-performance speaker models like **CAM++** and **ERes2Net** for extracting speaker embeddings and performing clustering-based diarization.

### CAM++ Model
`CAMPPlus` is a Densely Connected TDNN with Context-Aware Masking. It extracts a 192-dimensional embedding from variable-length audio [funasr/models/campplus/model.py:43-50]().

*   **Front-end:** Uses `FCM` (Feature Capture Module) [funasr/models/campplus/model.py:79]().
*   **Backbone:** `CAMDenseTDNNBlock` layers with `TransitLayer` for dimensionality reduction [funasr/models/campplus/model.py:105-121]().
*   **Pooling:** `StatsPool` aggregates frame-level features into a segment-level representation [funasr/models/campplus/model.py:126]().

### ERes2Net Model
`ERes2Net` and `ERes2NetV2` are enhanced Res2Net models for speaker verification, utilizing local and global feature fusion [funasr/models/eres2net/model.py:1-20]().

### Diarization Pipeline (ClusterBackend)
The `ClusterBackend` class manages the transition from embeddings to speaker labels using two main strategies:
1.  **Spectral Clustering:** Used for smaller sets or when the number of speakers is known [funasr/models/campplus/cluster_backend.py:16-58]().
2.  **UMAP + HDBSCAN:** Used for larger audio files or unknown speaker counts to handle topological structures [funasr/models/campplus/cluster_backend.py:147-191]().

```mermaid
graph LR
    subgraph "Feature Extraction (CAMPPlus)"
    A["Audio"] --> B["Kaldi.fbank (extract_feature)"]
    B --> C["CAMPPlus.forward"]
    end
    subgraph "Clustering (ClusterBackend)"
    C --> D{"Sample Count?"}
    D -- "< 2048" --> E["SpectralCluster"]
    D -- ">= 2048" --> F["UmapHdbscan"]
    E --> G["merge_by_cos"]
    F --> G
    end
    G --> H["Speaker Labels (correct_labels)"]
```
**Sources:** [funasr/models/campplus/model.py:43-156](), [funasr/models/campplus/cluster_backend.py:194-235](), [funasr/models/campplus/utils.py:119-156](), [funasr/models/eres2net/eres2netv2.py:1-30]()

---

## 4. Qwen-Audio Integration

FunASR supports the `Qwen-Audio` family, which are large-scale audio-language models capable of universal audio understanding [funasr/download/name_maps_from_hub.py:14]().

### QwenAudioWarp and QwenAudioChatWarp
These wrappers enable ASR and interactive chat capabilities:
*   **QwenAudioWarp:** Optimized for direct transcription using specific prompts.
*   **QwenAudioChatWarp:** Supports multi-turn dialogue about audio content.

**Sources:** [funasr/download/name_maps_from_hub.py:14-33]()

---

## 5. Keyword Spotting (KWS) Models

FunASR provides models specialized for wake-word detection and keyword spotting.

### Architecture Variants
*   **FSMN-KWS:** Uses Feedforward Sequential Memory Networks (FSMN) for efficient temporal modeling [funasr/models/fsmn_kws/model.py:1-20]().
*   **SANM-KWS:** Employs DFSMN-SANM (Self-Attention Network with Memory) for improved accuracy in complex acoustic environments [funasr/models/sanm_kws/model.py:1-20]().

**Sources:** [funasr/models/fsmn_kws/model.py:1-20](), [funasr/models/sanm_kws/model.py:1-20]()

---

## 6. Backbone Architectures

FunASR includes standard encoder implementations that can be used across various model families:

| Class | Description | File Reference |
| :--- | :--- | :--- |
| `Conformer` | Convolution-augmented Transformer | [funasr/models/conformer/encoder.py:53-120]() |
| `SANMEncoder` | Memory equipped self-attention | [funasr/models/sanm/encoder.py:188-210]() |
| `Branchformer` | Dual-path architecture | [funasr/models/branchformer/model.py:1-20]() |
| `E-Branchformer` | Enhanced Branchformer | [funasr/models/e_branchformer/model.py:1-20]() |

### Conformer Encoder Block
```mermaid
graph TD
    subgraph "EncoderLayer (Conformer)"
    X["Input (x_input)"] --> FF1["FeedForward (Macaron)"]
    FF1 --> MHA["Self-Attention (MultiHeadedAttention)"]
    MHA --> CONV["ConvolutionModule"]
    CONV --> FF2["FeedForward"]
    FF2 --> LN["LayerNorm"]
    LN --> Y["Output"]
    end
```
**Sources:** [funasr/models/conformer/encoder.py:122-185](), [funasr/models/conformer/encoder.py:53-120]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/datasets.py](funasr/datasets/audio_datasets/datasets.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/frontends/wav_frontend.py](funasr/frontends/wav_frontend.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/paraformer/decoder.py](funasr/models/paraformer/decoder.py)
- [funasr/models/sanm/attention.py](funasr/models/sanm/attention.py)
- [funasr/models/sanm_kws_streaming/model.py](funasr/models/sanm_kws_streaming/model.py)
- [funasr/models/scama/beam_search.py](funasr/models/scama/beam_search.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_fsmn_vad_streaming_buffers.py](tests/test_fsmn_vad_streaming_buffers.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



This document describes the comprehensive data processing pipeline in FunASR, covering how audio and text data flows from raw input through feature extraction, batching, and post-processing to produce final recognition results.

## Overview

FunASR's data processing pipeline handles multiple stages:

1.  **Audio Loading**: Supporting files, URLs, byte streams, and raw arrays.
2.  **Feature Extraction**: Converting audio to filter bank features.
3.  **Dataset Management**: Organizing and batching training/inference data via custom samplers.
4.  **Timestamp Prediction**: Aligning recognized text with audio timing.
5.  **Post-processing**: Text formatting, punctuation restoration, and ITN.

The pipeline is designed to support both training and inference workflows, with flexible input formats and configurable processing stages. For details on specific stages, see the child pages:
*   [Audio Loading and Preprocessing](#6.1)
*   [Feature Extraction](#6.2)
*   [Dataset Classes and Samplers](#6.3)
*   [Timestamp Generation](#6.4)
*   [Post-processing and Formatting](#6.5)

## Audio Loading and Input Handling

The `load_audio_text_image_video()` function serves as the universal entry point for loading various input types [funasr/auto/auto_model.py:28](). It supports local files, URLs, and byte streams [funasr/auto/auto_model.py:21-25]().

### Input Source Processing

```mermaid
graph TB
    subgraph "Input_Sources"
        URL["HTTP/HTTPS_URL"]
        FILE["Local_File_Path"]
        BYTES["BytesIO/Byte_Stream"]
        ARRAY["NumPy_Array/Tensor"]
    end
    
    subgraph "funasr_auto_auto_model"
        AM_GEN["AutoModel.generate"]
        L_FUNC["load_audio_text_image_video"]
        DOWNLOAD["download_from_url"]
        L_BYTES["load_bytes"]
    end
    
    subgraph "funasr_utils_vad_utils"
        VAD_SLICE["slice_padding_audio_samples"]
        VAD_MERGE["merge_vad"]
    end
    
    URL --> DOWNLOAD
    DOWNLOAD --> AM_GEN
    FILE --> AM_GEN
    BYTES --> L_BYTES
    L_BYTES --> AM_GEN
    ARRAY --> AM_GEN
    
    AM_GEN --> L_FUNC
    AM_GEN --> VAD_SLICE
    VAD_SLICE --> VAD_MERGE
    VAD_MERGE --> OUTPUT["torch.Tensor"]
```

FunASR automatically handles resampling and channel reduction to ensure audio matches the model requirements. For VAD-enabled inference, the `AutoModel` orchestrates slicing and padding of audio samples [funasr/auto/auto_model.py:26-27](). For details, see [Audio Loading and Preprocessing](#6.1).

**Sources:** [funasr/auto/auto_model.py:21-30](), [funasr/auto/auto_model.py:71-104]()

## Feature Extraction

The `WavFrontend` class processes raw waveforms into filter bank features [funasr/frontends/wav_frontend.py:91-110](). This stage typically involves:
1.  **Fbank Computation**: Invoking `kaldi.fbank` to compute Mel-filter bank features [funasr/frontends/wav_frontend.py:171-181]().
2.  **LFR (Low Frame Rate)**: Downsampling frames via `apply_lfr` (e.g., stacking `lfr_m` frames with `lfr_n` stride) to reduce computational load [funasr/frontends/wav_frontend.py:63-86]().
3.  **CMVN (Cepstral Mean and Variance Normalization)**: Applying global normalization using pre-computed CMVN files [funasr/frontends/wav_frontend.py:46-60](), [funasr/frontends/wav_frontend.py:185-186]().

For details, see [Feature Extraction](#6.2).

**Sources:** [funasr/frontends/wav_frontend.py:46-196]()

## Dataset Classes and Samplers

FunASR utilizes a specialized dataset architecture for large-scale training. The `IndexDSJsonlRankFull` class manages data indexing from `.jsonl` files [funasr/datasets/audio_datasets/index_ds.py:16-32]().

### Training Data Flow and Samplers

```mermaid
graph TB
    subgraph "Data_Indexing"
        JSONL["IndexDSJsonlRankFull"]
        SCP["gen_scp_from_jsonl"]
    end

    subgraph "Batching_Logic"
        B_SAMPLER["CustomDistributedBatchSampler"]
        D_SAMPLER["CustomDistributedDynamicBatchSampler"]
        E_SAMPLER["EspnetStyleBatchSampler"]
    end

    subgraph "Training_Execution"
        TRAIN_BIN["funasr.bin.train.main"]
        TRAINER["funasr.train_utils.trainer.Trainer"]
        D_LOADER["torch.utils.data.DataLoader"]
    end

    JSONL --> B_SAMPLER
    JSONL --> D_SAMPLER
    JSONL --> E_SAMPLER
    
    B_SAMPLER --> D_LOADER
    D_SAMPLER --> D_LOADER
    E_SAMPLER --> D_LOADER
    
    D_LOADER --> TRAINER
    TRAIN_BIN --> TRAINER
```

Key components include:
*   **Samplers**: `CustomDistributedBatchSampler` and `EspnetStyleBatchSampler` handle distributed data loading, ensuring each rank receives appropriate batches [funasr/datasets/audio_datasets/samplers.py:50-100](), [funasr/datasets/audio_datasets/espnet_samplers.py:41-56]().
*   **Dynamic Batching**: `CustomDistributedDynamicBatchSampler` groups samples by length to minimize padding [funasr/datasets/audio_datasets/samplers.py:16-20]().
*   **Trainer**: The `Trainer` class manages the training loop, including gradient accumulation and checkpointing [funasr/train_utils/trainer.py:39-100]().

For details, see [Dataset Classes and Samplers](#6.3).

**Sources:** [funasr/datasets/audio_datasets/samplers.py:14-100](), [funasr/datasets/audio_datasets/espnet_samplers.py:13-105](), [funasr/datasets/audio_datasets/index_ds.py:13-145](), [funasr/train_utils/trainer.py:39-146]()

## Timestamp Generation

Timestamping in FunASR provides millisecond-level alignment for recognized text.
1.  **Sentence Timestamping**: `timestamp_sentence` and `timestamp_sentence_en` tools handle language-specific alignment [funasr/auto/auto_model.py:23-24]().
2.  **VAD Alignment**: For long audio, `_vad_segment_sentences` maps ASR chunks back to original VAD segments [funasr/auto/auto_model.py:71-104]().
3.  **CIF Mechanism**: Integrated weights are used to predict token boundaries, which are then scaled to time units.

For details, see [Timestamp Generation](#6.4).

**Sources:** [funasr/auto/auto_model.py:23-24](), [funasr/auto/auto_model.py:71-104]()

## Post-processing and Formatting

After the model generates raw text or token sequences, the pipeline applies formatting to improve readability.

### Post-processing Components
*   **Punctuation Restoration**: The `_punctuate_surface_text` function inserts predicted punctuation without altering the original ASR text [funasr/auto/auto_model.py:134-151]().
*   **Inverse Text Normalization (ITN)**: Handled via `FunTextProcessing` integration to convert spoken numbers/dates to written forms.
*   **Hotword Processing**: `apply_postprocess_hotwords_to_results` applies contextual biasing and boosts specific terms [funasr/auto/auto_model.py:32]().
*   **VAD Text Joining**: `_join_vad_texts` merges segments while handling language-specific spacing (e.g., no spaces between Chinese characters) [funasr/auto/auto_model.py:56-68]().

For details, see [Post-processing and Formatting](#6.5).

**Sources:** [funasr/auto/auto_model.py:56-68](), [funasr/auto/auto_model.py:134-187](), [funasr/auto/auto_model.py:32]()

---

# Page: Audio Loading and Preprocessing

# Audio Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/aishell/paraformer/utils/text2token.py](examples/aishell/paraformer/utils/text2token.py)
- [examples/wenetspeech/conformer/README.md](examples/wenetspeech/conformer/README.md)
- [examples/wenetspeech/conformer/conf/conformer_12e_6d_2048_512.yaml](examples/wenetspeech/conformer/conf/conformer_12e_6d_2048_512.yaml)
- [examples/wenetspeech/conformer/local/aishell_data_prep.sh](examples/wenetspeech/conformer/local/aishell_data_prep.sh)
- [examples/wenetspeech/conformer/local/download_and_untar.sh](examples/wenetspeech/conformer/local/download_and_untar.sh)
- [examples/wenetspeech/conformer/run.sh](examples/wenetspeech/conformer/run.sh)
- [funasr/auto/auto_frontend.py](funasr/auto/auto_frontend.py)
- [funasr/bin/compute_audio_cmvn.py](funasr/bin/compute_audio_cmvn.py)
- [funasr/datasets/audio_datasets/datasets.py](funasr/datasets/audio_datasets/datasets.py)
- [funasr/frontends/wav_frontend.py](funasr/frontends/wav_frontend.py)
- [funasr/models/lcbnet/model.py](funasr/models/lcbnet/model.py)
- [funasr/models/paraformer/decoder.py](funasr/models/paraformer/decoder.py)
- [funasr/models/sanm/attention.py](funasr/models/sanm/attention.py)
- [funasr/models/sanm_kws_streaming/model.py](funasr/models/sanm_kws_streaming/model.py)
- [funasr/models/scama/beam_search.py](funasr/models/scama/beam_search.py)
- [funasr/utils/load_utils.py](funasr/utils/load_utils.py)
- [tests/test_fsmn_vad_streaming_buffers.py](tests/test_fsmn_vad_streaming_buffers.py)
- [tests/test_load_audio_bytes.py](tests/test_load_audio_bytes.py)

</details>



This document describes the audio loading and processing infrastructure in FunASR. It covers how audio data is loaded from various sources (local files, URLs, bytes, Kaldi archives) and formats (WAV, PCM, MP3, etc.), and the preprocessing utilities that prepare audio data for feature extraction.

---

## Overview

FunASR's audio loading system provides a unified interface for loading audio data from diverse sources and formats. The system is designed to handle:

- Multiple audio formats (WAV, PCM, MP3, FLAC, etc.)
- Multiple input types (file paths, URLs, byte streams, Kaldi archives, or raw tensors)
- Automatic format detection and conversion
- Sample rate resampling and channel reduction
- Integration with multiple audio libraries (`torchaudio`, `ffmpeg`, `soundfile`, `kaldiio`)

The audio loading system serves as the entry point for all inference and training pipelines, converting raw audio inputs into PyTorch tensors ready for feature extraction.

---

## Audio Loading Architecture

**Diagram: Audio Loading System Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        LocalFile["Local File Path<br/>.wav, .mp3, .pcm, etc."]
        URL["HTTP/HTTPS URL"]
        Bytes["Byte Stream<br/>BytesIO"]
        KaldiArk["Kaldi Archive<br/>ark:path"]
        Numpy["NumPy Array<br/>ndarray"]
    end
    
    subgraph "Entry Point"
        LATV["load_audio_text_image_video()<br/>funasr/utils/load_utils.py:48"]
    end
    
    subgraph "Storage Layer"
        DownloadURL["download_from_url()<br/>funasr/download/file.py:15"]
    end
    
    subgraph "Format Detection & Loading"
        TorchAudio["torchaudio.load()<br/>Primary backend"]
        SoundFile["sf.read()<br/>Secondary backend"]
        FFmpeg["_load_audio_ffmpeg()<br/>load_utils.py:224"]
        KaldIO["kaldiio.load_mat()<br/>Kaldi archives"]
    end
    
    subgraph "Preprocessing"
        Resample["torchaudio.transforms.Resample<br/>Sample rate conversion"]
        ChannelReduce["torch.mean(0)<br/>Stereo to mono"]
        Normalize["Normalization<br/>Scale to float32"]
    end
    
    subgraph "Output"
        Tensor["torch.Tensor<br/>[n_samples]"]
    end
    
    LocalFile --> LATV
    URL --> DownloadURL
    Bytes --> LATV
    KaldiArk --> LATV
    Numpy --> LATV
    
    DownloadURL --> LATV
    
    LATV --> TorchAudio
    LATV --> SoundFile
    LATV --> FFmpeg
    LATV --> KaldIO
    
    TorchAudio -.->|fallback| SoundFile
    SoundFile -.->|fallback| FFmpeg
    
    TorchAudio --> Resample
    SoundFile --> Resample
    FFmpeg --> Resample
    KaldIO --> Normalize
    
    Resample --> ChannelReduce
    Normalize --> Tensor
    ChannelReduce --> Tensor
```

**Sources:** [funasr/utils/load_utils.py:48-66](), [funasr/utils/load_utils.py:124-143](), [funasr/utils/load_utils.py:160-175]()

---

## Main Loading Function

The `load_audio_text_image_video()` function serves as the universal entry point for loading data.

**Function Signature:**
```python
def load_audio_text_image_video(
    data_or_path_or_list,
    fs: int = 16000,
    audio_fs: int = 16000,
    data_type="sound",
    tokenizer=None,
    **kwargs,
)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_or_path_or_list` | str, bytes, ndarray, list | Audio source (file path, URL, bytes, or array) |
| `fs` | int | Target sample rate (default: 16000 Hz) |
| `audio_fs` | int | Original audio sample rate |
| `data_type` | str | Data type: "sound", "text", "kaldi_ark", "image", "video" |
| `tokenizer` | Tokenizer | Optional tokenizer for text data encoding |
| `kwargs` | dict | Additional options (e.g., `reduce_channels`, `cache`) |

**Sources:** [funasr/utils/load_utils.py:48-55]()

---

## Supported Input Types

**Diagram: Input Type Routing and Processing**

```mermaid
graph LR
    subgraph "Input Type Detection"
        Input["Input Data"]
        IsURL{"str starts with<br/>http:// or https://"}
        IsFileOrBytes{"str (path) or<br/>has .read()"}
        IsNumpy{"isinstance<br/>np.ndarray"}
        IsKaldi{"data_type ==<br/>'kaldi_ark'"}
        IsList{"isinstance<br/>list or tuple"}
    end
    
    Input --> IsList
    IsList -->|Yes| RecursiveLoad["Recursive call<br/>for each element"]
    IsList -->|No| IsURL
    
    IsURL -->|Yes| URLDownload["download_from_url()<br/>line 98"]
    IsURL -->|No| IsFileOrBytes
    
    IsFileOrBytes -->|Yes| BackendChain["torchaudio -> soundfile -> ffmpeg"]
    IsFileOrBytes -->|No| IsNumpy
    
    IsNumpy -->|Yes| NumpyConvert["torch.from_numpy()<br/>line 158"]
    IsNumpy -->|No| IsKaldi
    
    IsKaldi -->|Yes| KaldiLoad["kaldiio.load_mat()<br/>line 160"]
    IsKaldi -->|No| RawReturn["Return raw data"]
```

**Sources:** [funasr/utils/load_utils.py:67-185]()

### 1. URL Input (HTTP/HTTPS)
When the input is a URL string starting with `http://` or `https://`, the system automatically downloads the file to a local temporary path using `download_from_url()` before processing [funasr/utils/load_utils.py:95-98]().

### 2. Local File Path and Byte Streams
For local files and byte streams (objects with `.read()`), the system attempts to load the audio using a prioritized backend chain:
1. **torchaudio**: Primary backend [funasr/utils/load_utils.py:125]().
2. **soundfile**: Fallback if `torchaudio` fails [funasr/utils/load_utils.py:132-133]().
3. **ffmpeg**: Final fallback using `_load_audio_ffmpeg()` [funasr/utils/load_utils.py:140-143]().

- **Channel Reduction**: By default, multi-channel audio is reduced to mono by taking the mean across channels [funasr/utils/load_utils.py:126-127](), [funasr/utils/load_utils.py:135-136]().

### 3. Kaldi Archive Format
Kaldi archives (`.ark` files) are supported via `kaldiio`.
- **Normalization**: If the matrix contains `int16` or `int32` data, it is normalized by dividing by 32768 [funasr/utils/load_utils.py:166-168]().
- **Channel Selection**: For 2D matrices, the first channel is selected [funasr/utils/load_utils.py:169-170]().

### 4. NumPy Array
Raw audio sample points provided as a `np.ndarray` are converted directly to a `torch.Tensor` [funasr/utils/load_utils.py:158-159]().

---

## Resampling and Normalization
If the detected or provided `audio_fs` does not match the target `fs`, `torchaudio.transforms.Resample` is applied to the tensor before returning [funasr/utils/load_utils.py:188-190](). Additionally, `load_bytes` utility (used in tests and some runtimes) ensures PCM data is normalized to float32 in the range `[-1.0, 1.0]` [tests/test_load_audio_bytes.py:98-100]().

---

## Frontend Feature Extraction

The `WavFrontend` class handles the conversion of raw audio waveforms into log-Mel filterbank (Fbank) features. It is registered under `frontend_classes` in the FunASR registry [funasr/frontends/wav_frontend.py:89-90]().

**Key Components:**
- **CMVN**: Cepstral Mean and Variance Normalization is applied if a `cmvn_file` is provided. The `load_cmvn` function parses Kaldi-style or JSON CMVN stats [funasr/frontends/wav_frontend.py:15-43](), [funasr/frontends/wav_frontend.py:143]().
- **LFR**: Low Frame Rate (LFR) processing stacks `lfr_m` adjacent frames every `lfr_n` frames using `apply_lfr()` [funasr/frontends/wav_frontend.py:63-86](), [funasr/frontends/wav_frontend.py:183-184]().
- **Kaldi Fbank**: Uses `torchaudio.compliance.kaldi.fbank` for feature computation, supporting parameters like `dither`, `frame_length`, and `frame_shift` [funasr/frontends/wav_frontend.py:171-181]().

**Sources:** [funasr/frontends/wav_frontend.py:89-143](), [funasr/frontends/wav_frontend.py:149-196]()

---

## Model-Specific Preprocessing

Different models may require specialized frontends or preprocessing steps:
- **AutoFrontend**: A wrapper class that automates the downloading of models/configs and instantiation of the appropriate frontend based on the model configuration [funasr/auto/auto_frontend.py:30-51]().
- **Dataset Preprocessors**: During training, `AudioDataset` utilizes `preprocessor_speech` and `preprocessor_text` to perform data augmentation or text cleaning before feature extraction [funasr/datasets/audio_datasets/datasets.py:42-57]().
- **Streaming VAD**: The `FsmnVADStreaming` model uses a `Stats` buffer to manage audio chunks and ensure alignment between audio samples and VAD scores during streaming inference [funasr/models/fsmn_vad_streaming/model.py:36-42](), [tests/test_fsmn_vad_streaming_buffers.py:63-77]().

**Sources:** [funasr/auto/auto_frontend.py:30-122](), [funasr/datasets/audio_datasets/datasets.py:9-63](), [tests/test_fsmn_vad_streaming_buffers.py:123-179]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/aishell/paraformer/utils/text2token.py](examples/aishell/paraformer/utils/text2token.py)
- [examples/wenetspeech/conformer/README.md](examples/wenetspeech/conformer/README.md)
- [examples/wenetspeech/conformer/conf/conformer_12e_6d_2048_512.yaml](examples/wenetspeech/conformer/conf/conformer_12e_6d_2048_512.yaml)
- [examples/wenetspeech/conformer/local/aishell_data_prep.sh](examples/wenetspeech/conformer/local/aishell_data_prep.sh)
- [examples/wenetspeech/conformer/local/download_and_untar.sh](examples/wenetspeech/conformer/local/download_and_untar.sh)
- [examples/wenetspeech/conformer/run.sh](examples/wenetspeech/conformer/run.sh)
- [funasr/auto/auto_frontend.py](funasr/auto/auto_frontend.py)
- [funasr/bin/compute_audio_cmvn.py](funasr/bin/compute_audio_cmvn.py)
- [funasr/datasets/audio_datasets/datasets.py](funasr/datasets/audio_datasets/datasets.py)
- [funasr/frontends/wav_frontend.py](funasr/frontends/wav_frontend.py)
- [funasr/frontends/whisper_frontend.py](funasr/frontends/whisper_frontend.py)
- [funasr/models/paraformer/decoder.py](funasr/models/paraformer/decoder.py)
- [funasr/models/sanm/attention.py](funasr/models/sanm/attention.py)
- [funasr/models/sanm_kws_streaming/model.py](funasr/models/sanm_kws_streaming/model.py)
- [funasr/models/scama/beam_search.py](funasr/models/scama/beam_search.py)
- [tests/test_fsmn_vad_streaming_buffers.py](tests/test_fsmn_vad_streaming_buffers.py)

</details>



## Purpose and Scope

This page documents FunASR's feature extraction system, detailing the implementation of filter bank (Fbank) extraction, Cepstral Mean and Variance Normalization (CMVN), Low Frame Rate (LFR) processing, and frontend processing. These components transform raw audio waveforms into acoustic features ready for ASR model ingestion. The page explains data flow, key classes/functions, and how these interact within the system.

For related topics, see [Audio Loading and Preprocessing (6.1)](6.1) and [Dataset Classes and Samplers (6.3)](6.3).

---

## System Overview

FunASR's feature extraction leverages a modular **frontend** abstraction responsible for converting raw audio signals into features, typically 80-dimensional log Mel filter bank features. This includes optional LFR frame stacking and CMVN normalization.

The process flow is:

- Raw audio waveform input
- Compute Mel filter bank (Fbank) features via Kaldi-style extraction
- Perform Low Frame Rate (LFR) frame stacking and sub-sampling
- Apply CMVN normalization for mean and variance standardization
- Forward features for training or inference pipeline

```mermaid
flowchart TB
    RawAudio["Raw Audio<br/>torch.Tensor"]
    FbankComp["kaldi.fbank<br/>(Mel Filter Bank Extraction)"]
    LFR["apply_lfr<br/>(Low Frame Rate Processing)"]
    CMVN["apply_cmvn<br/>(Normalization)"]
    Features["Acoustic Features<br/>[B, T, D] tensor"]

    RawAudio --> FbankComp
    FbankComp --> LFR
    LFR --> CMVN
    CMVN --> Features
```

**Diagram: Feature Extraction Pipeline Overview**

Sources: [funasr/frontends/wav_frontend.py:91-196](), [funasr/utils/load_utils.py:18-18]()

---

## Core Components

### WavFrontend

The main feature extractor module is the class `WavFrontend` which implements Kaldi's Mel filter bank computation wrapped with LFR and CMVN.

- Located in `funasr/frontends/wav_frontend.py` at lines 91-196.
- Uses `torchaudio.compliance.kaldi.fbank` for filter bank extraction.
- Supports parameters controlling sampling rate, window type, number of Mel bins, frame length and shift in milliseconds, LFR factors `lfr_m` and `lfr_n`.
- Optional CMVN normalization with pre-computed statistics loaded from a file.

**Key Parameters:**

| Parameter               | Default | Description                       |
|------------------------|---------|---------------------------------|
| `fs`                   | 16000   | Sampling rate (Hz)               |
| `window`               | "hamming"| Window function for STFT        |
| `n_mels`               | 80      | Number of Mel filter bank bins  |
| `frame_length`         | 25      | Frame window length (ms)         |
| `frame_shift`          | 10      | Frame shift (hop-size) in ms    |
| `lfr_m`                | 1       | Number of frames stacked in LFR |
| `lfr_n`                | 1       | Frame stride in LFR              |
| `cmvn_file`            | None    | Path to CMVN statistics file    |
| `dither`               | 1.0     | Dithering noise magnitude       |
| `snip_edges`           | True    | Whether to snip edges in window |

---

**Forward Method Workflow:**

For each waveform in the batch:
1. Optional upscaling by 2^15.
2. Compute Mel filter bank features with `kaldi.fbank` using configured parameters.
3. Apply LFR if `lfr_m != 1` or `lfr_n != 1`.
4. Apply CMVN normalization if CMVN statistics are loaded.
5. Collect feature lengths.

Outputs are padded sequences of features and their lengths.

---

### LFR: Low Frame Rate Processing

The `apply_lfr` function compresses time resolution by stacking and skipping frames:

- Inputs: feature tensor `[T, D]`, stacking factor `lfr_m`, stride factor `lfr_n`.
- Pads the left end with repeated first frame (half of stacking size).
- Calculates target length after frame skipping.
- Uses `torch.as_strided` to create stacked frames efficiently.
- Pads trailing frames as needed with the last frame.
- Output shape becomes `[T_lfr, D*lfr_m]`.

Function is defined and explained in `funasr/frontends/wav_frontend.py` lines 63-86.

---

### CMVN Normalization

FunASR supports normalization of acoustic features using CMVN statistics:

- `load_cmvn` reads CMVN statistics from file (Kaldi Nnet format `.mvn`), extracting mean shifts and rescaling factors. See lines 15-43 in `wav_frontend.py`.
- `apply_cmvn` applies additive and multiplicative normalization to feature tensors. See lines 46-60 in the same file.
- Utility script `compute_audio_cmvn.py` computes these statistics over large training datasets by accumulating sums and squared sums of feature vectors, then writes an `.mvn` file with means and variances. See lines 91-134 in `funasr/bin/compute_audio_cmvn.py`.

---

## Frontend Abstraction and Registry

FunASR manages frontends through a registry `tables.frontend_classes` for pluggable frontend systems.

| Frontend Class           | Registry Keys                      | Description                                      |
|-------------------------|----------------------------------|------------------------------------------------|
| `WavFrontend`            | `wav_frontend`, `WavFrontend`    | Standard Kaldi Fbank frontend (most common).   |
| `DefaultFrontend`        | `DefaultFrontend`, `EspnetFrontend` | STFT-based frontend with dereverberation (WPE) and beamforming, from `default.py`. |
| `MultiChannelFrontend`   | `MultiChannelFrontend`            | Multi-channel audio frontend with beamforming support. |

The `AutoFrontend` class wraps frontend loading and feature extraction in inference pipelines, supporting batch processing and device transitions.

### Data Flow in `AutoFrontend`

```mermaid
flowchart LR
    input["Raw Input"]
    prepare["prepare_data_iterator()"]
    load_audio["load_audio_text_image_video()"]
    extract_fbank["extract_fbank()"]
    frontend["self.frontend.forward()"]
    to_device["To device (GPU/CPU)"]
    result["Prepared Batch for Model"]

    input --> prepare --> load_audio --> extract_fbank --> frontend --> to_device --> result
```

Sources: [funasr/auto/auto_frontend.py:30-123](), [funasr/frontends/wav_frontend.py:89-196]()

---

## Integration with Datasets and Models

### Dataset Integration

In dataset implementations like `AudioDataset` (`funasr/datasets/audio_datasets/datasets.py`), feature extraction is integrated within the `__getitem__` method via:

```python
speech, speech_lengths = extract_fbank(
    data_src, data_type=self.data_type, frontend=self.frontend, is_final=True
)
```

This call ensures the raw audio is converted into features cached in the data pipeline before batching.

### Model Integration

Models use extracted features as input and often apply augmentation and normalization layers in their forward pass.

Example from `funasr/models/scama/model.py`:

```python
# Apply SpecAugmentation during training
if self.specaug is not None and self.training:
    speech, speech_lengths = self.specaug(speech, speech_lengths)

# Global normalization layer
if self.normalize is not None:
    speech, speech_lengths = self.normalize(speech, speech_lengths)
```

For LLM-ASR integration (e.g. `LLMASRNAR`), the frontend outputs are passed through an audio encoder and adaptable modules to match the large language model input conventions.

Sources: [funasr/datasets/audio_datasets/datasets.py:103-105](), [funasr/models/scama/model.py:200-210](), [funasr/models/llm_asr_nar/model.py:120-154]()

---

## Summary of Key Functions and Classes

| Name              | Location                                | Function                                      |
|-------------------|---------------------------------------|-----------------------------------------------|
| `WavFrontend`       | `funasr/frontends/wav_frontend.py:91-196`       | Core Kaldi-style frontend class. Extracts fbank, applies LFR & CMVN.  |
| `apply_lfr`         | `funasr/frontends/wav_frontend.py:63-86`         | Implements frame stacking/stride for LFR.     |
| `load_cmvn`         | `funasr/frontends/wav_frontend.py:15-43`         | Load CMVN statistics from file.                |
| `apply_cmvn`        | `funasr/frontends/wav_frontend.py:46-60`         | Apply CMVN normalization to features.         |
| `extract_fbank`     | `funasr/utils/load_utils.py:18`                   | Interface for fbank extraction using selected frontend. |
| `compute_audio_cmvn`| `funasr/bin/compute_audio_cmvn.py:91-134`        | Script to calculate global CMVN statistics from dataset. |
| `AutoFrontend`      | `funasr/auto/auto_frontend.py:30-123`            | Wrapper for frontend feature extraction pipeline during inference. |

---

## Summary

FunASR's feature extraction pipeline is centered around a flexible frontend abstraction, primarily using `WavFrontend` which wraps Kaldi-style Mel-filter bank extraction with optional frame rate reduction (LFR) and mean-variance normalization (CMVN). This modular design supports batch processing, streaming, and integration with various downstream models including large language and end-to-end ASR architectures. The system supports feature normalization computed offline by utilities, ensuring robust acoustic normalization across datasets.

---

# Appendix: Mermaid Diagrams

## Feature Extraction Pipeline Components to Code Entities

```mermaid
graph TB
    subgraph "Raw Audio Input"
        raw_audio[Raw Audio Tensor<br/>`torch.Tensor`]
    end

    subgraph "Frontend Processing"
        wav_frontend["`WavFrontend` Class<br/>funasr/frontends/wav_frontend.py:91-196"]
        kaldi_fbank["`kaldi.fbank` Function<br/>torchaudio.compliance.kaldi"]
        lfr_func["`apply_lfr` Function<br/>funasr/frontends/wav_frontend.py:63-86"]
        cmvn_func["`apply_cmvn` & `load_cmvn` Functions<br/>funasr/frontends/wav_frontend.py:15-60"]
    end

    raw_audio --> wav_frontend
    wav_frontend --> kaldi_fbank
    kaldi_fbank --> lfr_func
    lfr_func --> cmvn_func
    cmvn_func --> features[Acoustic Feature Tensor<br/>[Batch, Time, Dimensions]]

    style wav_frontend fill:none,stroke:#333,stroke-width:2px
```

## AutoFrontend Data Flow Bridging Natural Language to Code

```mermaid
graph LR
    Input["Raw input data"] --> Prepare["`prepare_data_iterator`<br/>funasr/auto/auto_model.py"]
    Prepare --> LoadAudio["`load_audio_text_image_video`<br/>funasr/utils/load_utils.py"]
    LoadAudio --> ExtractFbank["`extract_fbank` function<br/>funasr/utils/load_utils.py:18"]
    ExtractFbank --> FrontendCall["`self.frontend.forward()`<br/>`WavFrontend` or other"]
    FrontendCall --> ToDevice["Tensor to device (GPU/CPU)"]
    ToDevice --> Output["Batch for Model Input"]

    classDef code fill:#fff,stroke:#333,stroke-width:1px;
    class Prepare,LoadAudio,ExtractFbank,FrontendCall,ToDevice code;
```

Sources: [funasr/auto/auto_frontend.py:30-123](), [funasr/frontends/wav_frontend.py:91-196](), [funasr/utils/load_utils.py:18-18]()

---

# References

- `funasr/frontends/wav_frontend.py` lines 15-196
- `funasr/bin/compute_audio_cmvn.py` lines 91-134
- `funasr/auto/auto_frontend.py` lines 30-123
- `funasr/datasets/audio_datasets/datasets.py` lines 103-105
- `funasr/models/scama/model.py` lines 200-210
- `funasr/models/llm_asr_nar/model.py` lines 120-154
- `funasr/utils/load_utils.py` line 18

---

# Page: Dataset Classes and Samplers

# Dataset Classes and Samplers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/list/train_emo.txt](data/list/train_emo.txt)
- [data/list/train_event.txt](data/list/train_event.txt)
- [data/list/train_text_language.txt](data/list/train_text_language.txt)
- [docs/images/wechat.png](docs/images/wechat.png)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2jsonl.py](funasr/datasets/audio_datasets/scp2jsonl.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/sensevoice2jsonl.py](funasr/datasets/audio_datasets/sensevoice2jsonl.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/mossformer/mossformer_encoder.py](funasr/models/mossformer/mossformer_encoder.py)
- [funasr/schedulers/lambdalr_cus.py](funasr/schedulers/lambdalr_cus.py)
- [funasr/tokenizer/abs_tokenizer.py](funasr/tokenizer/abs_tokenizer.py)
- [funasr/tokenizer/build_tokenizer.py](funasr/tokenizer/build_tokenizer.py)
- [funasr/tokenizer/phoneme_tokenizer.py](funasr/tokenizer/phoneme_tokenizer.py)
- [funasr/tokenizer/word_tokenizer.py](funasr/tokenizer/word_tokenizer.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



This document details the dataset and sampler infrastructure within FunASR, focusing on how data flows from raw manifests through various dataset wrappers and custom samplers to the model training pipeline. It covers implementation details, distributed training support, dynamic batching, and integration points with the training loop.

---

## Overview

FunASR employs a modular and extensible data processing pipeline composed of:

- **Index Dataset Classes** that read and shard JSONL manifest files.
- **Dataset Classes** that interact with audio loading, feature extraction frontends, tokenizers, and provide sample-level data.
- **Batch Samplers** that produce batches with support for dynamic token length batching and distributed training-aware sharding.

Datasets and samplers are managed through a registry system allowing flexible instantiation based on config options. This modularity enables support for multiple data formats and batching strategies easily adaptable to different model architectures and distributed training environments.

The training entrypoint script (`funasr/bin/train.py`) constructs training dataloaders by selecting registered datasets and sampler classes according to runtime parameters, feeding batches into the `Trainer` abstraction which orchestrates training on single or multiple GPUs [funasr/bin/train.py:191-195](), [funasr/train_utils/trainer.py:335-386]().

---

## Dataset System Architecture

The dataset system is layered for flexible data handling:

| Layer                | Responsibilities                                                       | Example Classes                                                  |
|----------------------|------------------------------------------------------------------------|-----------------------------------------------------------------|
| **Index Dataset**    | Load and parse JSONL manifests; handle sharding/splitting long lists; apply length-based filtering | `IndexDSJsonlRankFull` (handles full data rank without split) [funasr/datasets/audio_datasets/index_ds.py:16-163]() |
| **Dataset Layer**    | Load audio files, extract features through frontends, tokenize target text, support multi-modal data | `OpenAIDataset`(SenseVoice-style multi-modal dataset) [funasr/datasets/openai_datasets/datasets.py:10-180]() |
| **Batch Samplers**   | Create batches with fixed or dynamic sample sizes; distribute batches across multiple GPUs; support length-based sorting for efficient dynamic batching | `CustomDistributedBatchSampler`, `CustomDistributedDynamicBatchSampler`, `EspnetStyleBatchSampler` [funasr/datasets/audio_datasets/samplers.py:14-141](), [funasr/datasets/audio_datasets/espnet_samplers.py:35-185]() |

### Registration System Overview

The core dataset and sampler classes are registered with `funasr.register.tables` to enable runtime retrieval and instantiation by name. This registry-driven design decouples dataset/sampler selection from static code, supporting extensibility.

```mermaid
graph TB
    subgraph "RegistrationSystem"
        tables["funasr.register.tables"]
    end
    
    subgraph "Datasets"
        IndexDS["IndexDSJsonlRankFull<br/>(funasr/datasets/audio_datasets/index_ds.py)"]
        OpenAIDataset["OpenAIDataset<br/>(funasr/datasets/openai_datasets/datasets.py)"]
        LLMASRDataset["LLMASRDataset<br/>(funasr/datasets/audio_datasets/datasets.py)"]
    end
    
    subgraph "Samplers"
        CustomBatchSampler["CustomDistributedBatchSampler<br/>(funasr/datasets/audio_datasets/samplers.py)"]
        DynamicBatchSampler["CustomDistributedDynamicBatchSampler<br/>(funasr/datasets/audio_datasets/samplers.py)"]
        EspnetBatchSampler["EspnetStyleBatchSampler<br/>(funasr/datasets/audio_datasets/espnet_samplers.py)"]
    end
    
    tables --> IndexDS
    tables --> OpenAIDataset
    tables --> LLMASRDataset
    tables --> CustomBatchSampler
    tables --> DynamicBatchSampler
    tables --> EspnetBatchSampler
```

Sources: [funasr/datasets/audio_datasets/index_ds.py:16-163](), [funasr/datasets/openai_datasets/datasets.py:10-180](), [funasr/datasets/audio_datasets/samplers.py:14-141](), [funasr/datasets/audio_datasets/espnet_samplers.py:35-185]()

---

## Index Dataset Classes

The `IndexDSJsonlRankFull` class serves as a primary dataset index loader that reads JSONL manifest files containing metadata paths and other sample information. It supports:

- Filtering samples based on source and target length limits (`max_source_length`, `min_source_length`, etc.).
- Data splitting into multiple slices (controlled by `data_split_num` and `data_split_i`) for memory-efficient large dataset handling.
- Optional sharding across distributed ranks is governed by the `rank_split` flag (although in the current example this is disabled).
- Loading JSONL entries into memory as a list of dictionaries containing keys like `source`, `target`, `source_len`, and `target_len`.

### Example Logic Flow

```python
# Simplified snippet for loading and filtering JSONL lines
with open(path, encoding="utf-8") as fin:
    file_list = [path] if path.endswith(".jsonl") else split_into_slices(path)
    contents = []
    for f in file_list:
        with open(f.strip(), encoding="utf-8") as fjsonl:
            for line in fjsonl:
                data = json.loads(line.strip())
                if data_meets_length_constraints(data):
                    contents.append(data)
self.contents = contents
```

This in-memory dataset provides `__getitem__` returning one data dictionary per sample. It also exposes methods like `get_source_len` and `get_target_len` for samplers to query sequence lengths needed for dynamic batch construction.

Sources: [funasr/datasets/audio_datasets/index_ds.py:16-163]()

---

## Dataset Classes: Example with OpenAIDataset

The `OpenAIDataset` focuses on SenseVoice-style multi-modal datasets where audio is embedded inside target text using special tokens (`<|startofspeech|>`, `<|endofspeech|>`). It:

- Maintains an internal index dataset (`index_ds`) for JSONL entry access.
- Uses a frontend for feature extraction from audio.
- Uses a tokenizer for text serialization and decoding.
- Supports retry logic to handle failed data reads up to 100 times before raising an error.

### Audio Token Length Computation

The dataset computes the placeholder lengths of audio tokens for audio-embedded text, adjusting for model-specific downsampling:

```python
if self.audio_encoder_downsample_rate == 4:
    olens = 1 + (speech_lengths[0].item() - 3 + 2 * 1) // 2
    olens = 1 + (olens - 3 + 2 * 1) // 2
elif self.audio_encoder_downsample_rate == 1:
    olens = speech_lengths[0].item()

sub_token_len = (olens - 1) // self.audio_adaptor_downsample_rate + 1
sub_token = [0] * sub_token_len
```

This token length corresponds to padding placeholder tokens within text sequences to align audio feature inputs with text tokens during training.

Sources: [funasr/datasets/openai_datasets/datasets.py:10-180]()

---

## Batch Sampler Implementations

Custom batch samplers address distributed training and dynamic batching needs.

### Sampler Selection Factory

Based on the `batch_type` and other flags from config, one of several sampler classes is instantiated by the factory function `CustomDistributedBatchSampler_fn`. It supports:

- `batch_type == "example"`: Uses fixed-size batch sampler `CustomDistributedBatchSampler`.
- Otherwise, dynamic batching is enabled, optionally with a buffer and sorting by sample length slice size (`sort_size`).

```mermaid
graph TB
    batch_type["batch_type (example/token)"]
    sort_size["sort_size"]

    batch_type --> factory["CustomDistributedBatchSampler_fn"]
    sort_size --> factory

    factory -->|batch_type='example'| fixed_batch["CustomDistributedBatchSampler"]
    factory -->|batch_type!='example' and sort_size>0| buffer_dynamic["CustomDistributedBufferDynamicBatchSampler"]
    factory -->|batch_type!='example' and sort_size<=0| dynamic["CustomDistributedDynamicBatchSampler"]
```

Sources: [funasr/datasets/audio_datasets/samplers.py:20-47]()

---

### CustomDistributedBatchSampler (Fixed batch size)

This sampler supports distributed training by splitting the dataset into contiguous chunks for each rank:

- Uses `dist.get_rank()` and `dist.get_world_size()` to compute per-replica indices.
- Supports shuffling per epoch with a seeded random generator.
- Pads samples to ensure the dataset size is divisible by number of replicas * batch size.
- Optionally filters samples exceeding a max token length if provided.

The `__iter__` method yields batches as lists of sample indices which are then collated by the dataloader.

Sources: [funasr/datasets/audio_datasets/samplers.py:51-150]()

---

### CustomDistributedDynamicBatchSampler (Dynamic batching)

This sampler forms batches based on cumulative length of samples rather than fixed count:

- Sorts dataset indices by sample lengths within a local buffer chunk.
- Accumulates samples in a batch such that `max_len_in_batch * batch_size` does not exceed configured `batch_size` threshold.
- Supports distributed sharding by distributing batches evenly across ranks.
- Shuffles the created batches after grouping to reduce bias.

This reduces memory wasted on padding, producing efficient GPU utilization especially for varying length speech sequences.

Sources: [funasr/datasets/audio_datasets/samplers.py:288-324]()

---

### EspnetStyleBatchSampler (Length Sorting with Distributed Sharding)

Inspired by ESPnet, this sampler:

- Loads dataset indices and sorts globally by length.
- Iterates to form batches using a length metric that depends on `batch_type`:
  - For "example" type: sample length = 1.
  - For "token" type: uses a weighted sum of source and target lengths.
- Distributes batches contiguously per rank, ensuring each rank has similar batch counts.
- Supports shuffling batches after creation.

This method ensures long sequences are batched with similar length samples first, reducing padding overhead and improving efficiency.

Sources: [funasr/datasets/audio_datasets/espnet_samplers.py:41-185]()

---

## Integration with Training Pipeline

The dataset and sampler system integrates seamlessly into the FunASR training loop.

### Data Loading Flow in Training Script

1. `funasr/bin/train.py` constructs an `AutoModel` instance for the desired model and configuration [funasr/bin/train.py:88-92]().
2. Datastore class and sampler class are retrieved via registry tables [funasr/bin/train.py:191-195]().
3. The dataset and sampler are instantiated with training arguments, including distributed rank info, batch size, and shuffling preferences.
4. The dataloader yields batches to the trainer for model forward and backward passes [funasr/train_utils/trainer.py:335-387]().

### Data Splitting for Large Data

For extremely large datasets, the loader can split data into slices (`data_split_num`) to avoid memory overload:

```python
for data_split_i in range(trainer.start_data_split_i, dataloader.data_split_num):
    dataloader_tr, dataloader_val = dataloader.build_iter(
        epoch, data_split_i=data_split_i, start_step=trainer.start_step
    )
    # Training in slices to save memory
```

### Diagram: Dataset to Training Integration

```mermaid
graph TB
    subgraph "Training Script"
        TrainPy["funasr/bin/train.py\n(main)"]
        AutoModelBuild["AutoModel(**kwargs)\nLine 90"]
        TrainerInit["Trainer(...)"]
    end
    
    subgraph "DataLoader"
        DataloaderClass["tables.dataloader_classes.get()\nLine 192"]
        DataLoaderInstance["dataloader_class(**kwargs)\nLine 195"]
    end
    
    subgraph "Dataset and Sampler"
        DatasetInstance["OpenAIDataset / others"]
        SamplerInstance["CustomDistributedBatchSampler / other samplers"]
    end
    
    subgraph "Training Loop"
        TrainerLoop["Trainer.train_epoch()\nfunasr/train_utils/trainer.py:335-386"]
        ModelForward["model(**batch)"]
    end
    
    TrainPy --> AutoModelBuild
    AutoModelBuild --> DataloaderClass
    DataloaderClass --> DataLoaderInstance
    DataLoaderInstance --> DatasetInstance
    DataLoaderInstance --> SamplerInstance
    DatasetInstance --> TrainerLoop
    SamplerInstance --> TrainerLoop
    TrainerLoop --> ModelForward
```

Sources: [funasr/bin/train.py:185-203](), [funasr/train_utils/trainer.py:335-386](), [funasr/datasets/audio_datasets/index_ds.py:16-163](), [funasr/datasets/audio_datasets/samplers.py:46-150]()

---

## Key Design Patterns and Best Practices

- **Registry-Driven Architecture**: Datasets and samplers are registered with string keys allowing dynamic selection in config-driven workflows.
- **Lazy Loading and On-Demand Processing**: Feature extraction and decoding are deferred until `__getitem__` calls, optimizing memory usage.
- **Distributed Coordination**: Samplers query PyTorch Distributed API (`dist.get_rank()`, `dist.get_world_size()`) to shard data properly and avoid overlap.
- **Length-Aware Batching**: Dynamic batch samplers build batches based on seq length to minimize padding overhead and optimize GPU memory.
- **Data Splitting**: Large datasets can be processed in data splits at runtime to manage memory during training.

---

## Summary

FunASR implements a robust, flexible dataset and sampling subsystem central to its training efficiency and scalability:

- **Index datasets** manage JSONL file loading with filtering and optional sharding.
- **Dataset classes** handle audio loading, feature extraction, multimodal data, and tokenization.
- **Batch samplers** provide fixed or dynamic batching strategies, allowing length-based sorting and distributed sampling for multi-GPU training.
- The system is integrated seamlessly in the official training script, supporting large-scale datasets and distributed training.

This design enables high-performance training workflows adaptable to various ASR and multi-modal model architectures.

---

# References

- `funasr/datasets/audio_datasets/index_ds.py:16-163`  
- `funasr/datasets/openai_datasets/datasets.py:10-180`  
- `funasr/datasets/audio_datasets/samplers.py:14-141`  
- `funasr/datasets/audio_datasets/espnet_samplers.py:35-185`  
- `funasr/bin/train.py:185-203`  
- `funasr/train_utils/trainer.py:335-386`

---

# Page: Timestamp Generation

# Timestamp Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/demo.py](examples/industrial_data_pretraining/bicif_paraformer/demo.py)
- [examples/industrial_data_pretraining/bicif_paraformer/export.py](examples/industrial_data_pretraining/bicif_paraformer/export.py)
- [examples/industrial_data_pretraining/bicif_paraformer/export.sh](examples/industrial_data_pretraining/bicif_paraformer/export.sh)
- [examples/industrial_data_pretraining/contextual_paraformer/demo.py](examples/industrial_data_pretraining/contextual_paraformer/demo.py)
- [examples/industrial_data_pretraining/ct_transformer/demo.py](examples/industrial_data_pretraining/ct_transformer/demo.py)
- [examples/industrial_data_pretraining/ct_transformer/export.sh](examples/industrial_data_pretraining/ct_transformer/export.sh)
- [examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py](examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py)
- [examples/industrial_data_pretraining/monotonic_aligner/demo.py](examples/industrial_data_pretraining/monotonic_aligner/demo.py)
- [examples/industrial_data_pretraining/paraformer-zh-spk/demo.py](examples/industrial_data_pretraining/paraformer-zh-spk/demo.py)
- [examples/industrial_data_pretraining/paraformer/demo.py](examples/industrial_data_pretraining/paraformer/demo.py)
- [examples/industrial_data_pretraining/paraformer/export.py](examples/industrial_data_pretraining/paraformer/export.py)
- [examples/industrial_data_pretraining/paraformer/export.sh](examples/industrial_data_pretraining/paraformer/export.sh)
- [examples/industrial_data_pretraining/paraformer/infer.sh](examples/industrial_data_pretraining/paraformer/infer.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/demo.py](examples/industrial_data_pretraining/paraformer_streaming/demo.py)
- [examples/industrial_data_pretraining/paraformer_streaming/export.py](examples/industrial_data_pretraining/paraformer_streaming/export.py)
- [examples/industrial_data_pretraining/paraformer_streaming/export.sh](examples/industrial_data_pretraining/paraformer_streaming/export.sh)
- [examples/industrial_data_pretraining/seaco_paraformer/demo.py](examples/industrial_data_pretraining/seaco_paraformer/demo.py)
- [funasr/bin/export.py](funasr/bin/export.py)
- [funasr/bin/inference.py](funasr/bin/inference.py)
- [funasr/frontends/fused.py](funasr/frontends/fused.py)
- [funasr/models/bicif_paraformer/export_meta.py](funasr/models/bicif_paraformer/export_meta.py)
- [funasr/models/contextual_paraformer/export_meta.py](funasr/models/contextual_paraformer/export_meta.py)
- [funasr/models/fsmn_vad_streaming/export_meta.py](funasr/models/fsmn_vad_streaming/export_meta.py)
- [funasr/models/paraformer/cif_predictor.py](funasr/models/paraformer/cif_predictor.py)
- [funasr/models/paraformer/export_meta.py](funasr/models/paraformer/export_meta.py)
- [funasr/models/paraformer_streaming/export_meta.py](funasr/models/paraformer_streaming/export_meta.py)
- [funasr/models/seaco_paraformer/export_meta.py](funasr/models/seaco_paraformer/export_meta.py)
- [funasr/utils/export_utils.py](funasr/utils/export_utils.py)
- [funasr/utils/timestamp_tools.py](funasr/utils/timestamp_tools.py)
- [runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py](runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py)

</details>



## Purpose and Scope

This document describes the design and implementation of FunASR's timestamp generation system. It focuses on **CIF-based timestamp prediction** and the **alignment mechanisms** that map acoustic frames to text tokens to produce precise time boundaries for each token or segment.

Timestamp generation is a key component in Paraformer-family models and their variants, enabling accurate character-level and sentence-level alignment between audio input and recognized text output. The system also supports integration with Voice Activity Detection (VAD) and punctuation models, as well as streaming scenarios.

**Sources:** [funasr/utils/timestamp_tools.py:1-122](), [funasr/models/paraformer/cif_predictor.py:17-143](), [funasr/models/seaco_paraformer/export_meta.py:200-204]()

---

## CIF-Based Alignment Mechanism

The core of FunASR's timestamp generation is the **Continuous Integrate-and-Fire (CIF)** mechanism. CIF converts frame-level acoustic features into a sequence of token embeddings aligned in time, determining the timestamps by accumulating "weights" or fusion scores (alphas) and firing when a threshold is met.

### CIF Algorithm Overview

- **Input:** Per-frame integration weights α (alphas) representing the importance or weight of each acoustic frame.
- **Process:** Accumulate the α values over time.
- **Output:** When the accumulation reaches or exceeds a threshold (commonly 1.0), a fire event occurs, representing a token boundary.
- **Reset:** After firing, subtract the threshold from the accumulated sum and continue accumulating.

### CIF Flow Diagram

```mermaid
graph TB
    ALPHAS["Alphas (α)<br/>Frame weights from CifPredictor"]
    INTEGRATE["Integration Process<br/>`cif_wo_hidden()`"]
    THRESHOLD["Threshold Check<br/>If accumulate ≥ threshold (e.g., 1.0)"]
    FIRE["Fire Event<br/>Token boundary detected"]
    RESET["Reset Integration<br/>accumulate -= threshold"]

    ALPHAS --> INTEGRATE
    INTEGRATE --> THRESHOLD
    THRESHOLD -- Yes --> FIRE
    THRESHOLD -- No --> INTEGRATE
    FIRE --> RESET
    RESET --> INTEGRATE
```

This process converts frame-level features into token-level segments aligned with speech timings.

**Sources:** [funasr/utils/timestamp_tools.py:11-34](), [funasr/models/paraformer/cif_predictor.py:105-111]()

---

### Implementation Detail: `cif_wo_hidden()`

The function `cif_wo_hidden` implements the core accumulation logic:

- Takes input tensor `alphas` of shape (batch_size, time_steps).
- Iterates over time steps, accumulating weights per batch.
- Fires (records accumulation) when threshold is met.
- Resets accumulation by subtracting threshold when fired.
- Returns a tensor `fires` tracking the accumulation at each time step.

**Pseudocode flow:**

```mermaid
flowchart LR
    ALPHAS_IN["Input: alphas (batch_size, time)"]
    THRESHOLD_IN["Input: threshold"]

    INIT["integrate = zeros(batch_size)"]
    LOOP["For t in time axis:"]
    ADD["integrate += alphas[:, t]"]
    CHECK["fire_place = integrate >= threshold"]
    SUB["integrate = where(fire_place, integrate - threshold, integrate)"]
    COLLECT["Append integrate to fires"]

    OUTPUT["Output: fires (batch_size, time)"]

    ALPHAS_IN --> INIT
    THRESHOLD_IN --> CHECK
    INIT --> LOOP
    LOOP --> ADD
    ADD --> CHECK
    CHECK --> SUB
    SUB --> LOOP
    COLLECT --> OUTPUT
```

**Sources:** [funasr/utils/timestamp_tools.py:11-34]()

---

### `CifPredictor` Class Role

- Located in `funasr/models/paraformer/cif_predictor.py`.
- Generates frame-level weights (alphas) from encoder hidden states.
- Applies a convolution to smooth context, followed by a linear projection and sigmoid activation.
- Implements tail processing to handle sequence ends.
- Produces acoustic embeddings aligned to tokens by firing on the accumulated weights.
- Offers `gen_frame_alignments()` method to produce token-to-frame alignments used for timestamp extraction.

**Components:**

| Component               | Code Symbol                | Description                                           |
|------------------------|----------------------------|-------------------------------------------------------|
| Integration Pad         | `self.pad`                  | Pads hidden features for convolution                   |
| Convolution             | `self.cif_conv1d`           | Depthwise convolution over context frames             |
| Linear Layer            | `self.cif_output`           | Projects features to scalar weights                    |
| Activation              | `torch.sigmoid`             | Outputs between 0 and 1 for firing weight prediction  |
| Smoothing & Noise       | `self.smooth_factor`        | Factor to smooth outputs                               |
| Tail Processing         | `tail_process_fn()`         | Handles tail weight adjustments                        |
| Forward Pass            | `forward()`                 | Produces alphas, token number, acoustic embeddings    |
| Alignment Generation    | `gen_frame_alignments()`    | Converts alphas to frame-wise alignment                |

**Sources:** [funasr/models/paraformer/cif_predictor.py:17-143]()

---

## Timestamp Prediction Process: `ts_prediction_lfr6_standard`

This function converts CIF outputs (upsampled alphas and peaks) into readable timestamps with start and end times per token:

- Inputs:
  - `us_alphas`: Upsampled alpha weights after CIF.
  - `us_peaks`: Peak positions indicating firing events.
  - `char_list`: List of recognized tokens or characters.
  - `vad_offset`: Offset added for VAD integration.
  - Various parameters for tuning timestamp generation.

- Process:
  - Detect "fire" positions (token boundaries) from peaks.
  - Apply forced time shifts to adjust timing.
  - Normalize weights if detected peak count mismatches expected tokens.
  - Assign silence tokens `<sil>` at start/end if needed.
  - Handle tokens that exceed max duration by splitting and adding silences.
  - Adjust timings by VAD offset if provided.
  - Format output strings and list of [start_ms, end_ms] pairs.

### Flowchart of `ts_prediction_lfr6_standard`

```mermaid
flowchart TB
    INPUTS["Inputs: us_alphas, us_peaks, char_list, vad_offset, etc."]
    PEAKS_DET["Detect fire places from peaks (≥ threshold)"]
    TIME_SHIFT["Apply force_time_shift offset"]
    NORM_CHECK["If peak count mismatch with tokens:<br/>Normalize alphas & re-run CIF"]
    SIL_DETECT["Detect silences at start/end (threshold=5)"]
    TOKEN_DUR["Check token durations; split long tokens (max=12)"]
    VAD_ADJ["Adjust timestamps by vad_offset if provided"]
    FORMAT_OUT["Format outputs:<br/>Result text string + list of timestamps"]

    INPUTS --> PEAKS_DET --> TIME_SHIFT --> NORM_CHECK --> SIL_DETECT --> TOKEN_DUR --> VAD_ADJ --> FORMAT_OUT
```

### Timing Constants

| Parameter            | Value / Description                                   |
|----------------------|------------------------------------------------------|
| `TIME_RATE`          | Calculated as `10.0 * 6 / 1000 / upsample_rate` to convert frame indices to seconds |
| `force_time_shift`   | Typically -1.5 to align firing time near token center |
| `MAX_TOKEN_DURATION` | 12 (upsampled frames) max duration per token before splitting |

**Sources:** [funasr/utils/timestamp_tools.py:37-122]()

---

## Sentence-Level Timestamp Generation

To provide segmented text with sentence-level timestamps, punctuation predictions are fused with character-level timestamps.

### `timestamp_sentence()` Function Logic

- Inputs:
  - `punc_id_list`: List of punctuation IDs (e.g., 1=none, 2=comma, 3=period, 4=question mark).
  - `timestamp_postprocessed`: List of per-character timestamps as `[start_ms, end_ms]`.
  - `text_postprocessed`: Recognized text tokens, space-separated.
  - `return_raw_text`: Option to include raw text in output.

- Operation:
  - Use `zip_longest` to synchronize punctuation, timestamps, and text tokens.
  - Aggregate tokens into sentences until a punctuation is detected.
  - Assign sentence start and end times based on token timestamps.
  - Generates a list of sentence dictionaries with keys: `text`, `start`, `end`, `timestamp`, and optionally `raw_text`.

### Sentence Timestamp Generation Diagram

```mermaid
flowchart LR
    PUNCS["Punctuation IDs"]
    TS["Character Timestamps"]
    TEXTS["Recognized Tokens"]

    ZIP["Synchronize inputs using zip_longest"]
    SENTENCE_ACC["Accumulate tokens until punctuation detected"]
    SENTENCE_FINAL["Finalize sentence with text and time bounds"]
    OUTPUT["Output list of sentence dicts"]

    PUNCS --> ZIP
    TS --> ZIP
    TEXTS --> ZIP
    ZIP --> SENTENCE_ACC --> SENTENCE_FINAL --> OUTPUT
```

**Sources:** [funasr/utils/timestamp_tools.py:125-230]()

---

## Integration with VAD and Streaming

### VAD-based Timestamp Offsets

- FunASR's ASR pipeline may use an external VAD to segment audio.
- Each segment timestamp is relative to that snippet.
- Final global timestamps are corrected by adding `vad_offset` (in milliseconds) to start and end times.
- Implemented in timestamp post-processing by adding `vad_offset / 1000.0` seconds to each timestamp.

```
for i in range(len(timestamp_list)):
    timestamp_list[i][0] += vad_offset / 1000.0
    timestamp_list[i][1] += vad_offset / 1000.0
```

**Sources:** [funasr/utils/timestamp_tools.py:106-109]()

### Streaming Timestamp Generation

- Models like `ParaformerStreaming` support chunk-wise audio input.
- The CIF accumulator state and weights persist across chunks by using a `cache`.
- This streaming cache maintains continuity so token boundaries don't break between chunks.
- Timestamp prediction then operates on accumulated alphas and peaks per chunk, concatenating outputs.

**Sources:** [funasr/auto/auto_model.py:191-193](), [funasr/models/paraformer_streaming/model.py:165-180]() (code not included here but referenced.)

---

## Export and Deployment Considerations

- Timestamp generation logic is preserved in model export formats like ONNX and TorchScript.
- The predictor export classes implement methods such as `get_upsample_timestmap` to expose timestamp generation during inference.
- Export utilities carefully handle the predictor modules to ensure fidelity of timestamp predictions after export.
- Quantization excludes nodes related to bias embedding to avoid timing inaccuracies.

**High-Level Export Flow for Timestamps**

```mermaid
flowchart TD
    MODEL_EXPORT["Model Export"]
    PRED_EXPORT["PredictorExport with get_upsample_timestmap()"]
    INFERENCE["Inference (TorchScript/ONNX)"]
    TIMESTAMP_PRED["Timestamp prediction during inference"]
    OUTPUT["Output with timestamps"]
    
    MODEL_EXPORT --> PRED_EXPORT --> INFERENCE --> TIMESTAMP_PRED --> OUTPUT
```

**Sources:** [funasr/models/seaco_paraformer/export_meta.py:200-204](), [funasr/utils/export_utils.py:112-136]()

---

## Summary Table: Key Code Entities for Timestamp Generation

| Natural Language Component  | Code Entity / Class              | File Path                          | Description                                      |
|-----------------------------|---------------------------------|-----------------------------------|-------------------------------------------------|
| CIF Accumulation            | `cif_wo_hidden()`                | `funasr/utils/timestamp_tools.py` | Core accumulation and firing logic               |
| Timestamp Prediction Utility| `ts_prediction_lfr6_standard()` | `funasr/utils/timestamp_tools.py` | Converts CIF alphas and peaks to time intervals  |
| CIF Predictor Module         | `CifPredictor` class             | `funasr/models/paraformer/cif_predictor.py` | Generates alphas, acoustic embeddings, alignments |
| Sentence Timestamp Generator | `timestamp_sentence()`          | `funasr/utils/timestamp_tools.py` | Splits recognized text into sentences with timestamps |
| Export Predictor             | `PredictorExport`                | `funasr/models/seaco_paraformer/export_meta.py`| Export-enabled CIF predictor supporting timestamps|

---

## Diagram: From Natural Language Timestamp to Code Entity Mapping

```mermaid
graph LR
    subgraph Natural_Language_Space
        CIF["Continuous Integrate-and-Fire (CIF)"]
        Timestamp_Prediction["Timestamp Prediction Utility"]
        Sentence_Timestamp["Sentence-level Timestamp Aggregation"]
        Streaming_Integration["Streaming & VAD Integration"]
    end

    subgraph Code_Entity_Space
        CIF_wo_hidden["Function: cif_wo_hidden (funasr/utils/timestamp_tools.py)"]
        ts_pred_fn["Function: ts_prediction_lfr6_standard (funasr/utils/timestamp_tools.py)"]
        CIF_Predictor["Class: CifPredictor (funasr/models/paraformer/cif_predictor.py)"]
        timestamp_sentence_fn["Function: timestamp_sentence (funasr/utils/timestamp_tools.py)"]
        export_predictor["Class: PredictorExport (funasr/models/seaco_paraformer/export_meta.py)"]
    end

    CIF --> CIF_wo_hidden
    Timestamp_Prediction --> ts_pred_fn
    CIF --> CIF_Predictor
    Sentence_Timestamp --> timestamp_sentence_fn
    Streaming_Integration --> CIF_Predictor
    Streaming_Integration --> export_predictor
```

---

## Diagram: Data Flow in Timestamp Generation Pipeline

```mermaid
flowchart TD
    Audio_Features["Acoustic Features (encoder output)"]
    CifPredictor_Module["CifPredictor Module"]
    Alphas["Frame-level alphas"]
    Fires["Fire positions (token boundaries)"]
    Upsample["Upsample alphas and peaks"]
    Timestamp_Prediction["Timestamp Prediction Utility (`ts_prediction_lfr6_standard`)"]
    Raw_Timestamps["Character-level timestamps"]
    Punctuation_Model["Punctuation Model (e.g., CT-Transformer)"]
    Sentence_Timestamps["Sentence-level timestamps"]
    VAD_Module["VAD Module (optional)"]
    Offset_Adjust["Timestamp Offset Adjustment with VAD"]
    Streaming_Cache["Streaming Cache (for chunk continuity)"]

    Audio_Features --> CifPredictor_Module
    CifPredictor_Module --> Alphas
    Alphas --> Fires
    Fires --> Upsample
    Upsample --> Timestamp_Prediction
    Timestamp_Prediction --> Raw_Timestamps
    Raw_Timestamps --> VAD_Module
    VAD_Module --> Offset_Adjust
    Offset_Adjust --> Sentence_Timestamps
    Raw_Timestamps --> Punctuation_Model
    Punctuation_Model --> Sentence_Timestamps
    Streaming_Cache -.-> CifPredictor_Module
    Streaming_Cache -.-> Alphas
```

---

# References

- `funasr/utils/timestamp_tools.py` [1-122]()
- `funasr/models/paraformer/cif_predictor.py` [17-143]()
- `funasr/models/seaco_paraformer/export_meta.py` [200-204]()
- `funasr/utils/export_utils.py` [112-136]()

---

This page is a leaf in section 6.4 of the FunASR wiki and provides a detailed technical overview of the timestamp generation system implemented in FunASR.

---

# Page: Post-processing and Formatting

# Post-processing and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/demo.py](examples/industrial_data_pretraining/bicif_paraformer/demo.py)
- [examples/industrial_data_pretraining/contextual_paraformer/demo.py](examples/industrial_data_pretraining/contextual_paraformer/demo.py)
- [examples/industrial_data_pretraining/ct_transformer/demo.py](examples/industrial_data_pretraining/ct_transformer/demo.py)
- [examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py](examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py)
- [examples/industrial_data_pretraining/monotonic_aligner/demo.py](examples/industrial_data_pretraining/monotonic_aligner/demo.py)
- [examples/industrial_data_pretraining/paraformer-zh-spk/demo.py](examples/industrial_data_pretraining/paraformer-zh-spk/demo.py)
- [examples/industrial_data_pretraining/paraformer/demo.py](examples/industrial_data_pretraining/paraformer/demo.py)
- [examples/industrial_data_pretraining/paraformer/infer.sh](examples/industrial_data_pretraining/paraformer/infer.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/demo.py](examples/industrial_data_pretraining/paraformer_streaming/demo.py)
- [examples/industrial_data_pretraining/seaco_paraformer/demo.py](examples/industrial_data_pretraining/seaco_paraformer/demo.py)
- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/bin/inference.py](funasr/bin/inference.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)
- [funasr/utils/speaker_utils.py](funasr/utils/speaker_utils.py)
- [funasr/utils/timestamp_tools.py](funasr/utils/timestamp_tools.py)

</details>



## Purpose and Scope

This page documents FunASR's text post-processing and output formatting utilities that transform raw model outputs into human-readable transcriptions. These utilities handle character normalization, timestamp integration, punctuation-based sentence segmentation, abbreviation processing, and rich transcription formatting such as emotion and event tagging.

For details on timestamp generation from model outputs, refer to [6.4 Timestamp Generation](). For punctuation model inference description, see [5.4 VAD and Punctuation Models]().

---

## Post-processing Pipeline Overview

The post-processing system converts raw ASR outputs into formatted, human-readable text via multiple processing stages involving character detection, abbreviation handling, timestamp alignment, punctuation-based sentence segmentation, and rich output formatting including emotion and event annotations.

### Data Flow: From Natural Language Space to Code Entity Space

```mermaid
flowchart TB
    subgraph "Model Outputs (Natural Language Space)"
        RAW_TEXT["Raw Token Sequence<br/>char_list"]
        RAW_TS["Raw Timestamps<br/>us_alphas, us_peaks"]
        PUNC_IDS["Punctuation IDs<br/>punc_id_list"]
    end
    
    subgraph "Core Post-processing (Code Entity Space)"
        CHAR_DETECT["Character Type Detection<br/>isAllChinese(), isAllAlpha()"]
        SENT_POST["sentence_postprocess()<br/>funasr/utils/postprocess_utils.py"]
        ABBR_PROC["abbr_dispose()<br/>Abbreviation Handling"]
        TS_PRED["ts_prediction_lfr6_standard()<br/>funasr/utils/timestamp_tools.py"]
    end
    
    subgraph "Timestamp Integration"
        TS_SENT_ZH["timestamp_sentence()<br/>Chinese Text Sentence Segmenter"]
        TS_SENT_EN["timestamp_sentence_en()<br/>English Text Sentence Segmenter"]
        SENT_SEG["Sentence Segmentation<br/>Based on Punctuation"]
    end
    
    subgraph "Rich Formatting"
        EMO_MAP["Emotion Mapping<br/>emo_dict"]
        EVENT_MAP["Event Mapping<br/>event_dict"]
        EMOJI_MAP["Emoji Mapping<br/>emoji_dict"]
        FORMAT_V2["format_str_v2()<br/>Symbol Replacement"]
        RICH_POST["rich_transcription_postprocess()<br/>Multi-modal Output"]
    end
    
    subgraph "Final Output"
        TEXT_OUT["Formatted Text<br/>With Punctuation"]
        TS_OUT["Timestamp List<br/>[[start, end], ...]"]
        SENT_OUT["Sentence List<br/>[{text, start, end, timestamp}, ...]"]
        RICH_OUT["Rich Transcription<br/>Text + Emojis + Metadata"]
    end
    
    RAW_TEXT --> CHAR_DETECT
    CHAR_DETECT --> SENT_POST
    RAW_TEXT --> SENT_POST
    RAW_TS --> SENT_POST
    SENT_POST --> ABBR_PROC
    
    RAW_TS --> TS_PRED
    RAW_TEXT --> TS_PRED
    TS_PRED --> TS_OUT
    
    PUNC_IDS --> SENT_SEG
    TS_OUT --> TS_SENT_ZH
    TS_OUT --> TS_SENT_EN
    TEXT_OUT --> TS_SENT_ZH
    TEXT_OUT --> TS_SENT_EN
    PUNC_IDS --> TS_SENT_ZH
    PUNC_IDS --> TS_SENT_EN
    TS_SENT_ZH --> SENT_OUT
    TS_SENT_EN --> SENT_OUT
    
    RAW_TEXT --> EMO_MAP
    RAW_TEXT --> EVENT_MAP
    EMO_MAP --> FORMAT_V2
    EVENT_MAP --> FORMAT_V2
    EMOJI_MAP --> FORMAT_V2
    FORMAT_V2 --> RICH_POST
    RICH_POST --> RICH_OUT
    
    ABBR_PROC --> TEXT_OUT
```

**Sources:** [funasr/utils/postprocess_utils.py:1-425](), [funasr/utils/timestamp_tools.py:1-278]()

---

## Text Post-processing

### Character Type Detection and Handling

Post-processing first detects the character types of the raw token list to determine the appropriate formatting approach. Three types are considered:

- **All Chinese characters:** Unicode range \u4e00 to \u9fff, digits and '@' also treated as Chinese.
- **All Alphabetic (English) characters:** Pure alphabetic tokens (letters and apostrophes), excluding Chinese characters.
- **Mixed characters**: Combination of Chinese and alphabetic tokens.

| Function           | Description                               | Details                                      |
|--------------------|-------------------------------------------|----------------------------------------------|
| `isChinese(ch)`     | Detect if a character is Chinese          | Chinese unicode range or digits or '@' symbol |
| `isAllChinese(word)`| Check if all tokens are Chinese            | Ignores special tokens like `<s>`, `<unk>`    |
| `isAllAlpha(word)`  | Check if all tokens are alphabetic English| Disallows Chinese alphabets and includes "'"   |

**Character Detection Flow**
```mermaid
flowchart TD
    INPUT["Token List<br/>words"]
    FILTER["Filter Special Tokens<br/>&lt;s&gt;, &lt;/s&gt;, &lt;unk&gt;, &lt;OOV&gt;"]
    
    CHECK_CN["isAllChinese()?"]
    CHECK_ALPHA["isAllAlpha()?"]
    
    PROC_CN["Chinese Processing<br/>Remove spaces<br/>Direct char output"]
    PROC_ALPHA["Alphabetic Processing<br/>Handle @@ markers<br/>Add spaces between words"]
    PROC_MIX["Mixed Processing<br/>Context-aware spacing<br/>Mixed character handling"]
    
    INPUT --> FILTER
    FILTER --> CHECK_CN
    CHECK_CN -->|Yes| PROC_CN
    CHECK_CN -->|No| CHECK_ALPHA
    CHECK_ALPHA -->|Yes| PROC_ALPHA
    CHECK_ALPHA -->|No| PROC_MIX
    
    PROC_CN --> OUTPUT["Formatted Text"]
    PROC_ALPHA --> OUTPUT
    PROC_MIX --> OUTPUT
```

**Sources:** [funasr/utils/postprocess_utils.py:8-67]()

---

### Sentence Post-processing Function

The main function for sentence-level text post-processing is `sentence_postprocess(words, time_stamp=None)` implemented in [funasr/utils/postprocess_utils.py:165-252](). It performs character-type detection, spacing correction, subword merging, and timestamp alignment.

**Strategies by character type:**

| Text Type    | Processing Method                                            | Notes                                                |
|--------------|--------------------------------------------------------------|------------------------------------------------------|
| All Chinese  | Remove spaces between characters, direct concatenation       | Retain timestamps directly if given                  |
| All Alphabetic | Handle "@@" subword markers to merge subword tokens          | Insert spaces between words, preserve timing         |
| Mixed        | Context-aware spacing based on character category transitions | Alphabets preceded by space, Chinese characters glued |

**All-Chinese Processing Highlights:**

- Strips spaces, retains sequence order.
- Returns identical timestamp lists if available.

**All-Alphabetic Processing Highlights:**

- Subword tokens end with "@@" to denote continuation, concatenated to form full words.
- Spaces inserted between finished words.
- Timestamp ranges merged for subword tokens.

**Mixed Characters Processing Highlights:**

- Tracks if previous token was alphabetic to decide on inserting spaces.
- Chinese tokens appended without leading spaces.
- Ensures natural mixed-language spacing.

**Sources:** [funasr/utils/postprocess_utils.py:165-252]()

---

### Abbreviation Processing

The `abbr_dispose(words, time_stamp=None)` function identifies abbreviation sequences and merges them into uppercase words. It also adjusts timestamps accordingly.

**Abbreviation Detection Logic:**

```mermaid
flowchart LR
    SINGLE["Single Letter<br/>isalpha()"]
    SPACE1["Space"]
    SINGLE2["Single Letter"]
    SPACE2["Space"]
    SINGLE3["Single Letter"]
    
    ABBR_START["Mark as Abbreviation Start"]
    CONTINUE["Continue Scanning for More Letters"]
    ABBR_END["Mark as Abbreviation End"]
    
    SINGLE --> SPACE1
    SPACE1 --> SINGLE2
    SINGLE2 --> ABBR_START
    ABBR_START --> SPACE2
    SPACE2 --> SINGLE3
    SINGLE3 --> CONTINUE
    CONTINUE --> ABBR_END
```

**Details:**

- Detects a pattern of alternating single alphabetic letters and spaces, e.g., "A B C".
- All letters are uppercased and merged to "ABC".
- Timestamps for abbreviation tokens are merged into a single timestamp.
- Returns corrected word list and timestamp list (if provided).

**Sources:** [funasr/utils/postprocess_utils.py:71-162]()

---

## Timestamp Integration

### CIF-based Timestamp Prediction

The function `ts_prediction_lfr6_standard(us_alphas, us_peaks, char_list, ...)` generates decoded token timestamps from CIF outputs, implemented in [funasr/utils/timestamp_tools.py:37-122]().

**Important Parameters:**

| Parameter           | Default Value       | Description                                                                     |
|---------------------|---------------------|---------------------------------------------------------------------------------|
| START_END_THRESHOLD  | 5 frames            | Minimum silence frame count to define start/end silence segments               |
| MAX_TOKEN_DURATION   | 12 frames           | Max token duration before splitting token durations with inserted <sil> marker  |
| TIME_RATE           | `10.0 * 6 / 1000 / upsample_rate` | Time frame to second conversion factor                                   |
| force_time_shift     | -1.5 frames         | Time offset adjustment for aligning fire timings                               |

**Fire Place Correction:**

- If detected peaks count differs from expected tokens + 1, peaks are recomputed using a helper `cif_wo_hidden()`.
- Ensures alignment between timestamps and tokens.

**Outputs:**

- Text string with tokens and their start/end timestamps.
- List of individual token timestamps formatted as `[start_ms, end_ms]`.

**Sources:** [funasr/utils/timestamp_tools.py:11-122]()

---

### Sentence Segmentation with Timestamps

FunASR provides two functions for splitting transcriptions into sentences using punctuation with timestamp alignment.

#### Chinese Sentence Segmentation

- Implemented in `timestamp_sentence(punc_id_list, timestamp_postprocessed, text_postprocessed, ...)` at [funasr/utils/timestamp_tools.py:125-191]().
- Uses Chinese punctuation marks: `["，", "。", "？", "、"]` (punctuation IDs 2, 3, 4, 5).
- Returns a list of sentence dictionaries with keys:
  - `"text"`: full sentence text including punctuation
  - `"start"`, `"end"`: start and end timestamps in ms
  - `"timestamp"`: list of per-token timestamps in ms

#### English Sentence Segmentation

- Implemented in `timestamp_sentence_en(...)` at [funasr/utils/timestamp_tools.py:193-278]().
- Uses English punctuation: `",", ".", "?", "、"` mapped accordingly.
- Inserts spaces before alphabetic tokens.
- Strips leading spaces in final sentence text.
- Tracks sentence start using `is_sentence_start` flag.
- Outputs list of sentence dictionaries similar to Chinese version.

**Sources:** [funasr/utils/timestamp_tools.py:125-278]()

---

## Rich Transcription Formatting

FunASR supports enhanced transcription outputs enriched with emotion, event, and language annotations. This functionality is primarily used in the SenseVoice system.

### Emotion and Event Dictionaries

- Mappings from special tags to emojis enable intuitive display:
  - Emotions: `<|HAPPY|> → 😊`, `<|SAD|> → 😔`, `<|ANGER|>`, `<|FEAR|>`, `<|NEUTRAL|>`
  - Events: `<|BGM|> → 🎼`, `<|Applause|> → 👏`, `<|Laughter|> → 😀`
  
These dictionaries are defined near lines [306-334] in `funasr/utils/postprocess_utils.py`.

### Rich Transcription Post-processing

The function `rich_transcription_postprocess(text: str)` at [funasr/utils/postprocess_utils.py:399-425]() transforms transcripts to:

- Replace language-specific tags with a generic `<|lang|>` token.
- Detect dominant emotion in segments to represent sentiment.
- Deduplicate consecutive identical event emojis.
- Return a cleaned, emoji-enriched, and semantically richer transcription.

**Sources:** [funasr/utils/postprocess_utils.py:306-425]()

---

## ITN (Inverse Text Normalization)

FunASR integrates Inverse Text Normalization (ITN) through the `fun_text_processing` library (FunTextProcessing). The pipeline applies ITN to convert spoken forms in transcriptions (e.g., numbers, dates, measurements) into normalized written text.

### Usage in Inference

- Triggered by the `use_itn` boolean flag in the `generate()` function calls.
- Applied in SenseVoice and Paraformer demos to improve output readability.
- Example usage is shown in SenseVoice demo code, lines [6-113] in `examples/industrial_data_pretraining/sense_voice/demo.py` where `use_itn=True`.

**Sources:** [examples/industrial_data_pretraining/sense_voice/demo.py:1-114]()

---

# Summary Diagram: From Raw Model Outputs to Formatted and Rich Text Output

```mermaid
flowchart LR
    RAW_OUTPUT["Raw Model Output (Tokens + Timestamps + Punctuation)"]
    POST_PROC["Post-processing<br/>sentence_postprocess(), abbr_dispose()"]
    TIMESTAMP_PRED["Timestamp Prediction<br/>ts_prediction_lfr6_standard()"]
    SENT_SEG["Sentence Segmentation<br/>timestamp_sentence(), timestamp_sentence_en()"]
    RICH_FORMAT["Rich Formatting<br/>rich_transcription_postprocess()"]
    ITN_PROC["Inverse Text Normalization<br/>FunTextProcessing (use_itn)"]
    FINAL_OUT["Final Output<br/>Formatted Text + Timestamps + Emotions + Events"]
    
    RAW_OUTPUT --> POST_PROC
    RAW_OUTPUT --> TIMESTAMP_PRED
    TIMESTAMP_PRED --> SENT_SEG
    POST_PROC --> ITN_PROC
    SENT_SEG --> ITN_PROC
    ITN_PROC --> RICH_FORMAT
    RICH_FORMAT --> FINAL_OUT
```

---

This completes the detailed documentation of FunASR's post-processing and formatting utilities, outlining the text processing strategies, timestamp integration methods, and formatting enhancements including punctuation insertion and ITN functionality.

# Sources

- funasr/utils/postprocess_utils.py:1-425
- funasr/utils/timestamp_tools.py:1-278
- examples/industrial_data_pretraining/sense_voice/demo.py:1-114

---

# Page: Model Export and Optimization

# Model Export and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/export.py](examples/industrial_data_pretraining/bicif_paraformer/export.py)
- [examples/industrial_data_pretraining/bicif_paraformer/export.sh](examples/industrial_data_pretraining/bicif_paraformer/export.sh)
- [examples/industrial_data_pretraining/ct_transformer/export.sh](examples/industrial_data_pretraining/ct_transformer/export.sh)
- [examples/industrial_data_pretraining/paraformer/export.py](examples/industrial_data_pretraining/paraformer/export.py)
- [examples/industrial_data_pretraining/paraformer/export.sh](examples/industrial_data_pretraining/paraformer/export.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/export.py](examples/industrial_data_pretraining/paraformer_streaming/export.py)
- [examples/industrial_data_pretraining/paraformer_streaming/export.sh](examples/industrial_data_pretraining/paraformer_streaming/export.sh)
- [funasr/bin/export.py](funasr/bin/export.py)
- [funasr/frontends/fused.py](funasr/frontends/fused.py)
- [funasr/models/bicif_paraformer/export_meta.py](funasr/models/bicif_paraformer/export_meta.py)
- [funasr/models/contextual_paraformer/export_meta.py](funasr/models/contextual_paraformer/export_meta.py)
- [funasr/models/fsmn_vad_streaming/export_meta.py](funasr/models/fsmn_vad_streaming/export_meta.py)
- [funasr/models/paraformer/cif_predictor.py](funasr/models/paraformer/cif_predictor.py)
- [funasr/models/paraformer/export_meta.py](funasr/models/paraformer/export_meta.py)
- [funasr/models/paraformer_streaming/export_meta.py](funasr/models/paraformer_streaming/export_meta.py)
- [funasr/models/seaco_paraformer/export_meta.py](funasr/models/seaco_paraformer/export_meta.py)
- [funasr/utils/export_utils.py](funasr/utils/export_utils.py)
- [runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py](runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py)

</details>



This page provides a high-level overview of the FunASR model export and optimization framework designed to transform trained ASR models into production-ready formats. It guides users through the main concepts of model export, format options, and optimization strategies while linking to detailed child pages for in-depth instructions.

## Purpose and Scope

FunASR's export system enables the conversion of PyTorch ASR models into efficient runtime formats tailored for deployment. The process focuses on:

- Translating model architectures into interoperable formats such as ONNX, TorchScript, and BladeDisc.
- Applying quantization and precision optimizations like INT8 and FP16 to improve inference speed and reduce model size.
- Supporting encoder-decoder style models with customized export behaviors.
- Offering GPU-specific and CPU-specific optimizations.
- Handling dynamic input shapes and associated export metadata.

This page serves as a navigation hub to the export and optimization child pages:

- For details on format conversions including ONNX and TorchScript export, visit **Export System (ONNX/TorchScript)** (#7.1).
- For model quantization techniques and optimization strategies, refer to **Quantization and Optimization** (#7.2).

## Export System Architecture

The export system centers around a main export dispatcher function that delegates to format-specific exporters. Models register or provide custom export configurations via `export_meta.py` helper modules, which define how to prepare models for conversion, how to generate dummy inputs for tracing, and how to specify input/output metadata.

Key components involved include:

- `export_utils.export()`: Main dispatch function that invokes exporters based on user parameters.
- Format exporter functions like `_onnx`, `_torchscripts`, `_bladedisc_opt_for_encdec`.
- Model-specific export rebuild functions such as `export_rebuild_model()` that inject export-related methods into model classes.
- Quantization utilities integrated with ONNXRuntime quantization.

### High-Level Export Flow and Code Entities

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["funasr.bin.export<br/>main_hydra()"]
        PythonAPI["AutoModel.export()<br/>Python API"]
    end
    
    subgraph "Core Export System [funasr/utils/export_utils.py]"
        ExportFunc["export() dispatcher<br/>Line 10-63"]
        ONNX["_onnx() ONNX Export<br/>Line 66-137"]
        TorchScript["_torchscripts() TorchScript Export<br/>Line 139-163"]
        BladeDisc["_bladedisc_opt_for_encdec() BladeDisc Opt<br/>Line 165-188"]
        ONNXFP16["_onnx_opt_for_encdec() ONNX FP16<br/>Line 60-61"]
    end
    
    subgraph "Model Export Metadata and Helpers"
        ParaformerMeta["export_rebuild_model() in<br/>paraformer/export_meta.py"]
        StreamingMeta["export_rebuild_model() in<br/>paraformer_streaming/export_meta.py"]
        ContextualEmbedder["ContextualEmbedderExport<br/>seaco_paraformer/export_meta.py"]
        BiCIFMeta["export_rebuild_model() in<br/>bicif_paraformer/export_meta.py"]
    end
    
    subgraph "Quantization & Performance"
        ONNXQuant["quantize_dynamic() ONNX INT8<br/>Line 128"]
        BladeOpt["torch_blade.optimize()<br/>Line 183"]
    end
    
    CLI --> PythonAPI
    PythonAPI --> ExportFunc
    ExportFunc --> ONNX
    ExportFunc --> TorchScript
    ExportFunc --> BladeDisc
    ExportFunc --> ONNXFP16

    ONNX --> ONNXQuant
    BladeDisc --> BladeOpt

    ParaformerMeta --> ExportFunc
    StreamingMeta --> ExportFunc
    ContextualEmbedder --> ExportFunc
    BiCIFMeta --> ExportFunc
```

**Sources:** [funasr/utils/export_utils.py:10-63](), [funasr/bin/export.py:9-48](), [funasr/models/paraformer/export_meta.py:11-41](), [funasr/models/paraformer_streaming/export_meta.py:11-57](), [funasr/models/seaco_paraformer/export_meta.py:11-40](), [funasr/models/bicif_paraformer/export_meta.py:12-41]()

## Supported Export Formats

| Format       | Runtime           | Precision | GPU Support | Typical Use Case                         |
|--------------|-------------------|-----------|-------------|----------------------------------------|
| ONNX         | ONNXRuntime       | FP32/INT8 | CPU/GPU     | Cross-platform inference with ONNXRuntime |
| TorchScript  | LibTorch          | FP32      | CPU/GPU     | PyTorch-native, portable across platforms |
| BladeDisc    | LibTorch + BladeDISC | FP16   | GPU only    | High-performance GPU execution with TorchBlade compiler |
| ONNX FP16    | ONNXRuntime       | FP16      | GPU only    | Memory and latency-optimized GPU inference |

Format selection is handled in `export_utils.export()`:

- ONNX export calls `_onnx()`, optionally followed by dynamic quantization if enabled.
- TorchScript export traces the model for PyTorch runtime compatibility.
- BladeDisc export optimizes encoder-decoder models with FP16 using TorchBlade.
- ONNX FP16 export optimizes ONNX models for FP16 precision on GPU.

**Sources:** [funasr/utils/export_utils.py:31-61]()

## Export Process Flow

The general export workflow is:

1. Model instance calls `export()` method.
2. The core exporter utility rebuilds the model with export-compatible methods using the appropriate `export_meta.py` logic for the model type.
3. Dummy inputs and metadata for inputs/outputs/dynamic axes are obtained via injected methods.
4. Exporter function (ONNX/TorchScript/BladeDisc) performs the actual conversion and saves exported model files.
5. Optional quantization or precision optimizations are applied for ONNX.

For an in-depth explanation of this process and the exporter utilities, refer to [Export System (ONNX/TorchScript)](#7.1).

### Export Metadata Requirements

Each model for export must implement or have injected:

| Method               | Purpose                                      | Return Type         | File Reference                                           |
|----------------------|----------------------------------------------|--------------------|----------------------------------------------------------|
| `export_dummy_inputs()` | Provides synthetic inputs for tracing        | Tuple of tensors    | e.g. [paraformer/export_meta.py:71-75]()                 |
| `export_input_names()`   | Names of model input tensors                   | List of strings     | e.g. [paraformer/export_meta.py:78-80]()                 |
| `export_output_names()`  | Names of model output tensors                  | List of strings     | e.g. [paraformer/export_meta.py:83-85]()                 |
| `export_dynamic_axes()`  | Specifies dynamic axes (batch size, seq len) | Dict[str, Dict[int,str]] | e.g. [paraformer/export_meta.py:88-97]()             |

This standardization enables consistent model serialization with dynamic shape support.

**Sources:** [funasr/models/paraformer/export_meta.py:33-98]()

## Model-Specific Export Configuration

Different ASR model families in FunASR require distinct export handling reflecting their architecture.

### Paraformer Family

- Uses `export_rebuild_model()` in `paraformer/export_meta.py` to rebuild model with export-friendly forward and metadata methods.
- CifPredictor handles acoustic embeddings required for alignment during decoding [paraformer/cif_predictor.py].
- Exports as a unified `model.onnx` file for offline models.
- Streaming variants export separate encoder (`model.onnx`) and decoder (`decoder.onnx`) models [paraformer_streaming/export_meta.py].
- BiCIF Paraformer exports timestamps and alignment outputs along with ASR logits [bicif_paraformer/export_meta.py].
- Contextual Paraformer models also export a separate hotword embedding model (`model_eb.onnx`) using `ContextualEmbedderExport` [seaco_paraformer/export_meta.py], [contextual_paraformer/export_meta.py].

### Contextual Embedder

- Extracts and exports hotword/keyword embeddings separately to allow biasing ASR decoding at runtime.
- Supports runtime contextual biasing refinement without re-exporting the full model.

**Sources:** [funasr/models/paraformer_streaming/export_meta.py:11-57](), [funasr/models/seaco_paraformer/export_meta.py:11-40](), [funasr/models/contextual_paraformer/export_meta.py:43-156](), [funasr/models/bicif_paraformer/export_meta.py:12-105]()

## Quantization and Optimization Overview

The export system integrates quantization and hardware-specific optimizations:

### ONNX Dynamic Quantization

- Implemented using ONNXRuntime's `quantize_dynamic()` in `_onnx()` function.
- Converts MatMul operators to QUInt8 type with per-channel quantization for efficiency.
- Excludes specific nodes like output and bias nodes to maintain accuracy [funasr/utils/export_utils.py:112-136]().

### GPU-Focused Optimizations

- **BladeDisc**: Utilizes TorchBlade compiler to optimize encoder-decoder models with FP16 precision [funasr/utils/export_utils.py:165-188]().
- **ONNX FP16**: Applies FP16 precision conversion methods to ONNX encoder-decoder models for reduced GPU memory usage.

For detailed optimization techniques, refer to [Quantization and Optimization](#7.2).

**Sources:** [funasr/utils/export_utils.py:112-136](), [funasr/utils/export_utils.py:165-188]()

## Export Usage Interfaces

### Python API

Typical usage involves creating or loading a model via `AutoModel` and calling its `export()` method:

```python
from funasr import AutoModel

model = AutoModel(model="iic/speech_paraformer-large-contextual_asr_nat-zh-cn-16k-common-vocab8404")
res = model.export(type="torchscript", quantize=False)
print(res)
```

This API internally dispatches to the export utilities and handles format and quantization.

**Sources:** [examples/industrial_data_pretraining/paraformer/export.py:10-18]()

### Command Line via Hydra

Users can also perform export through the CLI with Hydra configuration:

```bash
python -m funasr.bin.export ++model=${model} ++type="onnx" ++quantize=false
```

The CLI invokes `funasr.bin.export.main_hydra()`, which parses config arguments and calls the `AutoModel.export()` method with options.

**Sources:** [funasr/bin/export.py:9-48]()

---

For full export instructions, advanced configuration, and format-specific details, please visit the following child pages:

- [Export System (ONNX/TorchScript)](#7.1)
- [Quantization and Optimization](#7.2)

---

# Page: Export System (ONNX/TorchScript)

# Export System (ONNX/TorchScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/export.py](examples/industrial_data_pretraining/bicif_paraformer/export.py)
- [examples/industrial_data_pretraining/bicif_paraformer/export.sh](examples/industrial_data_pretraining/bicif_paraformer/export.sh)
- [examples/industrial_data_pretraining/ct_transformer/export.sh](examples/industrial_data_pretraining/ct_transformer/export.sh)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear2.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear2.yaml)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_transformer.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_transformer.yaml)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text.py](examples/industrial_data_pretraining/llm_asr/demo_speech2text.py)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text.sh](examples/industrial_data_pretraining/llm_asr/demo_speech2text.sh)
- [examples/industrial_data_pretraining/llm_asr/demo_speech2text_multi.py](examples/industrial_data_pretraining/llm_asr/demo_speech2text_multi.py)
- [examples/industrial_data_pretraining/llm_asr/infer_speech2text.sh](examples/industrial_data_pretraining/llm_asr/infer_speech2text.sh)
- [examples/industrial_data_pretraining/paraformer/export.py](examples/industrial_data_pretraining/paraformer/export.py)
- [examples/industrial_data_pretraining/paraformer/export.sh](examples/industrial_data_pretraining/paraformer/export.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/export.py](examples/industrial_data_pretraining/paraformer_streaming/export.py)
- [examples/industrial_data_pretraining/paraformer_streaming/export.sh](examples/industrial_data_pretraining/paraformer_streaming/export.sh)
- [funasr/bin/export.py](funasr/bin/export.py)
- [funasr/datasets/openai_datasets/datasets.py](funasr/datasets/openai_datasets/datasets.py)
- [funasr/datasets/openai_datasets/index_ds.py](funasr/datasets/openai_datasets/index_ds.py)
- [funasr/download/runtime_sdk_download_tool.py](funasr/download/runtime_sdk_download_tool.py)
- [funasr/frontends/fused.py](funasr/frontends/fused.py)
- [funasr/models/bicif_paraformer/export_meta.py](funasr/models/bicif_paraformer/export_meta.py)
- [funasr/models/contextual_paraformer/export_meta.py](funasr/models/contextual_paraformer/export_meta.py)
- [funasr/models/fsmn_vad_streaming/export_meta.py](funasr/models/fsmn_vad_streaming/export_meta.py)
- [funasr/models/llm_asr/model.py](funasr/models/llm_asr/model.py)
- [funasr/models/paraformer/cif_predictor.py](funasr/models/paraformer/cif_predictor.py)
- [funasr/models/paraformer/export_meta.py](funasr/models/paraformer/export_meta.py)
- [funasr/models/paraformer_streaming/export_meta.py](funasr/models/paraformer_streaming/export_meta.py)
- [funasr/models/seaco_paraformer/export_meta.py](funasr/models/seaco_paraformer/export_meta.py)
- [funasr/utils/dynamic_import.py](funasr/utils/dynamic_import.py)
- [funasr/utils/export_utils.py](funasr/utils/export_utils.py)
- [runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py](runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py)

</details>



The Export System within FunASR provides a unified and comprehensive set of utilities for converting trained PyTorch ASR models into deployment-optimized formats, primarily ONNX, TorchScript, and BladeDisc. This functionality bridges the research-focused PyTorch implementations and production runtime environments by ensuring models are exported with appropriate graph optimizations, dynamic shape support, and optional quantization.

## Purpose and Scope

The export system is responsible for:

- Rebuilding/transforming PyTorch models into export-friendly modules that isolate inference logic.
- Exporting models to multiple formats (ONNX, TorchScript, BladeDisc) for cross-platform inference support.
- Supporting advanced features like dynamic input lengths, quantization for reduced model size and faster inference.
- Handling model-specific export logic to account for architecture differences (paraformer streaming, contextual, seaco, etc.).
- Allowing easy integration into command line and programmatic workflows for model deployment.

The system is designed as a general utility, callable from the `AutoModel` export interface, and extensible via registration of export wrappers per model type.

---

## Export Architecture Overview

The export workflow is centered in the module `funasr/utils/export_utils.py`, which provides the main export function and internal implementations for each export format. Model-specific export adaptation is implemented in dedicated files like `funasr/models/paraformer/export_meta.py` and `funasr/models/seaco_paraformer/export_meta.py`.

Models are often wrapped or rebuilt into specialized export modules to provide explicit metadata methods used during export. These include dummy input preparation, input/output naming, and dynamic axis definitions critical for ONNX export.

### Export System Entity Mapping

This diagram links export system components described in natural language to exact code entities, aiding developers in navigating the codebase.

```mermaid
graph LR
    subgraph "Core_Orchestration"
        AutoModel_export["AutoModel.export()"] -- calls --> export_utils_export["export_utils.export()"]
        export_utils_export -- uses --> export_meta_rebuild["export_meta.export_rebuild_model()"]
    end
    
    subgraph "Format_Implementation"
        export_utils__onnx["_onnx() in export_utils"] -- controls --> torch_onnx_export["torch.onnx.export()"]
        export_utils__torchscripts["_torchscripts() in export_utils"] -- controls --> torch_jit_trace["torch.jit.trace()"]
        export_utils__bladedisc["_bladedisc_opt() in export_utils"] -- controls --> torch_blade_opt["torch_blade.optimize()"]
    end
    
    subgraph "Model_Components"
        ParaformerExport["ParaformerExport (in export_meta.py)"] -- wraps --> ParaformerEncoderExport["ParaformerEncoderExport"]
        ParaformerExport -- wraps --> ParaformerPredictorExport["ParaformerPredictorExport"]
        ParaformerExport -- wraps --> ParaformerDecoderExport["ParaformerSANMDecoderExport"]
    end

    export_utils_export --> export_utils__onnx
    export_utils_export --> export_utils__torchscripts
    export_utils_export --> export_utils__bladedisc
```

**Sources:** [funasr/utils/export_utils.py:10-54](), [funasr/models/paraformer/export_meta.py:11-41](), [funasr/bin/export.py:9-48]()

---

## Export Process Flow

The export flow process is summarized below with the key interactions:

```mermaid
sequenceDiagram
    participant U as "AutoModel"
    participant E as "export_utils.export"
    participant R as "export_rebuild_model()"
    participant ONNX as "_onnx()"
    
    U->>E: export(type='onnx', quantize=True)
    E->>R: rebuild model for export (wrap with export wrappers)
    R-->>E: returns rebuilt model or list of export scripts
    
    loop for each export script
        E->>ONNX: call ONNX export
        ONNX->>ONNX: use export_dummy_inputs()
        ONNX->>ONNX: torch.onnx.export(...)
        alt quantize enabled
            ONNX->>ONNX: call onnxruntime.quantization.quantize_dynamic()
        end
    end
    E-->>U: return export directory path
```

This design ensures that the model is in a pure inference mode with static or dynamic ONNX/TorchScript compatible graphs that export tools expect.

**Sources:** [funasr/utils/export_utils.py:23-39](), [funasr/models/paraformer/export_meta.py:33-41](), [funasr/utils/export_utils.py:86-110]()

---

## Export Format Support

### ONNX Export

ONNX is the primary export format for interoperability with many runtimes and supports dynamic batch sizes and sequence lengths.

- Uses PyTorch `torch.onnx.export` API with detailed configuration.
- Supports ONNX opset 14 by default.
- Allows dynamic axes declaration for varying dimensions in batch and feature lengths.
- Supports optional dynamic quantization post-export using ONNX Runtime quantization tools.
- Supports exclusion of certain nodes from quantization to maintain numerical stability.

| Feature | Implementation |
|--------------------------|--------------------|
| Export function | `_onnx()` in `export_utils.py` |
| Dynamic axes | Declared via model method `export_dynamic_axes()` |
| Input/output naming | From model methods `export_input_names()`, `export_output_names()` |
| Quantization | ONNX Runtime's `quantize_dynamic()` with exclusion list: "output", "bias_encoder", "bias_decoder" |
| Default opset | 14 |

**Sources:** [funasr/utils/export_utils.py:66-136]()

### TorchScript Export

TorchScript is PyTorch's native format for JIT compilation:

- Exported via `torch.jit.trace` using dummy inputs.
- Supports automatic hardware device detection (CUDA, XPU, MPS, CPU).
- Model and dummy inputs moved to the selected device before tracing.
- Saved as `.torchscript` files.

**Sources:** [funasr/utils/export_utils.py:41-43](), [funasr/utils/export_utils.py:139-163]()

### BladeDisc Optimization

BladeDisc provides aggressive graph compilation and kernel fusion optimized for GPUs:

- Requires GPU availability (CUDA, XPU, or MPS).
- Only supports encoder-decoder structured models.
- Uses `torch_blade.optimize` with `allow_tracing=True`.
- Supports FP16 quantization for performance benefits.
- Falls back to TorchScript if BladeDisc optimization unavailable.

**Sources:** [funasr/utils/export_utils.py:44-54](), [funasr/utils/export_utils.py:165-189]()

---

## Model-Specific Export Implementations

The export wrappers reside in model-specific `export_meta.py` files, rebuilding models into forms suited for static export.

| Model Family | Description | Export Characteristics | Reference File |
|--------------|-------------|------------------------|----------------|
| Paraformer (Standard) | Single model containing encoder, predictor, decoder | Single ONNX `model.onnx` with combined operators | `funasr/models/paraformer/export_meta.py` |
| Paraformer Streaming | Separate modules for encoder-predictor and decoder | Encoder+predictor as `model.onnx`, decoder as separate `decoder.onnx` | `funasr/models/paraformer_streaming/export_meta.py` |
| Contextual Paraformer | Backbone + separate hotword embedder | Backbone exports `model.onnx`, embedder exports `model_eb.onnx` | `funasr/models/contextual_paraformer/export_meta.py` |
| SeaCo Paraformer | Backbone + Seaco decoder + ASF mechanism | Similar split as Contextual with additional Seaco decoder module | `funasr/models/seaco_paraformer/export_meta.py` |
| SenseVoice | Includes ONNX model checking and export | Detects existing ONNX, auto-export if not present | Runtime `funasr_onnx/sensevoice_bin.py` |

**Sources:** [funasr/models/paraformer/export_meta.py](), [funasr/models/paraformer_streaming/export_meta.py](), [funasr/models/contextual_paraformer/export_meta.py](), [funasr/models/seaco_paraformer/export_meta.py](), [runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py]()

---

## Export Interface Standardization (Metadata Methods)

All exported models adhere to a metadata interface that provides necessary information for the export tools.

| Method / Attribute           | Role                              | Typical Return or Usage                                    | Example Location                      |
|-----------------------------|----------------------------------|-------------------------------------------------------------|-------------------------------------|
| `export_dummy_inputs()`      | Returns example input tensor(s)  | e.g. random tensor or tuple matching model input signature  | [paraformer/export_meta.py:71-75]()|
| `export_input_names()`       | Returns list of input tensor names| e.g. ["speech", "speech_lengths"]                         | [paraformer/export_meta.py:78-80]()|
| `export_output_names()`      | Returns list of output tensor names| e.g. ["logits", "token_num"]                              | [paraformer/export_meta.py:83-85]()|
| `export_dynamic_axes()`      | Returns axis names for dynamic shapes | Dict for ONNX dynamic axes support                        | [paraformer/export_meta.py:88-97]()|
| `export_name` (attr/method) | File name for exported model     | Usually "model.onnx" or custom name                          | [paraformer/export_meta.py:100-104]()|

This interface is injected into rebuilt export models using `types.MethodType` during export preparation.

---

## Optimization Strategies and Technical Details

### Numerical Stability via Rescaling Hooks (FP16 / BladeDisc)

When exporting models with FP16 precision (via BladeDisc or ONNX FP16), numerical instability can cause overflow or underflow in activations.

- The export system calculates a scale factor based on maximum absolute model weight values.
- Input and output tensors in encoder-decoder modules are rescaled using hooks: `_rescale_input_hook` and `_rescale_output_hook`.
- These hooks adjust inputs and outputs by the scale factor during export time to maintain numerical stability.

Example pseudocode for input hook:
```python
def _rescale_input_hook(module, inputs, scale):
    if len(inputs) > 1:
        return (inputs[0] / scale, *inputs[1:])
    else:
        return (inputs[0] / scale,)
```

**Sources:** [funasr/utils/export_utils.py:191-217]()

### CifPredictor Export Adjustments

Paraformer CIF predictor used for timestamp alignment is adapted during export to support upsampled timestamp calculation:

- Provides `get_upsample_timestmap()` method for frame alignment required in downstream timestamp prediction tasks.
- The export wrappers for CIF predictor include the necessary code to make this method available in ONNX-inferred graphs.

**Sources:** [funasr/models/paraformer/cif_predictor.py:144-187](), [funasr/models/seaco_paraformer/export_meta.py:200-201]()

---

## Usage Examples

### Python API Export Invocation

```python
from funasr import AutoModel

# Load model from hub
model = AutoModel(
    model="iic/speech_paraformer-large-contextual_asr_nat-zh-cn-16k-common-vocab8404"
)

# Export model as TorchScript without quantization
res = model.export(type="torchscript", quantize=False)
print(res)  # Export directory
```

**Sources:** [examples/industrial_data_pretraining/paraformer/export.py:10-18]()

### CLI Export Invocation

The command-line interface leverages the export system wrapped in Hydra configurations.

Example CLI usage:
```bash
python -m funasr.bin.export ++model="damo/speech_paraformer-streaming_asr_nat-zh-cn-16k-common-vocab8404" ++type="onnx"
```

The CLI handles downloading models if necessary and triggers export with specified parameters for quantization, export type, and device.

**Sources:** [funasr/bin/export.py:9-48](), [funasr/download/runtime_sdk_download_tool.py:8-59]()

---

# Summary

The FunASR Export System is a well-structured, extensible solution ensuring smooth transition of research models into production-ready formats. It abstracts complex export logic, maintains dynamic shape support, and integrates quantization and GPU acceleration features, providing users with flexibility and performance tuning options for deployment.

It supports multiple model architectures by implementing model-specific export wrappers and provides both Python API and CLI interfaces for end-to-end model export workflows.

---

# References and Sources

- `funasr/utils/export_utils.py` [lines 10-110, 139-189]()
- `funasr/models/paraformer/export_meta.py` [lines 11-41, 71-105]()
- `funasr/models/seaco_paraformer/export_meta.py` [lines 82-140, 200-201]()
- `funasr/bin/export.py` [lines 9-48]()
- `examples/industrial_data_pretraining/paraformer/export.py` [lines 10-18]()
- `funasr/download/runtime_sdk_download_tool.py` [lines 8-59]()
- `funasr/models/paraformer/cif_predictor.py` [lines 144-187]()
- `runtime/python/onnxruntime/funasr_onnx/sensevoice_bin.py` [lines 27-70]()

---

# Page: Quantization and Optimization

# Quantization and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-llamacpp-binaries.yml](.github/workflows/build-llamacpp-binaries.yml)
- [docs/vllm_guide.md](docs/vllm_guide.md)
- [docs/vllm_guide_zh.md](docs/vllm_guide_zh.md)
- [docs/vllm_guide_zh_v2.md](docs/vllm_guide_zh_v2.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh](examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh)
- [runtime/llama.cpp/CMakeLists.txt](runtime/llama.cpp/CMakeLists.txt)
- [runtime/llama.cpp/README.md](runtime/llama.cpp/README.md)
- [runtime/llama.cpp/convert-funasr-to-gguf.py](runtime/llama.cpp/convert-funasr-to-gguf.py)
- [runtime/llama.cpp/download-funasr-model.sh](runtime/llama.cpp/download-funasr-model.sh)
- [runtime/llama.cpp/tests/test_download_funasr_model.sh](runtime/llama.cpp/tests/test_download_funasr_model.sh)
- [runtime/llama.cpp/tests/test_release_workflow.py](runtime/llama.cpp/tests/test_release_workflow.py)
- [runtime/triton_gpu/Dockerfile/Dockerfile.sensevoice](runtime/triton_gpu/Dockerfile/Dockerfile.sensevoice)
- [runtime/triton_gpu/README.md](runtime/triton_gpu/README.md)
- [runtime/triton_gpu/README_paraformer_online.md](runtime/triton_gpu/README_paraformer_online.md)
- [runtime/triton_gpu/docker-compose.yml](runtime/triton_gpu/docker-compose.yml)
- [runtime/triton_gpu/model_repo_paraformer_large_offline/encoder/config.pbtxt](runtime/triton_gpu/model_repo_paraformer_large_offline/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_paraformer_large_online/encoder/config.pbtxt](runtime/triton_gpu/model_repo_paraformer_large_online/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/1/.gitkeep](runtime/triton_gpu/model_repo_sense_voice_small/encoder/1/.gitkeep)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt](runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt)
- [runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt.tensorrt](runtime/triton_gpu/model_repo_sense_voice_small/encoder/config.pbtxt.tensorrt)
- [runtime/triton_gpu/model_repo_sense_voice_small/feature_extractor/1/model.py](runtime/triton_gpu/model_repo_sense_voice_small/feature_extractor/1/model.py)
- [runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py](runtime/triton_gpu/scripts/build_sensevoice_tensorrt.py)
- [tests/test_docs_funasr_install_commands.py](tests/test_docs_funasr_install_commands.py)
- [tests/test_fun_asr_nano_lora_injection.py](tests/test_fun_asr_nano_lora_injection.py)
- [tests/test_sensevoice_tensorrt_builder.py](tests/test_sensevoice_tensorrt_builder.py)
- [tests/test_vllm_model_source_docs.py](tests/test_vllm_model_source_docs.py)

</details>



This page details the quantization techniques, model optimization strategies, and performance tuning approaches in FunASR to accelerate inference and reduce deployment resource consumption. We cover INT8 dynamic quantization, FP16 optimization with rescaling to avoid overflow, BladeDisc JIT compilation for GPU, and the high-throughput vLLM engine for LLM-based ASR models.

## Overview

FunASR provides a comprehensive optimization pipeline embedded in its export utilities that supports multiple backends and optimization types:

- **ONNX Export + Dynamic Quantization (INT8)**: Reduces model size and improves CPU inference speed.
- **FP16 Optimization with Rescaling**: Enables faster GPU inference with half precision while mitigating overflow via adaptive scaling.
- **BladeDisc Graph Compilation**: JIT compiles encoder and decoder modules separately for optimized GPU execution.
- **vLLM Engine Acceleration**: For LLM-based ASR models, significantly increases throughput through advanced batching, KV cache management, and multi-GPU support.

---

## Optimization Export Flow

The main entry for model export and optimization is the `export()` function in `funasr/utils/export_utils.py`. It dispatches based on the export type and applies quantization or optimization procedures accordingly.

```mermaid
graph TD
    PyTorchModel["PyTorch Model"] --> export["export() [funasr/utils/export_utils.py:10]"]
    export --> TypeSwitch{"Export Type"}
    
    TypeSwitch -->|"type=onnx"| _onnx["_onnx() [funasr/utils/export_utils.py:66]"]
    TypeSwitch -->|"type=torchscript"| _torchscripts["_torchscripts() [funasr/utils/export_utils.py:139]"]
    TypeSwitch -->|"type=bladedisc"| _bladedisc_opt_for_encdec["_bladedisc_opt_for_encdec() [funasr/utils/export_utils.py:200]"]
    TypeSwitch -->|"type=onnx_fp16"| _onnx_opt_for_encdec["_onnx_opt_for_encdec() [funasr/utils/export_utils.py:231]"]

    _onnx --> QuantCheck{"quantize=True?"}
    QuantCheck -->|"Yes"| quantize_dynamic["quantize_dynamic() [onnxruntime]"]
    QuantCheck -->|"No"| ONNXModel["model.onnx"]
    quantize_dynamic --> QuantONNX["model_quant.onnx"]
    
    _torchscripts --> TorchScript["model.torchscript"]
    _bladedisc_opt_for_encdec --> BladeModel["model_blade.torchscript"]
    _onnx_opt_for_encdec --> FP16Model["model_hook_fp16.onnx"]
```

| Type        | Internal Function              | Output Format           | Description                                  |
|-------------|-------------------------------|------------------------|----------------------------------------------|
| `onnx`      | `_onnx()`                     | `.onnx`                | Standard ONNX export                          |
| `onnx` + quantize | `_onnx()` + `quantize_dynamic()` | `_quant.onnx`           | Dynamic INT8 quantization for CPU inference  |
| `torchscript` | `_torchscripts()`              | `.torchscript`          | TorchScript export for C++ runtime           |
| `bladedisc` | `_bladedisc_opt_for_encdec()` | `_blade.torchscript`    | Alibaba BladeDisc accelerated TorchScript   |
| `onnx_fp16` | `_onnx_opt_for_encdec()`      | `_hook_fp16.onnx`       | FP16 optimized ONNX for GPU inference        |

Sources: `[funasr/utils/export_utils.py:10-63]()`, `[funasr/utils/export_utils.py:66-137]()`, `[funasr/utils/export_utils.py:165-288]()`.

---

## Dynamic Quantization for ONNX Models

Dynamic quantization is implemented leveraging `onnxruntime.quantization.quantize_dynamic()`, which converts float32 weights into 8-bit integers (INT8) to accelerate CPU inference and reduce model size.

### Key Implementation Details

- The output ONNX is saved under the name `model_quant.onnx`.
- There is selective exclusion of specific nodes from quantization to avoid numerical precision issues:
  - Output nodes and bias terms such as `bias_encoder` and `bias_decoder` are excluded.
- The dynamic quantization is applied primarily to MatMul operations with per-channel quantization enabled and quantized type set to `QUInt8`.

```mermaid
graph TD
    subgraph "Dynamic Quantization Logic"
        Start["Load model.onnx"] --> ExtractNodes["Extract graph node names"]
        ExtractNodes --> FilterNodes["Filter nodes excluded from quantization"]
        FilterNodes --> Quantize["quantize_dynamic() with MatMul ops, per_channel=True"]
    end
```

The exclusion list and quantization parameters ensure accuracy remains high while enabling efficient computation.

Sources: `[funasr/utils/export_utils.py:112-137]()`.

---

## FP16 Optimization and Overflow Rescaling

Half-precision floating point (FP16) reduces memory usage and speeds up GPU inference. However, directly converting encoder models to FP16 may cause overflow or underflow during runtime.

### Encoder Rescaling Process

FunASR implements `_rescale_encoder_model()` in `export_utils.py` to adjust the scale of encoder model activations during export:

1. Registers forward input/output hooks on all modules with parameters to monitor the max absolute value (`absmax`) of activations during a dummy forward pass.
2. Computes a scale factor as `scale = 2 * absmax // 65536 + 1` to bring values within the FP16 dynamic range.
3. Updates hooks to rescale the inputs and outputs by dividing tensors by the calculated `scale`, preventing precision loss or overflow.
4. The rescaled model is then saved for FP16 inference use.

```mermaid
graph TD
    rescale["_rescale_encoder_model() [funasr/utils/export_utils.py:171]"] --> hooks["Register stat_input_hook / stat_output_hook"]
    hooks --> forward["Run dummy input forward pass"]
    forward --> calc["Compute scale from absmax"]
    calc --> apply_hooks["Modify hooks to apply input/output rescaling"]
```

The hooks `_rescale_input_hook` and `_rescale_output_hook` adjust tensors dynamically during inference for balanced FP16 precision.

Sources: `[funasr/utils/export_utils.py:171-198]()`, `[funasr/utils/export_utils.py:231-288]()`.

---

## BladeDisc Acceleration

BladeDisc is a JIT compiler that fuses and optimizes computational graphs for better runtime throughput on supported devices.

In FunASR, BladeDisc optimization is applied specifically to encoder-decoder models to accelerate GPU inference. The function `_bladedisc_opt_for_encdec()` handles this with the following workflow:

- Checks that the device is GPU (CUDA, XPU, or MPS).
- Optimizes encoder and decoder modules independently using `torch_blade.optimize()`.
- Enables FP16 optimization internally if configured.
- Uses `allow_tracing=True` to trace model executions during optimization.

```mermaid
graph TD
    blade["_bladedisc_opt_for_encdec() [funasr/utils/export_utils.py:200]"] --> enc_opt["_bladedisc_opt(model.encoder)"]
    blade --> dec_opt["_bladedisc_opt(model.decoder)"]
    
    subgraph "BladeDisc optimization procedure"
        cfg["Configure FP16 enablement"]
        opt["Call torch_blade.optimize() with allow_tracing=True"]
    end
    
    enc_opt --> cfg
    dec_opt --> cfg
```

The output is a TorchScript model (`model_blade.torchscript`) with improved runtime characteristics leveraging graph fusion and kernel optimizations.

Sources: `[funasr/utils/export_utils.py:165-189]()`, `[funasr/utils/export_utils.py:200-229]()`.

---

## vLLM Engine for LLM-Based ASR Optimization

FunASR integrates with the vLLM engine to accelerate auto-regressive decoding for LLM-based ASR models like Fun-ASR-Nano and GLM-ASR-Nano, achieving up to 340x throughput increases (RTFx).

### High-Level Architecture

FunASR splits the ASR workflow between:

- **PyTorch single GPU component:** Frontend audio preprocessing, audio encoder (e.g., SenseVoice), and adaptor that compute audio embeddings.
- **vLLM engine:** Efficient autoregressive text decoding with advanced features like paged KV cache, continuous batching, and tensor parallelism.

```mermaid
graph LR
    Audio["Audio Input"] --> Frontend["Frontend (fbank features)"]
    Frontend --> Encoder["AudioEncoder [funasr/models/fun_asr_nano/inference_vllm.py:184]"]
    Encoder --> Adaptor["AudioAdaptor [funasr/models/fun_asr_nano/inference_vllm.py:184]"]
    Adaptor --> Concat["Concat Embeddings"]
    Prompt["Text Prompt"] --> Tokenize["Tokenize Text"]
    Tokenize --> Concat
    Concat --> vLLM["vLLM Engine [funasr/auto/auto_model_vllm.py:181]"]
    vLLM --> Output["Generated Text"]
```

### Optimization Features

- **PagedAttention:** Lazy allocation and management of KV cache to reduce GPU memory consumption.
- **Continuous Batching:** Automatically batches requests dynamically, improving GPU utilization.
- **Weight Conversion:** Extracts LLM weights from the original model checkpoint, converting to HuggingFace/Safetensors format for vLLM usage.

These innovations enable FunASR to run large LLM ASR models at unprecedented speeds while matching baseline transcription accuracy.

Sources: `[docs/vllm_guide.md:50-107]()`, `[funasr/auto/auto_model_vllm.py:181-210]()`, `[funasr/models/fun_asr_nano/inference_vllm.py:41-125]()`.

---

## Additional Model-Specific Optimizations

### CIF Predictor Precision Handling

The `CifPredictor` class in Paraformer models disables automatic mixed precision (`autocast(False)`) during its forward pass. This ensures the cumulative sum operations maintain numerical precision critical for accurate timestamp alignment and decoding consistency.

Source code location: `[funasr/models/paraformer/cif_predictor.py:72-111]()`

### Repetition Truncation for LLM Outputs

During online ASR decoding with LLMs, FunASR employs the `truncate_repetition` function to detect and prune repetitive decoded output fragments, improving transcription quality and reducing latency.

Source code location: `[examples/industrial_data_pretraining/fun_asr_nano/serve_vllm.py:35-45]()`

---

## Summary Table of Optimization Techniques

| Optimization Technique | Key Code Entities                         | Target Hardware                      | Deployment Use Case                            |
|------------------------|------------------------------------------|------------------------------------|-----------------------------------------------|
| Dynamic INT8 Quantization | `export_utils.py:_onnx()`, `quantize_dynamic()` | CPU (ONNX Runtime)                   | Smaller model size, faster CPU inference     |
| FP16 Rescaling          | `export_utils.py:_rescale_encoder_model()`        | GPU (CUDA, MPS, XPU)                | FP16 inference with overflow prevention      |
| BladeDisc JIT           | `export_utils.py:_bladedisc_opt_for_encdec()`     | GPU (CUDA, MPS, XPU)                | Graph fusion, kernel acceleration             |
| vLLM Engine             | `auto_model_vllm.py:AutoModelVLLM`                  | Multi-GPU GPU                      | High throughput LLM-based ASR decoding       |
| CIF Predictor           | `cif_predictor.py:CifPredictor.forward()`          | CPU/GPU                            | Precision-sensitive timestamp decoding       |
| Repetition Truncation   | `serve_vllm.py:truncate_repetition()`             | CPU/GPU                           | Removes decoding artifacts in autoregressive outputs |

---

# Technical Notes

- **Quantization Exclusions:** The exclusion of bias nodes and output nodes during quantization avoids accuracy degradation caused by quantizing small but critical parameters.
- **Rescaling Scale Formula:** The scale computed as twice the maximum absolute value of activations divided by 65536 balances numeric range for FP16.
- **BladeDisc Device Limitation:** Currently only GPU is supported for BladeDisc optimization; CPU and other devices are unsupported.
- **vLLM Weight Preparation:** The `prepare_vllm_weights` function extracts and converts LLM weights, critical for loading them into the vLLM engine.

---

# References

- `funasr/utils/export_utils.py:10-288`
- `docs/vllm_guide.md:9-107`
- `funasr/auto/auto_model_vllm.py:181-210`
- `funasr/models/fun_asr_nano/inference_vllm.py:41-125`
- `funasr/models/paraformer/cif_predictor.py:72-111`
- `examples/industrial_data_pretraining/fun_asr_nano/serve_vllm.py:35-45`

---

This completes the comprehensive documentation of quantization and optimization strategies within the FunASR codebase, enabling developers and deployers to efficiently accelerate speech recognition models for production environments.

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/aishell/branchformer/run.sh](examples/aishell/branchformer/run.sh)
- [examples/aishell/conformer/run.sh](examples/aishell/conformer/run.sh)
- [examples/aishell/e_branchformer/run.sh](examples/aishell/e_branchformer/run.sh)
- [examples/aishell/paraformer/run.sh](examples/aishell/paraformer/run.sh)
- [examples/aishell/transformer/run.sh](examples/aishell/transformer/run.sh)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/preprocessor.py](funasr/datasets/audio_datasets/preprocessor.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the training and fine-tuning infrastructure within FunASR. It covers the high-level system architecture, training scripts, distributed training strategies, the data pipeline for training, training loops, fine-tuning methodology, checkpoint management, and training monitoring.

This page is a parent page with links to detailed child pages on:

- [Training Configuration](#8.1)
- [Distributed Training](#8.2)
- [Fine-tuning Pre-trained Models](#8.3)
- [Data Preparation](#8.4)

For information on post-training inference, model export, and deployment, please refer to the relevant wiki sections.

---

## Training Architecture Overview

FunASR implements a modular and extensible training architecture supporting various model architectures and distributed computing strategies. The training system centers around two primary training entry points: a standard training script and a DeepSpeed-enabled training script.

```mermaid
title Training Architecture Overview (Natural to Code Entity)

graph TB
  subgraph "Entry Points"
    TrainPy["train.py<br/>Standard Training"]
    TrainDsPy["train_ds.py<br/>DeepSpeed Training"]
  end

  subgraph "Config & Model Initialization"
    HydraMain["@hydra.main<br/>main_hydra()"]
    DownloadModel["download_model()"]
    AutoModelInit["AutoModel.__init__()"]
  end

  subgraph "Trainer Classes"
    TrainerStd["Trainer<br/>funasr/train_utils/trainer.py"]
    TrainerDS["Trainer<br/>funasr/train_utils/trainer_ds.py"]
  end

  subgraph "Model & Optimization"
    ModelClass["tables.model_classes.get()"]
    OptimClasses["optim_classes"]
    SchedulerClasses["scheduler_classes"]
  end

  subgraph "Data Pipeline"
    DataloaderClass["DataloaderMapStyle<br/>from dataloader_entry.py"]
    Dataset["Dataset (AudioDataset / SenseVoiceDataset)"]
    BatchSampler["BatchSampler (various implementations)"]
    IndexDS["IndexDSJsonl (IndexDS)"]
  end

  subgraph "Distributed Strategies"
    DDP["DistributedDataParallel (DDP)"]
    FSDP["FullyShardedDataParallel (FSDP)"]
    DeepSpeed["DeepSpeed Engine"]
  end

  subgraph "Training Loop"
    TrainerLoop["train_epoch(), validate_epoch(), save_checkpoint()"]
  end

  TrainPy --> HydraMain
  TrainDsPy --> HydraMain
  HydraMain --> DownloadModel
  DownloadModel --> AutoModelInit
  AutoModelInit --> ModelClass
  ModelClass --> TrainerStd
  ModelClass --> TrainerDS

  TrainerStd --> TrainerLoop
  TrainerDS --> TrainerLoop

  TrainerLoop --> OptimClasses
  TrainerLoop --> SchedulerClasses

  TrainerStd --> DDP
  TrainerStd --> FSDP
  TrainerDS --> DeepSpeed

  TrainerStd --> DataloaderClass
  TrainerDS --> DataloaderClass
  DataloaderClass --> Dataset
  Dataset --> BatchSampler
  Dataset --> IndexDS
```

**Sources:**  
[funasr/bin/train.py:1-266](), [funasr/bin/train_ds.py:1-245](),  
[funasr/train_utils/trainer.py:39-731](), [funasr/train_utils/trainer_ds.py:45-900]()

---

## Training Entry Points

### Standard Training (`train.py`)

- Utilizes PyTorch DDP and FSDP for distributed training.
- Initializes model via `AutoModel`, supporting model hub downloads.
- Supports freezing parameters and LoRA fine-tuning.
- Wraps model with DDP or FSDP based on configuration.
- Builds optimizer and learning rate scheduler based on configuration.
- Runs structured training loop with checkpoint saving and validation.

```mermaid
title train.py Call Flow (Natural to Code Entity)

graph LR
  main_hydra["@hydra.main main_hydra()"] --> main_fn["main(**kwargs)"]
  main_fn --> set_seed["set_all_random_seed()"]
  main_fn --> dist_init["dist.init_process_group() (if multi-GPU)"]
  main_fn --> automodel["AutoModel(**kwargs)"]
  automodel --> build_model["Build model & tokenizer & frontend"]
  main_fn --> freeze_params["Freeze parameters if configured"]
  main_fn --> wrap_model["Wrap model with DDP or FSDP"]
  main_fn --> build_optim["Create optimizer & scheduler"]
  main_fn --> dataloader["Build dataloader"]
  main_fn --> trainer["Trainer"]
  trainer --> train_loop["Training loop: train_epoch(), validate_epoch()"]
```

**Sources:** [funasr/bin/train.py:41-266]()

---

### DeepSpeed Training (`train_ds.py`)

- Extends standard training with DeepSpeed support for large models.
- Initializes distributed environment including DeepSpeed.
- Wraps model with DeepSpeed engine.
- Uses `Trainer` class tailored for DeepSpeed integration.
- Supports mixed precision and distributed checkpointing.

```mermaid
title train_ds.py Call Flow (Natural to Code Entity)

graph LR
  main_hydra["@hydra.main main_hydra()"] --> main_fn["main(**kwargs)"]
  main_fn --> set_seed["set_all_random_seed()"]
  main_fn --> dist_deepspeed_init["deepspeed.init_distributed() or dist.init_process_group()"]
  main_fn --> automodel["AutoModel(**kwargs)"]
  automodel --> build_model["Build model & tokenizer & frontend"]
  main_fn --> freeze_params["Freeze parameters if configured"]
  main_fn --> mark_lora["Mark LoRA parameters trainable if configured"]
  main_fn --> trainer_ds["Trainer (DeepSpeed version)"]
  trainer_ds --> warp_model["Wrap model with DeepSpeed"]
  trainer_ds --> warp_optim["Wrap optimizer & scheduler with DeepSpeed"]
  trainer_ds --> resume_ckpt["Resume checkpoint"]
  trainer_ds --> train_loop["Training loop"]
```

**Sources:** [funasr/bin/train_ds.py:44-245]()

---

## Data Pipeline for Training

The data pipeline for training is designed to handle large-scale ASR datasets efficiently, supporting distributed data loading and batching strategies.

### Index Dataset (`IndexDSJsonl`)

- Loads and indexes a JSONL dataset for efficient random access.
- Supports splitting large datasets for parallel training shards.

### Dataset Implementations

- **AudioDataset:** Main dataset handling audio and transcriptions, connects with feature frontend and tokenizers.
- **SenseVoiceDataset:** Specialized dataset for multimodal and multi-task training (language id, emotion, events).

### Batch Sampling Strategies

To facilitate efficient batching, several batch sampler classes are registered:

| Sampler Class                      | Batch Type | Description                               | Typical Usage                  |
|-----------------------------------|------------|-------------------------------------------|-------------------------------|
| `CustomDistributedBatchSampler`   | example    | Fixed number of samples per batch         | Simple distributed training   |
| `CustomDistributedDynamicBatchSampler` | token/length | Dynamic batching based on token/frame count | Adaptive GPU memory usage     |
| `CustomDistributedBufferBatchSampler`  | token/length | Buffer-based sorting to batch similar lengths | Better padding efficiency    |
| `EspnetStyleBatchSampler`          | token/length | ESPnet-style batching with length sorting, dynamic batching | ESPnet recipe compatibility |

The **EspnetStyleBatchSampler** batches samples by sorting them based on length and aggregating into batches constrained by target batch size, helping reduce padding and GPU memory waste.

```mermaid
title Data Pipeline Components (Natural to Code Entity)

graph LR
  IndexDS["IndexDSJsonl\n(fun_asr.datasets.audio_datasets.index_ds)"] --> Dataset["AudioDataset / SenseVoiceDataset"]
  Dataset --> BatchSampler["CustomDistributedBatchSampler / EspnetStyleBatchSampler\n(fun_asr.datasets.audio_datasets.samplers)"]
  BatchSampler --> Dataloader["DataloaderMapStyle"]
```

**Sources:** [funasr/datasets/audio_datasets/samplers.py:14-203](), [funasr/datasets/audio_datasets/espnet_samplers.py:13-184](), [funasr/bin/train.py:192-195]()

---

## Training Loop and Components

The core training loop logic is encapsulated in the `Trainer` classes. There are two variants: one for standard training and one for DeepSpeed training.

### Trainer Features:

- Handles **epoch-level training** and validation loops.
- Supports **gradient accumulation** for larger effective batch sizes.
- Implements **mixed precision training** with PyTorch autocast and `GradScaler`.
- Performs **gradient clipping** by norm or value.
- Saves **model checkpoints** periodically.
- Supports **training resume** from checkpoints including optimizer and scheduler state.
- Optionally logs metrics to **TensorBoard** and **Weights & Biases (W&B)**.

### Training and Validation Steps

- `train_epoch()` executes per-batch training, computing loss and gradients, performing optimizer steps.
- `validate_epoch()` runs model evaluation on a validation split without gradient updates.
- Models return a tuple `(loss, stats, weight)` where `stats` contains metrics like accuracy or loss components for logging.

```python
loss, stats, weight = model(**batch)
```

### Checkpointing and Averaging

- Model checkpoints store model, optimizer, scheduler states and tracking metadata.
- Best-N checkpoint averaging is supported via `average_checkpoints()`, saving a smoothed final model improving generalization.

**Sources:** [funasr/train_utils/trainer.py:39-731](), [funasr/train_utils/trainer_ds.py:45-900]()

---

## Fine-tuning Pre-trained Models

Fine-tuning in FunASR integrates smoothly with pretrained models from hubs or local checkpoints.

### Pre-trained Model Loading

- The function `load_pretrained_model()` supports:
  - Flexible key remapping between checkpoint and model state dict keys.
  - Ignoring shape mismatches optionally.
  - Excluding parameters by prefixes.
- Works with local files or OSS buckets transparently.

### Parameter Freezing and LoRA

- Specific parameters or modules can be frozen from training gradients by configuring `freeze_param`.
- LoRA-only fine-tuning is supported by marking only LoRA-related parameters as trainable.

```python
for t in freeze_param:
    for k, p in model.named_parameters():
        if k.startswith(t + ".") or k == t:
            p.requires_grad = False
```

```python
if lora_only:
    mark_only_lora_as_trainable(model, bias=lora_bias)
```

This enables targeted fine-tuning for efficiency or adaptation purposes.

**Sources:** [funasr/bin/train.py:109-126](), [funasr/train_utils/load_pretrained_model.py:14-115]()

---

## Distributed Training

FunASR provides comprehensive distributed training support with the following strategies:

### DistributedDataParallel (DDP)

- Utilizes PyTorch’s built-in DDP.
- Synchronized gradient averaging across GPUs in a single or multiple nodes.
- Default for multi-GPU training when DeepSpeed or FSDP are disabled.

### FullyShardedDataParallel (FSDP)

- For memory-efficient training of large models.
- Automatically shards model parameters and gradients across GPUs.
- Provides customizable wrapping policies.

### DeepSpeed

- Integrates DeepSpeed's ZeRO optimizations for large-scale training.
- Supports mixed precision and optimizer state sharding.
- Configured via JSON config files.
  
```mermaid
title Distributed Training Wrappers (Natural to Code Entity)

graph LR
  TrainerStd["Trainer (funasr/train_utils/trainer.py)"] -->|wrap model| DDP["torch.nn.parallel.DistributedDataParallel"]
  TrainerStd -->|wrap model| FSDP["torch.distributed.fsdp.FullyShardedDataParallel"]
  TrainerDS["Trainer (funasr/train_utils/trainer_ds.py)"] --> DeepSpeed["deepspeed engine"]
```

**Sources:** [funasr/bin/train.py:79-170](), [funasr/bin/train_ds.py:86-99](), [funasr/train_utils/trainer_ds.py:158-160]()

---

## Checkpointing and Model Averaging

FunASR manages checkpoints with sophisticated logic to enhance training robustness:

- Regular checkpoint saving includes model, optimizer, scheduler states.
- Checkpoints are ranked by configured metric (accuracy or loss) to track best models.
- Supports averaging top-N best checkpoints for final deployment.

```mermaid
title Checkpoint Management Flow

graph TB
  Trainer["Trainer"] --> SaveCheckpoint["save_checkpoint()"]
  SaveCheckpoint --> CheckpointFile["Checkpoint File (model.pt)"]
  Trainer --> AverageModels["average_checkpoints()"]
  AverageModels --> AveragedModel["Averaged Model (model.pt.avg)"]
  Trainer --> ResumeCheckpoint["resume_checkpoint()"]
```

**Sources:** [funasr/train_utils/trainer.py:148-333](), [funasr/train_utils/average_nbest_models.py:1-150]()

---

## Training Monitoring

### Logging

- Console logs training metrics every configurable number of steps.
- Metrics include loss, accuracy, GPU memory usage, gradient norms.

### TensorBoard

- Metrics and learning rates are logged with `tensorboardX` to the output directory.

### Weights & Biases (W&B)

- Optional cloud-based monitoring enabled via configuration flags.
- Logs all metrics, gradients, and model checkpoints.

**Sources:** [funasr/train_utils/trainer.py:135-146](), [funasr/train_utils/trainer_ds.py:149-154]()

---

## See Also

- 8.1 [Training Configuration](#8.1)
- 8.2 [Distributed Training](#8.2)
- 8.3 [Fine-tuning Pre-trained Models](#8.3)
- 8.4 [Data Preparation](#8.4)

---

*This page summarizes the training and fine-tuning infrastructure in FunASR, bridging the high-level concepts to specific code entities.*

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [docs/tutorial/Tables.md](docs/tutorial/Tables.md)
- [docs/tutorial/Tables_zh.md](docs/tutorial/Tables_zh.md)
- [examples/aishell/branchformer/conf/branchformer_12e_6d_2048_256.yaml](examples/aishell/branchformer/conf/branchformer_12e_6d_2048_256.yaml)
- [examples/aishell/conformer/conf/conformer_12e_6d_2048_256.yaml](examples/aishell/conformer/conf/conformer_12e_6d_2048_256.yaml)
- [examples/aishell/e_branchformer/conf/e_branchformer_12e_6d_2048_256.yaml](examples/aishell/e_branchformer/conf/e_branchformer_12e_6d_2048_256.yaml)
- [examples/aishell/paraformer/conf/paraformer_conformer_12e_6d_2048_256.yaml](examples/aishell/paraformer/conf/paraformer_conformer_12e_6d_2048_256.yaml)
- [examples/aishell/transformer/conf/transformer_12e_6d_2048_256.yaml](examples/aishell/transformer/conf/transformer_12e_6d_2048_256.yaml)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/branchformer/template.yaml](funasr/models/branchformer/template.yaml)
- [funasr/models/e_branchformer/template.yaml](funasr/models/e_branchformer/template.yaml)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



This page provides a detailed technical explanation of the training configuration system in FunASR. It covers the configuration structure, hyperparameter definitions, data flow from configuration to the training engine, and setup for different model types and distributed environments.

## Overview

FunASR utilizes a hierarchical configuration system primarily managed through [Hydra](https://hydra.cc/) and [OmegaConf](https://omegaconf.readthedocs.io/). The training process is orchestrated by `funasr/bin/train.py` (standard training) or `funasr/bin/train_ds.py` (DeepSpeed/distributed-optimized training), which ingest configuration files and command-line overrides to instantiate models, optimizers, schedulers, and dataloaders.

**Sources:** [funasr/bin/train.py:41-61](), [funasr/bin/train_ds.py:75-95]()

## Configuration Structure

The configuration is categorized into several functional blocks. When using the command line, these blocks are accessed via the `++` prefix (e.g., `++train_conf.max_epoch=50`).

| Category | Key Code Entities | Description |
| :--- | :--- | :--- |
| **Model** | `model`, `model_conf` | Defines the architecture type and structural parameters (layers, heads, dims). |
| **Training** | `train_conf` | Hyperparameters for the training loop, checkpointing, and precision. |
| **Dataset** | `dataset_conf` | Data loading strategies, batching types, and worker settings. |
| **Optimizer** | `optim`, `optim_conf` | Choice of optimizer (Adam, AdamW, etc.) and its parameters. |
| **Scheduler** | `scheduler`, `scheduler_conf` | LR scheduling logic (WarmupLR, TriStageLR, etc.). |

**Sources:** [funasr/bin/train.py:177-195](), [funasr/bin/train_ds.py:175-201](), [docs/tutorial/Tables_zh.md:116-198]()

### Configuration Flow to Code Entities

The following diagram maps configuration categories to the specific classes and functions they initialize within the codebase.

**Configuration Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space_(Config)"
        C_Model["model / model_conf"]
        C_Train["train_conf"]
        C_Data["dataset_conf"]
        C_Optim["optim / optim_conf"]
        C_Sched["scheduler / scheduler_conf"]
    end

    subgraph "Code_Entity_Space_(Implementation)"
        E_AutoModel["AutoModel (funasr/auto/auto_model.py)"]
        E_Trainer["Trainer (funasr/train_utils/trainer.py)"]
        E_Dataloader["dataloader_classes (funasr/register/tables.py)"]
        E_OptimClass["optim_classes (funasr/optimizers/__init__.py)"]
        E_SchedClass["scheduler_classes (funasr/schedulers/__init__.py)"]
    end

    C_Model -.->|instantiates| E_AutoModel
    C_Train -.->|configures| E_Trainer
    C_Data -.->|instantiates| E_Dataloader
    C_Optim -.->|initializes| E_OptimClass
    C_Sched -.->|initializes| E_SchedClass
```

**Sources:** [funasr/bin/train.py:90-195](), [funasr/bin/train_ds.py:140-201]()

## Training Engine and Hyperparameters

The training logic is encapsulated in the `Trainer` class. There are two primary implementations:
1. `funasr.train_utils.trainer.Trainer`: Standard trainer supporting Single-GPU, DDP, and FSDP. [funasr/train_utils/trainer.py:39-64]()
2. `funasr.train_utils.trainer_ds.Trainer`: Optimized trainer supporting DeepSpeed and complex distributed setups. [funasr/train_utils/trainer_ds.py:45-73]()

### Key Hyperparameters in `train_conf`

| Parameter | Code Reference | Default | Impact |
| :--- | :--- | :--- | :--- |
| `max_epoch` | `self.max_epoch` | 100 | Total passes over the dataset. |
| `accum_grad` | `self.accum_grad` | 1 | Steps to accumulate gradients before an optimizer update. |
| `grad_clip` | `self.grad_clip` | 10.0 | Maximum norm for gradient clipping. |
| `use_fp16` | `self.use_fp16` | False | Enables mixed-precision training via `GradScaler`. |
| `log_interval` | `self.log_interval` | 50 | Frequency of logging to console/TensorBoard. |
| `keep_nbest_models` | `self.keep_nbest_models` | 500 | Number of top checkpoints to retain on disk. |
| `avg_nbest_model` | `self.avg_nbest_model` | 10 | Number of best models to average for the final output. |

**Sources:** [funasr/train_utils/trainer.py:85-109](), [funasr/train_utils/trainer_ds.py:101-120]()

### Optimizer and Scheduler Setup

FunASR uses a registry-based system to build optimizers and schedulers.
- **Optimizers**: Built using `optim_classes` registry in `funasr/optimizers/`. [funasr/bin/train.py:177-181]()
- **Schedulers**: Built using `scheduler_classes` registry in `funasr/schedulers/`. [funasr/bin/train.py:184-188]()

## Dataset and Batching Configuration

The `dataset_conf` block controls how data is fed into the model. FunASR supports complex batching strategies to handle variable-length audio efficiently.

### Batching Types (`batch_type`)
- **`example`**: Each batch contains a fixed number of samples regardless of length. [funasr/datasets/audio_datasets/samplers.py:29-30]()
- **`token`**: Dynamic batching where the number of samples is determined by the total sum of source and target tokens (or frames). [funasr/datasets/audio_datasets/espnet_samplers.py:139-142]()
- **`length`**: Dynamic batching based solely on the source audio length. [funasr/datasets/audio_datasets/espnet_samplers.py:144]()

### Data Flow Architecture

**Data Loading and Batching Pipeline**
```mermaid
graph LR
    subgraph "Data_Storage"
        JSONL["JSONL Files (IndexDSJsonlRankFull)"]
    end

    subgraph "Sampling_Logic"
        Sampler["BatchSampler / EspnetStyleBatchSampler"]
        Buffer["Sort Buffer (sort_size)"]
    end

    subgraph "Loading"
        Loader["dataloader_class (funasr/register/tables.py)"]
    end

    JSONL --> Sampler
    Sampler --> Buffer
    Buffer --> Loader
    Loader --> TrainingStep["Model Forward Pass"]
```

**Sources:** [funasr/datasets/audio_datasets/samplers.py:14-47](), [funasr/datasets/audio_datasets/espnet_samplers.py:13-32](), [funasr/datasets/audio_datasets/index_ds.py:13-16]()

## Model-Specific Configurations

### Paraformer Family
Paraformer models typically use structural configurations for the encoder and predictor.
- `model_conf.length_normalized_loss`: Whether to normalize loss by length. [docs/tutorial/Tables_zh.md:137]()
- `frontend_conf.lfr_m` and `lfr_n`: Contextual frame settings for Low Frame Rate (LFR) processing. [docs/tutorial/Tables_zh.md:155-156]()

### LoRA (Low-Rank Adaptation)
For fine-tuning, FunASR supports LoRA. If `lora_only` is set to `True`, the trainer uses `mark_only_lora_as_trainable` to freeze base model parameters and only train the low-rank adapters.
- `lora_only`: `True` [funasr/bin/train.py:122-126]()
- `lora_bias`: `none`, `all`, or `lora_only` [funasr/bin/train.py:124-126]()

**Sources:** [funasr/bin/train.py:122-126](), [funasr/bin/train_ds.py:167-171]()

## Distributed Training Configuration

FunASR supports multiple distributed backends. The choice is made in the training script based on environment variables and `train_conf`.

### DDP (Distributed Data Parallel)
Enabled if `WORLD_SIZE > 1`. Uses standard PyTorch DDP. [funasr/bin/train.py:80-84]()
- `find_unused_parameters`: Configurable via `train_conf`. [funasr/bin/train.py:135-138]()

### FSDP (Fully Sharded Data Parallel)
Enabled via `++use_fsdp=True`. It shards model parameters, gradients, and optimizer states to reduce memory footprint. [funasr/bin/train.py:81]()
- `auto_wrap_policy`: FunASR provides a `custom_auto_wrap_policy` based on parameter count (default `min_num_params=1e5`). [funasr/bin/train.py:142-170]()

### DeepSpeed
Used via `funasr/bin/train_ds.py` and `++use_deepspeed=True`. Requires a DeepSpeed configuration JSON. [funasr/bin/train_ds.py:124-126]()
- `deepspeed_config`: Path to the `.json` config file. [funasr/train_utils/trainer_ds.py:159]()

**Sources:** [funasr/bin/train.py:79-86](), [funasr/bin/train_ds.py:124-133](), [funasr/train_utils/trainer_ds.py:158-159]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/aishell/branchformer/run.sh](examples/aishell/branchformer/run.sh)
- [examples/aishell/conformer/run.sh](examples/aishell/conformer/run.sh)
- [examples/aishell/e_branchformer/run.sh](examples/aishell/e_branchformer/run.sh)
- [examples/aishell/paraformer/run.sh](examples/aishell/paraformer/run.sh)
- [examples/aishell/transformer/run.sh](examples/aishell/transformer/run.sh)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/preprocessor.py](funasr/datasets/audio_datasets/preprocessor.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



This document describes FunASR's distributed training infrastructure, including the supported parallelism strategies, data distribution mechanisms, and checkpoint management. Distributed training enables model training across multiple GPUs and multiple nodes to accelerate training and handle larger models.

---

## Overview

FunASR supports three primary distributed training strategies:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| **DDP** (DistributedDataParallel) | Data parallel training with full model replication per GPU. | Standard multi-GPU training for models that fit in GPU memory. |
| **FSDP** (FullyShardedDataParallel) | Shards model parameters, gradients, and optimizer states across ranks. | Very large models that exceed single GPU memory capacity. |
| **DeepSpeed** | Integration with Microsoft's optimization library for ZeRO stages. | Advanced memory efficiency and speed optimizations for large-scale training. |

All strategies utilize the PyTorch `torch.distributed` backend (typically NCCL for GPU communication) and support multi-node execution through standard environment variable configuration.

Sources: [funasr/bin/train.py:79-85](), [funasr/bin/train_ds.py:124-134]()

---

## Architecture Overview

The distributed training system bridges the gap between high-level configuration and low-level communication primitives.

### Distributed Training Flow

```mermaid
graph TB
    subgraph "Process_Initialization"
        LAUNCHER["torchrun / deepspeed launcher"]
        DIST_INIT["dist.init_process_group()"]
        SET_DEV["torch.cuda.set_device(local_rank)"]
    end
    
    subgraph "Model_Preparation"
        AUTO_MODEL["AutoModel instantiation"]
        WRAPPING_LOGIC{"Strategy?"}
        DDP_WRAP["DDP(model)"]
        FSDP_WRAP["FSDP(model, auto_wrap_policy)"]
        DS_INIT["trainer.warp_model(model)"]
    end
    
    subgraph "Data_Handling"
        SAMPLER["CustomDistributedBatchSampler"]
        DATALOADER["DataloaderMapStyle"]
    end

    LAUNCHER --> DIST_INIT
    DIST_INIT --> SET_DEV
    SET_DEV --> AUTO_MODEL
    AUTO_MODEL --> WRAPPING_LOGIC
    WRAPPING_LOGIC -- "use_ddp" --> DDP_WRAP
    WRAPPING_LOGIC -- "use_fsdp" --> FSDP_WRAP
    WRAPPING_LOGIC -- "use_deepspeed" --> DS_INIT
    
    DDP_WRAP --> SAMPLER
    FSDP_WRAP --> SAMPLER
    DS_INIT --> SAMPLER
```

**Diagram: System Initialization and Model Wrapping**

Sources: [funasr/bin/train.py:76-170](), [funasr/bin/train_ds.py:110-190](), [funasr/datasets/audio_datasets/samplers.py:50-80]()

---

## Training Scripts

### DDP and FSDP (train.py)

The standard entry point for DDP and FSDP is [funasr/bin/train.py](). It detects the distributed environment via `WORLD_SIZE` and `LOCAL_RANK` environment variables.

*   **DDP Wrapping**: The model is moved to the specific GPU and wrapped using `torch.nn.parallel.DistributedDataParallel`. [funasr/bin/train.py:130-138]()
*   **FSDP Wrapping**: Uses a `custom_auto_wrap_policy` that shards modules based on parameter count (default threshold `1e5`) and ensures `requires_grad` uniformity. [funasr/bin/train.py:142-170]()

### DeepSpeed (train_ds.py)

For DeepSpeed, [funasr/bin/train_ds.py]() is used. It initializes the distributed backend via `deepspeed.init_distributed()` and uses the `Trainer` class from `funasr.train_utils.trainer_ds` to handle model sharding and optimizer state management. [funasr/bin/train_ds.py:124-126](), [funasr/bin/train_ds.py:175-189]()

---

## Trainer Classes

FunASR utilizes specialized `Trainer` classes to abstract the complexities of distributed optimization and checkpointing.

### Core Trainer (DDP/FSDP)
Defined in [funasr/train_utils/trainer.py](), this class manages the standard training loop.

*   **Gradient Accumulation**: Supports `accum_grad` to simulate larger batch sizes by skipping optimizer steps. [funasr/train_utils/trainer.py:107]()
*   **Mixed Precision**: Implements `maybe_autocast` to support FP16 and BF16 training via `torch.cuda.amp.autocast`. [funasr/train_utils/trainer.py:25-36]()
*   **Distributed Coordination**: Uses `dist.get_rank()` and `dist.get_world_size()` to manage logging and I/O. [funasr/train_utils/trainer.py:111-119]()

### DeepSpeed Trainer
Defined in [funasr/train_utils/trainer_ds.py](), this class extends functionality for DeepSpeed engines.

*   **Model Sharding**: Handles the specific `warp_model` logic required for DeepSpeed initialization, utilizing `deepspeed.initialize`. [funasr/bin/train_ds.py:189](), [funasr/train_utils/trainer_ds.py:158]()
*   **Autocast Logic**: Specifically handles `cache_enabled=False` for DeepSpeed mixed precision within the `maybe_autocast` context manager. [funasr/train_utils/trainer_ds.py:27-43]()

---

## Distributed Data Loading

Data must be sharded across ranks to ensure that each GPU processes a unique subset of the dataset.

### Sampler Logic

```mermaid
graph LR
    subgraph "Sampler_Entity_Space"
        DS["Dataset (DataloaderMapStyle)"]
        SAMP["CustomDistributedBatchSampler"]
        REPLICAS["num_replicas (dist.get_world_size)"]
        RANK["rank (dist.get_rank)"]
    end

    DS --> SAMP
    REPLICAS --> SAMP
    RANK --> SAMP
    SAMP -- "indices[rank::num_replicas]" --> BATCHES["Batches per Rank"]
```

**Diagram: Data Sharding in CustomDistributedBatchSampler**

FunASR provides several distributed samplers registered in `tables`:
*   **CustomDistributedBatchSampler**: Handles standard fixed-batch sharding. [funasr/datasets/audio_datasets/samplers.py:50-145]()
*   **EspnetStyleBatchSampler**: Implements dynamic batching where the number of samples per batch is determined by the total token count (`source_len + target_len * 1.2`). [funasr/datasets/audio_datasets/espnet_samplers.py:41-184]()

Sources: [funasr/datasets/audio_datasets/samplers.py:124](), [funasr/datasets/audio_datasets/espnet_samplers.py:137-142](), [funasr/register.py:20]()

---

## Checkpoint Management

### Distributed Saving
To prevent file corruption and redundant I/O, only the master process (`rank == 0`) saves the full model state.

*   **Standard Save**: `Trainer.save_checkpoint()` captures `state_dict`, `optimizer`, and `scheduler` states. [funasr/train_utils/trainer.py:169-183]()
*   **Model Averaging**: After training, `average_checkpoints` can be used to average the last $N$ checkpoints (or best $N$ based on accuracy/loss) to improve model robustness. [funasr/train_utils/average_nbest_models.py:61-97]()

### Checkpoint Averaging Flow
1.  Identify the $N$ best checkpoints using metrics like `val_acc_step_or_epoch`. [funasr/train_utils/average_nbest_models.py:32-37]()
2.  Load `state_dict` for each using `torch.load`. [funasr/train_utils/average_nbest_models.py:71-73]()
3.  Perform `torch.mean` for floating point tensors and `sum` for integer tensors to create the averaged model. [funasr/train_utils/average_nbest_models.py:84-94]()

Sources: [funasr/train_utils/trainer.py:169-183](), [funasr/train_utils/average_nbest_models.py:19-97]()

---

## Launch Configuration

Distributed training is typically executed using `torchrun` in shell scripts.

**Example Shell Configuration (Paraformer):**
```bash
# [examples/aishell/paraformer/run.sh:115-128]()
gpu_num=$(echo $CUDA_VISIBLE_DEVICES | awk -F "," '{print NF}')
torchrun \
--nnodes 1 \
--nproc_per_node ${gpu_num} \
--master_port ${master_port} \
../../../funasr/bin/train.py \
--config-path "${workspace}/conf" \
--config-name "${config}" \
++train_data_set_list="${feats_dir}/data/${train_set}/audio_datasets.jsonl" \
++output_dir="${exp_dir}/exp/${model_dir}"
```

Sources: [examples/aishell/paraformer/run.sh:115-128](), [examples/aishell/conformer/run.sh:117-128]()

---

# Page: Fine-tuning Pre-trained Models

# Fine-tuning Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial/README.md](docs/tutorial/README.md)
- [docs/tutorial/README_zh.md](docs/tutorial/README_zh.md)
- [docs/vllm_guide.md](docs/vllm_guide.md)
- [docs/vllm_guide_zh.md](docs/vllm_guide_zh.md)
- [docs/vllm_guide_zh_v2.md](docs/vllm_guide_zh_v2.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [examples/industrial_data_pretraining/bicif_paraformer/finetune.sh](examples/industrial_data_pretraining/bicif_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/contextual_paraformer/finetune.sh](examples/industrial_data_pretraining/contextual_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh](examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_vicuna_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_vicuna_linear.yaml)
- [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune.sh](examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune.sh)
- [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh](examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh)
- [examples/industrial_data_pretraining/paraformer-zh-spk/README_zh.md](examples/industrial_data_pretraining/paraformer-zh-spk/README_zh.md)
- [examples/industrial_data_pretraining/paraformer/README.md](examples/industrial_data_pretraining/paraformer/README.md)
- [examples/industrial_data_pretraining/paraformer/README_zh.md](examples/industrial_data_pretraining/paraformer/README_zh.md)
- [examples/industrial_data_pretraining/paraformer/finetune.sh](examples/industrial_data_pretraining/paraformer/finetune.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/README_zh.md](examples/industrial_data_pretraining/paraformer_streaming/README_zh.md)
- [examples/industrial_data_pretraining/paraformer_streaming/finetune.sh](examples/industrial_data_pretraining/paraformer_streaming/finetune.sh)
- [examples/industrial_data_pretraining/seaco_paraformer/finetune.sh](examples/industrial_data_pretraining/seaco_paraformer/finetune.sh)
- [examples/industrial_data_pretraining/sense_voice/finetune.sh](examples/industrial_data_pretraining/sense_voice/finetune.sh)
- [funasr/datasets/llm_datasets_vicuna/__init__.py](funasr/datasets/llm_datasets_vicuna/__init__.py)
- [funasr/optimizers/__init__.py](funasr/optimizers/__init__.py)
- [funasr/schedulers/__init__.py](funasr/schedulers/__init__.py)
- [model_zoo/readme_zh.md](model_zoo/readme_zh.md)
- [runtime/docs/aliyun_server_tutorial.md](runtime/docs/aliyun_server_tutorial.md)
- [runtime/grpc/Readme.md](runtime/grpc/Readme.md)
- [tests/test_docs_funasr_install_commands.py](tests/test_docs_funasr_install_commands.py)
- [tests/test_fun_asr_nano_lora_injection.py](tests/test_fun_asr_nano_lora_injection.py)
- [tests/test_markdown_relative_links.py](tests/test_markdown_relative_links.py)
- [tests/test_vllm_model_source_docs.py](tests/test_vllm_model_source_docs.py)

</details>



This page describes the process of fine-tuning pre-trained ASR models in FunASR on custom datasets. Fine-tuning adapts a pre-trained model to specific domains, accents, or vocabularies by continuing training with domain-specific data.

**Scope**: This page covers model loading, parameter configuration for fine-tuning, training execution, and model evaluation. For general training configuration parameters, see [Training Configuration](#8.1). For distributed training setup, see [Distributed Training](#8.2). For data format requirements, see [Data Preparation](#8.4).

---

## Fine-tuning Workflow

Fine-tuning in FunASR involves loading a pre-trained model checkpoint and continuing training with custom data. The pre-trained model provides initialization that typically requires fewer training epochs and achieves better performance than training from scratch.

### Fine-tuning Process Flow

```mermaid
flowchart TD
    PreTrained["Pre-trained Model<br/>(ModelScope/HuggingFace/Local)"]
    LoadModel["Load Model<br/>++model=model_name"]
    CustomData["Custom Dataset<br/>train.jsonl, val.jsonl"]
    FinetuneConfig["Fine-tune Configuration<br/>lr, batch_size, epochs"]
    
    TrainScript["train_ds.py"]
    Training["Training Loop<br/>Forward, Backward, Optimize"]
    Validation["Validation<br/>Compute loss/acc"]
    
    Checkpoints["Checkpoints<br/>model.pt, optimizer states"]
    NBestModels["N-best Models<br/>Sorted by acc/loss"]
    Averaging["Model Averaging<br/>Average top-n models"]
    
    FinalModel["Fine-tuned Model<br/>configuration.json, model.pt"]
    Inference["Inference<br/>AutoModel.generate()"]
    
    PreTrained --> LoadModel
    CustomData --> FinetuneConfig
    LoadModel --> FinetuneConfig
    FinetuneConfig --> TrainScript
    
    TrainScript --> Training
    Training --> Validation
    Validation --> Checkpoints
    
    Checkpoints --> NBestModels
    NBestModels --> Averaging
    Averaging --> FinalModel
    
    FinalModel --> Inference
```

**Sources**: [examples/industrial_data_pretraining/paraformer/finetune.sh:1-82](), [examples/industrial_data_pretraining/paraformer/README_zh.md:194-210]()

---

## Loading Pre-trained Models

FunASR supports loading pre-trained models from multiple sources through the `++model` parameter.

### Model Source Options

| Model Source | Syntax | Example | Description |
|--------------|--------|---------|-------------|
| ModelScope Hub | Model ID | `iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` | Auto-downloads from ModelScope [examples/industrial_data_pretraining/paraformer/finetune.sh:13]() |
| HuggingFace Hub | Model ID with `hub=hf` | `FunAudioLLM/Fun-ASR-Nano-2512` + `++hub=hf` | Downloads from HuggingFace [docs/tutorial/README.md:117]() |
| Local Path | Absolute/relative path | `/path/to/model_dir` | Uses locally saved model [docs/tutorial/README.md:42]() |
| Git Clone | Local path after cloning | `./modelscope_models/model_name` | Manual git clone approach [examples/industrial_data_pretraining/paraformer/finetune.sh:16-19]() |

### Model Loading Mechanism

```mermaid
flowchart LR
    subgraph "User Input"
        ModelParam["++model parameter"]
    end
    
    subgraph "Model Resolution"
        CheckLocal["Check if local path"]
        CheckHub["Determine hub (ms/hf)"]
        Download["download_from_hub"]
        Cache["Local cache<br/>~/.cache/modelscope<br/>~/.cache/huggingface"]
    end
    
    subgraph "Model Files"
        ConfigYAML["config.yaml<br/>Model architecture config"]
        ModelPT["model.pt<br/>Pre-trained weights"]
        TokenList["tokens.txt<br/>Vocabulary"]
        CMVN["am.mvn<br/>Feature normalization"]
    end
    
    subgraph "Training Initialization"
        TrainDS["train_ds.py"]
        InitParam["++init_param"]
        LoadWeights["Load pre-trained weights"]
    end
    
    ModelParam --> CheckLocal
    CheckLocal -->|Remote| CheckHub
    CheckLocal -->|Local| ModelPT
    CheckHub --> Download
    Download --> Cache
    Cache --> ConfigYAML
    Cache --> ModelPT
    Cache --> TokenList
    Cache --> CMVN
    
    ModelPT --> InitParam
    InitParam --> TrainDS
    TrainDS --> LoadWeights
```

**Sources**: [examples/industrial_data_pretraining/paraformer/finetune.sh:10-19](), [docs/tutorial/README.md:40-48](), [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh:67]()

---

## Fine-tuning Configuration

Fine-tuning inherits the pre-trained model's architecture and initial weights but uses custom training hyperparameters optimized for the target domain.

### Essential Fine-tuning Parameters

```mermaid
graph TB
    subgraph "Model Loading"
        Model["++model<br/>Pre-trained model ID or path"]
    end
    
    subgraph "Data Configuration"
        TrainData["++train_data_set_list<br/>Path to train.jsonl"]
        ValidData["++valid_data_set_list<br/>Path to val.jsonl"]
    end
    
    subgraph "Batch Configuration"
        BatchType["++dataset_conf.batch_type<br/>token/example/length"]
        BatchSize["++dataset_conf.batch_size<br/>Tokens or samples per batch"]
        NumWorkers["++dataset_conf.num_workers<br/>Data loading threads"]
    end
    
    subgraph "Training Schedule"
        MaxEpoch["++train_conf.max_epoch<br/>Total epochs (50 default)"]
        LR["++optim_conf.lr<br/>Learning rate (0.0002 typical)"]
        LogInterval["++train_conf.log_interval<br/>Steps between logs"]
    end
    
    subgraph "Checkpointing"
        SaveInterval["++train_conf.save_checkpoint_interval<br/>Steps between saves (2000)"]
        ValidInterval["++train_conf.validate_interval<br/>Steps between validation (2000)"]
        KeepNBest["++train_conf.keep_nbest_models<br/>Keep top N models (20)"]
        AvgNBest["++train_conf.avg_nbest_model<br/>Average top N models (10)"]
    end
    
    subgraph "Output"
        OutputDir["++output_dir<br/>Experiment output path"]
    end
    
    Model --> TrainData
    TrainData --> ValidData
    ValidData --> BatchType
    BatchType --> BatchSize
    BatchSize --> NumWorkers
    NumWorkers --> MaxEpoch
    MaxEpoch --> LR
    LR --> LogInterval
    LogInterval --> SaveInterval
    SaveInterval --> ValidInterval
    ValidInterval --> KeepNBest
    KeepNBest --> AvgNBest
    AvgNBest --> OutputDir
```

### Typical Fine-tuning Script Structure

The following command structure shows parameter passing to the training script [examples/industrial_data_pretraining/paraformer/finetune.sh:59-82]():

```bash
torchrun --nnodes 1 --nproc_per_node ${gpu_num} \
../../../funasr/bin/train_ds.py \
++model="${model_name_or_model_dir}" \
++train_data_set_list="${train_data}" \
++valid_data_set_list="${val_data}" \
++dataset_conf.batch_size=6000 \
++dataset_conf.batch_type="token" \
++dataset_conf.num_workers=4 \
++train_conf.max_epoch=50 \
++train_conf.log_interval=1 \
++train_conf.validate_interval=2000 \
++train_conf.save_checkpoint_interval=2000 \
++train_conf.keep_nbest_models=20 \
++train_conf.avg_nbest_model=10 \
++optim_conf.lr=0.0002 \
++output_dir="${output_dir}"
```

**Sources**: [examples/industrial_data_pretraining/paraformer/finetune.sh:59-82](), [examples/industrial_data_pretraining/sense_voice/finetune.sh:48-69]()

### Parameter Inheritance and Override

Any parameter in the pre-trained model's configuration can be overridden using the `++param=value` syntax. Parameters not explicitly overridden retain their pre-trained values [docs/tutorial/README.md:48]().

---

## Selective Module Fine-tuning (Freezing)

For different data scales, it is recommended to freeze specific parts of the model to avoid overfitting.

### Recommended Strategies
| Data Scale | Recommended Strategy | Configuration |
|------------|----------------------|---------------|
| < 1000 hrs | Fine-tune Adaptor only | `audio_adaptor_conf.freeze=false` [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:92]() |
| < 5000 hrs | Fine-tune Encoder + Adaptor | `audio_encoder_conf.freeze=false`, `audio_adaptor_conf.freeze=false` [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:93]() |
| > 10000 hrs | Full parameter fine-tuning | All `freeze=false` [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:94]() |

**Sources**: [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:80-94](), [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md:80-94]()

---

## LoRA Fine-tuning

For Large Language Model (LLM) based ASR models like `Fun-ASR-Nano`, LoRA (Low-Rank Adaptation) provides an efficient alternative to full fine-tuning by injecting trainable adapters into the LLM layers.

### LoRA Implementation Details
- **Target Layers**: Typically `q_proj` and `v_proj` in the LLM [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:99]().
- **Activation**: Set `llm_conf.use_lora=true` [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:107]().
- **Freeze Mode**: Use `lora_only=true` to freeze all non-LoRA parameters (Encoder, Adaptor, CTC) [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:109]().

### Configuration Example
```bash
bash lora_finetune.sh \
++llm_conf.lora_conf.r=32 \
++llm_conf.lora_conf.lora_alpha=16
```
**Sources**: [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:96-128](), [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh:1-20]()

---

## Fine-tuning Execution

### Directory Structure

After starting fine-tuning, the output directory contains training artifacts [examples/industrial_data_pretraining/paraformer/finetune.sh:41-47]():

```
output_dir/
├── config.yaml                          # Merged configuration
├── log.txt                              # Training log
├── checkpoint/
│   ├── model.pt.ep0.step1000           # Checkpoint at epoch 0, step 1000
│   ├── valid.acc.best.lst              # List of best models by accuracy
│   └── ...
└── configuration.json                   # Generated config for inference
```

### Training Process

The training script `funasr/bin/train_ds.py` manages the fine-tuning loop:

1. **Initialization**: Loads pre-trained model and merges configurations [examples/industrial_data_pretraining/paraformer/finetune.sh:61]().
2. **Training Loop**: Processes batches, computes loss, updates weights [examples/industrial_data_pretraining/paraformer/finetune.sh:72-73]().
3. **Validation**: Periodically evaluates on validation set [examples/industrial_data_pretraining/paraformer/finetune.sh:75]().
4. **Checkpointing**: Saves model at specified intervals [examples/industrial_data_pretraining/paraformer/finetune.sh:76]().
5. **Model Selection**: Tracks n-best models by validation metric [examples/industrial_data_pretraining/paraformer/finetune.sh:77-78]().

---

## Model Evaluation and Averaging

### N-best Model Selection

FunASR automatically tracks the best-performing models during training based on validation metrics.

```mermaid
flowchart TD
    Training["Training Step"]
    Validation["Validation Evaluation<br/>++train_conf.validate_interval"]
    ComputeMetric["Compute Metric<br/>(acc or loss)"]
    
    CheckNBest{"Is model in<br/>top N?"}
    UpdateList["Update valid.acc.best.lst"]
    
    KeepModels["Keep top N models<br/>++train_conf.keep_nbest_models"]
    
    Training --> Validation
    Validation --> ComputeMetric
    ComputeMetric --> CheckNBest
    
    CheckNBest -->|Yes| UpdateList
    CheckNBest -->|No| Training
    UpdateList --> KeepModels
    KeepModels --> Training
```

Parameters controlling model selection:

- `++train_conf.avg_keep_nbest_models_type`: Metric for ranking (e.g., `loss`) [examples/industrial_data_pretraining/seaco_paraformer/finetune.sh:76]().
- `++train_conf.keep_nbest_models`: Maximum number of checkpoints to retain (default: 20) [examples/industrial_data_pretraining/paraformer/finetune.sh:77]().

**Sources**: [examples/industrial_data_pretraining/paraformer/finetune.sh:75-77](), [examples/industrial_data_pretraining/seaco_paraformer/finetune.sh:74-77]()

### Model Averaging

After training, the top-N models are averaged to produce the final model:

```mermaid
flowchart LR
    subgraph "N-best Models"
        Model1["model.pt.ep10.step5000"]
        Model2["model.pt.ep12.step6000"]
        ModelN["...<br/>Top N models"]
    end
    
    subgraph "Averaging Process"
        SelectTopN["Select top N models<br/>++train_conf.avg_nbest_model"]
        AvgWeights["Average model weights"]
    end
    
    subgraph "Output"
        AveragedModel["valid.acc.ave_10best.pt"]
        ConfigJSON["configuration.json"]
    end
    
    Model1 --> SelectTopN
    Model2 --> SelectTopN
    ModelN --> SelectTopN
    
    SelectTopN --> AvgWeights
    AvgWeights --> AveragedModel
    AveragedModel --> ConfigJSON
```

**Parameter**: `++train_conf.avg_nbest_model=10` (default: average top 10 models) [examples/industrial_data_pretraining/paraformer/finetune.sh:78]().

---

## Testing Fine-tuned Models

### Testing with configuration.json

If the training process generated `configuration.json` in the output directory, the fine-tuned model can be used directly with the `AutoModel` API [docs/tutorial/README.md:29-35]():

**Python API**:
```python
from funasr import AutoModel

# Load from the local output directory
model = AutoModel(model="./outputs")
res = model.generate(input="test.wav")
print(res)
```

**Sources**: [docs/tutorial/README.md:29-48](), [examples/industrial_data_pretraining/paraformer/README_zh.md:26-32]()

---

## Fine-tuning Best Practices

### Learning Rate Selection

For fine-tuning, use a learning rate lower than pre-training. Typical values range from `0.0001` to `0.0002` [examples/industrial_data_pretraining/paraformer/finetune.sh:81](), [examples/industrial_data_pretraining/llm_asr/demo_train_or_finetune2.sh:66]().

### Batch Size Tuning

Use dynamic batching with `batch_type="token"` for efficient memory usage [examples/industrial_data_pretraining/paraformer/finetune.sh:68-70]():

```bash
++dataset_conf.batch_type="token" \
++dataset_conf.batch_size=6000
```

### LoRA Deployment
Fine-tuned LoRA checkpoints work directly with `decode.py`. The forward pass automatically adds the adapter output to base weights [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:131](). To fold adapters into base weights for production, compute $W' = W + (\frac{\alpha}{r}) \cdot B A$ [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:133]().

**Sources**: [examples/industrial_data_pretraining/paraformer/finetune.sh:68-81](), [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md:130-135]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/list/train_emo.txt](data/list/train_emo.txt)
- [data/list/train_event.txt](data/list/train_event.txt)
- [data/list/train_text_language.txt](data/list/train_text_language.txt)
- [docs/images/wechat.png](docs/images/wechat.png)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2jsonl.py](funasr/datasets/audio_datasets/scp2jsonl.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/sensevoice2jsonl.py](funasr/datasets/audio_datasets/sensevoice2jsonl.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/mossformer/mossformer_encoder.py](funasr/models/mossformer/mossformer_encoder.py)
- [funasr/schedulers/lambdalr_cus.py](funasr/schedulers/lambdalr_cus.py)
- [funasr/tokenizer/abs_tokenizer.py](funasr/tokenizer/abs_tokenizer.py)
- [funasr/tokenizer/build_tokenizer.py](funasr/tokenizer/build_tokenizer.py)
- [funasr/tokenizer/phoneme_tokenizer.py](funasr/tokenizer/phoneme_tokenizer.py)
- [funasr/tokenizer/word_tokenizer.py](funasr/tokenizer/word_tokenizer.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

This document describes the data preparation system in FunASR for both training and inference. It covers the supported data formats, format conversion utilities, dataset indexing mechanisms, and the pipeline for transforming raw audio and text into structured formats suitable for model consumption. FunASR primarily uses a JSONL (JSON Lines) format for training to accommodate rich metadata, while supporting Kaldi-style formats for legacy compatibility and organization.

---

## Data Format Requirements

FunASR supports multiple data formats for different use cases. The primary formats are JSONL for training and various input formats for inference.

### JSONL Format (Training)

The JSONL format is the standard data format for training in FunASR. Each line contains a JSON object representing one sample. This format allows for easy extension to multi-modal or multi-task data (e.g., adding emotion or event tags).

```json
{"key": "BAC009S0764W0121", "source": "/path/to/audio.wav", "source_len": 150, "target": "transcription text", "target_len": 18}
```

**Key fields:**
- `key`: Unique utterance identifier.
- `source`: Audio file path (local path, URL, or OSS path).
- `source_len`: Length of the source, typically calculated as frames or duration [funasr/datasets/audio_datasets/index_ds.py:99]().
- `target`: Transcription text [funasr/datasets/audio_datasets/index_ds.py:98]().
- `target_len`: Length of the target text (tokens or characters) [funasr/datasets/audio_datasets/index_ds.py:100]().
- `text_language` (optional): Language identifier, e.g., `zh` or `en` [funasr/datasets/audio_datasets/index_ds.py:101]().
- `emo_target` (optional): Emotion label [funasr/datasets/audio_datasets/index_ds.py:128-129]().
- `event_target` (optional): Audio event label [funasr/datasets/audio_datasets/index_ds.py:130-131]().

**Sources:** [funasr/datasets/audio_datasets/index_ds.py:88-137](), [funasr/datasets/audio_datasets/scp2jsonl.py:65-73]()

### Kaldi-Style Format (wav.scp + text.txt)

FunASR maintains compatibility with the Kaldi-style format, where data is split across multiple plain text files linked by a common ID.

**wav.scp:**
```
BAC009S0764W0121 /path/to/audio1.wav
ID0012W0014 /path/to/audio2.wav
```

**text:**
```
BAC009S0764W0121 欢迎大家来体验语音识别模型
ID0012W0014 he tried to think how it could be
```

---

## Data Format Conversion

FunASR provides conversion scripts to transform Kaldi-style files into the unified JSONL format required by the training pipeline.

### Diagram: Data Format Conversion Flow

This diagram illustrates how the conversion utilities bridge the gap between raw text files and the structured JSONL used by the `Trainer`.

```mermaid
graph TD
    subgraph "Natural Language & Filesystem Space"
        SCP["wav.scp<br/>(ID path)"]
        TXT["text.txt<br/>(ID transcript)"]
    end

    subgraph "Code Entity Space (Conversion)"
        S2J["funasr.datasets.audio_datasets.scp2jsonl"]
        GEN["gen_jsonl_from_wav_text_list()"]
        UPD["funasr.datasets.audio_datasets.update_jsonl"]
        LIB["librosa.load"]
    end

    subgraph "Training Data Space"
        JSONL["audio_datasets.jsonl<br/>(Structured JSON Lines)"]
    end

    SCP --> GEN
    TXT --> GEN
    GEN --> JSONL
    JSONL --> UPD
    UPD --> LIB
    LIB -- "Calculates sample_num" --> UPD
    UPD -- "Updates source_len" --> JSONL
```
**Sources:** [funasr/datasets/audio_datasets/scp2jsonl.py:13-111](), [funasr/datasets/audio_datasets/update_jsonl.py:15-49]()

### scp2jsonl and update_jsonl Utilities

The conversion process involves two main steps: initial mapping and length calculation.

- **Initial Mapping**: `scp2jsonl.py` joins multiple input files (source, target, etc.) based on their utterance keys [funasr/datasets/audio_datasets/scp2jsonl.py:65-72]().
- **Length Update**: The `update_jsonl.py` script utilizes `librosa` to load audio and calculate the number of samples, updating the `source_len` field [funasr/datasets/audio_datasets/update_jsonl.py:63-69]().
- **Parallel Processing**: Both utilities use `ThreadPoolExecutor` to process audio files in parallel across CPU cores [funasr/datasets/audio_datasets/scp2jsonl.py:44-60](), [funasr/datasets/audio_datasets/update_jsonl.py:30-37]().

---

## Dataset Organization and Loading

The training pipeline relies on a hierarchical loading system. The `IndexDS` layer handles the manifest (JSONL), while `Samplers` manage batching strategies.

### Diagram: Dataset Loading Architecture

This diagram shows the relationship between the `IndexDSJsonlRankFull` class and the various `Samplers` used during training.

```mermaid
graph LR
    subgraph "Indexing Layer"
        IDS["IndexDSJsonlRankFull"]
        LOAD["funasr.datasets.audio_datasets.index_ds"]
    end

    subgraph "Sampling Layer (Code Entity Space)"
        SAM["funasr.datasets.audio_datasets.samplers"]
        ESP["funasr.datasets.audio_datasets.espnet_samplers"]
        CBS["CustomDistributedBatchSampler"]
        DBS["CustomDistributedDynamicBatchSampler"]
        EBS["EspnetStyleBatchSampler"]
    end

    subgraph "Execution"
        TRN["funasr.bin.train.py"]
        DL["DataloaderMapStyle"]
    end

    IDS -- "provides content" --> SAM
    IDS -- "provides content" --> ESP
    SAM --> CBS
    SAM --> DBS
    ESP --> EBS
    CBS --> DL
    DBS --> DL
    EBS --> DL
    DL --> TRN
```
**Sources:** [funasr/datasets/audio_datasets/index_ds.py:16-139](), [funasr/datasets/audio_datasets/samplers.py:50-101](), [funasr/datasets/audio_datasets/espnet_samplers.py:41-105](), [funasr/bin/train.py:192-195]()

### Indexing Mechanism

The `IndexDSJsonlRankFull` class is responsible for parsing JSONL files and applying length-based filtering [funasr/datasets/audio_datasets/index_ds.py:16-31]().
- **Filtering**: It discards samples that fall outside defined `min_source_length`, `max_source_length`, or `max_token_length` constraints [funasr/datasets/audio_datasets/index_ds.py:104-116]().
- **Multi-task Support**: It extracts auxiliary targets like `emo_target` and `event_target` for multi-modal models like SenseVoice [funasr/datasets/audio_datasets/index_ds.py:128-131]().

### Samplers and Batching

FunASR provides several sampling strategies to optimize GPU utilization:
- **CustomDistributedBatchSampler**: Standard fixed batch size sampler [funasr/datasets/audio_datasets/samplers.py:50-145]().
- **CustomDistributedDynamicBatchSampler**: Implements dynamic batching where the number of samples in a batch is determined by the maximum sequence length to prevent OOM [funasr/datasets/audio_datasets/samplers.py:228-310]().
- **EspnetStyleBatchSampler**: Groups samples by length and organizes them into batches that do not exceed a total token limit [funasr/datasets/audio_datasets/espnet_samplers.py:118-160]().

---

## Summary of Data Utilities

| Utility | Source File | Description |
|:---|:---|:---|
| `IndexDSJsonlRankFull` | `funasr/datasets/audio_datasets/index_ds.py` | Main dataset class for reading JSONL manifests [funasr/datasets/audio_datasets/index_ds.py:16](). |
| `scp2jsonl` | `funasr/datasets/audio_datasets/scp2jsonl.py` | Converts wav.scp/text to JSONL [funasr/datasets/audio_datasets/scp2jsonl.py:13](). |
| `update_wav_len` | `funasr/datasets/audio_datasets/update_jsonl.py` | Recalculates and updates audio durations in JSONL [funasr/datasets/audio_datasets/update_jsonl.py:75](). |
| `EspnetStyleBatchSampler` | `funasr/datasets/audio_datasets/espnet_samplers.py` | Token-based dynamic batching sampler [funasr/datasets/audio_datasets/espnet_samplers.py:41](). |
| `CustomDistributedBatchSampler` | `funasr/datasets/audio_datasets/samplers.py` | Distributed sampler for fixed batch sizes [funasr/datasets/audio_datasets/samplers.py:50](). |

**Sources:** [funasr/datasets/audio_datasets/index_ds.py:1-174](), [funasr/datasets/audio_datasets/samplers.py:1-310](), [funasr/datasets/audio_datasets/espnet_samplers.py:1-188](), [funasr/datasets/audio_datasets/update_jsonl.py:1-112]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask_questions.md](.github/ISSUE_TEMPLATE/ask_questions.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/deployment_help.md](.github/ISSUE_TEMPLATE/deployment_help.md)
- [.github/ISSUE_TEMPLATE/error_docs.md](.github/ISSUE_TEMPLATE/error_docs.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Contribution.md](Contribution.md)
- [docs/blog_whisper_vs_funasr_zh.md](docs/blog_whisper_vs_funasr_zh.md)
- [docs/repository_roles.md](docs/repository_roles.md)
- [docs/repository_roles_zh.md](docs/repository_roles_zh.md)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml)
- [funasr/register.py](funasr/register.py)

</details>



This guide provides technical documentation for developers who want to extend FunASR by adding custom models, datasets, training strategies, or other components. It covers the internal architecture, registration system, and extension points.

For basic usage and training existing models, see [Getting Started](#2). For fine-tuning pre-trained models, see [Training and Fine-tuning](#8). This guide focuses on architectural patterns and extension mechanisms.

## Registration System Architecture

FunASR uses a centralized registration system to manage all pluggable components. The `tables` registry in [funasr/register.py:92]() maintains dictionaries of classes indexed by string identifiers, enabling dynamic component instantiation through configuration files.

### Component Registration Pattern

All extensible components use the `@tables.register()` decorator pattern [funasr/register.py:49-89](). This decorator automatically populates internal dictionaries like `model_classes`, `frontend_classes`, and `dataset_classes` [funasr/register.py:11-24]().

```python
from funasr.register import tables

@tables.register("model_classes", "MyCustomModel")
class CustomModel(nn.Module):
    pass
```

**Registry Categories:**

| Registry Name | Purpose | Example |
|--------------|---------|---------|
| `model_classes` | ASR model architectures | `SenseVoiceSmall`, `Paraformer`, `LLMASR` |
| `frontend_classes` | Feature extractors | `WavFrontend`, `WhisperFrontend` |
| `dataset_classes` | Dataset implementations | `AudioDataset`, `AudioLLMQwenAudioDataset` |
| `tokenizer_classes` | Text processing | `HuggingfaceTokenizer`, `CharTokenizer` |
| `batch_sampler_classes` | Batch sampling strategies | `CustomDistributedBatchSampler` |
| `index_ds_classes` | Index dataset loaders | `IndexDSJsonl` |

For details on the registration internals, see [Model Registration System](#9.1).

**Sources:** [funasr/register.py:7-92](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]()

## Model Building Pipeline

The following diagram shows how components flow through the registration system to create a model instance, specifically illustrating how `AutoModel` bridges the configuration to the code entities.

**Model Instantiation Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Request: 'SenseVoiceSmall'"]
        ConfigYAML["whisper_qwen_linear.yaml: 'model: LLMASR'"]
    end

    subgraph "Code Entity Space"
        AutoModel["AutoModel.__init__()<br/>funasr/auto/auto_model.py"]
        Tables["tables (RegisterTables)<br/>funasr/register.py"]
        BuildModel["AutoModel.build_model()<br/>funasr/auto/auto_model.py"]
        
        subgraph "Registry Tables"
            MClasses["tables.model_classes"]
            EClasses["tables.encoder_classes"]
            FClasses["tables.frontend_classes"]
            DClasses["tables.dataset_classes"]
        end

        LoadWeights["load_pretrained_model()<br/>funasr/train_utils/load_pretrained_model.py"]
    end

    UserReq --> AutoModel
    ConfigYAML --> BuildModel
    AutoModel --> BuildModel
    BuildModel --> Tables
    Tables --> MClasses
    Tables --> EClasses
    Tables --> FClasses
    Tables --> DClasses
    
    MClasses -.-> ModelInstance["Model Instance"]
    LoadWeights --> ModelInstance
```

**Key Steps:**
1. **Resolution**: `AutoModel.build_model()` looks up the class in `tables.model_classes` using the string key from the configuration file [funasr/register.py:49-89]().
2. **Component Mapping**: The configuration file (e.g., `.yaml`) defines which registered classes to use for sub-components like the `audio_encoder`, `frontend`, and `tokenizer` [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]().
3. **Weight Loading**: The system uses hub mappings (ModelScope/HuggingFace) to fetch and load weights into the instantiated model [docs/repository_roles.md:23-26]().

**Sources:** [funasr/register.py:49-89](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90](), [docs/repository_roles.md:23-26]()

## Adding Custom Models

To add a new architecture, you must register the class and implement the required interface.

### Model Interface Contract
All models must follow this interface to be compatible with the `Trainer` and `AutoModel` pipelines:

*   **Registration**: Use `@tables.register("model_classes", "ModelName")` [funasr/register.py:49]().
*   **Forward Pass**: The `forward()` method must handle keyword arguments and return training metrics.
*   **Configuration**: Models are driven by a `.yaml` that specifies sub-components (e.g., `encoder`, `decoder`, `llm`) that are also registered in `tables` [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-38]().

### Example: LLMASR Configuration
The `LLMASR` model configuration demonstrates how components like `WhisperFrontend`, `HuggingfaceTokenizer`, and `AudioLLMQwenAudioDataset` are linked via the registry [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]().

For a step-by-step guide, see [Adding Custom Models](#9.2).

**Sources:** [funasr/register.py:49-89](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]()

## Storage and File Utilities

FunASR provides an abstraction layer for file access, allowing the toolkit to read from local paths, HTTP URLs, or OSS (Object Storage Service). This abstraction ensures that models can be loaded seamlessly from different hubs like ModelScope or HuggingFace [docs/repository_roles.md:23-26]().

For details on the storage backend, see [Storage and File Utilities](#9.3).

**Sources:** [docs/repository_roles.md:23-26]()

## Testing Infrastructure

FunASR includes infrastructure for verifying model integrity and pipeline performance. Developers can use `tables.print()` to debug the registry state and ensure their custom components are correctly loaded [funasr/register.py:26-47]().

Before submitting contributions, developers should run `python -m compileall` to check for syntax errors across the toolkit [CONTRIBUTING.md:50-52]().

For details on running tests, see [Testing Infrastructure](#9.4).

**Sources:** [funasr/register.py:26-47](), [CONTRIBUTING.md:50-52]()

## Text Processing (ITN/TN)

FunASR integrates the `FunTextProcessing` sub-library to provide multilingual Inverse Text Normalization (ITN) and Text Normalization (TN). This is a critical part of the post-processing pipeline for production-ready ASR [docs/repository_roles.md:23]().

For details, see [FunTextProcessing (ITN/TN)](#9.5).

**Sources:** [docs/repository_roles.md:23]()

## Developer Utilities

### Registry Inspection
Developers can inspect all registered components and their source code locations using the `tables.print()` method. This is useful for identifying naming conflicts or verifying registration [funasr/register.py:26-47]().

```python
from funasr.register import tables
tables.print("model") # Prints all registered model classes and their file paths
```

**Registry Debugging Flow**
```mermaid
graph LR
    subgraph "Registry System"
        Reg["RegisterTables<br/>funasr/register.py"]
        Meta["registry_meta<br/>(key, class, location)"]
        Print["tables.print()"]
    end

    subgraph "Developer Tools"
        Inspect["inspect.getfile()"]
        Source["inspect.getsourcelines()"]
    end

    Reg --> Meta
    Meta --> Print
    Inspect --> Meta
    Source --> Meta
```

**Sources:** [funasr/register.py:26-87]()

---

# Page: Model Registration System

# Model Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [funasr/__init__.py](funasr/__init__.py)
- [funasr/models/campplus/__init__.py](funasr/models/campplus/__init__.py)
- [funasr/models/campplus/cluster_backend.py](funasr/models/campplus/cluster_backend.py)
- [funasr/models/campplus/components.py](funasr/models/campplus/components.py)
- [funasr/models/campplus/model.py](funasr/models/campplus/model.py)
- [funasr/models/campplus/template.yaml](funasr/models/campplus/template.yaml)
- [funasr/models/campplus/utils.py](funasr/models/campplus/utils.py)
- [funasr/register.py](funasr/register.py)
- [tests/test_auto_model.py](tests/test_auto_model.py)
- [tests/test_top_level_import.py](tests/test_top_level_import.py)

</details>



## Purpose and Scope

The Model Registration System in FunASR provides a centralized registry mechanism for dynamically registering and instantiating components throughout the framework. This system uses a decorator-based pattern to register classes (models, frontends, encoders, datasets, tokenizers, samplers, etc.) into named registries, enabling flexible component selection at runtime without hard-coded imports. This architecture is designed to make model integration easier by treating components as building blocks that can be swapped via configuration.

## Architecture Overview

The core of the registration system is the `RegisterTables` class and its singleton instance `tables` [funasr/register.py:8-92](). This system maintains dictionaries of registered classes organized by category. Components register themselves using the `@tables.register()` decorator, which stores the class reference and metadata (file location and line number) for introspection [funasr/register.py:49-89]().

### Registration Flow: From Code to Registry

```mermaid
graph TB
    subgraph "Natural Language Space (Configuration)"
        ConfModel["'model: CAMPPlus'"]
        ConfFrontend["'frontend: WavFrontend'"]
    end

    subgraph "Code Entity Space (funasr/register.py)"
        RegisterTables["class RegisterTables"]
        TablesObj["tables = RegisterTables()"]
        RegisterMethod["tables.register(register_tables_key, key)"]
        
        subgraph "Registry Storage"
            ModelDict["model_classes = {}"]
            FrontendDict["frontend_classes = {}"]
            MetaDict["model_classes_meta = {}"]
        end
    end

    subgraph "Implementation Space"
        CPClass["@tables.register('model_classes', 'CAMPPlus')<br/>class CAMPPlus"]
        WFClass["@tables.register('frontend_classes', 'WavFrontend')<br/>class WavFrontend"]
    end

    CPClass -- "Registers via decorator" --> RegisterMethod
    WFClass -- "Registers via decorator" --> RegisterMethod
    RegisterMethod -- "Stores Class Ref" --> ModelDict
    RegisterMethod -- "Stores Class Ref" --> FrontendDict
    RegisterMethod -- "Stores Metadata [key, class, file:line]" --> MetaDict
    
    ConfModel -- "Lookup Key" --> ModelDict
    ConfFrontend -- "Lookup Key" --> FrontendDict
```
**Sources:** [funasr/register.py:8-25](), [funasr/register.py:49-89](), [funasr/models/campplus/model.py:42-43]()

## The Registry Mechanism

The `RegisterTables` class defines several dictionary attributes to categorize different parts of the ASR and speech processing pipeline [funasr/register.py:11-24]().

### Registration Categories
| Category | Purpose | Code Attribute |
|----------|---------|----------------|
| **Models** | Top-level model architectures | `model_classes` |
| **Frontends** | Audio feature extraction (Fbank, WavFrontend) | `frontend_classes` |
| **Encoders** | Encoder networks | `encoder_classes` |
| **Decoders** | Decoder networks | `decoder_classes` |
| **Predictors** | CIF or other predictor networks | `predictor_classes` |
| **Tokenizers** | Text processing and vocabulary mapping | `tokenizer_classes` |
| **Datasets** | Data loading logic | `dataset_classes` |
| **Samplers** | Batching strategies | `batch_sampler_classes` |

**Sources:** [funasr/register.py:11-24]()

### The Register Decorator
The `register` method is a higher-order function that returns a decorator. It performs the following steps:
1.  **Table Initialization**: If the requested registry table (e.g., `model_classes`) doesn't exist, it creates it using `setattr` [funasr/register.py:58-60]().
2.  **Class Mapping**: Maps the provided `key` (or the class name if no key is provided) to the `target_class` [funasr/register.py:63-70]().
3.  **Metadata Tracking**: Uses `inspect` to record the source file and line number where the class is defined, storing this in a corresponding `_meta` table (e.g., `model_classes_meta`) [funasr/register.py:72-86]().

## Implementation Examples

### Registering a Model
In the implementation of a model like `CAMPPlus`, the decorator is applied directly to the class definition.

```python
from funasr.register import tables

@tables.register("model_classes", "CAMPPlus")
class CAMPPlus(torch.nn.Module):
    # ... implementation ...
```
**Sources:** [funasr/models/campplus/model.py:42-43]()

### Configuration-Driven Instantiation
The configuration files (like `template.yaml`) use these registration keys. When `AutoModel` builds a model, it retrieves the corresponding classes from the `tables` registry.

```yaml
# funasr/models/campplus/template.yaml
model: CAMPPlus
model_conf:
    feat_dim: 80
frontend: WavFrontend
```
**Sources:** [funasr/models/campplus/template.yaml:9-21]()

## Component Retrieval Flow

The following diagram illustrates how the system bridges the gap between a string in a configuration file and a live Python object during the model building process.

```mermaid
sequenceDiagram
    participant Config as template.yaml
    participant AM as AutoModel.build_model
    participant Reg as funasr.register.tables
    participant Target as CAMPPlus Class

    Config->>AM: "model: CAMPPlus"
    AM->>Reg: model_classes.get("CAMPPlus")
    Reg-->>AM: <class CAMPPlus>
    
    Config->>AM: "frontend: WavFrontend"
    AM->>Reg: frontend_classes.get("WavFrontend")
    Reg-->>AM: <class WavFrontend>
    
    AM->>Target: CAMPPlus(**model_conf)
    Note over Target: Instantiates with configuration
    Target-->>AM: model_instance
```
**Sources:** [funasr/models/campplus/template.yaml:9-21](), [funasr/register.py:49-70](), [tests/test_auto_model.py:141-147]()

## Introspection and Debugging

To help developers verify which components are available, the `tables` object provides a `print()` method. This function iterates through all registered tables and prints a formatted table containing the register name, the actual class name, and the source code location [funasr/register.py:26-47]().

```python
from funasr.register import tables

# Print all registered components and their file locations
tables.print()

# Print only model-related components
tables.print("model")
```
**Sources:** [funasr/register.py:26-47]()

## Automatic Submodule Discovery

FunASR uses a dynamic import mechanism in its root `__init__.py` to ensure all models and components are discovered and registered at startup. The `import_submodules` function recursively walks through the package directory and imports every module, which triggers the `@tables.register` decorators [funasr/__init__.py:48-78]().

### Import Error Handling
If a module fails to import (e.g., due to missing optional dependencies), the error is recorded in `_IMPORT_ERRORS` rather than crashing the entire toolkit [funasr/__init__.py:15-36]().
*   **Debug Mode**: Setting `FUNASR_IMPORT_DEBUG=1` prints import failures to the console [funasr/__init__.py:17, 34-35]().
*   **Strict Mode**: Setting `FUNASR_STRICT_IMPORT=1` causes the system to raise exceptions immediately upon import failure [funasr/__init__.py:18, 60-61, 70-71]().

**Sources:** [funasr/__init__.py:15-78](), [tests/test_auto_model.py:73-132]()

---

# Page: Adding Custom Models

# Adding Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial/README.md](docs/tutorial/README.md)
- [docs/tutorial/README_zh.md](docs/tutorial/README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [examples/industrial_data_pretraining/paraformer-zh-spk/README_zh.md](examples/industrial_data_pretraining/paraformer-zh-spk/README_zh.md)
- [examples/industrial_data_pretraining/paraformer/README.md](examples/industrial_data_pretraining/paraformer/README.md)
- [examples/industrial_data_pretraining/paraformer/README_zh.md](examples/industrial_data_pretraining/paraformer/README_zh.md)
- [examples/industrial_data_pretraining/paraformer/finetune.sh](examples/industrial_data_pretraining/paraformer/finetune.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/README_zh.md](examples/industrial_data_pretraining/paraformer_streaming/README_zh.md)
- [funasr/datasets/llm_datasets/__init__.py](funasr/datasets/llm_datasets/__init__.py)
- [funasr/datasets/llm_datasets/datasets.py](funasr/datasets/llm_datasets/datasets.py)
- [funasr/datasets/llm_datasets/preprocessor.py](funasr/datasets/llm_datasets/preprocessor.py)
- [funasr/datasets/llm_datasets_qwenaudio/datasets.py](funasr/datasets/llm_datasets_qwenaudio/datasets.py)
- [funasr/datasets/llm_datasets_vicuna/datasets.py](funasr/datasets/llm_datasets_vicuna/datasets.py)
- [funasr/frontends/default.py](funasr/frontends/default.py)
- [funasr/metrics/compute_acc.py](funasr/metrics/compute_acc.py)
- [funasr/metrics/wer.py](funasr/metrics/wer.py)
- [funasr/models/bicif_paraformer/cif_predictor.py](funasr/models/bicif_paraformer/cif_predictor.py)
- [funasr/models/llm_asr/__init__.py](funasr/models/llm_asr/__init__.py)
- [funasr/models/llm_asr/adaptor.py](funasr/models/llm_asr/adaptor.py)
- [funasr/models/llm_asr_nar/model.py](funasr/models/llm_asr_nar/model.py)
- [funasr/models/transformer/encoder.py](funasr/models/transformer/encoder.py)
- [funasr/register.py](funasr/register.py)
- [model_zoo/readme_zh.md](model_zoo/readme_zh.md)
- [runtime/docs/aliyun_server_tutorial.md](runtime/docs/aliyun_server_tutorial.md)
- [runtime/grpc/Readme.md](runtime/grpc/Readme.md)
- [tests/test_markdown_relative_links.py](tests/test_markdown_relative_links.py)

</details>



This page provides a step-by-step guide for implementing and integrating custom model architectures into FunASR. It covers the model registration system, required class structure, training and inference integration, and data flow.

---

## Overview

Adding a custom model to FunASR involves:
1. Creating a model class that inherits from `torch.nn.Module` [funasr/models/llm_asr_nar/model.py:26-26]().
2. Implementing required methods (`forward`, `inference`) [funasr/models/llm_asr_nar/model.py:182-194]().
3. Registering the model using the `@tables.register` decorator [funasr/register.py:49-89]().
4. Defining a configuration or script to link the model with its components [examples/industrial_data_pretraining/paraformer/finetune.sh:60-70]().

The registration system allows `AutoModel` to dynamically instantiate your model by name [funasr/register.py:58-70]().

---

## Model Registration System

FunASR uses a central registry (`RegisterTables`) to manage model classes and sub-components. This allows the framework to build complex architectures (like LLM-ASR) by looking up registered components at runtime [funasr/register.py:8-24]().

### Registration Architecture

```mermaid
graph TB
    subgraph "Model Definition Space"
        CustomModel["Custom Model Class<br/>LLMASRNAR(nn.Module)"]
        Decorator["@tables.register('model_classes', 'LLMASRNAR')"]
    end
    
    subgraph "Code Entity: RegisterTables"
        ModelTable["tables.model_classes<br/>{<br/>'LLMASRNAR': LLMASRNAR,<br/>'Paraformer': Paraformer,<br/>...}"]
        EncoderTable["tables.encoder_classes<br/>{<br/>'Transformer': Transformer,<br/>...}"]
        DatasetTable["tables.dataset_classes<br/>{<br/>'AudioLLMNARDataset': AudioLLMNARDataset,<br/>...}"]
    end
    
    subgraph "Execution Space"
        AutoModel["AutoModel(model='LLMASRNAR')"]
        Trainer["funasr.bin.train_ds.py"]
        BuildModel["model_class = tables.model_classes.get(model_name)<br/>model = model_class(**model_conf)"]
    end
    
    Decorator --> CustomModel
    CustomModel --> ModelTable
    AutoModel --> BuildModel
    Trainer --> BuildModel
    BuildModel --> ModelTable
    BuildModel --> EncoderTable
    BuildModel --> DatasetTable
```

**Sources:** [funasr/register.py:8-24](), [funasr/models/llm_asr_nar/model.py:25-26](), [funasr/datasets/llm_datasets/datasets.py:8-9]()

### Registration Pattern

Models are registered using the `@tables.register` decorator. The first argument specifies the registry category, and the second is the unique identifier used in configuration files [funasr/register.py:49-63]().

```python
from funasr.register import tables
import torch.nn as nn

@tables.register("model_classes", "MyCustomModel")
class MyCustomModel(nn.Module):
    def __init__(self, **kwargs):
        super().__init__()
```

**Sources:** [funasr/register.py:49-89](), [funasr/models/llm_asr_nar/model.py:25-26]()

---

## Model Class Structure

### Component Data Flow

A typical FunASR model (such as `LLMASRNAR`) acts as an orchestrator, connecting encoders, adaptors, and decoders.

```mermaid
graph LR
    subgraph "Data Input"
        Audio["speech (Tensor)"]
        Text["input_ids (Tensor)"]
    end

    subgraph "Model Entity: LLMASRNAR"
        Encoder["audio_encoder<br/>(Paraformer/Custom)"]
        Adaptor["adaptor<br/>(Linear/Transformer)"]
        LLM["llm<br/>(HuggingFace/Custom)"]
        Criterion["criterion_att<br/>(LabelSmoothingLoss)"]
    end

    Audio --> Encoder
    Encoder --> Adaptor
    Adaptor --> LLM
    Text --> LLM
    LLM --> Criterion
    Criterion --> Loss["loss (Tensor)"]
```

**Sources:** [funasr/models/llm_asr_nar/model.py:108-154](), [funasr/models/llm_asr_nar/model.py:165-170](), [funasr/models/llm_asr/adaptor.py:9-10]()

### Required Implementation: `__init__`

The constructor should initialize sub-components by querying the `tables` registry. This allows flexible swapping of components via configuration [funasr/models/llm_asr_nar/model.py:100-154]().

| Task | Code Implementation |
| :--- | :--- |
| **Get Encoder** | `encoder_class = tables.encoder_classes.get(encoder)` [funasr/models/llm_asr_nar/model.py:126-127]() |
| **Get Adaptor** | `adaptor_class = tables.adaptor_classes.get(adaptor)` [funasr/models/llm_asr_nar/model.py:151-152]() |
| **Get Frontend** | `frontend_class = tables.frontend_classes.get(frontend)` [funasr/frontends/default.py:22-23]() |

### Required Implementation: `forward`

The `forward` method is used during training. It must accept input tensors (speech, text, masks) and return a tuple: `(loss, stats, weight)` [funasr/models/llm_asr_nar/model.py:182-194]().

- **Loss**: The primary optimization objective [funasr/models/llm_asr_nar/model.py:165-170]().
- **Stats**: A dictionary of metrics (e.g., accuracy, loss values) [funasr/models/llm_asr_nar/model.py:194-194]().
- **Weight**: Typically the batch size or token count, used for gradient averaging [funasr/train_utils/device_funcs.py:17-17]().

**Sources:** [funasr/models/llm_asr_nar/model.py:182-194](), [funasr/register.py:8-24]()

---

## Step-by-Step Implementation Guide

### 1. Define the Model Class
Create a new implementation and register it in the appropriate table.

```python
from funasr.register import tables
import torch.nn as nn

@tables.register("model_classes", "MyNewModel")
class MyNewModel(nn.Module):
    def __init__(self, encoder: str = None, encoder_conf: dict = None, **kwargs):
        super().__init__()
        # Load registered encoder
        encoder_class = tables.encoder_classes.get(encoder)
        self.encoder = encoder_class(**encoder_conf)
```

**Sources:** [funasr/models/llm_asr_nar/model.py:25-42](), [funasr/register.py:49-89]()

### 2. Implement the Forward Pass
Ensure the method signature matches the training data keys provided by your `Dataset` class [funasr/datasets/llm_datasets/datasets.py:159-170]().

```python
    def forward(self, speech, speech_lengths, text, text_lengths, **kwargs):
        # 1. Processing
        enc_out, _ = self.encoder(speech, speech_lengths)
        # 2. Loss calculation
        loss = self.calculate_loss(enc_out, text)
        # 3. Stats gathering
        stats = {"loss": loss.detach()}
        return loss, stats, speech.shape[0]
```

**Sources:** [funasr/models/llm_asr_nar/model.py:182-194](), [funasr/datasets/llm_datasets/datasets.py:159-170]()

### 3. Configure and Train
Launch training using `funasr-train` or `torchrun` with the custom model name specified in the `++model` argument [examples/industrial_data_pretraining/paraformer/finetune.sh:59-61]().

**Sources:** [examples/industrial_data_pretraining/paraformer/finetune.sh:59-61](), [docs/tutorial/README.md:22-24]()

---

## Integration with AutoModel

To use your custom model for inference, use the `AutoModel` interface. If the code is not part of the main library, use `trust_remote_code=True` and point to your implementation [docs/tutorial/README.md:135-138]().

```python
from funasr import AutoModel

model = AutoModel(
    model="path/to/your/model_dir",
    trust_remote_code=True,
    remote_code="./model.py", # Your implementation file
    device="cuda:0"
)

res = model.generate(input="test.wav")
```

**Sources:** [docs/tutorial/README.md:133-143](), [docs/tutorial/README.md:51-53]()

---

## Checklist for Custom Models

- [ ] Class is decorated with `@tables.register("model_classes", "...")` [funasr/register.py:49-50]().
- [ ] `__init__` handles component lookup via `tables` [funasr/models/llm_asr_nar/model.py:101-105]().
- [ ] `forward` returns `(loss, stats, weight)` [funasr/models/llm_asr_nar/model.py:182-194]().
- [ ] `inference` or `generate` logic is implemented for `AutoModel` compatibility [docs/tutorial/README.md:51-53]().
- [ ] Sub-components (encoders/adaptors/frontends) are registered in their respective tables [funasr/register.py:12-24]().

**Sources:** [funasr/register.py:8-24](), [funasr/models/llm_asr_nar/model.py:25-26](), [docs/tutorial/README.md:51-53]()

---

# Page: Storage and File Utilities

# Storage and File Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [funasr/models/lcbnet/model.py](funasr/models/lcbnet/model.py)
- [funasr/utils/load_utils.py](funasr/utils/load_utils.py)
- [funasr/utils/version_checker.py](funasr/utils/version_checker.py)
- [tests/test_load_audio_bytes.py](tests/test_load_audio_bytes.py)

</details>



## Purpose and Scope

This document describes FunASR's storage abstraction layer that provides a unified interface for reading and writing files across multiple storage backends. The system supports local file systems, HTTP/HTTPS URLs, and Alibaba Cloud OSS (Object Storage Service). This abstraction allows FunASR components to work seamlessly with files regardless of their storage location, simplifying model loading, data access, and file operations throughout the codebase.

Beyond the core storage layer, FunASR provides high-level utilities for loading multi-modal data (audio, text, image, video) and handling specialized formats like Kaldi `.ark` files and audio byte streams.

**Sources:** [funasr/utils/load_utils.py:48-162](), [funasr/download/file.py:15-17]()

## Architecture Overview

The storage system follows an abstract factory pattern with pluggable backends. The `File` class serves as a facade that automatically selects the appropriate storage backend based on URI schemes. For model-specific storage, the hub integration layer handles the mapping between model names and physical locations.

### Natural Language to Code Entity Space: Storage Flow

Title: Storage Abstraction and Model Resolution
```mermaid
graph TB
    subgraph "Entry Points"
        AutoModel["AutoModel(model='...')"]
        LoadUtils["load_audio_text_image_video()"]
    end
    
    subgraph "Hub Resolution"
        HubDownload["download_model()<br/>(funasr/download/download_model_from_hub.py)"]
        NameMaps["name_maps_ms / name_maps_hf / name_maps_openai<br/>(name_maps_from_hub.py)"]
    end
    
    subgraph "Data Loading Logic"
        AudioLoader["load_audio_text_image_video()<br/>(funasr/utils/load_utils.py)"]
        Resampler["torchaudio.transforms.Resample"]
        FFMPEG["_load_audio_ffmpeg()"]
    end
    
    subgraph "Storage Backends"
        HTTP["download_from_url()<br/>(funasr/download/file.py)"]
        Local["os.path.exists()"]
        Kaldi["kaldiio.load_mat()"]
    end
    
    AutoModel --> HubDownload
    HubDownload --> NameMaps
    HubDownload --> Local
    
    LoadUtils --> AudioLoader
    AudioLoader --> HTTP
    AudioLoader --> Local
    AudioLoader --> Kaldi
    AudioLoader --> FFMPEG
    AudioLoader --> Resampler
```

**Sources:** [funasr/utils/load_utils.py:48-162](), [funasr/download/file.py:15-17]()

## Audio and Multi-modal Loading Utilities

The `funasr/utils/load_utils.py` file contains the primary logic for ingesting various data types into the pipeline.

### load_audio_text_image_video Function

This function acts as a universal loader for different data formats [funasr/utils/load_utils.py:48-55]().

**Supported Inputs:**
- **URLs**: Automatically downloads files using `download_from_url` if the string starts with `http://` or `https://` [funasr/utils/load_utils.py:95-98]().
- **Audio Files**: Supports loading via `torchaudio.load()`. If it fails, it attempts `soundfile.read()` before falling back to `_load_audio_ffmpeg()` [funasr/utils/load_utils.py:124-143]().
- **Kaldi Ark**: Supports loading Kaldi matrix files via `kaldiio.load_mat` [funasr/utils/load_utils.py:160-171]().
- **Numpy/Tensors**: Directly converts arrays to torch Tensors [funasr/utils/load_utils.py:158-159]().
- **Text**: Decodes text using a provided `tokenizer` if the `data_type` is set to "text" [funasr/utils/load_utils.py:144-146]().

**Sources:** [funasr/utils/load_utils.py:48-171]()

### Natural Language to Code Entity Space: Audio Loading Flow

Title: Audio Loading and Resampling Pipeline
```mermaid
graph TD
    Input["Input Data<br/>(Path, URL, Tensor, Ark)"] --> Loader["load_audio_text_image_video()<br/>(funasr/utils/load_utils.py)"]
    
    subgraph "Data Acquisition"
        Loader --> IsURL{"Is URL?"}
        IsURL -- Yes --> Download["download_from_url()"]
        IsURL -- No --> IsArk{"Is Kaldi Ark?"}
        IsArk -- Yes --> Kaldi["kaldiio.load_mat()"]
        IsArk -- No --> LocalFile["Local File/Tensor/Bytes"]
    end
    
    subgraph "Decoding Backend"
        LocalFile --> TorchAudio["torchaudio.load()"]
        TorchAudio -- Fail --> SoundFile["soundfile.read()"]
        SoundFile -- Fail --> FFMPEG["_load_audio_ffmpeg()"]
    end
    
    subgraph "Post-processing"
        FFMPEG --> Resample{"audio_fs != fs?"}
        TorchAudio --> Resample
        Resample -- Yes --> TorchResample["torchaudio.transforms.Resample"]
        Resample -- No --> Final["torch.Tensor"]
    end
```

**Sources:** [funasr/utils/load_utils.py:48-162]()

## Byte Stream Handling

FunASR provides specialized logic for handling audio bytes in `funasr/utils/load_utils.py`. The system attempts to differentiate between raw PCM bytes and containerized audio (like WAV/MP3) to ensure correct decoding.

### Audio Container Validation
The `_is_audio_container` function performs a fast check of the magic header of bytes to identify formats without full decoding [funasr/utils/load_utils.py:1200-1219]().
- **WAV**: Checks for `RIFF` [funasr/utils/load_utils.py:1209]().
- **MP3**: Checks for `ID3` or sync words [funasr/utils/load_utils.py:1212]().
- **FLAC**: Checks for `fLaC` [funasr/utils/load_utils.py:1218]().

### Byte Loading Logic
The `load_bytes` function processes raw byte input [funasr/utils/load_utils.py:1222-1250](). If the bytes represent a supported container (WAV/MP3/FLAC), it uses `load_audio_text_image_video` via a `BytesIO` wrapper [funasr/utils/load_utils.py:1229-1234](). Otherwise, it treats the input as raw 16-bit PCM [funasr/utils/load_utils.py:1236-1239]().

**Sources:** [funasr/utils/load_utils.py:1200-1250](), [tests/test_load_audio_bytes.py:92-180]()

## Versioning and Updates

The toolkit includes utilities to check for updates against the PyPI registry to ensure users are running the latest version of the storage and processing logic.

- `get_pypi_version`: Fetches the latest version string from `pypi.org/pypi/funasr/json` [funasr/utils/version_checker.py:5-19]().
- `check_for_update`: Compares the current `__version__` with the PyPI version and prints an upgrade notice if necessary [funasr/utils/version_checker.py:22-43]().

**Sources:** [funasr/utils/version_checker.py:1-43]()

## Model Integration Utilities

Models such as `LCBNet` utilize these storage utilities during their forward pass and initialization to handle dynamic data loading and result logging.
- `DatadirWriter`: Used for writing results or intermediate features to specific directories during training or inference [funasr/models/lcbnet/model.py:23]().
- `extract_fbank`: Integrates with the loading utilities to convert raw audio tensors into Filterbank features [funasr/models/lcbnet/model.py:21]().

**Sources:** [funasr/models/lcbnet/model.py:21-28]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/eres2netv2_sv/demo.py](examples/industrial_data_pretraining/eres2netv2_sv/demo.py)
- [examples/industrial_data_pretraining/eres2netv2_sv/demo_sv.py](examples/industrial_data_pretraining/eres2netv2_sv/demo_sv.py)
- [funasr/models/eres2net/eres2netv2.py](funasr/models/eres2net/eres2netv2.py)
- [funasr/models/eres2net/model.py](funasr/models/eres2net/model.py)
- [funasr/utils/kws_utils.py](funasr/utils/kws_utils.py)
- [tests/run_test.py](tests/run_test.py)
- [tests/test_asr_inference_pipeline.py](tests/test_asr_inference_pipeline.py)
- [tests/test_asr_vad_punc_inference_pipeline.py](tests/test_asr_vad_punc_inference_pipeline.py)
- [tests/test_kws_utils.py](tests/test_kws_utils.py)
- [tests/test_lm_pipeline.py](tests/test_lm_pipeline.py)
- [tests_models/run_all_tests.py](tests_models/run_all_tests.py)
- [tests_models/test_eres2netv2.py](tests_models/test_eres2netv2.py)

</details>



The FunASR testing infrastructure provides a comprehensive suite of validation tools ranging from low-level utility unit tests to end-to-end model inference and pipeline verification. The system is split into two primary testing domains: legacy/pipeline tests located in `tests/` and modern model-specific tests in `tests_models/`.

## Test Architecture and Data Flow

FunASR utilizes a hierarchical testing approach. The infrastructure ensures that individual components (like KWS decoders), full model architectures (like Paraformer), and integrated pipelines (ASR + VAD + Punctuation) function correctly across different hardware backends.

### Code Entity to Test Space Mapping

The following diagram bridges the core code entities to their respective testing suites.

```mermaid
graph TD
    subgraph "Core Entities"
        AM["AutoModel<br/>(funasr/auto/auto_model.py)"]
        KWS["KwsCtcPrefixDecoder<br/>(funasr/utils/kws_utils.py)"]
        ERES["ERes2NetV2SV<br/>(funasr/models/eres2net/model.py)"]
    end

    subgraph "Testing Infrastructure"
        RTR["run_test.py<br/>(tests/run_test.py)"]
        RAM["run_all_tests.py<br/>(tests_models/run_all_tests.py)"]
    end

    subgraph "Test Suites"
        UT["Unit Tests<br/>(tests/test_kws_utils.py)"]
        MT["Model Tests<br/>(tests_models/test_*.py)"]
        PT["Pipeline Tests<br/>(tests/test_asr_inference_pipeline.py)"]
    end

    AM --> MT
    AM --> PT
    KWS --> UT
    ERES --> MT
    RTR --> UT
    RTR --> PT
    RAM --> MT
```

Sources: [tests/run_test.py:15-34](), [tests_models/run_all_tests.py:12-22](), [funasr/utils/kws_utils.py:90-124](), [funasr/models/eres2net/model.py:19-31]()

---

## Model Test Suite (`tests_models/`)

The `tests_models/` directory contains standalone scripts designed to verify the integrity of specific model architectures. These tests typically instantiate an `AutoModel`, load a pre-trained checkpoint, and run inference on a sample audio file to check for regressions in output text or embeddings.

### Automated Test Runner
The `run_all_tests.py` script serves as the central orchestration point for model validation.

- **Implementation**: It uses `subprocess.run` to execute each test file in a separate process with a 300-second timeout [tests_models/run_all_tests.py:46-52]().
- **Environment**: It automatically configures the `PYTHONPATH` to include the project root, ensuring local code changes are tested rather than installed packages [tests_models/run_all_tests.py:31-32]().
- **Coverage**: The suite includes tests for VAD (`test_fsmn_vad.py`), ASR (`test_paraformer.py`), Speaker Verification (`test_eres2netv2.py`), and LLM-based ASR (`test_qwen3_asr.py`, `test_glm_asr.py`) [tests_models/run_all_tests.py:12-22]().

### Speaker Verification Testing
Tests like `test_eres2netv2.py` verify both integrated diarization and standalone embedding extraction.
- **Diarization Test**: Combines `speech_paraformer-large-vad-punc`, `speech_fsmn_vad`, and `speech_eres2netv2_sv` to ensure the pipeline returns both `text` and `spk` labels [tests_models/test_eres2netv2.py:15-38]().
- **Embedding Test**: Validates that the standalone `ERes2NetV2SV` model produces a `spk_embedding` tensor [tests_models/test_eres2netv2.py:46-57]().

Sources: [tests_models/run_all_tests.py:1-85](), [tests_models/test_eres2netv2.py:7-63](), [funasr/models/eres2net/model.py:105-137]()

---

## Inference Pipeline Testing (`tests/`)

Pipeline tests focus on the integration between FunASR and the ModelScope framework, ensuring that the `pipeline` abstraction works correctly for multi-model tasks.

### Multi-Model Integration
The `TestParaformerInferencePipelines` class in `test_asr_vad_punc_inference_pipeline.py` verifies the joint operation of:
1. **ASR Model**: Paraformer-large.
2. **VAD Model**: FSMN-VAD.
3. **Punctuation Model**: CT-Transformer.

This test ensures that timestamps from the VAD model correctly guide the ASR decoding and that the punctuation model correctly formats the final merged text [tests/test_asr_vad_punc_inference_pipeline.py:17-32]().

### Keyword Spotting (KWS) Utilities
Unit tests for KWS utilities in `tests/test_kws_utils.py` validate the regex patterns and tokenization logic used in keyword-guided decoding.

| Function Tested | Purpose | File Reference |
|:---|:---|:---|
| `split_mixed_label` | Verifies correct splitting of English words and Chinese characters. | [tests/test_kws_utils.py:11-12]() |
| `query_token_set` | Ensures punctuation is stripped before looking up tokens in the symbol table. | [tests/test_kws_utils.py:14-19]() |
| `symbol_str` | Validates the regex used for stripping special characters and whitespace. | [tests/test_kws_utils.py:8-9]() |

Sources: [tests/test_asr_vad_punc_inference_pipeline.py:10-33](), [tests/test_kws_utils.py:1-23](), [funasr/utils/kws_utils.py:13-29]()

---

## Running Tests

### Standard Unit and Pipeline Tests
Use the `run_test.py` utility to discover and execute tests based on patterns.

```bash
# Run all tests in the tests/ directory
python tests/run_test.py --test_dir tests --pattern "test_*.py"

# List available tests without executing
python tests/run_test.py --list_tests
```
The runner uses `unittest.defaultTestLoader.discover` to recursively find test cases [tests/run_test.py:25-26]().

### Model Integrity Tests
To run the full model suite and generate a summary report:

```bash
python tests_models/run_all_tests.py
```
This will output a summary table indicating the status (PASSED/FAILED/TIMEOUT) and execution time for each model architecture [tests_models/run_all_tests.py:66-81]().

### Inference Flow in Testing

```mermaid
sequenceDiagram
    participant T as Test Script
    participant AM as AutoModel
    participant M as Model Instance
    participant D as Data Loader

    T->>AM: AutoModel(model="path/to/model")
    AM->>M: Instantiate & Load Weights
    T->>D: load_audio_text_image_video(audio_in)
    D-->>T: Audio Samples
    T->>AM: generate(input=samples)
    AM->>M: inference(data_in=samples)
    M-->>AM: Results (Text/Embeddings)
    AM-->>T: List[Dict]
    T->>T: assert result["text"] == expected
```

Sources: [tests/test_asr_inference_pipeline.py:17-25](), [tests_models/test_eres2netv2.py:28-38](), [funasr/models/eres2net/model.py:105-137]()

---

# Page: FunTextProcessing (ITN/TN)

# FunTextProcessing (ITN/TN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/demo.py](examples/industrial_data_pretraining/bicif_paraformer/demo.py)
- [examples/industrial_data_pretraining/contextual_paraformer/demo.py](examples/industrial_data_pretraining/contextual_paraformer/demo.py)
- [examples/industrial_data_pretraining/ct_transformer/demo.py](examples/industrial_data_pretraining/ct_transformer/demo.py)
- [examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py](examples/industrial_data_pretraining/fsmn_vad_streaming/demo.py)
- [examples/industrial_data_pretraining/monotonic_aligner/demo.py](examples/industrial_data_pretraining/monotonic_aligner/demo.py)
- [examples/industrial_data_pretraining/paraformer-zh-spk/demo.py](examples/industrial_data_pretraining/paraformer-zh-spk/demo.py)
- [examples/industrial_data_pretraining/paraformer/demo.py](examples/industrial_data_pretraining/paraformer/demo.py)
- [examples/industrial_data_pretraining/paraformer/infer.sh](examples/industrial_data_pretraining/paraformer/infer.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/demo.py](examples/industrial_data_pretraining/paraformer_streaming/demo.py)
- [examples/industrial_data_pretraining/seaco_paraformer/demo.py](examples/industrial_data_pretraining/seaco_paraformer/demo.py)
- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/bin/inference.py](funasr/bin/inference.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)
- [funasr/utils/timestamp_tools.py](funasr/utils/timestamp_tools.py)

</details>



FunTextProcessing is a sub-library within the FunASR ecosystem designed to handle **Inverse Text Normalization (ITN)** and **Text Normalization (TN)**. It bridges the gap between raw ASR outputs (often spoken-form, lowercase, or digit-spelled) and readable, production-ready text. It supports over 10 languages, providing critical post-processing for models like SenseVoice and Paraformer.

## Overview and Integration

The text processing pipeline is typically triggered during the inference stage within the `AutoModel.generate` workflow. For models like SenseVoice, ITN is a configurable parameter that transforms spoken entities (e.g., "twenty twenty four") into written forms ("2024").

### Key Components
*   **ITN (Inverse Text Normalization):** Converts spoken-form text to written-form (e.g., "five dollars" -> "$5").
*   **TN (Text Normalization):** Converts written-form text to spoken-form, primarily used for TTS (Text-to-Speech) data preparation.
*   **Post-processing Utilities:** Handles character cleaning, abbreviation merging, and punctuation-aware sentence splitting.

**Sources:**
* `funasr/models/sense_voice/model.py` [1-20]()
* `examples/industrial_data_pretraining/sense_voice/demo.py` [24-28]()

---

## Data Flow: From ASR to Normalized Text

The following diagram illustrates how raw ASR tokens are transformed into structured, normalized text within the `funasr` inference pipeline.

### Text Processing Data Flow
```mermaid
graph TD
    A["Raw Audio Input"] --> B["ASR Model (e.g., SenseVoice)"]
    B --> C["Raw Token Sequence"]
    C --> D["sentence_postprocess()"]
    D --> E["abbr_dispose()"]
    E --> F{"use_itn=True?"}
    F -- Yes --> G["FunTextProcessing (ITN)"]
    F -- No --> H["Cleaned Spoken Text"]
    G --> I["Final Normalized Text"]
    I --> J["rich_transcription_postprocess()"]

    subgraph "funasr/utils/postprocess_utils.py"
        D
        E
    end
    
    subgraph "FunTextProcessing Engine"
        G
    end
```
**Sources:**
* `funasr/utils/postprocess_utils.py` [165-230]()
* `examples/industrial_data_pretraining/sense_voice/demo.py` [20-45]()

---

## Implementation Details

### Post-Processing Logic
The library utilizes several utility functions in `funasr/utils/postprocess_utils.py` to handle multilingual text nuances:

1.  **`sentence_postprocess`**: This function serves as the primary entry point for cleaning ASR output. It filters out special tokens like `<s>`, `</s>`, `<unk>`, and `<OOV>` [funasr/utils/postprocess_utils.py:178-189](). It distinguishes between Chinese, Alpha (English/Latin), and mixed-language sequences to apply specific spacing rules [funasr/utils/postprocess_utils.py:191-223]().
2.  **`abbr_dispose`**: Specifically designed to handle English abbreviations. It detects single-letter sequences separated by spaces (e.g., "U S A") and merges them into a single uppercase token ("USA") while maintaining timestamp alignment [funasr/utils/postprocess_utils.py:71-118]().

### Timestamp Alignment
When ITN is applied, maintaining the mapping between the normalized text and the original audio timestamps is critical. The system uses a `ts_prediction_lfr6_standard` logic to map CIF (Continuous Integrate-and-Fire) peaks to characters [funasr/utils/timestamp_tools.py:37-72]().

**Sources:**
* `funasr/utils/postprocess_utils.py` [71-163]()
* `funasr/utils/timestamp_tools.py` [37-122]()

---

## Code Entity Mapping

This diagram maps the conceptual "Normalization" process to the specific classes and functions in the codebase.

### Normalization Code Map
```mermaid
classDiagram
    class AutoModel {
        +generate(input, use_itn, **kwargs)
    }
    class PostProcessUtils {
        +sentence_postprocess(words, time_stamp)
        +abbr_dispose(words, time_stamp)
        +isAllChinese(word)
        +isAllAlpha(word)
    }
    class TimestampTools {
        +ts_prediction_lfr6_standard()
        +timestamp_sentence()
    }
    class SenseVoiceDataset {
        +tokenizer
        +preprocessor_text
    }

    AutoModel ..> PostProcessUtils : calls for cleaning
    AutoModel ..> TimestampTools : calls for alignment
    PostProcessUtils ..> SenseVoiceDataset : uses tokenizer output
```
**Sources:**
* `funasr/auto/auto_model.py` [5-35]()
* `funasr/utils/postprocess_utils.py` [8-70]()
* `funasr/datasets/sense_voice_datasets/datasets.py` [11-60]()

---

## Usage Example

In the `SenseVoice` model, ITN is enabled via the `use_itn=True` flag in the `generate` method.

```python
# example from SenseVoice demo
res = model.generate(
    input=f"{model.model_path}/example/en.mp3",
    language="auto", 
    use_itn=True,      # Triggers FunTextProcessing ITN
    batch_size_s=60,
    output_timestamp=True
)

# Further post-processing for rich transcription (emotions, events)
from funasr.utils.postprocess_utils import rich_transcription_postprocess
text = rich_transcription_postprocess(res[0]["text"])
```
**Sources:**
* `examples/industrial_data_pretraining/sense_voice/demo.py` [20-29]()
* `funasr/models/sense_voice/model.py` [18-22]()

## Supported Languages
FunTextProcessing provides normalization rules for:
*   Chinese (Mandarin/Cantonese)
*   English
*   Japanese
*   Korean
*   And 6+ other major languages.

The language-specific logic is determined by the `language` parameter passed to `AutoModel.generate` or automatically detected by models like SenseVoice [examples/industrial_data_pretraining/sense_voice/demo.py:23-24]().

**Sources:**
* `examples/industrial_data_pretraining/sense_voice/demo.py` [23-114]()
* `funasr/datasets/sense_voice_datasets/datasets.py` [133-145]()

---

# Page: Community Integrations and Ecosystem

# Community Integrations and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-mcp-server.yml](.github/workflows/publish-mcp-server.yml)
- [docs/community_growth_20k.md](docs/community_growth_20k.md)
- [docs/community_projects.md](docs/community_projects.md)
- [docs/community_projects_zh.md](docs/community_projects_zh.md)
- [examples/mcp_server/Dockerfile](examples/mcp_server/Dockerfile)
- [examples/mcp_server/README.md](examples/mcp_server/README.md)
- [examples/mcp_server/funasr_mcp.py](examples/mcp_server/funasr_mcp.py)
- [examples/mcp_server/glama.json](examples/mcp_server/glama.json)
- [examples/mcp_server/server.json](examples/mcp_server/server.json)
- [examples/mcp_server/smoke_test.py](examples/mcp_server/smoke_test.py)
- [examples/mcp_server/test_funasr_mcp.py](examples/mcp_server/test_funasr_mcp.py)
- [examples/mcp_server/test_registry_metadata.py](examples/mcp_server/test_registry_metadata.py)
- [glama.json](glama.json)
- [integrations/openclaw/.gitignore](integrations/openclaw/.gitignore)
- [integrations/openclaw/LICENSE](integrations/openclaw/LICENSE)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/openclaw/openclaw.plugin.json](integrations/openclaw/openclaw.plugin.json)
- [integrations/openclaw/package-lock.json](integrations/openclaw/package-lock.json)
- [integrations/openclaw/package.json](integrations/openclaw/package.json)
- [integrations/openclaw/scripts/build.mjs](integrations/openclaw/scripts/build.mjs)
- [integrations/openclaw/src/index.ts](integrations/openclaw/src/index.ts)
- [integrations/openclaw/src/realtime-transcription-provider.ts](integrations/openclaw/src/realtime-transcription-provider.ts)
- [scripts/check_funasr_website_static.py](scripts/check_funasr_website_static.py)
- [scripts/collect_growth_metrics.py](scripts/collect_growth_metrics.py)
- [tests/test_check_funasr_website_static.py](tests/test_check_funasr_website_static.py)
- [tests/test_collect_growth_metrics.py](tests/test_collect_growth_metrics.py)
- [tests/test_community_projects_entries.py](tests/test_community_projects_entries.py)
- [tests/test_growth_plan_doc.py](tests/test_growth_plan_doc.py)
- [tests/test_mcp_server_example.py](tests/test_mcp_server_example.py)

</details>



The FunASR ecosystem extends beyond the core Python toolkit to include third-party integrations, workflow recipes, and standardized protocols. This allows FunASR models, such as **SenseVoice** and **Paraformer**, to be utilized within AI assistant frameworks, automation platforms, and community-driven applications.

## Model Context Protocol (MCP) Server

FunASR provides an official implementation of the [Model Context Protocol](https://modelcontextprotocol.io/), enabling AI assistants like **Claude Desktop**, **Claude Code**, and **Cursor** to perform local audio transcription.

### Architecture and Data Flow
The MCP server operates over a newline-delimited JSON-RPC protocol via standard input/output (stdio) [examples/mcp_server/funasr_mcp.py:51-57](). It encapsulates the `AutoModel` inference pipeline into a tool named `transcribe_audio` [examples/mcp_server/funasr_mcp.py:125-164]().

**Key Components:**
*   **Transport Layer:** Standard I/O handling via `sys.stdout.write` and `sys.stdin` [examples/mcp_server/funasr_mcp.py:51-57]().
*   **Model Lifecycle:** Lazy initialization of the model via `get_model()` to avoid overhead during discovery [examples/mcp_server/funasr_mcp.py:72-86]().
*   **Tool Interface:** Defines `audio_path` and `language` (Mandarin, Cantonese, English, Japanese, Korean) as input parameters [examples/mcp_server/funasr_mcp.py:138-161]().

### MCP Implementation Diagram

The following diagram shows how the MCP server bridges the AI Assistant's Natural Language requests to the FunASR inference code.

"MCP Server Integration Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Transcribe meeting.wav'"]
        Assistant["AI Assistant (Claude/Cursor)"]
    end

    subgraph "MCP Entity Space"
        MCP_Client["MCP Client Interface"]
        MCP_Server["funasr_mcp.py"]
        Tool_Call["tool: transcribe_audio"]
    end

    subgraph "Code Entity Space"
        AM["funasr.AutoModel"]
        VAD["fsmn-vad"]
        SV["iic/SenseVoiceSmall"]
    end

    User --> Assistant
    Assistant --> MCP_Client
    MCP_Client -- "JSON-RPC (tools/call)" --> MCP_Server
    MCP_Server --> Tool_Call
    Tool_Call -- "generate(input=audio_path)" --> AM
    AM --> VAD
    AM --> SV
    SV -- "Raw Transcript" --> AM
    AM -- "result[0]['text']" --> MCP_Server
    MCP_Server -- "JSON-RPC Response" --> MCP_Client
```
Sources: [examples/mcp_server/funasr_mcp.py:89-107](), [examples/mcp_server/funasr_mcp.py:110-165]()

### Configuration
The server can be configured via environment variables to specify the backend device and model:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `FUNASR_DEVICE` | `cpu` | Inference device (`cuda`, `cpu`, or `mps`) |
| `FUNASR_MODEL` | `iic/SenseVoiceSmall` | Model identifier or local path |

Sources: [examples/mcp_server/README.md:169-175](), [examples/mcp_server/funasr_mcp.py:77-78]()

---

## Workflow and Agent Integrations

FunASR is integrated into several popular workflow engines and agent frameworks, allowing for complex speech-to-text pipelines.

### Dify Plugin
The official FunASR plugin for Dify provides a speech-to-text model provider for self-hosted FunASR endpoints [docs/community_projects.md:28]().
*   **Supported Models:** SenseVoice, Fun-ASR-Nano, Paraformer.
*   **Implementation:** The provider implementation maps Dify's STT interface to FunASR's OpenAI-compatible `/v1/audio/transcriptions` endpoint [docs/community_projects.md:28]().

### Pipecat
For real-time voice and multimodal agents, FunASR is integrated into Pipecat via `FunASRSTTService` [docs/community_projects.md:14]().
*   **Capabilities:** Backed by SenseVoice for transcription in voice-agent pipelines [docs/community_projects.md:14]().

### Integration Ecosystem Mapping

"FunASR External Integration Registry"
```mermaid
graph LR
    subgraph "External Ecosystems"
        Dify["Dify Workflow"]
        HA["Home Assistant"]
        DVR["DaVinci Resolve"]
        Feishu["Feishu/Lark"]
    end

    subgraph "Integration Proxies"
        DifyPlugin["Dify FunASR Plugin"]
        Wyoming["wyoming-faster-whisper"]
        AutoSubs["AutoSubs (ONNX)"]
        Inbox["recording-inbox"]
    end

    subgraph "FunASR Runtimes"
        API["funasr-server (FastAPI)"]
        CPP["llama.cpp / GGUF"]
        Lib["funasr (Python)"]
    end

    Dify --> DifyPlugin
    DifyPlugin --> API
    HA --> Wyoming
    Wyoming --> Lib
    DVR --> AutoSubs
    AutoSubs --> CPP
    Feishu --> Inbox
    Inbox --> Lib
```
Sources: [docs/community_projects.md:13-29](), [docs/community_projects_zh.md:13-29]()

---

## Community Project Registry

The community maintains a variety of projects that leverage FunASR models across different platforms.

### Voice Agents and Desktop Apps
| Project | Capability Integrated | Key Code Entity / Path |
| :--- | :--- | :--- |
| **Pipecat** | `FunASRSTTService` | `pipecat.services.stt.funasr` |
| **SmartSub** | Offline Paraformer/SenseVoice via sherpa-onnx | `FunasrModelSection.tsx` |
| **Stet** | macOS local dictation via `llama.cpp` runtime | `Packages/StetEngine/Vendor/FunASRPackage` |
| **TMSpeech** | Fun-ASR-Nano INT8 for meeting subtitles | `simulate-streaming-funasr-nano.py` |
| **GPT-SoVITS** | Dataset transcription via SenseVoice/Nano | `tools/asr/funasr_asr.py` |

Sources: [docs/community_projects.md:14-25](), [docs/community_projects_zh.md:14-25]()

### Specialized Workflows
*   **recording-inbox:** A self-hosted workflow for Feishu/Lark that uses SenseVoiceSmall to generate meeting minutes from long recordings [docs/community_projects.md:13]().
*   **clowder-ai:** A service launcher that treats Qwen3-ASR as a backend variant for local ASR setup [docs/community_projects.md:19]().
*   **wyoming-faster-whisper:** Provides a FunASR backend for Home Assistant voice assistants via the Wyoming protocol [docs/community_projects.md:27]().

---

## OpenClaw Plugin
The OpenClaw integration provides a real-time transcription provider for web-based applications.

*   **Implementation:** Located in `integrations/openclaw/src/` [integrations/openclaw/package.json:1-10]().
*   **Key Class:** `RealtimeTranscriptionProvider` handles the WebSocket connection to FunASR streaming services [integrations/openclaw/src/realtime-transcription-provider.ts:1-20]().
*   **Metadata:** Defined in `openclaw.plugin.json` for discovery within the OpenClaw plugin system [integrations/openclaw/openclaw.plugin.json:1-10]().

Sources: [integrations/openclaw/README.md:1-15](), [integrations/openclaw/openclaw.plugin.json:1-10]()

---

# Page: Model Zoo and Resources

# Model Zoo and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [examples/industrial_data_pretraining/whisper/README.md](examples/industrial_data_pretraining/whisper/README.md)
- [examples/industrial_data_pretraining/whisper/demo.py](examples/industrial_data_pretraining/whisper/demo.py)
- [examples/industrial_data_pretraining/whisper/demo_from_openai.py](examples/industrial_data_pretraining/whisper/demo_from_openai.py)
- [examples/industrial_data_pretraining/whisper/finetune.sh](examples/industrial_data_pretraining/whisper/finetune.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_local.sh](examples/industrial_data_pretraining/whisper/infer_from_local.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_openai.sh](examples/industrial_data_pretraining/whisper/infer_from_openai.sh)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [funasr/download/name_maps_from_hub.py](funasr/download/name_maps_from_hub.py)
- [funasr/models/whisper/model.py](funasr/models/whisper/model.py)
- [model_zoo/modelscope_models.md](model_zoo/modelscope_models.md)
- [model_zoo/modelscope_models_zh.md](model_zoo/modelscope_models_zh.md)
- [model_zoo/readme.md](model_zoo/readme.md)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh)
- [runtime/docs/SDK_tutorial.md](runtime/docs/SDK_tutorial.md)
- [runtime/docs/SDK_tutorial_en.md](runtime/docs/SDK_tutorial_en.md)
- [runtime/docs/SDK_tutorial_en_zh.md](runtime/docs/SDK_tutorial_en_zh.md)
- [runtime/docs/SDK_tutorial_online.md](runtime/docs/SDK_tutorial_online.md)
- [runtime/docs/SDK_tutorial_online_zh.md](runtime/docs/SDK_tutorial_online_zh.md)
- [runtime/docs/SDK_tutorial_zh.md](runtime/docs/SDK_tutorial_zh.md)
- [tests/test_hf_model_aliases.py](tests/test_hf_model_aliases.py)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)

</details>



## Purpose and Scope

This page catalogs the pre-trained models available in FunASR, including their specifications, performance characteristics, and access methods. FunASR provides a comprehensive collection of industrial-grade speech models across multiple repositories (ModelScope, HuggingFace, OpenAI), covering tasks such as automatic speech recognition (ASR), voice activity detection (VAD), punctuation restoration, speaker verification, emotion recognition, and multimodal processing.

For information about model architecture implementations, see [Model Architectures](#5). For training custom models, see [Training and Fine-tuning](#8). For deploying models as services, see [Runtime and Deployment](#4).

---

## Model Repository Architecture

FunASR integrates with major model repositories through the `AutoModel` class. Models are resolved via name mappings and automatically downloaded to local cache directories on first use.

### Repository Integration and Code Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserCode["User Code:<br/>model = AutoModel(model='paraformer-zh')"]
    end
    
    subgraph "AutoModel Class - funasr/auto/auto_model.py"
        AutoModelInit["AutoModel.__init__()"]
        NameResolver["_resolve_model_name()<br/>using name_maps_ms/hf/openai"]
        DownloadFunc["download_model()<br/>funasr/download/download_model_from_hub.py"]
    end
    
    subgraph "Name Maps - funasr/download/name_maps_from_hub.py"
        MSMap["name_maps_ms<br/>Dict[str, str]"]
        HFMap["name_maps_hf<br/>Dict[str, str]"]
        OAMap["name_maps_openai<br/>Dict[str, str]"]
    end
    
    subgraph "Model Hub APIs"
        ModelScope["ModelScope API<br/>download_from_ms()"]
        HuggingFace["HuggingFace API<br/>download_from_hf()"]
        OpenAI["OpenAI Whisper<br/>whisper.load_model()"]
    end
    
    subgraph "Local Cache Directories"
        MSCache["~/.cache/modelscope/hub/models/"]
        HFCache["~/.cache/huggingface/hub/models/"]
    end
    
    subgraph "Model Registry - funasr/register/tables.py"
        ModelRegistry["tables.model_classes<br/>@tables.register decorator"]
        ModelClasses["Registered Models:<br/>Paraformer, SenseVoice,<br/>WhisperWarp, QwenAudioWarp"]
    end
    
    UserCode --> AutoModelInit
    AutoModelInit --> NameResolver
    NameResolver --> MSMap
    NameResolver --> HFMap
    NameResolver --> OAMap
    
    MSMap -->|hub='ms'| DownloadFunc
    HFMap -->|hub='hf'| DownloadFunc
    OAMap -->|hub='openai'| DownloadFunc
    
    DownloadFunc -->|download_from_ms| ModelScope
    DownloadFunc -->|download_from_hf| HuggingFace
    DownloadFunc -->|hub='openai'| OpenAI
    
    ModelScope --> MSCache
    HuggingFace --> HFCache
    
    MSCache --> ModelRegistry
    HFCache --> ModelRegistry
    
    ModelRegistry --> ModelClasses
```

**Sources:** [funasr/download/name_maps_from_hub.py:1-57](), [funasr/models/whisper/model.py:20-33](), [funasr/download/download_model_from_hub.py:9-41]()

---

## Model Registry System

FunASR uses dictionary-based name mappings to translate user-friendly model names into repository-specific identifiers. Parallel dictionaries (`name_maps_ms`, `name_maps_hf`, `name_maps_openai`) support the corresponding model hubs.

### Name Resolution Mechanism

```mermaid
graph LR
    subgraph "User Code"
        UserCall["AutoModel(model='paraformer-zh', hub='ms')"]
    end
    
    subgraph "name_maps_from_hub.py Dictionaries"
        MSMap["name_maps_ms"]
        HFMap["name_maps_hf"]
        OAMap["name_maps_openai"]
    end
    
    subgraph "Resolved Repository IDs"
        MSID["'iic/speech_paraformer-large_asr_nat-zh-cn...'"]
        HFID["'funasr/paraformer-zh'"]
        OAID["'large-v3'"]
    end
    
    subgraph "Hub API Calls"
        MSDownload["download_from_ms()"]
        HFDownload["download_from_hf()"]
        OADownload["whisper.load_model()"]
    end
    
    UserCall -->|hub='ms'| MSMap
    UserCall -->|hub='hf'| HFMap
    UserCall -->|hub='openai'| OAMap
    
    MSMap -->|Dict lookup| MSID
    HFMap -->|Dict lookup| HFID
    OAMap -->|Dict lookup| OAID
    
    MSID --> MSDownload
    HFID --> HFDownload
    OAID --> OADownload
```

**Sources:** [funasr/download/name_maps_from_hub.py:1-57](), [funasr/models/whisper/model.py:52-56]()

---

## Primary ASR Models

The following table lists the representative speech recognition models available in FunASR, their capabilities, and performance profiles.

| Model Alias | Hub Mapping (ModelScope) | Languages | Key Features | Speed (GPU) |
|:-----------|:-------------------------|:----------|:-------------|:------------|
| `sensevoice` | `iic/SenseVoiceSmall` | zh/en/ja/ko/yue | Emotion, Event detection, LID | 170x |
| `paraformer` | `iic/speech_paraformer-large_asr_nat-zh-cn...` | zh/en | Industrial-grade, Punctuation | 120x |
| `paraformer-zh-streaming` | `iic/speech_paraformer-large_asr_nat-zh-cn...online` | zh/en | Real-time/Streaming ASR | - |
| `fun-asr-nano` | `FunAudioLLM/Fun-ASR-Nano` | zh/en/ja + Dialects | LLM-based, Timestamps | 17x |
| `Whisper-large-v3-turbo` | `iic/Whisper-large-v3-turbo` | Multilingual | ASR, Translation, LID | - |

**Sources:** [funasr/download/name_maps_from_hub.py:1-19](), [examples/openai_api/README.md:89-95](), [model_zoo/modelscope_models_zh.md:19-27]()

---

## Supporting Models

### VAD, Punctuation, and Enhancement Models

These models are often used as components within an `AutoModel` pipeline to provide end-to-end processing.

| Model Alias | Type | ModelScope Path | Code Registry Key |
|:-----------|:-----|:----------------|:------------------|
| `fsmn-vad` | VAD | `iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` | `fsmn-vad` |
| `ct-punc` | Punctuation | `iic/punc_ct-transformer_cn-en-common-vocab471067-large` | `ct-punc` |
| `cam++` | Speaker | `iic/speech_campplus_sv_zh-cn_16k-common` | `cam++` |
| `emotion2vec_plus_large` | Emotion | `iic/emotion2vec_plus_large` | `emotion2vec_plus_large` |
| `fa-zh` | Alignment | `iic/speech_timestamp_prediction-v1-16k-offline` | `fa-zh` |

**Sources:** [funasr/download/name_maps_from_hub.py:7-17](), [model_zoo/readme.md:30-32](), [examples/industrial_data_pretraining/whisper/demo.py:12]()

---

## Accessing Models

### Using AutoModel API

Models are loaded using the `AutoModel` class. The toolkit handles the mapping from aliases (like `Whisper-large-v3-turbo`) to the actual hub path and initializes the corresponding wrapper class (e.g., `WhisperWarp` for Whisper models).

```python
from funasr import AutoModel

# Load Whisper via FunASR wrapper with integrated VAD
model = AutoModel(
    model="Whisper-large-v3-turbo",
    vad_model="iic/speech_fsmn_vad_zh-cn-16k-common-pytorch",
    vad_kwargs={"max_single_segment_time": 30000},
)

# Inference with specific DecodingOptions for Whisper
DecodingOptions = {
    "task": "transcribe",
    "language": None,
    "beam_size": None,
    "fp16": True,
    "without_timestamps": False,
}

res = model.generate(
    input="https://isv-data.oss-cn-hangzhou.aliyuncs.com/ics/MaaS/ASR/test_audio/asr_example_zh.wav",
    DecodingOptions=DecodingOptions,
)
```

**Sources:** [examples/industrial_data_pretraining/whisper/demo.py:10-30](), [funasr/models/whisper/model.py:20-33](), [funasr/models/whisper/model.py:111-190]()

### Deployment Matrix and Resource Selection

For production deployment, users should select a path based on throughput and latency requirements:

*   **Python API**: Best for offline jobs and first evaluation [docs/deployment_matrix.md:10]().
*   **OpenAI-compatible API**: Easiest integration for apps already supporting OpenAI audio APIs, providing endpoints like `/v1/audio/transcriptions` [examples/openai_api/README.md:5-16]().
*   **Runtime WebSocket**: Required for live captions and long-lived audio streams [docs/deployment_matrix.md:15]().
*   **vLLM Acceleration**: Recommended for high-throughput LLM-based ASR like `fun-asr-nano` [docs/deployment_matrix.md:17]().

**Sources:** [docs/deployment_matrix.md:5-21](), [examples/openai_api/README.md:98-103]()

---

## Model Licensing

### Software License
The FunASR framework code is licensed under the **MIT License**.
**Sources:** [examples/industrial_data_pretraining/whisper/demo.py:4]()

### Model License
Pre-trained models from the ModelScope ecosystem typically follow the **FunASR Model Open Source License Agreement**. Users are free to use, copy, modify, and share models provided they indicate the model source and author information.
**Sources:** [model_zoo/readme.md:5-6](), [docs/index.rst:10]()

---

# Page: License and Community

# License and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask_questions.md](.github/ISSUE_TEMPLATE/ask_questions.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/deployment_help.md](.github/ISSUE_TEMPLATE/deployment_help.md)
- [.github/ISSUE_TEMPLATE/error_docs.md](.github/ISSUE_TEMPLATE/error_docs.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Contribution.md](Contribution.md)
- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)
- [docs/blog_whisper_vs_funasr_zh.md](docs/blog_whisper_vs_funasr_zh.md)
- [docs/community_growth_20k.md](docs/community_growth_20k.md)
- [docs/community_projects.md](docs/community_projects.md)
- [docs/community_projects_zh.md](docs/community_projects_zh.md)
- [docs/repository_roles.md](docs/repository_roles.md)
- [docs/repository_roles_zh.md](docs/repository_roles_zh.md)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml)
- [scripts/check_funasr_website_static.py](scripts/check_funasr_website_static.py)
- [scripts/collect_growth_metrics.py](scripts/collect_growth_metrics.py)
- [tests/test_check_funasr_website_static.py](tests/test_check_funasr_website_static.py)
- [tests/test_collect_growth_metrics.py](tests/test_collect_growth_metrics.py)
- [tests/test_community_projects_entries.py](tests/test_community_projects_entries.py)
- [tests/test_growth_plan_doc.py](tests/test_growth_plan_doc.py)

</details>



This page documents the licensing terms for FunASR software and models, community communication channels, and guidelines for contributing to the project. FunASR employs a dual-license structure: the MIT License governs the framework code, while model weights are released under a separate FunASR Model Open Source License Agreement.

---

## Dual License Structure

FunASR uses two distinct licenses to govern different components of the project:

### Software License: MIT

The FunASR framework code is released under the **MIT License** (Copyright FunASR 2025) [LICENSE:1-2](). This includes all Python modules, training infrastructure, and deployment tools.

**Key Terms:**
- **Permissions**: Free to use, modify, distribute, sublicense, and sell [LICENSE:4-9]().
- **Conditions**: Must include copyright notice and license text [LICENSE:11-12]().
- **Limitations**: Provided "as is" without warranty [LICENSE:14-20]().

**Sources:** [LICENSE:1-20]()

### Model License: FunASR Model Open Source License Agreement

Pre-trained model weights and their fine-tuned derivatives are governed by the **FunASR Model Open Source License Agreement Version 1.1** (Copyright Alibaba Group 2023-2028) [MODEL_LICENSE:1-5]().

**Key Terms:**
- **Permissions**: Free to use, copy, modify, and share model weights [MODEL_LICENSE:16-18]().
- **Requirements**:
  - Must attribute source and author information [MODEL_LICENSE:22-23]().
  - Must retain relevant model names in [FunASR Software] [MODEL_LICENSE:22-23]().
  - Fine-tuned models (derivatives) are included in this scope [MODEL_LICENSE:12]().
- **Purpose**: For reference and learning purposes [MODEL_LICENSE:26]().
- **Liability**: Alibaba Group assumes no responsibility for direct or indirect losses [MODEL_LICENSE:26]().

**Sources:** [MODEL_LICENSE:1-108]()

---

## Repository Roles and Ecosystem

The FunASR ecosystem is distributed across four primary repositories, each with specific maintenance responsibilities to prevent duplicate implementation drift [docs/repository_roles.md:15-16]().

| Repository | Canonical Responsibility |
| :--- | :--- |
| `modelscope/FunASR` | **Toolkit/Runtime**: Framework, inference pipelines, deployment services (WebSocket), and components (VAD/Punctuation/ITN) [docs/repository_roles.md:23](). |
| `QwenAudio/Fun-ASR` | **Model Family**: Fun-ASR-Nano/MLT weights, documentation, benchmarks, and GGUF/vLLM model-level integrations [docs/repository_roles.md:24](). |
| `QwenAudio/SenseVoice` | **Foundation Model**: SenseVoice weights, LID/SER/AED capabilities, and model-side usage [docs/repository_roles.md:25](). |
| `modelscope/FunClip` | **Application**: Video transcription UI, subtitle generation, and LLM-assisted clipping [docs/repository_roles.md:26](). |

**Sources:** [docs/repository_roles.md:1-69](), [docs/repository_roles_zh.md:1-69]()

---

## License Jurisdiction and Code Entities

The following diagram bridges the natural language license concepts to the specific code entities and artifacts they govern within the repository.

**Diagram: License Jurisdiction over Code Entities**
```mermaid
graph TB
    subgraph "MIT_License_Scope"
        ["funasr/"] -- "Core Library"
        ["scripts/"] -- "Utility Scripts"
        ["examples/"] -- "Code Samples"
    end
    
    subgraph "Model_License_Scope"
        WEIGHTS["Model Weights (.pt, .onnx)"]
        DERIVATIVES["Fine-tuned Checkpoints"]
        HUB_MODELS["ModelScope/HF Repositories"]
    end
    
    subgraph "User_Actions"
        INSTALL["pip install funasr"]
        INFERENCE["AutoModel.from_pretrained()"]
        METRICS["python scripts/collect_growth_metrics.py"]
    end
    
    INSTALL --> ["funasr/"]
    METRICS --> ["scripts/"]
    INFERENCE --> HUB_MODELS
    
    ["funasr/"] -. governed_by .-> MIT["MIT License Text"]
    HUB_MODELS -. governed_by .-> MODEL_LIC["Model License Agreement"]
    
    style MIT stroke-dasharray: 5 5
    style MODEL_LIC stroke-dasharray: 5 5
```

**Sources:** [LICENSE:1-20](), [MODEL_LICENSE:1-108](), [scripts/collect_growth_metrics.py:1-20]()

---

## Community Resources and Support

FunASR maintains several channels for community communication and technical support, organized by user needs.

### Official Communication Channels

| Channel | Purpose | Links / Access |
| :--- | :--- | :--- |
| **GitHub Issues** | Bug reports, questions, and feature requests | [Issue Templates](https://github.com/modelscope/FunASR/issues/new/choose) |
| **GitHub Discussions** | Share ideas, showcases, and open-ended questions | [Discussions](https://github.com/modelscope/FunASR/discussions) |
| **Model Hubs** | Access pre-trained checkpoints | [Hugging Face](https://huggingface.co/funasr), [ModelScope](https://www.modelscope.cn/) |
| **Documentation** | Official guides and API references | [FunASR Docs](https://modelscope.github.io/FunASR/) |

**Sources:** [.github/ISSUE_TEMPLATE/config.yaml:3-11](), [Contribution.md:7-13]()

### Community Metrics
The project tracks its growth using `scripts/collect_growth_metrics.py`, which aggregates data from GitHub (stars, forks, issues) and PyPI (version, package info) [scripts/collect_growth_metrics.py:47-71](). This script also monitors integration status in external projects like `huggingface/transformers` and `ray-project/ray` [scripts/collect_growth_metrics.py:35-42]().

---

## Contribution Guidelines

The community welcomes contributions that improve first-time user success, deployment reliability, or benchmark reproducibility [docs/community_growth_20k.md:3-5]().

### High-Impact Areas
- **Quick start reliability**: Installation notes and dependency fixes [docs/community_growth_20k.md:88-92]().
- **Deployment recipes**: OpenAI-compatible API, WebSocket, Docker, and vLLM integration [docs/community_growth_20k.md:94-100]().
- **Benchmarks**: Reproducible speed and WER/CER scripts [docs/community_growth_20k.md:89]().

### Development Workflow
1. **Setup**: Clone the repo and install in editable mode: `pip install -e ./` [CONTRIBUTING.md:16-20]().
2. **Validation**: Run `python -m compileall funasr examples tests` before submitting [CONTRIBUTING.md:33-37]().
3. **Issue Reporting**: Use specific templates for `bug_report.md`, `deployment_help.md`, or `ask_questions.md` to provide environment details [CONTRIBUTING.md:49-52]().

**Diagram: Contribution and Issue Triage Flow**
```mermaid
graph LR
    subgraph "User_Interaction"
        BUG["bug_report.md"]
        HELP["deployment_help.md"]
        STORY["showcase.md"]
    end

    subgraph "Maintenance_Process"
        TRIAGE["Weekly Triage"]
        LABELS["Labels: bug, question, good-first-issue"]
        DOCS["Update Documentation"]
    end

    subgraph "Code_Contribution"
        PR["PULL_REQUEST_TEMPLATE.md"]
        CHECK["compileall validation"]
    end

    BUG --> TRIAGE
    HELP --> TRIAGE
    STORY --> TRIAGE
    TRIAGE --> LABELS
    LABELS --> PR
    PR --> CHECK
    CHECK --> DOCS
```

**Sources:** [CONTRIBUTING.md:1-56](), [.github/ISSUE_TEMPLATE/bug_report.md:1-10](), [docs/community_growth_20k.md:63-68]()

---

## Community Conduct and Enforcement

### Conduct Guidelines
- **Encouraged**: Friendly, polite, and respectful interaction [MODEL_LICENSE:30-32]().
- **Prohibited**: Unjustified denigration, malicious smearing, or baseless insults against [FunASR Software] [MODEL_LICENSE:34-36]().

### Enforcement and Termination
- **Automatic Forfeiture**: Engaging in prohibited behavior results in the automatic forfeiture of all licenses under the Model License Agreement [MODEL_LICENSE:36-37]().
- **Termination**: Violation of any terms results in immediate termination of the license, requiring the user to cease all use and sharing of the software/models [MODEL_LICENSE:39-40]().

**Sources:** [MODEL_LICENSE:30-41](), [MODEL_LICENSE:84-95]()

---

## Summary of Compliance

| Artifact | License | Requirement |
| :--- | :--- | :--- |
| **Framework Code** | MIT | Include copyright and permission notice [LICENSE:11-12](). |
| **Model Weights** | FunASR Model License | Attribute source/author; retain model names [MODEL_LICENSE:22-23](). |
| **Fine-tuned Models** | FunASR Model License | Governed as derivatives of [FunASR Software] [MODEL_LICENSE:12](). |
| **Issues/PRs** | Community Guidelines | Follow templates; maintain respectful discourse [CONTRIBUTING.md:49-52](). |

**Sources:** [LICENSE:1-20](), [MODEL_LICENSE:1-108](), [CONTRIBUTING.md:1-56]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [docs/images/wechat.png](docs/images/wechat.png)
- [docs/vllm_guide.md](docs/vllm_guide.md)
- [docs/vllm_guide_zh.md](docs/vllm_guide_zh.md)
- [docs/vllm_guide_zh_v2.md](docs/vllm_guide_zh_v2.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh](examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh)
- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)
- [funasr/version.txt](funasr/version.txt)
- [runtime/docs/SDK_advanced_guide_offline.md](runtime/docs/SDK_advanced_guide_offline.md)
- [runtime/docs/SDK_advanced_guide_offline_en.md](runtime/docs/SDK_advanced_guide_offline_en.md)
- [runtime/docs/SDK_advanced_guide_offline_en_zh.md](runtime/docs/SDK_advanced_guide_offline_en_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu.md](runtime/docs/SDK_advanced_guide_offline_gpu.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu_zh.md](runtime/docs/SDK_advanced_guide_offline_gpu_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_zh.md](runtime/docs/SDK_advanced_guide_offline_zh.md)
- [runtime/docs/SDK_advanced_guide_online.md](runtime/docs/SDK_advanced_guide_online.md)
- [runtime/docs/SDK_advanced_guide_online_zh.md](runtime/docs/SDK_advanced_guide_online_zh.md)
- [runtime/readme.md](runtime/readme.md)
- [runtime/readme_cn.md](runtime/readme_cn.md)
- [setup.py](setup.py)
- [tests/test_docs_funasr_install_commands.py](tests/test_docs_funasr_install_commands.py)
- [tests/test_fun_asr_nano_lora_injection.py](tests/test_fun_asr_nano_lora_injection.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)
- [tests/test_vllm_model_source_docs.py](tests/test_vllm_model_source_docs.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural patterns found within the FunASR toolkit. It is intended to help onboarding engineers navigate the technical jargon and implementation details of the repository.

## Core Architectural Terms

### AutoModel
The primary entry point for users to interact with the FunASR toolkit. It provides a high-level interface for model loading, inference, and pipeline management.
*   **Implementation**: `AutoModel` acts as a factory and manager, handling the downloading of models from various hubs (ModelScope, HuggingFace) and orchestrating sub-models like VAD and Punctuation. It supports loading from local paths or remote URLs.
*   **Code Pointers**:
    *   Class definition: [funasr/auto/auto_model.py:182-184]()
    *   Inference logic: [funasr/auto/auto_model.py:228-230]()
    *   Data iterator preparation: [funasr/auto/auto_model.py:111-179]()
    *   Rich Transcription Post-processing: [funasr/utils/postprocess_utils.py:1-50]()

### Tables Registry
A central registration system used to decouple the toolkit's core logic from specific model implementations. It allows for dynamic lookup of classes (models, frontends, tokenizers) based on configuration strings.
*   **Implementation**: Uses decorators to register classes into a global dictionary. Errors during import are tracked to provide debugging information if a component fails to load.
*   **Code Pointers**:
    *   Registry logic: [funasr/register.py:1-20]()
    *   Unregistered component error formatting: [funasr/auto/auto_model.py:66-101]()
    *   Printing registered components: [funasr/bin/train.py:78-78]()

## ASR Domain Concepts

### CIF (Continuous Integrate-and-Fire)
A mechanism used in non-autoregressive models (like Paraformer) to predict the number of output tokens and their locations from speech frames by integrating acoustic information.
*   **Implementation**: It integrates frame-level weights (`alphas`) until a threshold is reached, signaling a "fire" (a token boundary).
*   **Code Pointers**:
    *   CIF calculation without hidden states: [funasr/utils/timestamp_tools.py:11-34]()
    *   Standard LFR6 timestamp prediction: [funasr/utils/timestamp_tools.py:37-122]()

### vLLM Inference Engine
An integration that splits LLM-based ASR models (like Fun-ASR-Nano or GLM-ASR-Nano) into a PyTorch encoder stage and a vLLM decoding stage for massive throughput gains.
*   **Implementation**: Uses PagedAttention and continuous batching to achieve up to 340x speedup compared to standard PyTorch `generate()`.
*   **Code Pointers**:
    *   Architecture documentation: [docs/vllm_guide.md:102-143]()
    *   Supported models list: [docs/vllm_guide.md:52-95]()
    *   AutoModelVLLM Class: [funasr/auto/auto_model_vllm.py:1-100]()

### VAD (Voice Activity Detection)
The process of detecting the presence or absence of human speech. FunASR typically uses FSMN-VAD which supports both streaming and non-streaming modes with dynamic silence thresholds.
*   **Implementation**: Uses a state machine to track speech segments and silences.
*   **Code Pointers**:
    *   VAD State Machine: [funasr/models/fsmn_vad_streaming/model.py:44-48]()
    *   Silence Schedules: [funasr/models/fsmn_vad_streaming/model.py:23-41]()
    *   Merging VAD segments: [funasr/auto/auto_model.py:27-27]()

## Training & Infrastructure

### DDP vs. FSDP vs. DeepSpeed
*   **DDP (Distributed Data Parallel)**: Standard PyTorch data parallelism where the model is replicated across GPUs. [funasr/bin/train.py:130-138]()
*   **FSDP (Fully Sharded Data Parallel)**: Memory-efficient strategy sharding model parameters and gradients. Includes custom auto-wrap policies. [funasr/bin/train.py:139-170]()
*   **DeepSpeed**: Integrated for large-scale training with specialized `Trainer` logic for sharded states. [funasr/train_utils/trainer_ds.py:158-170]()

### Trainer
The core class managing the training loop, including epoch iteration, gradient accumulation, and checkpoint management.
*   **Implementation**: Handles mixed precision (FP16/BF16) via `autocast` and manages N-best model averaging.
*   **Code Pointers**:
    *   Standard Trainer: [funasr/train_utils/trainer.py:39-147]()
    *   DeepSpeed Trainer: [funasr/train_utils/trainer_ds.py:45-170]()
    *   Checkpoint saving: [funasr/train_utils/trainer.py:148-182]()

## Code Entity Space Mapping

### Natural Language to Code Entity Mapping (Inference)

The following diagram maps high-level inference concepts to their corresponding code entities within the `funasr` package.

**Diagram: Inference Pipeline Mapping**
```mermaid
graph TD
    "Audio Input" -->|"prepare_data_iterator()"| B["funasr/auto/auto_model.py"]
    B -->|"AutoModel.inference()"| C["Model Pipeline"]
    subgraph "Model Pipeline"
        C --> D["FSMN-VAD (vad_model)"]
        D --> E["Paraformer/SenseVoice (model)"]
        E --> F["CT-Transformer (punc_model)"]
    end
    F --> G["timestamp_sentence()"]
    G -->|"Transcription Output"| H["Final Result"]

    style B stroke-width:2px
    style G stroke-width:2px
```
**Sources**: [funasr/auto/auto_model.py:111-182](), [funasr/utils/timestamp_tools.py:125-130]()

### Natural Language to Code Entity Mapping (Training)

The following diagram maps the training workflow to the specific classes and functions responsible for execution.

**Diagram: Training Infrastructure Mapping**
```mermaid
graph LR
    "Config (Hydra)" --> A["funasr/bin/train.py:main_hydra"]
    A --> B["funasr/auto/auto_model.py:AutoModel"]
    B --> C["funasr/train_utils/trainer.py:Trainer"]
    
    subgraph "Trainer Execution"
        C --> D["Trainer.train_epoch()"]
        D --> E["Trainer.save_checkpoint()"]
        E --> F["average_checkpoints()"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
```
**Sources**: [funasr/bin/train.py:41-90](), [funasr/train_utils/trainer.py:38-143](), [funasr/train_utils/average_nbest_models.py:25-25]()

## Glossary Table

| Term | Definition | Primary Code Location |
| :--- | :--- | :--- |
| **Frontend** | Handles audio feature extraction (e.g., Fbank). | [funasr/auto/auto_model.py:105-105]() |
| **Tokenizer** | Converts text to subword units or IDs. | [funasr/tokenizer/sentencepiece_tokenizer.py:1-10]() |
| **LFR** | Low Frame Rate; technique to reduce temporal resolution for efficiency. | [funasr/utils/timestamp_tools.py:37-37]() |
| **CMVN** | Cepstral Mean and Variance Normalization for acoustic features. | [funasr/auto/auto_model.py:33-33]() |
| **SeACo** | Semantic-Aware Contextual Paraformer for hotword biasing. | [funasr/models/seaco_paraformer/model.py:49-58]() |
| **LoRA** | Low-Rank Adaptation; marks only LoRA layers as trainable. | [funasr/bin/train.py:122-126]() |
| **SCP** | Kaldi-style file format mapping IDs to audio paths. | [funasr/auto/auto_model.py:115-115]() |
| **JSONL** | Newline-delimited JSON for structured dataset storage. | [funasr/auto/auto_model.py:131-134]() |
| **SANM** | Self-Attention Network with FSMN memory block. | [funasr/models/sense_voice/model.py:99-146]() |

**Sources**: [funasr/auto/auto_model.py:1-182](), [funasr/bin/train.py:1-130](), [funasr/utils/timestamp_tools.py:37-122](), [funasr/models/seaco_paraformer/model.py:49-120](), [funasr/models/sense_voice/model.py:99-146]()