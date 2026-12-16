# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



## Purpose and Scope

Fish Speech is an advanced, LLM-based multilingual text-to-speech (TTS) and voice-cloning system designed to bridge natural language text input with high-fidelity audio waveform generation [README.md:1-44](). It supports dozens of languages, low-latency production streaming, precise prosody manipulation via inline natural-language tags, and zero-shot voice cloning [README.md:84-98]().

This page serves as the high-level parent overview of the system. For deeper technical explorations, please refer to the child pages:
- **System Architecture**: Detailed breakdown of S2-Pro's DualAR transformer and Drama 3's FishOmni MoE models, configuration detection, and unified runtimes. For details, see [System Architecture](#1.1).
- **Project Structure**: Repository layout, key source directories (`fish_speech/`, `tools/`), configuration files, and tooling. For details, see [Project Structure](#1.2).

**Sources:** [README.md:1-121](), [docs/en/index.md:1-120]()

## Flagship Models

Fish Speech features two primary flagship model lines, both of which are automatically detected from their respective `config.json` files and served through a unified runtime and command-line interface [README.md:73-81]().

| Model | Size / Architecture | HuggingFace Weights | Primary Focus |
|-------|--------------------|---------------------|---------------|
| **Drama 3** | 35B-A3B (3B active per token, MoE) [README.md:77]() | [HuggingFace (`fishaudio/drama-3`)](https://huggingface.co/fishaudio/drama-3) [README.md:33-35]() | Multi-character scene production, multi-turn director revision, local audio editing/infilling, and long-form conversational synthesis [README.md:84-97](). |
| **S2-Pro** | 4B parameters (DualAR transformer) | [HuggingFace (`fishaudio/s2-pro`)](https://huggingface.co/fishaudio/s2-pro) [README.md:36-38]() | High-speed multilingual inference, zero-shot voice cloning, and production-grade streaming [README.md:116-121](). |

**Sources:** [README.md:73-81](), [docs/en/index.md:69-76]()

## Key Capabilities

The system provides a comprehensive suite of speech generation and editing capabilities:
- **Voice Cloning:** Rapid zero-shot voice cloning using 10–30 seconds of reference audio, achieving state-of-the-art cross-lingual cloning error rates (CER / WER) [README.md:93-97]().
- **Inline Natural-Language Tags:** Fine-grained control over emotion, prosody, and style using inline tags such as `[whisper]`, `[angry]`, and `[laughing]` [README.md:98]().
- **Multi-Speaker Production:** Native multi-speaker and script-style multi-character scene generation [README.md:88]().
- **Infilling and Local Editing:** Precise audio editing (e.g., replacing individual words or phrases) while preserving surrounding timbre and acoustic continuity (supported natively in Drama 3) [README.md:89]().
- **Streaming and Low Latency:** Production-grade streaming architectures supporting integration with advanced inference backends like SGLang-Omni and vLLM-Omni [README.md:63-65]().

**Sources:** [README.md:84-111](), [docs/en/index.md:80-107]()

## Licensing Notice

The codebase and its associated model weights are released under the **FISH AUDIO COMMUNITY LICENSE** (see `LICENSE`), while S2-Pro weights remain under the Fish Audio Research License [README.md:47-50](). Commercial use is subject to the revenue thresholds and licensing terms outlined in `LICENSE`.

**Sources:** [README.md:47-50](), [LICENSE:1-34]()

## Natural Language to Code Entity Mapping

The following diagrams map high-level natural language concepts and system features to their concrete code entities within the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LC["VoiceCloningAndInlining"]
        MC["MultiCharacterSceneAndRevision"]
    end

    subgraph "CodeEntitySpace"
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
        ModelMgr["ModelManager<br/>tools/api_server.py"]
        TextProc["FishTokenizer<br/>fish_speech/tokenizer.py"]
        ModelDir["fish_speech/models/"]
    end

    LC --> TextProc
    MC --> Engine
    Engine --> ModelMgr
    ModelMgr --> ModelDir
```
**Model and Component Mapping Diagram**

**Sources:** [README.md:73-81](), [fish_speech/inference_engine/]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Gen["TextToSpeechGeneration"]
    end

    subgraph "CodeEntitySpace"
        CLI["CLI Entrypoint<br/>tools/llama/generate.py"]
        API["API Server Routes<br/>tools/api_server.py"]
        Backbone["FishOmni / DualARTransformer<br/>fish_speech/models/"]
        Codec["DAC Decoder<br/>fish_speech/models/dac/"]
    end

    NL_Gen --> CLI
    NL_Gen --> API
    CLI --> Backbone
    API --> Backbone
    Backbone --> Codec
```
**Inference Pipeline Mapping Diagram**

**Sources:** [README.md:55-81](), [tools/api_server.py]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/index.md](docs/en/index.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/fish_omni/generate.py](fish_speech/models/text2semantic/fish_omni/generate.py)
- [fish_speech/models/text2semantic/fish_omni/tower.py](fish_speech/models/text2semantic/fish_omni/tower.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the core architectural designs of Fish Speech, contrasting the S2-Pro model's Dual-Autoregressive (Dual-AR) transformer and Descript Audio Codec (DAC) three-stage pipeline with Drama 3's single-pass FishOmni Mixture-of-Experts (MoE) 35B-A3B backbone. It covers how checkpoints are automatically inspected for model-type detection via `config.json` and how the command-line interface (CLI) and HTTP API share a unified runtime execution engine.

Sources: [fish_speech/models/text2semantic/llama.py:25-94](), [fish_speech/models/text2semantic/fish_omni/model.py:1-60]()

---

## Architectural Paradigms: S2-Pro vs. Drama 3

Fish Speech supports two primary model families. S2-Pro uses a 4B parameter Dual-AR transformer coupled with a 10-codebook RVQ DAC audio codec, requiring a three-stage pipeline (reference audio VQ extraction, semantic text-to-token generation, and codebook audio synthesis). Drama 3 utilizes a single-pass 35B-A3B FishOmni Mixture-of-Experts (MoE) architecture that integrates text, semantic codes, and residual codebooks directly into a unified backbone.

**Diagram: Natural Language Space to Code Entity Space — Flagship Architectures**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        S2ProDesc["S2-Pro: 3-Stage DualAR Pipeline<br/>(Text → Semantic AR → Residual Fast AR → DAC)"]
        Drama3Desc["Drama 3: Single-Pass FishOmni MoE<br/>(Unified Text + Interleaved Codebooks)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DualARClass["DualARTransformer<br/>fish_speech/models/text2semantic/llama.py"]
        FishOmniClass["FishOmniModel<br/>fish_speech/models/text2semantic/fish_omni/model.py"]
        DACEncoder["modded_dac.py / dac/inference.py"]
    end

    S2ProDesc --> DualARClass
    S2ProDesc --> DACEncoder
    Drama3Desc --> FishOmniClass
```

Sources: [fish_speech/models/text2semantic/llama.py:659-795](), [fish_speech/models/text2semantic/fish_omni/model.py:1-100]()

---

## Automatic Model-Type Detection via config.json

Both S2-Pro and Drama 3 checkpoints are loaded and configured dynamically. The model loading utility inspects the `config.json` file at the checkpoint root directory to determine whether to instantiate a naive transformer, a dual-ar transformer, or a fish-omni model.

**Diagram: Natural Language Space to Code Entity Space — Configuration Dispatch**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Configuration Dispatch Flow"]
        ConfigLoad["Load config.json from Checkpoint Path"]
        TypeCheck["Inspect model_type field"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BaseArgs["BaseModelArgs.from_pretrained()<br/>fish_speech/models/text2semantic/llama.py"]
        NaiveMatch["case 'naive' → NaiveModelArgs"]
        DualARMatch["case 'dual_ar' → DualARModelArgs"]
        OmniMatch["case 'fish_qwen3_omni' → _from_fish_qwen3_omni()"]
        OmniCheck["is_fish_omni_checkpoint()<br/>fish_speech/models/text2semantic/fish_omni/model.py"]
    end

    ConfigLoad --> TypeCheck
    TypeCheck --> BaseArgs
    BaseArgs --> NaiveMatch
    BaseArgs --> DualARMatch
    BaseArgs --> OmniMatch
    TypeCheck --> OmniCheck
```

Sources: [fish_speech/models/text2semantic/llama.py:70-137](), [fish_speech/models/text2semantic/fish_omni/model.py:35-80]()

---

## Unified Runtime for CLI and API

The inference engine provides a shared execution runtime for both command-line tools and the HTTP API server. Whether invoked via `tools/api_server.py`, `tools/api_client.py`, or individual model scripts, requests pass through abstract inference wrappers that handle tokenization, VQ reference prompt construction, and decoding strategies without duplicating model execution logic.

**Diagram: Natural Language Space to Code Entity Space — Unified Runtime**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Execution Interfaces"]
        CLIClient["CLI Tools<br/>(inference.py, api_client.py)"]
        APIServer["HTTP API Server<br/>(tools/api_server.py)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TTSInfEngine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
        RefLoader["ReferenceLoader & VQManager<br/>fish_speech/inference_engine/"]
        GenFunc["generate() / generate_drama3()<br/>inference.py & fish_omni/generate.py"]
    end

    CLIClient --> TTSInfEngine
    APIServer --> TTSInfEngine
    TTSInfEngine --> RefLoader
    TTSInfEngine --> GenFunc
```

Sources: [fish_speech/models/text2semantic/inference.py:1-60](), [fish_speech/models/text2semantic/fish_omni/generate.py:1-50]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.project-root](.project-root)
- [API_FLAGS.txt](API_FLAGS.txt)
- [fish_speech/configs/modded_dac_vq.yaml](fish_speech/configs/modded_dac_vq.yaml)
- [fish_speech/content_sequence.py](fish_speech/content_sequence.py)
- [fish_speech/conversation.py](fish_speech/conversation.py)
- [fish_speech/models/dac/inference.py](fish_speech/models/dac/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [fish_speech/tokenizer.py](fish_speech/tokenizer.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_visualization.py](tests/test_visualization.py)

</details>



This document maps the physical and logical layout of the `fish-speech` repository. It provides technical details on the directory organization, core module responsibilities, configuration files, and how high-level architectural concepts bridge to specific code entities within the codebase.

## Repository Layout Overview

The repository is structured around a core Python library (`fish_speech/`), an auxiliary tooling and server package (`tools/`), a React-based frontend (`awesome_webui/`), container files (`docker/`), and automated tests (`tests/`). Root-level configuration files govern dependencies, type checking, and workspace root discovery [.project-root:1](), [pyproject.toml:1-43]().

```mermaid
graph TD
    Root["fish-speech (Root)"] --> FishSpeech["fish_speech/"]
    Root --> Tools["tools/"]
    Root --> WebUI["awesome_webui/"]
    Root --> Docker["docker/"]
    Root --> Tests["tests/"]
    Root --> Docs["docs/"]
    Root --> Configs["Root Config Files"]

    FishSpeech --> Models["models/ (text2semantic, dac, fish_omni)"]
    FishSpeech --> InferenceEngine["inference_engine/"]
    FishSpeech --> Utils["utils/"]
    FishSpeech --> ConfigDir["configs/"]

    Tools --> ApiServer["api_server.py & server/"]
    Tools --> ApiClient["api_client.py"]

    Configs --> Pyproject["pyproject.toml"]
    Configs --> ProjectRoot[".project-root"]
    Configs --> Pyright["pyrightconfig.json"]
    Configs --> ApiFlags["API_FLAGS.txt"]
```
**Title**: Repository physical layout and directory organization.
**Sources**: [.project-root:1](), [pyproject.toml:1-43](), [fish_speech/models/dac/inference.py:15]()

---

## Core Directory Modules

### `fish_speech/`
The primary Python package containing all model definitions, inference engines, tokenizers, and utility functions.
*   **`models/`**: Houses model implementations separated by subsystem:
    *   `text2semantic/`: Contains LLaMA-based transformers such as `BaseModelArgs`, `NaiveModelArgs`, `DualARModelArgs`, and `KVCache` [fish_speech/models/text2semantic/llama.py:24-195]().
    *   `dac/`: Descript Audio Codec implementations (`modded_dac.py`, `rvq.py`, and `inference.py`) for audio encoding and reconstruction [fish_speech/models/dac/inference.py:23-127]().
    *   `fish_omni/`: Backbone components, MoE routing (`moe.py`, `fp8_moe.py`), and generation modules for Drama 3.
*   **`inference_engine/`**: Manages runtime TTS execution, reference audio loading, VQ caching, and voice cloning pipelines.
*   **`utils/`**: Shared helper utilities including sequence formatting, file handling, and logging.
*   **`configs/`**: Hydra configuration YAML files (e.g., `modded_dac_vq.yaml`) used to instantiate model architectures [fish_speech/configs/modded_dac_vq.yaml:1-50]().
*   **Key Root Modules**: 
    *   `tokenizer.py`: Defines `FishTokenizer` and special token mapping for semantic IDs [fish_speech/tokenizer.py:55-88]().
    *   `content_sequence.py`: Manages multimodal sequence representation via `ContentSequence`, `TextPart`, `VQPart`, and `AudioPart` [fish_speech/content_sequence.py:25-121]().
    *   `conversation.py`: Implements chat-template abstractions via `Message` and `Conversation` [fish_speech/conversation.py:19-38]().

### `tools/`
Contains executable utilities, API servers, and client entry points.
*   `api_server.py`: FastAPI / HTTP server providing endpoints for TTS inference, VQ encoding/decoding, and serving the WebUI.
*   `server/`: Modular server sub-components including route views, exception handlers, and model managers.
*   `api_client.py`: Command-line HTTP client for interacting with the running API server.

### Supporting Directories
*   `awesome_webui/`: React and TypeScript single-page application built with Vite and Tailwind CSS, bundled and served directly by the API server at `/ui`.
*   `docker/`: Container recipes including standard and ROCm-accelerated Dockerfiles and Docker Compose manifests.
*   `tests/`: Unit and integration test suite (e.g., `test_visualization.py`) verifying token visualization and sequence handling [tests/test_visualization.py:1-95]().
*   `docs/`: MkDocs Material documentation source tree supporting multi-language translations.

**Sources**: [fish_speech/models/text2semantic/llama.py:24-195](), [fish_speech/models/dac/inference.py:23-127](), [fish_speech/tokenizer.py:55-88](), [fish_speech/content_sequence.py:25-121](), [fish_speech/conversation.py:19-38](), [tests/test_visualization.py:1-95]()

---

## Key Configuration Files

The repository relies on several root-level files to manage dependencies, static analysis, and runtime flags:

*   **`pyproject.toml`**: Defines project metadata, build system requirements (`setuptools`), core pinned dependencies (`torch==2.8.0`, `transformers==5.19.0`), optional GPU/CPU target extras (`stable`, `cpu`, `cu126`, `cu128`, `cu129`), and `uv` package manager overrides [pyproject.toml:1-123]().
*   **`.project-root`**: An empty anchor file utilized by `pyrootutils` to programmatically locate the repository root directory across modules [.project-root:1](), [fish_speech/models/dac/inference.py:15]().
*   **`pyrightconfig.json`**: Configures static analysis and type checking exclusions for local data and build artifacts.
*   **`API_FLAGS.txt`**: Serves as a quick-reference guide for command-line arguments and environment variables required when launching S2-Pro versus Drama 3 models [API_FLAGS.txt:1-16]().

```mermaid
graph LR
    subgraph "Root Config Files"
        PT["pyproject.toml"]
        PR[".project-root"]
        PC["pyrightconfig.json"]
        AF["API_FLAGS.txt"]
    end

    subgraph "Consumption Points"
        UV["uv / pip dependency resolver"] -->|Reads metadata| PT
        PYROOT["pyrootutils.setup_root()"] -->|Finds marker| PR
        IDE["Pyright Type Checker"] -->|Applies exclusions| PC
        CLI["Operator / Shell Script"] -->|Copies flags| AF
    end
```
**Title**: Configuration files and their consumers across the codebase.
**Sources**: [pyproject.toml:1-123](), [.project-root:1](), [API_FLAGS.txt:1-16](), [fish_speech/models/dac/inference.py:15]()

---

## Natural Language to Code Entity Mapping

To bridge conceptual architectural components with the codebase, the following diagram maps high-level system functions directly to their implementing classes and files.

```mermaid
graph TD
    subgraph "Natural Language Concept Space"
        NC1["Text Tokenization & Vocabulary"]
        NC2["Dual-Autoregressive Model Args"]
        NC3["Multimodal Content Sequences"]
        NC4["Audio Codec VQ Encoding"]
    end

    subgraph "Code Entity Space"
        CE1["fish_speech.tokenizer.FishTokenizer"]
        CE2["fish_speech.models.text2semantic.llama.DualARModelArgs"]
        CE3["fish_speech.content_sequence.ContentSequence"]
        CE4["fish_speech.models.dac.modded_dac.DAC"]
    end

    NC1 -->|Implemented by| CE1
    NC2 -->|Implemented by| CE2
    NC3 -->|Implemented by| CE3
    NC4 -->|Implemented by| CE4
```
**Title**: Mapping from conceptual modules to concrete code entities.
**Sources**: [fish_speech/tokenizer.py:55-88](), [fish_speech/models/text2semantic/llama.py:149-188](), [fish_speech/content_sequence.py:76-121](), [fish_speech/configs/modded_dac_vq.yaml:1-50]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/install.md](docs/en/install.md)
- [docs/ja/install.md](docs/ja/install.md)
- [docs/ko/install.md](docs/ko/install.md)
- [docs/pt/install.md](docs/pt/install.md)
- [docs/zh/install.md](docs/zh/install.md)

</details>



This page provides a high-level overview of the installation paths, hardware requirements, and checkpoint configuration needed to deploy Fish Speech. Fish Speech supports two flagship models—**Drama 3 (35B-A3B)** and **S2-Pro (4B)**—which share a unified runtime and CLI/API server architecture [docs/en/install.md:13-15](). 

For detailed technical configuration of Python dependencies, environment pinning, and backend setups, see [Environment Setup](#2.1). For production containerization, volume mounts, and compose profiles, see [Docker Deployment](#2.2).

Sources: [docs/en/install.md:1-16]()

---

## Hardware and Software Requirements

System requirements depend heavily on whether you are running the high-performance Drama 3 model or the lighter S2-Pro architecture [docs/en/install.md:1-7]().

| Model | Minimum GPU Memory | Supported Hardware | Notes |
| --- | --- | --- | --- |
| **Drama 3** | At least 48 GB (FP8) | NVIDIA GPU only | No CPU, Apple MPS, or AMD ROCm; no `--compile` support [docs/en/install.md:5]() |
| **S2-Pro** | At least 24 GB | NVIDIA GPU or CPU | Supports CPU fallback and optional compilation [docs/en/install.md:6]() |

- **Operating System**: Linux (recommended) or WSL [docs/en/install.md:8]()
- **System Dependencies**: Audio processing tools including `portaudio19-dev`, `libsox-dev`, and `ffmpeg` [docs/en/install.md:17-20]()

```mermaid
graph TB
    subgraph "Hardware Options"
        Nvidia["NVIDIA GPU (SM80+)"]
        CPU["CPU Fallback"]
        Other["Apple MPS / AMD ROCm"]
    end

    subgraph "Model Selection"
        Drama3["Drama 3 (35B-A3B)"]
        S2Pro["S2-Pro (4B)"]
    end

    Nvidia --> Drama3
    Nvidia --> S2Pro
    CPU --> S2Pro
    Other -.->|"Unsupported for Drama 3"| Drama3

    Sources: [docs/en/install.md:3-8]()
```

Sources: [docs/en/install.md:1-8]()

---

## Installation Paths

Fish Speech supports multiple installation methods ranging from manual environment managers like Conda and UV to automated Docker deployments [docs/en/install.md:13-105]().

### Conda and UV Package Management
For local development, you can create a Python 3.12 environment and install dependencies via pip or UV [docs/en/install.md:22-53](). UV offers faster dependency resolution using pinned lock files [docs/en/install.md:43-45]().

For detailed dependency pinning, torch versions, CUDA backend selections (`cu126`, `cu128`, `cu129`), CPU fallbacks, and verification steps, see [Environment Setup](#2.1).

Sources: [docs/en/install.md:22-53]()

### Docker Deployment
Pre-built Docker images and Docker Compose profiles are available for running the API server and integrated WebUI (`http://localhost:8080/ui`) [docs/en/install.md:101-106](). 

For documentation on `docker/Dockerfile`, ROCm builds, compose files (`compose.yml`, `compose.base.yml`), volume mounts (`checkpoints`, `references`), and runtime environment variables (`COMPILE`, `LLAMA_CHECKPOINT_PATH`), see [Docker Deployment](#2.2).

Sources: [docs/en/install.md:101-106]()

---

## Checkpoint Management

Both Drama 3 and S2-Pro share the same inference engine and command-line interfaces; the model type is automatically identified from the checkpoint's `config.json` [docs/en/install.md:75-77](). Checkpoints should be placed within a shared `checkpoints` directory [docs/en/install.md:75-77]().

Using the Hugging Face CLI [docs/en/install.md:79-83](), download the required model weights:

```bash
# Install Hugging Face CLI
pip install -U "huggingface_hub[cli]"

# Download Drama 3
hf download fishaudio/drama-3 --local-dir checkpoints/drama-3

# Download S2-Pro (also provides fallback codec.pth if needed)
hf download fishaudio/s2-pro --local-dir checkpoints/s2-pro
```

> **Note**: If the Drama 3 checkpoint directory does not contain a `codec.pth` file, the system falls back to the S2-Pro codec at `checkpoints/s2-pro/codec.pth` [docs/en/install.md:91-92]().

Sources: [docs/en/install.md:75-98]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ar/install.md](docs/ar/install.md)
- [docs/en/install.md](docs/en/install.md)
- [docs/es/install.md](docs/es/install.md)
- [docs/zh/install.md](docs/zh/install.md)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)

</details>



This document details the environment configuration, dependency management, Python and PyTorch version pinning in `pyproject.toml` and `uv.lock`, CUDA backend selection, CPU fallback, checkpoint directory layouts, and installation verification steps for Fish Speech (`fish_speech/`).

---

## 1. Python and PyTorch Dependency Pinning

Fish Speech manages its dependencies and build specifications through `pyproject.toml` and lock files managed by `uv`. The runtime strictly pins critical framework versions to ensure compatibility across accelerated CUDA backends and model layers [pyproject.toml:1-44]().

### Core Dependency Specifications
- **PyTorch Stack**: `torch==2.8.0` and `torchaudio==2.8.0` are strictly pinned across all backends [pyproject.toml:17-18]().
- **Transformers & Tokenization**: `transformers==5.19.0`, `tokenizers==0.23.2`, and `tiktoken>=0.8.0` [pyproject.toml:19,36,41]().
- **Audio & Utilities**: `descript-audio-codec`, `librosa>=0.10.1`, `resampy>=0.4.3`, and `soundfile>=0.12.1` [pyproject.toml:23,28,39,42]().
- **Build Overrides**: `tool.uv` overrides pin `protobuf>=3.20.0,<6.0.0` to resolve transitive dependency conflicts from legacy audio toolkits [pyproject.toml:67-72]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ConfigReq["pyproject.toml Dependency Specification"]
    end

    subgraph "Code_Entity_Space"
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
        TORCH["torch==2.8.0 / torchaudio==2.8.0"]
        TRANS["transformers==5.19.0"]
        DAC["descript-audio-codec"]
    end

    ConfigReq --> PYPROJ
    PYPROJ --> UVLOCK
    UVLOCK --> TORCH
    UVLOCK --> TRANS
    UVLOCK --> DAC
```
Sources: [pyproject.toml:1-118]()

---

## 2. Hardware Backends and CPU Fallback

Fish Speech supports multiple hardware targets via optional dependencies and custom index mapping in `pyproject.toml`. 

### Hardware Backend Options
- **NVIDIA CUDA**: Explicit indices for `cu126`, `cu128`, and `cu129` pointing to PyTorch wheel servers [pyproject.toml:85-94,101-114]().
- **CPU Fallback**: Explicit `pytorch-cpu` index URL for non-accelerated environments [pyproject.toml:84,96-100]().
- **Mutually Exclusive Extras**: Conflict configurations in `pyproject.toml` prevent mixing `cpu`, `cu126`, `cu128`, and `cu129` extras [pyproject.toml:73-80]().

| Backend Option | Extra Flag | Index URL / Target | Hardware Requirement |
|----------------|------------|-------------------|----------------------|
| **CUDA 12.6** | `[cu126]` | `https://download.pytorch.org/whl/cu126` [pyproject.toml:85,101]() | NVIDIA GPU (SM80+ recommended) [docs/en/install.md:3-6]() |
| **CUDA 12.8** | `[cu128]` | `https://download.pytorch.org/whl/cu128` [pyproject.toml:86,106]() | NVIDIA GPU |
| **CUDA 12.9** | `[cu129]` | `https://download.pytorch.org/whl/cu129` [pyproject.toml:87,111]() | NVIDIA GPU (Recommended) [docs/en/install.md:3-6]() |
| **CPU Fallback**| `[cpu]` | `https://download.pytorch.org/whl/cpu` [pyproject.toml:84,96]() | Any CPU (S2-Pro only) [docs/en/install.md:6]() |

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserChoice["User Hardware Selection"]
    end

    subgraph "Code_Entity_Space"
        PYPR["pyproject.toml [tool.uv.sources]"]
        CU129["pytorch-cu129 index"]
        CU126["pytorch-cu126 index"]
        CPU["pytorch-cpu index"]
        TORCH_RUNTIME["torch.nn Runtime Execution"]
    end

    UserChoice --> PYPR
    PYPR -->|--extra cu129| CU129
    PYPR -->|--extra cu126| CU126
    PYPR -->|--extra cpu| CPU
    CU129 --> TORCH_RUNTIME
    CU126 --> TORCH_RUNTIME
    CPU --> TORCH_RUNTIME
```
Sources: [pyproject.toml:50-115](), [docs/en/install.md:1-7]()

---

## 3. Checkpoint Directory Layout and Model Type Detection

Both S2-Pro and Drama 3 share a unified runtime configuration parser located in `fish_speech/models/text2semantic/llama.py`. The model type is automatically detected from the checkpoint directory's `config.json` via `BaseModelArgs.from_pretrained()` [fish_speech/models/text2semantic/llama.py:70-94]().

### Checkpoint Structure
```text
checkpoints/
├── drama-3/
│   ├── config.json
│   └── model.safetensors
└── s2-pro/
    ├── config.json
    ├── model.safetensors
    └── codec.pth
```
If `codec.pth` is missing in the primary model directory, the runtime falls back to the S2-Pro codec path at `checkpoints/s2-pro/codec.pth` [docs/en/install.md:91]().

Sources: [fish_speech/models/text2semantic/llama.py:70-94](), [docs/en/install.md:75-98]()

---

## 4. Verifying an Installation

To verify that the Python environment, PyTorch bindings, and checkpoint layouts are correctly configured, execute the following validation steps.

### 1. Hardware and Compilation Check
Run a quick Python check to verify CUDA availability and `torch.compile` subsystem readiness [inference.ipynb:38-46]().

```python
import torch
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"Device Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
```

### 2. Functional Inference Pipeline Verification
Execute the breakdown CLI commands to verify the `DAC` codec and `DualARTransformer` execution path [inference.ipynb:100-191]().

**Step A: Encode Reference Audio**
```bash
python fish_speech/models/dac/inference.py \
    -i "reference.wav" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```
*Expected Output*: Generates `fake.npy` (VQ prompt tokens) [inference.ipynb:122-126]().

**Step B: Generate Semantic Tokens**
```bash
python fish_speech/models/text2semantic/inference.py \
    --text "Hello world" \
    --prompt-tokens "fake.npy" \
    --checkpoint-path "checkpoints/s2-pro"
```
*Expected Output*: Generates `codes_0.npy` [inference.ipynb:158-164]().

**Step C: Decode to Audio Waveform**
```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```
*Expected Output*: Generates `fake.wav` [inference.ipynb:184-187]().

Sources: [inference.ipynb:100-191](), [docs/en/install.md:75-98]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-docker-image.yml](.github/workflows/build-docker-image.yml)
- [compose.base.yml](compose.base.yml)
- [compose.rocm.yml](compose.rocm.yml)
- [compose.yml](compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.rocm](docker/Dockerfile.rocm)
- [dockerfile.dev](dockerfile.dev)

</details>



This document provides a technical overview of the containerization and deployment strategies for Fish Speech. The system utilizes a multi-stage Docker build process to support diverse execution environments—including NVIDIA CUDA, AMD ROCm, and CPU-only targets—while maintaining secure non-root execution and optimized layer caching via `uv`.

Sources: [docker/Dockerfile:1-45](), [compose.base.yml:1-25]()

---

## 1. Multi-Stage Build Architecture

The main build definition in `docker/Dockerfile` employs a multi-stage pipeline. It splits dependency acquisition, Node.js frontend asset compilation, and backend-specific runtime configuration into distinct target layers.

```mermaid
graph TD
    subgraph "Backend Selection"
        base_cuda["base-cuda\n(nvidia/cuda:runtime)"]
        base_cpu["base-cpu\n(python:slim)"]
    end

    subgraph "External Tooling"
        uv_bin["uv-bin\n(ghcr.io/astral-sh/uv)"]
        webui_build["webui-build\n(node:slim)"]
    end

    subgraph "Application Base & Target"
        app_base["app-base\n(tools/api_server.py runtime)"]
        server["server target\n(tools/api_server.py)"]
    end

    base_cuda --> app_base
    base_cpu --> app_base
    uv_bin --> app_base
    webui_build --> server
    app_base --> server

    style server stroke-width:2px
```
*Diagram 1: Multi-stage build pipeline linking build stages to execution targets.*

Sources: [docker/Dockerfile:66-121](), [docker/Dockerfile:125-205]()

### Build Arguments and Parameters

The build process is parameterized via standard Docker `ARG` instructions defined at the top of `docker/Dockerfile`:

| Argument | Default Value | Description |
| :--- | :--- | :--- |
| `CUDA_VER` | `12.9.0` | Base NVIDIA CUDA runtime tag [docker/Dockerfile:47]() |
| `UV_EXTRA` | `cu129` | Package manager extra specifier (e.g., `cu126`, `cu128`, `cu129`, `cpu`) [docker/Dockerfile:48](), [.github/workflows/build-docker-image.yml:62]() |
| `BACKEND` | `cuda` | Target hardware backend (`cuda` or `cpu`) [docker/Dockerfile:50]() |
| `UBUNTU_VER` | `24.04` | Ubuntu base distribution version [docker/Dockerfile:52]() |
| `PY_VER` | `3.12` | Python runtime version [docker/Dockerfile:53]() |
| `UV_VERSION` | `0.8.15` | Version of astral-sh `uv` package manager [docker/Dockerfile:54]() |
| `NODE_VER` | `22` | Node.js version for Awesome WebUI frontend bundle [docker/Dockerfile:55]() |

Sources: [docker/Dockerfile:46-56]()

---

## 2. Docker Compose Configuration and Volume Mounts

Fish Speech uses a modular Docker Compose structure where `compose.base.yml` establishes shared runtime characteristics, GPU reservations, and volume mounts, while `compose.yml` configures production environment defaults for services.

```mermaid
graph LR
    subgraph "HostFileSystem"
        HostCheckpoints["./checkpoints/"]
        HostReferences["./references/"]
    end

    subgraph "DockerContainer"
        ContainerCheckpoints["/app/checkpoints"]
        ContainerReferences["/app/references"]
        ApiServer["tools/api_server.py"]
    end

    HostCheckpoints -- "Volume Mount" --> ContainerCheckpoints
    HostReferences -- "Volume Mount" --> ContainerReferences
    ContainerCheckpoints --> ApiServer
    ContainerReferences --> ApiServer

    style ApiServer stroke-width:2px
```
*Diagram 2: Volume mount mapping between host directories and container runtime paths.*

Sources: [compose.base.yml:11-13](), [compose.yml:1-18]()

### Volume Mounts for Checkpoints and References

Because container images do not bundle model weights or audio references, the host filesystem must be mounted explicitly:
* **Checkpoints:** `./checkpoints` on the host is mounted to `/app/checkpoints` inside the container [compose.base.yml:12](). This stores model definitions, weights, and tokenizer configurations.
* **References:** `./references` on the host is mounted to `/app/references` to supply few-shot voice cloning audio snippets [compose.base.yml:13]().

### Environment Variables

Runtime configuration is passed via environment variables handled in `compose.base.yml` and `compose.yml`:
* `COMPILE`: Controls whether `torch.compile` is invoked during model initialization (default `0` for CPU/CUDA, `1` for ROCm) [compose.base.yml:15](), [docker/Dockerfile.rocm:69]().
* `LLAMA_CHECKPOINT_PATH`: Specifies the path to the text-to-semantic model directory (e.g., `checkpoints/s2-pro` or `checkpoints/drama-3`) [compose.yml:12]().
* `DECODER_CHECKPOINT_PATH`: Path to the DAC decoder checkpoint file [compose.yml:13]().
* `DEVICE`: Hardware placement string (e.g., `cuda:0`) [compose.yml:15]().

Sources: [compose.base.yml:11-15](), [compose.yml:10-18]()

---

## 3. AMD ROCm Support

For AMD hardware running RDNA3 or RDNA4 architectures, containerization is handled via a dedicated ROCm Dockerfile (`docker/Dockerfile.rocm`) and compose file (`compose.rocm.yml`).

### ROCm Implementation Highlights
* **Base Image:** Utilizes `rocm/pytorch:rocm7.2.3_ubuntu24.04_py3.12_pytorch_release_2.9.1` which includes a pre-compiled, gfx-tuned PyTorch build [docker/Dockerfile.rocm:19]().
* **Environment Overrides:** Sets `ROCBLAS_USE_HIPBLASLT=0` to ensure stability across AMD BLAS routines [docker/Dockerfile.rocm:25](), [docker/Dockerfile.rocm:35]().
* **Device Mapping:** `compose.rocm.yml` exposes `/dev/kfd` and `/dev/dri` devices with `video` and `render` group permissions [compose.rocm.yml:24-29]().

Sources: [docker/Dockerfile.rocm:1-95](), [compose.rocm.yml:1-32]()

---

## 4. Exclusion Control and Security

### Build Context Filtering (`.dockerignore`)
To minimize build context overhead and prevent local build artifacts, temporary files, or unencrypted keys from entering the image, `.dockerignore` excludes:
* Git metadata and IDE configuration files [.dockerignore:4-16]()
* Python cache structures and virtual environments [.dockerignore:19-46]()
* Local checkpoint directories (`checkpoints/`, `models/`, `*.pth`, `*.safetensors`) [.dockerignore:87-94]()
* Local reference audio (`references/`, `*.wav`) [.dockerignore:95-104]()
* Local logs, test suites, and temporary build outputs [.dockerignore:62-123]()

Sources: [.dockerignore:1-161]()

### Non-Root Execution
To ensure container hardening, `docker/Dockerfile` inspects or creates a non-root user `fish` (UID/GID 1000). All working directories, caches, and reference mount folders are assigned to this user prior to execution [docker/Dockerfile:57-61](), [docker/Dockerfile:171-192]().

Sources: [docker/Dockerfile:57-61](), [docker/Dockerfile:171-192]()

---

## 5. Automated CI/CD Pipeline

Continuous integration workflows are managed via GitHub Actions in `.github/workflows/build-docker-image.yml`. 

### Build Matrix Strategy
The workflow constructs images using a matrix strategy targeting server images across different backends:
* `target: server`, `backend: cuda` [indices: .github/workflows/build-docker-image.yml:19-20]
* `target: server`, `backend: cpu` [indices: .github/workflows/build-docker-image.yml:19-20]

### Tagging Convention
Images are pushed to Docker Hub (`fishaudio/fish-speech`) with tags corresponding to git references:
* **Nightly / Branch Builds:** Tagged with branch or nightly indicators [.github/workflows/build-docker-image.yml:32]()
* **Versioned Releases:** Tagged automatically when pushing semantic version tags matching `v*` [.github/workflows/build-docker-image.yml:7-8](), [.github/workflows/build-docker-image.yml:64-67]()

Sources: [.github/workflows/build-docker-image.yml:1-84]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides an overview of the major model subsystems that comprise the Fish Speech architecture: the DualAR text-to-semantic transformer, the Drama 3 FishOmni backbone, the DAC audio codec, and the text tokenization layers. Each subsystem is introduced at a high level, illustrating how text tokens, semantic codes, and audio waveforms flow through the pipeline. 

For deep technical details, implementation specifics, and configuration parameters, refer to the child pages:
- For DualAR transformer arguments, fast layers, attention mechanisms, and checkpoint remapping, see [Text-to-Semantic Models (DualAR)](#3.1).
- For the Drama 3 FishOmni architecture, mixture-of-experts (MoE), FP8 expert optimizations, and device sharding, see [Drama 3 FishOmni Backbone](#3.2).
- For audio encoding, residual vector quantization (RVQ), and Snake activations, see [Audio Codec (DAC)](#3.3).
- For tokenizers, chat templates, and content sequence structures, see [Text Processing and Tokenization](#3.4).

Sources: [fish_speech/models/text2semantic/llama.py:24-194](), [fish_speech/models/dac/modded_dac.py:18-64]()

## Subsystem Architecture Overview

Fish Speech routes multimodal inputs through specialized neural layers, converting natural text and reference audio into discrete token spaces and finally back into continuous audio streams.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputText["Input Text & Prompts"]
        RefAudio["Reference Audio"]
    end

    subgraph "Code Entity Space - Text & Tokenization"
        FT["FishTokenizer<br/>(fish_speech/tokenizer.py)"]
        CS["ContentSequence<br/>(fish_speech/content_sequence.py)"]
        CV["Conversation<br/>(fish_speech/conversation.py)"]
    end

    subgraph "Code Entity Space - Text-to-Semantic"
        DualAR["DualARTransformer<br/>(fish_speech/models/text2semantic/llama.py)"]
        Omni["FishOmniModel<br/>(fish_speech/models/text2semantic/fish_omni/model.py)"]
    end

    subgraph "Code Entity Space - Audio Codec"
        DAC["Model / RVQ<br/>(fish_speech/models/dac/modded_dac.py)"]
    end

    InputText --> FT
    RefAudio --> DAC
    FT --> CS
    CS --> CV
    CV --> DualAR
    CV --> Omni
    DualAR --> DAC
    Omni --> DAC
```
**Figure 1**: Bridging natural language and audio spaces to concrete code entities across tokenization, semantic generation, and audio codec subsystems.

Sources: [fish_speech/tokenizer.py:14-58](), [fish_speech/content_sequence.py:24-85](), [fish_speech/models/text2semantic/llama.py:249-270](), [fish_speech/models/dac/modded_dac.py:97-122]()

---

## 3.1 Text-to-Semantic Models (DualAR)

The DualAR architecture employs a two-stage autoregressive strategy: a slow autoregressive layer sequence generates primary semantic token streams, followed by fast layers predicting residual codebook indices in parallel or sequential sub-steps. Configuration classes like `BaseModelArgs`, `NaiveModelArgs`, and `DualARModelArgs` handle hyperparameter initialization and automatic migration of legacy formats such as `fish_qwen3_omni` [fish_speech/models/text2semantic/llama.py:24-188]().

For detailed coverage of `BaseTransformer`, `NaiveTransformer`, `DualARTransformer`, rotary positional embeddings (RoPE), scaled dot-product attention (SDPA), RMS normalization, KV caching, and weight remapping, see [Text-to-Semantic Models (DualAR)](#3.1).

Sources: [fish_speech/models/text2semantic/llama.py:24-194]()

---

## 3.2 Drama 3 FishOmni Backbone

The Drama 3 FishOmni subsystem introduces a unified backbone capable of handling massive scale (such as 35B-A3B models) using advanced Mixture-of-Experts (MoE) towers and FP8 quantization parameters [fish_speech/models/text2semantic/fish_omni/model.py:44-50](). It incorporates specialized chunking logic and multi-GPU device sharding to maintain low-latency streaming inference.

For detailed analysis of `fish_speech/models/text2semantic/fish_omni/` modules (including `model.py`, `backbone.py`, `tower.py`, `moe.py`, `fp8_moe.py`, `layers.py`, and `generate.py`), see [Drama 3 FishOmni Backbone](#3.2).

Sources: [fish_speech/models/text2semantic/fish_omni/model.py:1-60]()

---

## 3.3 Audio Codec (DAC)

The audio codec layer utilizes a modified Descript Audio Codec (DAC) implementation supporting causal convolutions, Snake activation functions (`Snake1d`), and residual vector quantization (`RVQ`) [fish_speech/models/dac/modded_dac.py:10-25](). It maps continuous audio signals into multi-codebook discrete tokens (`VQResult`) and reconstructs high-fidelity output waveforms [fish_speech/models/dac/modded_dac.py:18-26]().

For detailed documentation on encoder/decoder structures, CLI inference scripts, and configuration YAMLs (`modded_dac_vq.yaml`), see [Audio Codec (DAC)](#3.3).

Sources: [fish_speech/models/dac/modded_dac.py:1-112]()

---

## 3.4 Text Processing and Tokenization

The text and tokenization layer manages formatting, string parsing, and structured multimodal representations. `FishTokenizer` wraps tokenization routines while `ContentSequence` manages interleaved text, VQ, and audio parts (`TextPart`, `VQPart`, `AudioPart`) [fish_speech/content_sequence.py:24-85](). Additionally, chat templates in `conversation.py` handle speaker tags and inline natural-language prosody tags [fish_speech/conversation.py:8-42]().

For complete implementation guides on `FishTokenizer`, chat message templates, and inline tag handling, see [Text Processing and Tokenization](#3.4).

Sources: [fish_speech/tokenizer.py:14-58](), [fish_speech/content_sequence.py:24-85](), [fish_speech/conversation.py:8-42]()

---

# Page: Text-to-Semantic Models (DualAR)

# Text-to-Semantic Models (DualAR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fish_speech/models/text2semantic/__init__.py](fish_speech/models/text2semantic/__init__.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the text-to-semantic transformer models that form the core inference engine of the Fish Speech system. These models convert text tokens and reference audio conditioning into discrete semantic VQ tokens, which are subsequently decoded into raw audio waveforms.

---

## 1. Model Configuration Classes (`BaseModelArgs`, `NaiveModelArgs`, `DualARModelArgs`)

The configuration subsystem relies on Python dataclasses with inheritance to support different architecture variants [fish_speech/models/text2semantic/llama.py:24-188](). `BaseModelArgs` provides shared architectural attributes such as vocabulary size, layer depth, attention heads, embedding dimensions, and codebook counts [fish_speech/models/text2semantic/llama.py:25-58]().

### Configuration Hierarchy and Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Config / JSON file"] --> LoadConfig["BaseModelArgs.from_pretrained()"]
    end

    subgraph "Code Entity Space"
        LoadConfig --> CheckType{{"data['model_type']"}}
        CheckType -->|"naive"| NaiveArgs["NaiveModelArgs"]
        CheckType -->|"dual_ar"| DualARArgs["DualARModelArgs"]
        CheckType -->|"fish_qwen3_omni"| QwenRemap["BaseModelArgs._from_fish_qwen3_omni()"]

        NaiveArgs --> BaseInit["BaseModelArgs.__post_init__()"]
        DualARArgs --> DualInit["DualARModelArgs.__post_init__()"]
        QwenRemap --> DualARArgs
    end

    BaseInit --> FinalArgs["Instantiated Model Args Object"]
    DualInit --> FinalArgs
```

Sources: [fish_speech/models/text2semantic/llama.py:24-188]()

`NaiveModelArgs` inherits directly from `BaseModelArgs` with `model_type = "naive"` [fish_speech/models/text2semantic/llama.py:143-146](). `DualARModelArgs` extends `BaseModelArgs` with parameters specific to the fast autoregressive layers (`n_fast_layer`, `fast_dim`, `fast_n_head`, etc.) and normalizes optional parameters during `__post_init__` [fish_speech/models/text2semantic/llama.py:149-187]().

Sources: [fish_speech/models/text2semantic/llama.py:24-188]()

---

## 2. Checkpoint Loading and `fish_qwen3_omni` Remapping

The static method `BaseModelArgs.from_pretrained()` detects the model type from `config.json` and instantiates the matching configuration class [fish_speech/models/text2semantic/llama.py:70-94](). When encountering `"fish_qwen3_omni"` checkpoints, it invokes `_from_fish_qwen3_omni()` to flatten and map external Qwen3-style configuration schemas into internal `DualARModelArgs` parameters [fish_speech/models/text2semantic/llama.py:84-137]().

### Checkpoint Loading Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        ConfigJSON["config.json file"] --> ReadJSON["json.load(f)"]
    end

    subgraph "Code Entity Space"
        ReadJSON --> DetectModel{"data['model_type']"}
        DetectModel -->|"fish_qwen3_omni"| QwenFunc["BaseModelArgs._from_fish_qwen3_omni()"]
        QwenFunc --> ExtractTC["Extract text_config & audio_decoder_config"]
        ExtractTC --> MapKeys["Map keys to DualARModelArgs fields"]
        MapKeys --> ReturnDual["Return DualARModelArgs"]
    end
```

Sources: [fish_speech/models/text2semantic/llama.py:70-137]()

Sources: [fish_speech/models/text2semantic/llama.py:70-137]()

---

## 3. Transformer Architectures (`BaseTransformer`, `NaiveTransformer`, `DualARTransformer`)

The base transformer implementation manages embeddings, stacked transformer blocks, Root Mean Square Layer Normalization (`RMSNorm`), and final linear projection heads [fish_speech/models/text2semantic/llama.py:218-403]().

- **`BaseTransformer`**: Implements shared embedding lookups, layer iteration, and cache allocation.
- **`NaiveTransformer`**: Implements standard single-path autoregressive prediction over codebook outputs [fish_speech/models/text2semantic/llama.py:151-153]().
- **`DualARTransformer`**: Implements a dual autoregressive structure featuring slow layers (text/semantic backbone) and fast layers (`n_fast_layer`) for parallel codebook generation [fish_speech/models/text2semantic/llama.py:156-167]().

### Transformer Execution Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputText["Input Tokens / Prompt Audio"] --> Embed["BaseTransformer.embed()"]
    end

    subgraph "Code Entity Space"
        Embed --> Blocks["nn.ModuleList[TransformerBlock]"]
        Blocks --> CheckVariant{{"Model Variant"}}
        
        CheckVariant -->|"NaiveTransformer"| NaivePath["Naive Forward Path"]
        CheckVariant -->|"DualARTransformer"| DualPath["DualAR Slow/Fast Layers"]
        
        NaivePath --> LinearOut["codebook_output: nn.Linear"]
        DualPath --> FastLinear["fast_output: nn.Linear"]
        
        LinearOut --> Logits["Output Logits / VQ Tokens"]
        FastLinear --> Logits
    end
```

Sources: [fish_speech/models/text2semantic/llama.py:218-403]()

Sources: [fish_speech/models/text2semantic/llama.py:218-403]()

---

## 4. Attention, Normalization, and Caching (`Attention`, `RMSNorm`, `KVCache`)

### Attention Mechanism
The attention layers support Multi-Head Attention (MHA) / Grouped-Query Attention (GQA), Rotary Positional Embeddings (RoPE), and PyTorch Scaled Dot-Product Attention (`sdpa_kernel`) with flash attention backends [fish_speech/models/text2semantic/llama.py:749-841]().

### RMSNorm
`RMSNorm` provides Root Mean Square Layer Normalization without mean centering, stabilizing deep transformer training [fish_speech/models/text2semantic/llama.py:843-858]().

### KVCache
The `KVCache` module allocates pre-sized tensor buffers (`k_cache` and `v_cache`) for efficient incremental decoding during autoregressive generation [fish_speech/models/text2semantic/llama.py:189-204]().

### Caching and Attention Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        QKVQuery["Query, Key, Value Tensors"] --> RoPE["Apply Rotary Embeddings"]
    end

    subgraph "Code Entity Space"
        RoPE --> CacheUpdate["KVCache.update(k, v, start_pos)"]
        CacheUpdate --> SDPA["torch.nn.functional.scaled_dot_product_attention()"]
        SDPA --> RMSLayer["RMSNorm Layer Normalization"]
        RMSLayer --> OutputProj["Attention Output Projection"]
    end
```

Sources: [fish_speech/models/text2semantic/llama.py:189-204](), [fish_speech/models/text2semantic/llama.py:749-858]()

Sources: [fish_speech/models/text2semantic/llama.py:189-204](), [fish_speech/models/text2semantic/llama.py:749-858]()

---

# Page: Drama 3 FishOmni Backbone

# Drama 3 FishOmni Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fish_speech/models/text2semantic/fish_omni/generate.py](fish_speech/models/text2semantic/fish_omni/generate.py)
- [fish_speech/models/text2semantic/fish_omni/tower.py](fish_speech/models/text2semantic/fish_omni/tower.py)
- [tests/test_fish_omni_generate.py](tests/test_fish_omni_generate.py)
- [tests/test_server_drama3.py](tests/test_server_drama3.py)
- [tools/drama3_ref_test.py](tools/drama3_ref_test.py)

</details>



This page documents the implementation of the Drama 3 FishOmni backbone located in `fish_speech/models/text2semantic/fish_omni/`. It covers the system architecture, configuration schemas, backbone layers (including Mixture-of-Experts and FP8 optimizations), audio decoder tower components, prompt building, long-text chunking, generation loops, and execution optimizations such as multi-GPU device sharding and CUDA-graph decoding.

Sources: `fish_speech/models/text2semantic/fish_omni/model.py`, `fish_speech/models/text2semantic/fish_omni/backbone.py`, `fish_speech/models/text2semantic/fish_omni/tower.py`, `fish_speech/models/text2semantic/fish_omni/moe.py`, `fish_speech/models/text2semantic/fish_omni/layers.py`, `fish_speech/models/text2semantic/fish_omni/config.py`, `fish_speech/models/text2semantic/fish_omni/generate.py`, `fish_speech/models/text2semantic/fish_omni/chunking.py`

---

## 1. Model Configuration and Architecture Layout

The FishOmni architecture integrates a text backbone (based on hybrid linear/full attention and Mixture-of-Experts layers) with an audio decoder tower (Multi-Task Prediction / MTP residual codebook heads). The model configuration is managed through dataclasses defined in `config.py`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CFG["FishOmniConfig\nfish_speech/models/text2semantic/fish_omni/config.py"] --> TXT["FishOmniTextConfig\nfish_speech/models/text2semantic/fish_omni/config.py"]
    CFG --> AUD["AudioDecoderConfig\nfish_speech/models/text2semantic/fish_omni/config.py"]
    TXT --> BB["FishOmniBackbone\nfish_speech/models/text2semantic/fish_omni/backbone.py"]
    AUD --> TWR["FishOmniAudioDecoder\nfish_speech/models/text2semantic/fish_omni/tower.py"]
    BB --> MDL["FishOmniModel\nfish_speech/models/text2semantic/fish_omni/model.py"]
    TWR --> MDL
```
*Figure 1: FishOmni Component Architecture bridging configuration dataclasses to model execution classes.*

Sources: `fish_speech/models/text2semantic/fish_omni/config.py`, `fish_speech/models/text2semantic/fish_omni/model.py`, `fish_speech/models/text2semantic/fish_omni/backbone.py`, `fish_speech/models/text2semantic/fish_omni/tower.py`

---

## 2. Text Backbone and Mixture-of-Experts (MoE)

The text backbone (`FishOmniBackbone`) processes text prompts interleaved with speaker tags and speech tokens. It supports hybrid layer types combining linear attention and full causal self-attention (`[tests/test_fish_omni_generate.py:60-82]()`).

### MoE and FP8 Experts
Feed-forward blocks utilize Mixture-of-Experts routing (`moe.py` and `fp8_moe.py`), where tokens are dynamically routed to a subset of expert FFN networks (`num_experts_per_tok`) alongside shared experts (`shared_expert_intermediate_size`). For memory-constrained high-throughput inference, `fp8_moe.py` provides quantized FP8 weight representations for expert weights.

```mermaid
graph TD
    subcode["Code Entity Space"]
    INP["Token Embeddings\nFishOmniBackbone"] --> ATN["Hybrid Attention\nFishOmniBackbone"]
    ATN --> MOE["MoE / FP8 Router\nmoe.py / fp8_moe.py"]
    MOE --> EXP["Sparse Experts\nnum_experts_per_tok"]
    MOE --> SHR["Shared Experts\nshared_expert_intermediate_size"]
    EXP --> NRM["ZeroCenteredRMSNorm\nlayers.py"]
    SHR --> NRM
```
*Figure 2: Data flow through the FishOmni text backbone layer.*

Sources: `fish_speech/models/text2semantic/fish_omni/backbone.py`, `fish_speech/models/text2semantic/fish_omni/moe.py`, `fish_speech/models/text2semantic/fish_omni/fp8_moe.py`, `fish_speech/models/text2semantic/fish_omni/layers.py`

---

## 3. Audio Decoder Tower and Sampling

The audio decoder tower (`FishOmniAudioDecoder` in `tower.py`) predicts residual codebook tokens autoregressively alongside the main semantic token. 

### Sampling Strategies
Two primary sampling primitives are implemented in `tower.py`:
1. `sample_top_k_top_p`: Standard top-k and top-p (nucleus) filtering over logits scaled by temperature (`[fish_speech/models/text2semantic/fish_omni/tower.py:47-73]()`).
2. `reference_sample`: Specialized reference sampling for Drama 3 combining top-k, top-p, and epsilon cutoff (`REFERENCE_EPSILON_CUTOFF = 1e-3`), paired with repetition-aware sampling (`RAS_WINDOW_FRAMES = 16`) (`[fish_speech/models/text2semantic/fish_omni/tower.py:24-144]()`).

Sources: `fish_speech/models/text2semantic/fish_omni/tower.py`

---

## 4. Prompt Construction and Chunking

Prompt formatting is handled in `generate.py` via `build_drama3_prompt`, which formats system instructions, reference transcripts, historical turns, and user requests into structured tensor rows (`[fish_speech/models/text2semantic/fish_omni/generate.py:96-173]()`).

### Text Validation and Chunking
Texts are validated against structural token injection (`validate_drama3_text`) (`[fish_speech/models/text2semantic/fish_omni/generate.py:70-87]()`). Long inputs are split into manageable segments using `split_drama3_text` in `chunking.py`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    TXT_IN["Raw Input Text"] --> VAL["validate_drama3_text\ngenerate.py"]
    VAL --> CHK["split_drama3_text\nchunking.py"]
    CHK --> PRMT["build_drama3_prompt\ngenerate.py"]
    PRMT --> TENS["CPU int64 Tensors [rows, 1 + num_codebooks]"]
```
*Figure 3: Prompt preparation pipeline from raw input text to model-ready tensor rows.*

Sources: `fish_speech/models/text2semantic/fish_omni/generate.py`, `fish_speech/models/text2semantic/fish_omni/chunking.py`

---

## 5. Execution Optimizations: Multi-GPU Sharding and CUDA Graphs

To achieve low latency during autoregressive decoding, `generate.py` implements two core optimization mechanisms:

- **Multi-GPU Device Sharding**: Controlled via `resolve_drama3_devices`, splitting backbone layers across available devices up to `DRAMA3_MAX_DEFAULT_DEVICES = 4` (`[fish_speech/models/text2semantic/fish_omni/generate.py:57]()`).
- **CUDA-Graph Decoding**: Caches graph execution buckets (`DRAMA3_GRAPH_KV_BUCKETS = (1024, 2048, 4096, 8192)`) to eliminate kernel launch overhead during auto-regressive step execution (`[fish_speech/models/text2semantic/fish_omni/generate.py:58-61]()`). Environment variables such as `FISH_DRAMA3_FP8_EXPERTS` and `FISH_DRAMA3_CUDA_GRAPH` govern runtime execution flags.

Sources: `fish_speech/models/text2semantic/fish_omni/generate.py`

---

# Page: Audio Codec (DAC)

# Audio Codec (DAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fish_speech/configs/modded_dac_vq.yaml](fish_speech/configs/modded_dac_vq.yaml)
- [fish_speech/models/dac/__init__.py](fish_speech/models/dac/__init__.py)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/dac/rvq.py](fish_speech/models/dac/rvq.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The audio codec is a critical subsystem in Fish Speech that bridges raw audio waveforms and discrete token representations. Located in `fish_speech/models/dac/`, the subsystem uses a modified Descript Audio Codec (`modded_dac.py`) paired with Residual Vector Quantization (`rvq.py`) to encode audio into discrete multi-codebook representations (typically 1 codebook for semantic features and 9 residual codebooks for fine acoustic detail) and decode them back into high-fidelity 44.1 kHz waveforms.

This page covers the implementation details of `modded_dac.py`, residual vector quantization (`rvq.py`), causal convolutions and `Snake1d` activations, encoding/decoding CLI workflows, and the `modded_dac_vq.yaml` configuration.

---

## 1. Codec Architecture and `modded_dac.py`

The audio codec follows an encoder-decoder architecture. The encoder compresses raw audio waveforms into continuous latent representations, which are then quantized into discrete tokens via RVQ. Conversely, the decoder takes quantized representations (or reconstructed tokens) and upsamples them back into audio waveforms.

The `DAC` model uses weight-normalized 1D convolutions (`WNConv1d` and `WNConvTranspose1d`), `Snake1d` periodic activations, and embedded transformer blocks (`Transformer`, `TransformerBlock`, `Attention`) to model long-range temporal dependencies.

```mermaid
graph TB
    subgraph "EncodingPipeline"
        RawAudio["RawAudio"]
        Encoder["WNConv1dEncoder"]
        Latent["ContinuousLatent"]
        RawAudio --> Encoder
        Encoder --> Latent
    end

    subgraph "QuantizationPipeline"
        Latent --> RVQ["ResidualVectorQuantize"]
        RVQ --> Codes["DiscreteCodes"]
    end

    subgraph "DecodingPipeline"
        Codes --> Decoder["WNConvTranspose1dDecoder"]
        Decoder --> OutputAudio["ReconstructedAudio"]
    end
```

**Sources:** [fish_speech/models/dac/modded_dac.py:1-17](), [fish_speech/models/dac/modded_dac.py:97-171]()

---

## 2. Residual Vector Quantization (`rvq.py`)

Residual Vector Quantization (RVQ) discretizes continuous latent vectors across multiple codebooks. The implementation in `fish_speech/models/dac/rvq.py` includes specialized causal components to prevent future information leakage during stream processing:

- **`CausalConvNet`**: Implements 1D convolutions with padding adjustments (`get_extra_padding_for_conv1d`, `pad1d`) to ensure strict causal alignment [fish_speech/models/dac/rvq.py:58-98]().
- **`CausalTransConvNet`**: Implements causal transposed convolutions with dynamic unpadding (`unpad1d`) [fish_speech/models/dac/rvq.py:100-126]().
- **`ConvNeXtBlock`**: Depthwise causal convolution blocks combined with pointwise linear layers and LayerNorm [fish_speech/models/dac/rvq.py:129-192]().

```mermaid
graph LR
    subgraph "CausalQuantization"
        InputTensor["InputTensor"]
        CausalConv["CausalConvNet"]
        RVQModule["ResidualVectorQuantize"]
        CausalTrans["CausalTransConvNet"]
        
        InputTensor --> CausalConv
        CausalConv --> RVQModule
        RVQModule --> CausalTrans
    end
```

**Sources:** [fish_speech/models/dac/rvq.py:13-192]()

---

## 3. Configuration (`modded_dac_vq.yaml`)

The codec architecture parameters are defined in `fish_speech/configs/modded_dac_vq.yaml`. This configuration specifies the sample rate, encoder/decoder dimensions and stride rates, transformer blocks, and quantizer settings.

| Configuration Parameter | Value / Structure | Description |
|-------------------------|-------------------|-------------|
| `sample_rate` | `44100` | Target audio sample rate in Hz |
| `encoder_dim` / `decoder_dim` | `64` / `1536` | Base channel dimensions for encoder and decoder |
| `encoder_rates` / `decoder_rates` | `[2, 4, 8, 8]` / `[8, 8, 4, 2]` | Strides for convolutional layers |
| `quantizer` | `DownsampleResidualVectorQuantize` | RVQ module configuration with 9 codebooks [fish_speech/configs/modded_dac_vq.yaml:22-29]() |

```mermaid
graph TB
    subgraph "ConfigMapping"
        YamlConfig["modded_dac_vq.yaml"]
        ModelInst["fish_speech.models.dac.modded_dac.DAC"]
        QuantInst["fish_speech.models.dac.rvq.DownsampleResidualVectorQuantize"]
        
        YamlConfig --> ModelInst
        YamlConfig --> QuantInst
    end
```

**Sources:** [fish_speech/configs/modded_dac_vq.yaml:1-50]()

---

## 4. Encode and Decode Inference CLI (`inference.py`)

The audio codec provides command-line utilities to encode audio files into discrete `.npy` token matrices and decode token matrices back into `.wav` audio files. 

During inference, the codec loads the pretrained checkpoint specified by configuration files, processes input audio through the causal encoder and RVQ layers, and serializes codebook indices. For decoding, it ingests codebook arrays, maps them through codebook embeddings, and passes them through the decoder network to reconstruct the waveform.

```mermaid
graph TB
    subgraph "CLIWorkflow"
        AudioFile["InputWavFile"]
        EncodeScript["inference.py encode"]
        TokenFile["CodesNpyFile"]
        DecodeScript["inference.py decode"]
        OutputWav["OutputWavFile"]
        
        AudioFile --> EncodeScript
        EncodeScript --> TokenFile
        TokenFile --> DecodeScript
        DecodeScript --> OutputWav
    end
```

**Sources:** [fish_speech/models/dac/modded_dac.py:1-17](), [fish_speech/configs/modded_dac_vq.yaml:1-50]()

---

# Page: Text Processing and Tokenization

# Text Processing and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_FLAGS.txt](API_FLAGS.txt)
- [fish_speech/content_sequence.py](fish_speech/content_sequence.py)
- [fish_speech/conversation.py](fish_speech/conversation.py)
- [fish_speech/models/dac/inference.py](fish_speech/models/dac/inference.py)
- [fish_speech/tokenizer.py](fish_speech/tokenizer.py)
- [fish_speech/utils/schema.py](fish_speech/utils/schema.py)
- [tests/test_visualization.py](tests/test_visualization.py)

</details>



This page details the text processing, tokenization, and multimodal sequence handling subsystems of Fish Speech. The architecture relies on `FishTokenizer` (wrapping a tiktoken/Qwen-based `AutoTokenizer`) and a hierarchical multimodal representation (`ContentSequence`, `Message`, and `Conversation`) to seamlessly interleave text, audio features, and vector quantization (VQ) semantic tokens.

Sources: [fish_speech/tokenizer.py:55-129](), [fish_speech/content_sequence.py:75-121](), [fish_speech/conversation.py:32-78]()

## FishTokenizer and Special Token System

The `FishTokenizer` class manages vocabulary loading, special token injection, and semantic code mappings [fish_speech/tokenizer.py:55-88](). It exposes standard Hugging Face tokenizer interfaces while bridging discrete acoustic VQ indices (0–4095) with text token spaces.

```mermaid
flowchart TD
    ModelPath["model_path"] --> AutoTokenizer["AutoTokenizer.from_pretrained()"]
    AutoTokenizer --> HFTokenizer["self._tokenizer"]
    
    HFTokenizer --> GetVocab["get_vocab()"]
    GetVocab --> BuildMapping["Build semantic_id_to_token_id"]
    
    BuildMapping --> SemanticRange["semantic_begin_id<br/>semantic_end_id<br/>semantic_map_tensor"]
    
    SemanticTokenTemplate["SEMANTIC_TOKEN_TEMPLATE<br/>'<|semantic:{i}|>'"] --> BuildMapping
```

**FishTokenizer Initialization Flow**

Sources: [fish_speech/tokenizer.py:55-88]()

### Special Token Categories

The tokenizer recognizes a rigid set of control, dialogue, modality, and acoustic tokens defined in [fish_speech/tokenizer.py:14-52]():

| Category | Tokens | Purpose |
|----------|--------|---------|
| Control & Padding | `EOS_TOKEN`, `PAD_TOKEN` | Sequence boundaries and padding |
| Dialogueing | `IM_START_TOKEN`, `IM_END_TOKEN` | Multi-turn chat message bounds |
| Modalities | `MODALITY_TEXT_TOKEN`, `MODALITY_VOICE_TOKEN`, `MODALITY_INTERLEAVE_TOKEN` | Modality designation flags |
| Acoustic Bounds | `AUDIO_START_TOKEN`, `AUDIO_END_TOKEN`, `AUDIO_EMBED_TOKEN` | Audio stream encapsulation |
| Semantic VQ | `<|semantic:0|>` through `<|semantic:4095|>` | Discrete codebook representations |
| Phoneme | `PHONEME_START_TOKEN`, `PHONEME_END_TOKEN` | Optional phoneme transcription markers |

Sources: [fish_speech/tokenizer.py:14-52]()

### Semantic Token Mapping

During initialization, `FishTokenizer` extracts the token IDs for all 4096 semantic tokens [fish_speech/tokenizer.py:60-84](). It determines the contiguous bounds (`semantic_begin_id` and `semantic_end_id`) and constructs a `semantic_map_tensor` for vectorized conversion [fish_speech/content_sequence.py:201-212]().

Sources: [fish_speech/tokenizer.py:58-88](), [fish_speech/content_sequence.py:201-212]()

## Multimodal Content Structures

To represent mixed text and speech data during training and inference, the codebase defines a dataclass hierarchy centered around `ContentSequence` and `BasePart` subclasses [fish_speech/content_sequence.py:25-109]().

```mermaid
classDiagram
    class BasePart {
        +type: str | None
        +cal_loss: bool
    }
    
    class TextPart {
        +type = "text"
        +text: str | None
        +tokens: list[int] | None
        +cal_loss: bool
        __post_init__()
    }
    
    class VQPart {
        +type = "vq"
        +codes: torch.Tensor
        +cal_loss: bool
        __post_init__()
    }
    
    class AudioPart {
        +type = "audio"
        +features: torch.Tensor
        +cal_loss: bool
        __post_init__()
    }
    
    BasePart <|-- TextPart
    BasePart <|-- VQPart
    BasePart <|-- AudioPart
```

**Content Part Class Hierarchy**

Sources: [fish_speech/content_sequence.py:25-62]()

### Part Types and Encoding Behavior

- **`TextPart`**: Encapsulates raw text strings or pre-tokenized integer lists. Encoded via `FishTokenizer.encode()` [fish_speech/content_sequence.py:42-51](), [fish_speech/content_sequence.py:192-200]().
- **`VQPart`**: Holds residual vector quantization (RVQ) code tensors of shape `[num_codebooks, T]`. During encoding, the primary codebook is offset by `semantic_begin_id` [fish_speech/content_sequence.py:31-39](), [fish_speech/content_sequence.py:201-212]().
- **`AudioPart`**: Manages continuous audio feature representations [fish_speech/content_sequence.py:54-61]().

Sources: [fish_speech/content_sequence.py:31-61]()

### ContentSequence Operations

`ContentSequence` orchestrates lists of parts, appending modality tags automatically and compiling sequences for training or inference [fish_speech/content_sequence.py:77-121]().

```mermaid
flowchart LR
    Parts["parts: list[BasePart]"] --> ContentSeq["ContentSequence"]
    Modality["modality:<br/>'text' | 'voice' | 'interleave'"] --> ContentSeq
    Metadata["metadata: dict"] --> ContentSeq
    
    ContentSeq --> ModalityToken["Auto-prepend modality token<br/>if not present"]
    ContentSeq --> Append["append(part, add_end, speaker)"]
    ContentSeq --> Encode["encode(tokenizer) → EncodedMessage"]
    ContentSeq --> EncodeInf["encode_for_inference() → tensors"]
```

**ContentSequence Structure and Methods**

Sources: [fish_speech/content_sequence.py:77-324]()

## Conversation and Message Templates

Chat templates and multi-turn dialogue structures are built on top of `ContentSequence` using `Message` and `Conversation` classes [fish_speech/conversation.py:19-146]().

```mermaid
flowchart TD
    Messages["messages:<br/>list[Message]"] --> Conv["Conversation"]
    
    Conv --> BuildSeq["_build_content_sequence()"]
    BuildSeq --> FlattenParts["Flatten all Message.parts<br/>with im_start/im_end"]
    FlattenParts --> ContentSeq["ContentSequence"]
    
    Conv --> Encode["encode(tokenizer)"]
    Conv --> EncodeInf["encode_for_inference(tokenizer)"]
    Conv --> Visualize["visualize(tokenizer)"]
    
    Encode --> EncodedMessage["EncodedMessage"]
    EncodeInf --> Tensors["Tensor format"]
```

**Conversation Processing Flow**

Each `Message` specifies a `role` (`system`, `user`, `assistant`), content parts, and loss calculation flags (`cal_loss`, `ignore_im_start_loss`) [fish_speech/conversation.py:19-30](). When building a sequence, `Conversation` automatically inserts `IM_START_TOKEN`, role descriptors, modality tokens, and `IM_END_TOKEN` delimiters [fish_speech/conversation.py:39-77]().

Sources: [fish_speech/conversation.py:19-146]()

## Token Encoding and Label Generation

The system supports distinct encoding paths for gradient-based training (`ContentSequence.encode()`) and autoregressive generation (`encode_for_inference()`) [fish_speech/content_sequence.py:154-324]().

```mermaid
flowchart TD
    ContentSeq["ContentSequence.parts"] --> IterParts["Iterate parts"]
    
    IterParts --> TextBranch["TextPart"]
    IterParts --> VQBranch["VQPart"]
    IterParts --> AudioBranch["AudioPart"]
    
    TextBranch --> EncodeText["tokenizer.encode(text)"]
    VQBranch --> EncodeVQ["codes[0] + semantic_begin_id"]
    AudioBranch --> EncodeAudio["Feature tensor"]
    
    EncodeText --> AllTokens["all_tokens list"]
    EncodeVQ --> AllTokens
    EncodeVQ --> VQParts["vq_parts list"]
    EncodeAudio --> AllTokens
    
    AllTokens --> Concat["torch.cat()"]
    Concat --> Shift["Apply add_shift<br/>(tokens[:-1], labels[1:])"]
    Shift --> IgnoreLoss["Mask ignore_loss_tokens"]
    IgnoreLoss --> EncodedMsg["EncodedMessage"]
```

**Training Encoding Pipeline**

### Label Generation and Masking

Labels are derived from token streams based on the `cal_loss` flag assigned to each part [fish_speech/content_sequence.py:255-263](). Positions where `cal_loss` is `False` receive a target ID of `-100`, which is ignored by standard cross-entropy loss functions [fish_speech/content_sequence.py:257-260]().

Sources: [fish_speech/content_sequence.py:154-280]()

## Speaker Tags and Inline Natural-Language Tags

The text processing layer handles specialized tagging conventions:
- **Speaker Tags**: Formatted as `<|speaker:N|>` (where $N$ is an integer ID between 0 and 15), inserted via `ContentSequence.append(..., speaker=N)` [fish_speech/content_sequence.py:141-144]() or defined in `ServeReferenceAudio` [fish_speech/utils/schema.py:48-54]().
- **Inline Prosody / Natural-Language Tags**: Text prompts can incorporate bracketed style modifiers (e.g., `[whisper]`, `[angry]`) which are processed by the tokenizer and conditioning layers to control voice delivery during inference.

Sources: [fish_speech/content_sequence.py:141-144](), [fish_speech/utils/schema.py:48-54]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/inference.md](docs/en/inference.md)
- [docs/zh/inference.md](docs/zh/inference.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [uv.lock](uv.lock)

</details>



This page provides an architectural overview of how text and reference audio are transformed into synthesized speech across Fish Speech's two flagship models: the S2-Pro three-stage token pipeline and the Drama 3 single-command generation engine. The system automatically detects model types via `config.json` at startup [docs/en/inference.md:3-3]().

For detailed command-line interface instructions, see [Running Inference](#4.1). For generation algorithms, sampling routines, and text chunking internals, see [Sampling, Chunking and Generation Internals](#4.2). For voice cloning and reference audio management, see [Inference Engine and Reference Audio](#4.3).

## System Architecture and Pipeline Overview

Fish Speech bridges natural language processing and neural audio codecs through two distinct generation paradigms. S2-Pro relies on a decoupled three-stage pipeline (reference VQ extraction, DualAR semantic token generation, and DAC audio decoding), whereas Drama 3 utilizes a unified single-pass FishOmni Mixture-of-Experts (MoE) backbone to produce final audio directly from text and prompt audio.

### Pipeline Architecture Bridge

The following diagram bridges natural language processing tasks to their corresponding execution modules in the codebase for both pipeline variants.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TextIn["Text & Reference Audio Input"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TextIn --> S2Pro["S2-Pro Pipeline<br/>fish_speech/models/text2semantic/inference.py"]
        TextIn --> Drama3["Drama 3 Pipeline<br/>fish_speech/models/text2semantic/fish_omni/generate.py"]

        S2Pro --> DACEnc["VQ Extraction<br/>fish_speech/models/dac/inference.py"]
        S2Pro --> DualAR["Semantic Generation<br/>DualARTransformer"]
        DualAR --> DACDec["Audio Decoding<br/>modded_dac.py"]

        Drama3 --> OmniGen["FishOmniModel Generation<br/>FishOmniModel"]
    end
```

**Sources:** [docs/en/inference.md:14-72](), [fish_speech/models/text2semantic/inference.py:35-56]()

## 4.1 Running Inference

The command-line interface and API server provide unified entry points for both model families. S2-Pro requires a sequential execution of VQ extraction, semantic token generation, and audio decoding, while Drama 3 handles end-to-end generation in a single command [docs/en/inference.md:13-72](). 

Key configuration flags include `--compile` for kernel fusion (S2-Pro only), `--half` for FP16 precision on non-BF16 hardware, `--chunk_length` for S2-Pro stream splitting, `--single_chunk` for unified Drama 3 blocks, and multi-GPU device assignment via `--device` [docs/en/inference.md:39-74](). Environment variables such as `FISH_DRAMA3_FP8_EXPERTS` and `FISH_DRAMA3_CUDA_GRAPH` further tune execution performance for Drama 3 [docs/en/inference.md:189-190]().

For step-by-step CLI commands, server endpoints, request schemas, and flag definitions, see [Running Inference](#4.1).

**Sources:** [docs/en/inference.md:13-190]()

## 4.2 Sampling, Chunking and Generation Internals

At the core of the token generation loop are specialized autoregressive decoding routines, repetition-aware sampling (RAS), and intelligent text segmentation. Functions like `decode_one_token_ar()` handle per-step sequence advancement for the DualAR model, applying semantic logit biasing and fallback sampling temperatures to prevent looping [fish_speech/models/text2semantic/inference.py:132-183]().

For long-form generation, text is split by speaker boundaries and byte-budget batching via utilities in `chunking.py` before being processed through thread-safe worker queues [docs/en/inference.md:182-183](). 

For deep dives into `generate()`, `generate_long()`, Repetition Aware Sampling (RAS), and queue execution, see [Sampling, Chunking and Generation Internals](#4.2).

**Sources:** [fish_speech/models/text2semantic/inference.py:1-210](), [docs/en/inference.md:182-183]()

## 4.3 Inference Engine and Reference Audio

Voice cloning and multi-speaker synthesis are managed by the `fish_speech/inference_engine/` subsystem. This layer coordinates `TTSInferenceEngine`, reference audio loading (`reference_loader.py`), vector quantization management (`vq_manager.py`), and prosody control [docs/en/inference.md:131-142](). It processes 10–30 second reference audio samples to extract and cache speaker embeddings, enabling consistent zero-shot voice cloning across inference requests.

For complete details on reference caching, multi-speaker token assignment, and inline prosody tag interpretation, see [Inference Engine and Reference Audio](#4.3).

**Sources:** [docs/en/inference.md:131-142]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/inference.md](docs/en/inference.md)
- [docs/ja/inference.md](docs/ja/inference.md)
- [docs/zh/inference.md](docs/zh/inference.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [mkdocs.yml](mkdocs.yml)
- [uv.lock](uv.lock)

</details>



This page details the step-by-step CLI usage for running inference in Fish Speech using `fish_speech/models/dac/inference.py` for VQ extraction and decoding, and `fish_speech/models/text2semantic/inference.py` for semantic token generation and Drama 3 direct output. It covers key command-line flags (`--compile`, `--half`, `--chunk-length`, `--single_chunk`, `--device` lists, and seeds) as well as critical environment variables (`FISH_DRAMA3_FP8_EXPERTS`, `FISH_DRAMA3_CUDA_GRAPH`).

## Overview and Purpose

Fish Speech supports two flagship models: **S2-Pro** and **Drama 3** [docs/en/inference.md:3](). Both models share a unified runtime and command-line interface, with the model type automatically detected via the weight directory's `config.json` [docs/en/inference.md:3](). 

* **S2-Pro**: Employs a three-stage pipeline (VQ extraction → Semantic generation via `DualARTransformer` [fish_speech/models/text2semantic/llama.py:74]() → DAC audio decoding).
* **Drama 3**: Employs a single-pass FishOmni MoE backbone (`FishOmniModel` [fish_speech/models/text2semantic/fish_omni/model.py:45]()) that directly outputs decoded audio from text and reference inputs [docs/en/inference.md:60-63]().

**Sources:** [docs/en/inference.md:1-4](), [fish_speech/models/text2semantic/inference.py:44-47]()

---

## Command-Line Inference

### S2-Pro: Three-Stage Pipeline

S2-Pro requires separating audio encoding, semantic token generation, and audio decoding [docs/en/inference.md:17](). If utilizing a random voice timbre, Step 1 can be omitted [docs/en/inference.md:19-20]().

**1. Extract VQ tokens from reference audio** [docs/en/inference.md:22-28]()
```bash
python fish_speech/models/dac/inference.py \
    -i "test.wav" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```
This produces `fake.npy` (VQ codes) and `fake.wav` (reconstructed audio).

**2. Generate semantic tokens from text** [docs/en/inference.md:32-40]()
```bash
python fish_speech/models/text2semantic/inference.py \
    --text "The text you want to convert" \
    --prompt-text "Your reference text" \
    --prompt-tokens "fake.npy" \
    # --compile
```
This writes a `codes_N.npy` file to the working directory.

**3. Decode semantic tokens to audio** [docs/en/inference.md:51-56]()
```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy"
```
This outputs the final synthesized `fake.wav`.

### Drama 3: Direct Single-Pass Generation

Drama 3 generates audio directly in a single command, writing out the final waveform specified by `--output` [docs/en/inference.md:60-72]():
```bash
python fish_speech/models/text2semantic/inference.py \
    --checkpoint-path checkpoints/drama-3 \
    --text "The text you want to convert" \
    --prompt-audio "reference.wav" \
    --prompt-text "Your reference text" \
    --output "output.wav" \
    --device cuda:0
```

**Figure 1: Inference Pipeline Architecture and Data Flow**
```mermaid
graph TB
    subgraph "Input Space"
        RefAudio["Reference Audio<br/>test.wav"]
        Text["Input Text<br/>with speaker tags"]
    end
    
    subgraph "S2-Pro Three-Stage Pipeline"
        DACEnc["fish_speech/models/dac/inference.py<br/>DAC Encoder"]
        VQ["VQ Tokens<br/>fake.npy"]
        T2S["fish_speech/models/text2semantic/inference.py<br/>DualARTransformer"]
        Sem["Semantic Tokens<br/>codes_N.npy"]
        DACDec["fish_speech/models/dac/inference.py<br/>DAC Decoder"]
    end
    
    subgraph "Drama 3 Direct Output"
        DramaGen["generate_drama3()<br/>fish_speech/models/text2semantic/fish_omni/generate.py"]
    end
    
    RefAudio --> DACEnc
    DACEnc --> VQ
    VQ --> T2S
    Text --> T2S
    T2S --> Sem
    Sem --> DACDec
    
    RefAudio --> DramaGen
    Text --> DramaGen
    DramaGen --> Output["Direct Audio Output<br/>output.wav"]
    DACDec --> OutputAudio["fake.wav"]
```

**Sources:** [docs/en/inference.md:15-72](), [fish_speech/models/text2semantic/inference.py:35-43]()

---

## Inference Flags and Configuration

Both CLI scripts accept specific control flags and environment variables to tune hardware utilization, batching, and compilation.

### Key Command-Line Flags

* `--compile`: Enables `torch.compile` kernel fusion via inductor settings (`torch._inductor.config`) [fish_speech/models/text2semantic/inference.py:17-21]() (S2-Pro only; not supported by Drama 3 [docs/en/inference.md:8]()).
* `--half`: Forces `float16` precision for GPUs lacking native `bfloat16` support [docs/en/inference.md:48-49]().
* `--chunk_length`: Controls the length of text chunks for S2-Pro generation (default: `200`) [docs/en/inference.md:164]().
* `--single_chunk`: Forces Drama 3 to generate the entire text input in a single pass without splitting into chunks [docs/en/inference.md:163]().
* `--device`: Specifies device placement (e.g., `--device cuda:0` or multi-GPU lists like `--device cuda:0,cuda:1,cuda:2,cuda:3` where the final device holds the audio decoder and codec) [docs/en/inference.md:71-74]().
* `--seed`: Fixes the random sampling seed for reproducibility [docs/en/inference.md:167]().

### Environment Variables for Drama 3

* `FISH_DRAMA3_FP8_EXPERTS`: Set to `0` or `1` to force unquantized or FP8 expert routing in the Mixture-of-Experts backbone [docs/en/inference.md:189]().
* `FISH_DRAMA3_CUDA_GRAPH`: Set to `0` to disable CUDA graph decoding optimizations during inference [docs/en/inference.md:189]().

**Sources:** [docs/en/inference.md:8-109](), [fish_speech/models/text2semantic/inference.py:17-68]()

---

## Code Entity Mapping

The following diagram bridges the abstract inference pipeline steps to their corresponding code functions and classes within the repository:

**Figure 2: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Entrypoints"
        T2SCLI["inference.py<br/>fish_speech/models/text2semantic/inference.py"]
        DACCLI["inference.py<br/>fish_speech/models/dac/inference.py"]
    end
    
    subgraph "Core Execution Entities"
        ARLoop["decode_one_token_ar()<br/>fish_speech/models/text2semantic/inference.py"]
        DualAR["DualARTransformer<br/>fish_speech/models/text2semantic/llama.py"]
        DramaGen["generate_drama3()<br/>fish_speech/models/text2semantic/fish_omni/generate.py"]
        ModDAC["CodecMixin / Modded DAC<br/>fish_speech/models/dac/modded_dac.py"]
    end
    
    T2SCLI --> ARLoop
    T2SCLI --> DramaGen
    ARLoop --> DualAR
    DACCLI --> ModDAC
```

**Sources:** [fish_speech/models/text2semantic/inference.py:35-132](), [fish_speech/models/dac/modded_dac.py:10-15]()

---

# Page: Sampling, Chunking and Generation Internals

# Sampling, Chunking and Generation Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [tests/test_active_kv_attention.py](tests/test_active_kv_attention.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page details the internal mechanics of generation, sampling, text chunking, and worker queue management within the Fish Speech inference stack. It covers the primary auto-regressive generation entry points (`generate()`, `generate_long()`, and `generate_long_drama3()`), single-token decoding loops (`decode_one_token_ar`), probabilistic sampling strategies including Repetition Aware Sampling (RAS) and semantic logit biasing, text splitting by speaker tags with byte-budget batching (`chunking.py`), and thread-safe asynchronous execution via `launch_thread_safe_queue`.

Sources: [fish_speech/models/text2semantic/inference.py:1-210](), [fish_speech/models/text2semantic/fish_omni/chunking.py:1-35]()

---

## Generation Entry Points (`generate()`, `generate_long()`, `generate_long_drama3()`)

Fish Speech provides multiple tiers of generation entry points depending on input sequence length, target model architecture (S2-Pro DualAR vs. Drama 3 FishOmni), and streaming requirements.

*   `generate()`: Executes short-form single-pass sequence generation for pre-tokenized inputs.
*   `generate_long()`: Handles long-form text by segmenting input tokens, maintaining rolling Key-Value cache boundaries, and chaining sequential generation chunks for S2-Pro models.
*   `generate_long_drama3()`: Coordinates long-form inference specifically for Drama 3 models, integrating with text splitting utilities (`split_drama3_text`) and context history managers (`Drama3History`) [fish_speech/models/text2semantic/inference.py:30-34]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserInput["Raw Text Input"] --> SpeakerSplit["Speaker Parsing & Text Splitting"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SpeakerSplit --> ChunkingModule["fish_speech/models/text2semantic/fish_omni/chunking.py:split_drama3_text"]
        ChunkingModule --> GenLongDrama["fish_speech/models/text2semantic/fish_omni/generate.py:generate_drama3"]
        GenLongDrama --> GenStandard["fish_speech/models/text2semantic/inference.py:generate"]
        GenStandard --> DecodeStep["fish_speech/models/text2semantic/inference.py:decode_one_token_ar"]
    end

    DecodeStep --> OutputAudio["Output Audio Tokens / Stream"]

    style Natural_Language_Space fill:none,stroke:#333,stroke-width:2px
    style Code_Entity_Space fill:none,stroke:#333,stroke-width:2px
```

Sources: [fish_speech/models/text2semantic/inference.py:1-43](), [fish_speech/models/text2semantic/fish_omni/chunking.py:1-35]()

---

## Auto-Regressive Decoding (`decode_one_token_ar` & Sampling)

The core auto-regressive decoding step is implemented in `decode_one_token_ar()` [fish_speech/models/text2semantic/inference.py:132-210](). This function performs a single forward pass through the transformer model, applies semantic logit biasing, samples the primary semantic token, executes Repetition Aware Sampling (RAS) fallbacks, and cascades through residual codebooks via `forward_generate_fast()` [fish_speech/models/text2semantic/inference.py:187-210]().

### Sampling and RAS Implementation

Probabilistic sampling is controlled via `sample()` and `logits_to_probs()` [fish_speech/models/text2semantic/inference.py:90-130](), which compute top-k and top-p (nucleus) filtering followed by Gumbel-max or multinomial sampling (`multinomial_sample_one_no_sync`) [fish_speech/models/text2semantic/inference.py:79-83]().

Repetition Aware Sampling (RAS) prevents loops by tracking recent tokens within `RAS_WIN_SIZE`. If a newly sampled semantic token matches any token in the recent history window, the model re-samples from a higher temperature distribution (`RAS_HIGH_TEMP = 1.0`, `RAS_HIGH_TOP_P = 0.9`) using purely tensor-based conditional operations (`torch.where`) to remain compatible with `torch.compile` [fish_speech/models/text2semantic/inference.py:85-182]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        LogitsIn["Raw Transformer Logits"] --> BiasApply["Apply Semantic Logit Bias"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        BiasApply --> LogitsToProbs["fish_speech/models/text2semantic/inference.py:logits_to_probs"]
        LogitsToProbs --> SampleMain["fish_speech/models/text2semantic/inference.py:sample"]
        SampleMain --> CheckRepeat{{"Token in Previous Window?"}}
        CheckRepeat -- Yes --> SampleHigh["Re-sample with High Temp RAS"]
        CheckRepeat -- No --> KeepToken["Retain Normal Token"]
        SampleHigh --> FastEmbed["fish_speech/models/text2semantic/llama.py:fast_embeddings"]
        KeepToken --> FastEmbed
        FastEmbed --> CodebookLoop["Iterate Residual Codebooks"]
    end

    CodebookLoop --> FinalToken["Next Token Tuple"]

    style Natural_Language_Space fill:none,stroke:#333,stroke-width:2px
    style Code_Entity_Space fill:none,stroke:#333,stroke-width:2px
```

Sources: [fish_speech/models/text2semantic/inference.py:79-210]()

---

## Text Splitting, Speaker Parsing, and Byte-Budget Batching

Long-form generation requires dividing continuous input text into manageable chunks. The chunking subsystem (`chunking.py`) parses text by speaker turns and batches text segments according to configured byte budgets (`DRAMA3_CHUNK_MAX_NEW_TOKENS`) [fish_speech/models/text2semantic/fish_omni/chunking.py:1-35]().

This ensures that prompts stay within maximum context length limits (`Drama3PromptTooLongError`) [fish_speech/models/text2semantic/fish_omni/generate.py:38-38]() while preserving prosodic continuity across speaker transitions.

| Component / Function | File Path | Role |
| :--- | :--- | :--- |
| `split_drama3_text` | `fish_speech/models/text2semantic/fish_omni/chunking.py` | Splits raw text inputs by speaker markers and token length constraints. |
| `Drama3History` | `fish_speech/models/text2semantic/fish_omni/chunking.py` | Manages historical KV state and generated audio segments across chunk boundaries. |
| `build_drama3_prompt` | `fish_speech/models/text2semantic/fish_omni/generate.py` | Constructs formatted prompt tensors with appropriate attention masks for Drama 3. |

Sources: [fish_speech/models/text2semantic/inference.py:30-43](), [fish_speech/models/text2semantic/fish_omni/chunking.py:1-35]()

---

## Thread-Safe Queue Worker (`launch_thread_safe_queue`)

To support concurrent streaming API requests and multi-client inference tasks without race conditions on GPU memory or model execution states, the inference engine relies on thread-safe background workers. 

The worker pattern initializes a thread-safe request queue (`launch_thread_safe_queue`) that serializes execution requests to the underlying model instance. Incoming tasks push parameters (reference audio tokens, target text, sampling hyperparameters) into the queue, and background consumer threads execute generation iteratively, yielding audio chunks back to individual client response streams.

Sources: [fish_speech/models/text2semantic/inference.py:1-12]()

---

# Page: Inference Engine and Reference Audio

# Inference Engine and Reference Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fish_speech/inference_engine/__init__.py](fish_speech/inference_engine/__init__.py)
- [fish_speech/inference_engine/reference_loader.py](fish_speech/inference_engine/reference_loader.py)
- [fish_speech/inference_engine/utils.py](fish_speech/inference_engine/utils.py)
- [fish_speech/inference_engine/vq_manager.py](fish_speech/inference_engine/vq_manager.py)
- [fish_speech/utils/file.py](fish_speech/utils/file.py)
- [tools/api_client.py](tools/api_client.py)

</details>



This page details the inference engine and reference audio management subsystems located in `fish_speech/inference_engine/`, covering `TTSInferenceEngine` [fish_speech/inference_engine/__init__.py:50](), `ReferenceLoader` [fish_speech/inference_engine/reference_loader.py:23](), `VQManager` [fish_speech/inference_engine/vq_manager.py:9](), and utility functions [fish_speech/inference_engine/utils.py:10](). It explains rapid voice cloning from 10–30 second reference audio clips, reference caching and storage, multi-speaker tokens, and inline prosody control.

## Architecture Overview of the Inference Engine

The inference engine coordinates text processing, reference voice conditioning, transformer generation, and audio decoding. The core class `TTSInferenceEngine` inherits from both `ReferenceLoader` and `VQManager`, providing a unified interface across model families (`s2` and `drama3`) [fish_speech/inference_engine/__init__.py:32](), [fish_speech/inference_engine/__init__.py:50]().

```mermaid
graph TD
    subgraph "Natural Language & Audio Space"
        InputText["Raw Text & Inline Tags"]
        RefAudio["Reference Audio (.wav/.mp3)"]
    end

    subgraph "Code Entity Space (fish_speech/inference_engine/)"
        Engine["TTSInferenceEngine<br/>(__init__.py)"]
        RefLoader["ReferenceLoader<br/>(reference_loader.py)"]
        VQM["VQManager<br/>(vq_manager.py)"]
        DACModel["DAC Decoder<br/>(fish_speech/models/dac/modded_dac.py)"]
    end

    InputText --> Engine
    RefAudio --> RefLoader
    RefLoader --> VQM
    VQM --> DACModel
    DACModel --> Engine
```
Sources: `fish_speech/inference_engine/__init__.py:50-71](), `fish_speech/inference_engine/reference_loader.py:23-35](), `fish_speech/inference_engine/vq_manager.py:9-15`()

## Reference Loading and Caching (`ReferenceLoader`)

The `ReferenceLoader` class manages the loading, caching, and preprocessing of reference voices and transcripts [fish_speech/inference_engine/reference_loader.py:23-28](). It supports two distinct loading paths: by unique identifier (`load_by_id`) and by content hash (`load_by_hash`) [fish_speech/inference_engine/reference_loader.py:62](), [fish_speech/inference_engine/reference_loader.py:99]().

### Reference Storage and Identification
References loaded by ID expect a directory structure under `references/<id>/` containing audio files alongside matching `.lab` transcription files [fish_speech/inference_engine/reference_loader.py:70-74](). IDs are validated against strict alphanumeric, hyphen, underscore, and space patterns via `_validate_id` to prevent path traversal issues [fish_speech/inference_engine/reference_loader.py:20-21](), [fish_speech/inference_engine/reference_loader.py:55-60]().

### Caching Strategies
- **ID-Based Caching (`load_by_id`)**: When `use_cache="on"`, encoded prompt tokens and transcripts are stored in `self.ref_by_id` [fish_speech/inference_engine/reference_loader.py:76](), [fish_speech/inference_engine/reference_loader.py:90]().
- **Hash-Based Caching (`load_by_hash`)**: When clients upload raw reference audio bytes via `ServeReferenceAudio`, `ReferenceLoader` computes SHA-256 hashes (`audio_hashes`) of the audio payloads, caching results in `self.ref_by_hash` to bypass redundant VQ encoding [fish_speech/inference_engine/reference_loader.py:101-119]().

```mermaid
sequenceDiagram
    participant Client as "API Server / Client"
    participant RL as "ReferenceLoader<br/>(reference_loader.py)"
    participant VQM as "VQManager<br/>(vq_manager.py)"
    participant DAC as "DAC<br/>(modded_dac.py)"

    Client->>RL: "load_by_hash(references, use_cache)"
    alt Cache Miss or Cache Off
        RL->>VQM: "encode_reference(ref.audio, True)"
        VQM->>DAC: "encode(audios, audio_lengths)"
        DAC-->>VQM: "prompt_tokens"
        VQM-->>RL: "prompt_tokens"
        RL->>RL: "Store in self.ref_by_hash"
    else Cache Hit
        RL->>RL: "Retrieve cached token"
    end
    RL-->>Client: "prompt_tokens, prompt_texts"
```
Sources: `fish_speech/inference_engine/reference_loader.py:99-132](), `fish_speech/inference_engine/vq_manager.py:26-56`()

Sources: `fish_speech/inference_engine/reference_loader.py:23-133](), `fish_speech/inference_engine/vq_manager.py:26-56`()

## Vector Quantization Management (`VQManager`)

The `VQManager` class bridges raw waveforms and discrete codebook representations using the Residual Vector Quantization (RVQ) mechanism implemented by the `DAC` model [fish_speech/inference_engine/vq_manager.py:9]().

### Key Methods
- **`encode_reference`**: Loads reference audio through torchaudio, handles stereo-to-mono downmixing, resamples to match the decoder sample rate, and passes the tensor through `DAC.encode` to obtain prompt tokens [fish_speech/inference_engine/vq_manager.py:26-56]().
- **`decode_vq_tokens`**: Converts generated discrete VQ indices back into audio waveforms using `DAC.from_indices` [fish_speech/inference_engine/vq_manager.py:16-24]().

Sources: `fish_speech/inference_engine/vq_manager.py:9-56`()

## Multi-Speaker Tokens and Inline Prosody Control

`TTSInferenceEngine` coordinates multi-speaker prompting and inline prosody tag management [fish_speech/inference_engine/__init__.py:72]().

### Speaker Tagging (`tag_reference_text`)
When processing reference texts with explicit speaker assignments (`req.references`), `tag_reference_text` prefixes transcripts with `<|speaker:N|>` tags if missing [fish_speech/inference_engine/__init__.py:88-96](). Model family differences are accommodated: Drama 3 incorporates a space after the speaker tag, whereas S2-Pro does not [fish_speech/inference_engine/__init__.py:94-96]().

Sources: `fish_speech/inference_engine/__init__.py:72-97`()

## Inference Execution Flow and Streaming (`utils.py` & `__init__.py`)

The inference generator orchestrates the end-to-end synthesis pipeline, yielding intermediate status headers, audio segments, and final aggregated outputs [fish_speech/inference_engine/__init__.py:98-192]().

### Data Flow and Streaming Internals
1. **Reference Loading**: Invokes `load_references` to collect conditioning tokens and texts [fish_speech/inference_engine/__init__.py:107]().
2. **Seed Setting**: Sets random number generator seeds if requested [fish_speech/inference_engine/__init__.py:110]().
3. **Queue Dispatch**: Sends generation requests to the backend Llama worker queue via `send_Llama_request` [fish_speech/inference_engine/__init__.py:115]().
4. **Header Emission**: If streaming is enabled (`req.streaming`), yields a 44-byte dummy WAV header generated by `wav_chunk_header()` [fish_speech/inference_engine/__init__.py:124-132](), [fish_speech/inference_engine/utils.py:17-36]().
5. **Segment Consumption**: Iterates over queue responses, decoding VQ features into audio numpy arrays, yielding intermediate segments for streaming clients, and aggregating them into a final output [fish_speech/inference_engine/__init__.py:136-191]().

```mermaid
graph TD
    subgraph "Execution Pipeline (TTSInferenceEngine)"
        Req[("ServeTTSRequest")] --> LoadRef["load_references()"]
        LoadRef --> LlamaReq["send_Llama_request()"]
        LlamaReq --> QueueLoop{{"Response Queue Loop"}}
        QueueLoop -->|Segment Action| Decode["get_audio_segment()"]
        Decode --> StreamCheck{"req.streaming?"}
        StreamCheck -->|Yes| YieldSeg["Yield InferenceResult (segment)"]
        StreamCheck -->|No| Accum["Accumulate Segment"]
        QueueLoop -->|Next/Done| Finalize["Concatenate & Yield Final"]
    end
```
Sources: `fish_speech/inference_engine/__init__.py:98-192](), `fish_speech/inference_engine/utils.py:10-36`()

Sources: `fish_speech/inference_engine/__init__.py:98-193](), `fish_speech/inference_engine/utils.py:10-37`()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome_webui/README.md](awesome_webui/README.md)
- [tools/api_server.py](tools/api_server.py)

</details>



Fish Speech provides multiple ways to drive the system depending on whether you require programmatic HTTP integration, scriptable automation via command-line clients, or an interactive browser-based frontend. All user interfaces interact with a shared backend runtime centered around `ModelManager` [tools/server/model_manager.py:11-21]() and `TTSInferenceEngine` [fish_speech/inference_engine/inference.py:1-40]().

The primary interfaces offered by the repository are organized into the following subsystems:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command Line Tools<br/>(tools/api_client.py, tools/tts_sample.py)"]
        WebUI["Awesome WebUI<br/>(awesome_webui/)"]
        API["HTTP API Server<br/>(tools/api_server.py)"]
    end
    
    subgraph "Backend Services"
        Mgr["ModelManager<br/>tools/server/model_manager.py"]
        Views["API Routes<br/>tools/server/views.py"]
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
    end
    
    CLI -->|"HTTP / REST"| API
    WebUI -->|"Served at /ui"| API
    API -->|"Routing"| Views
    Views -->|"Lifecycle"| Mgr
    Mgr -->|"Inference"| Engine
```
Sources: `[tools/api_server.py:35-102]`, `[tools/server/views.py:58-211]`, `[tools/server/model_manager.py:11-54]`

---

## 5.1 API Server

The HTTP API server is built using the `Kui` ASGI framework and served via `uvicorn` in `tools/api_server.py`. It handles multi-worker deployments, authentication via `bearer_auth` [tools/api_server.py:39-56](), and binary payload serialization using `msgpack` [tools/api_server.py:75](). The route handlers defined in `tools/server/views.py` expose endpoints for text-to-speech generation (`/v1/tts`), VQGAN encoding/decoding (`/v1/vqgan/encode`, `/v1/vqgan/decode`), reference management (`/v1/references/*`), and health checking (`/v1/health`) [tools/server/views.py:58-211](). 

For full details on request/response schemas, view routes, and exception handling, see [API Server](#5.1).

Sources: `[tools/api_server.py:35-102]`, `[tools/server/views.py:58-211]`, `[tools/server/model_manager.py:11-54]`

---

## 5.2 Command Line Tools

Command-line scripts provide automation and direct evaluation pathways without requiring an active browser or external HTTP client wrapper. These include `tools/api_client.py` for interacting with the REST API, testing utilities such as `tools/tts_sample.py` and `tools/drama3_ref_test.py`, environment configuration references like `API_FLAGS.txt`, and interactive development workflows via Jupyter notebooks (`inference.ipynb`).

For detailed usage instructions, flags, and workflow examples, see [Command Line Tools](#5.2).

Sources: `[tools/api_client.py:1-50]`, `[tools/tts_sample.py:1-30]`

---

## 5.3 Awesome WebUI

The modern user-facing frontend is built as a single-page application using React, TypeScript, and Vite inside the `awesome_webui/` directory. It uses Tailwind CSS and Radix UI primitives for layout and component design. During production builds or server runtime, the static assets are bundled and served directly at the `/ui` route by the API server [tools/server/views.py:61-72]().

For instructions on building the frontend, managing dependencies with npm, and component layouts, see [Awesome WebUI](#5.3).

Sources: `[awesome_webui/README.md:1-44]`, `[tools/server/views.py:61-72]`

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fish_speech/utils/schema.py](fish_speech/utils/schema.py)
- [tools/api_server.py](tools/api_server.py)
- [tools/server/api_utils.py](tools/server/api_utils.py)
- [tools/server/exception_handler.py](tools/server/exception_handler.py)
- [tools/server/inference.py](tools/server/inference.py)
- [tools/server/model_manager.py](tools/server/model_manager.py)
- [tools/server/model_utils.py](tools/server/model_utils.py)
- [tools/server/views.py](tools/server/views.py)

</details>



The API Server provides a RESTful HTTP interface for Fish Speech TTS functionality, enabling programmatic access to text-to-speech generation, audio encoding/decoding, and reference voice management. It serves as the backend for production deployments and integration with external applications.

## Architecture Overview

The API server is built on the Kui ASGI framework and follows a layered architecture with clear separation of concerns, routing client requests via ASGI middleware to the `ModelManager` and underlying model engines.

```mermaid
graph TB
    subgraph "Client_Layer"
        [HTTPClient]
        [tools/api_client.py]
    end
    
    subgraph "API_Server_Layer"
        ["Kui(app)"]
        ["tools/server/views.py:routes"]
        ["api_auth (Middleware)"]
        ["CORSConfig"]
    end
    
    subgraph "Business_Logic_Layer"
        ["ModelManager"]
        ["TTSInferenceEngine"]
        ["ReferenceLoader"]
    end
    
    subgraph "Model_Layer"
        ["llama_queue"]
        ["decoder_model (DAC)"]
    end
    
    [HTTPClient] --> ["Kui(app)"]
    [tools/api_client.py] --> ["Kui(app)"]
    ["Kui(app)"] --> ["api_auth (Middleware)"]
    ["api_auth (Middleware)"] --> ["CORSConfig"]
    ["CORSConfig"] --> ["tools/server/views.py:routes"]
    ["tools/server/views.py:routes"] --> ["ModelManager"]
    ["ModelManager"] --> ["TTSInferenceEngine"]
    ["ModelManager"] --> ["ReferenceLoader"]
    ["TTSInferenceEngine"] --> ["llama_queue"]
    ["TTSInferenceEngine"] --> ["decoder_model (DAC)"]
    ["ReferenceLoader"] --> ["decoder_model (DAC)"]
```

Sources: [tools/api_server.py:9-77](), [tools/server/views.py:58-206](), [tools/api_server.py:87-97]()

---

## Core Components and Implementation

### API Server Application Factory (`tools/api_server.py`)
The main `API` class in `tools/api_server.py` acts as the ASGI application factory. It handles command-line/environment argument parsing via `parse_args()`, configures Bearer token authentication via `api_auth`, defines OpenAPI documentation routes, and instantiates the `Kui` ASGI application [tools/api_server.py:35-85](). During startup, `initialize_app` constructs the `ModelManager` instance and binds it to `app.state.model_manager` [tools/api_server.py:87-102]().

```mermaid
graph LR
    ["API.__init__"] --> ["parse_args"]
    ["API.__init__"] --> ["api_auth (verify/passthrough)"]
    ["API.__init__"] --> ["Kui (app)"]
    ["API.__init__"] --> ["app.state (Lock/Device)"]
    ["Kui (app)"] -- "on_startup" --> ["initialize_app"]
    ["initialize_app"] --> ["ModelManager.__init__"]
```

Sources: [tools/api_server.py:35-102]()

### Model Manager (`tools/server/model_manager.py`)
The `ModelManager` handles model lifecycle initialization for either S2-Pro or Drama 3 model families, automatically detecting model types via `is_fish_omni_checkpoint` [tools/server/model_manager.py:23-46](). It initializes thread-safe inference queues via `launch_thread_safe_queue()`, loads VQGAN/DAC decoder weights, wraps them in a `TTSInferenceEngine`, and performs model warm-up [tools/server/model_manager.py:73-143]().

| Component / Function | Purpose | Code Reference |
|----------------------|---------|----------------|
| `ModelManager` | Manages model loading, device placement, and validation | [tools/server/model_manager.py:23-46]() |
| `validate_sampling()` | Rejects incompatible sampling flags prior to request processing | [tools/server/model_manager.py:95-107]() |
| `load_llama_model()` | Launches thread-safe LLaMA/Backbone generation queue | [tools/server/model_manager.py:108-124]() |
| `load_decoder_model()` | Loads DAC codec / VQGAN weights | [tools/server/model_manager.py:125-138]() |

Sources: [tools/server/model_manager.py:23-143]()

### Utilities and Wrappers
- **`tools/server/api_utils.py`**: Contains `parse_args()` for server configuration, custom `MsgPackRequest` supporting `application/msgpack`, `application/json`, and `multipart/form-data`, audio encoding helpers (`encode_audio`), and response formatters (`format_response`) [tools/server/api_utils.py:26-202]().
- **`tools/server/model_utils.py`**: Provides `batch_encode`, `cached_vqgan_batch_encode` (backed by LRU cache), and `batch_vqgan_decode` for efficient VQGAN token processing [tools/server/model_utils.py:15-82]().
- **`tools/server/inference.py`**: Implements `inference_wrapper` which consumes generator results from `TTSInferenceEngine`, handling headers, audio segments, and error mappings (`InvalidInputError` to `400 Bad Request`) [tools/server/inference.py:13-57]().
- **`tools/server/exception_handler.py`**: Defines `ExceptionHandler` to uniformly format `HTTPException` and generic exceptions into JSON error responses [tools/server/exception_handler.py:7-27]().

Sources: [tools/server/api_utils.py:26-202](), [tools/server/model_utils.py:15-82](), [tools/server/inference.py:13-57](), [tools/server/exception_handler.py:7-27]()

---

## HTTP Endpoints (`tools/server/views.py`)

The server exposes REST endpoints defined in `tools/server/views.py`:

### Health and UI
- **`GET /ui`**: Serves the Awesome WebUI HTML interface if built [tools/server/views.py:61-73]().
- **`GET /v1/health`**, **`POST /v1/health`**: Returns service health status `{"status": "ok"}` [tools/server/views.py:75-84]().

### Defaults and VQGAN Processing
- **`GET /v1/tts/defaults`**: Returns sampling defaults configured in the active model engine [tools/server/views.py:86-91]().
- **`POST /v1/vqgan/encode`**: Encodes raw audio bytes into multi-codebook VQ tokens via `cached_vqgan_batch_encode` [tools/server/views.py:93-120]().
- **`POST /v1/vqgan/decode`**: Decodes multi-codebook VQ tokens back into audio byte streams via `batch_vqgan_decode` [tools/server/views.py:122-151]().

### Text-to-Speech Generation (`POST /v1/tts`)
Generates speech audio from text requests using `ServeTTSRequest` schemas [tools/server/views.py:153-206](). Supports both streaming (`StreamResponse` with `inference_async`) and non-streaming buffered audio responses [tools/server/views.py:174-200]().

```mermaid
graph TD
    ["ServeTTSRequest"] --> ["Validate max_text_length"]
    ["Validate max_text_length"] --> ["api_auth Check"]
    ["api_auth Check"] --> ["Access app.state.model_manager"]
    ["app.state.model_manager"] --> ["TTSInferenceEngine.inference"]
    ["TTSInferenceEngine.inference"] --> ["StreamCheck"]
    ["StreamCheck"] -- "streaming=true" --> ["StreamResponse (inference_async)"]
    ["StreamCheck"] -- "streaming=false" --> ["Buffer & sf.write"]
```

Sources: [tools/server/views.py:61-206](), [fish_speech/utils/schema.py:76-119]()

---

## Request and Response Schemas (`fish_speech/utils/schema.py`)

Data payloads exchanged with the API server adhere to Pydantic models defined in `fish_speech/utils/schema.py`:

- **`ServeTTSRequest`**: Configures text generation parameters (`text`, `chunk_length`, `single_chunk`, `format`, `latency`, `references`, `seed`, `temperature`, `top_p`, `top_k`, `epsilon_cutoff`, etc.) [fish_speech/utils/schema.py:76-119]().
- **`ServeReferenceAudio`**: Encapsulates reference audio bytes, transcript text, and target speaker ID, with automatic Base64 decoding support [fish_speech/utils/schema.py:48-74]().
- **`ServeVQGANEncodeRequest` / `ServeVQGANDecodeRequest`**: Payloads for batch audio encoding and token decoding [fish_speech/utils/schema.py:30-46]().

Sources: [fish_speech/utils/schema.py:1-119]()

---

## Authentication, Content Negotiation, and Deployment

### Bearer Token Authentication & CORS
- **Authentication**: Optional token verification via `--api-key` checks the `Authorization: Bearer <token>` header in `API` middleware [tools/api_server.py:39-51]().
- **CORS**: Enabled globally using `CORSConfig()` [tools/api_server.py:76]().

### Content Negotiation
The server uses `MsgPackRequest` and `format_response` to negotiate payloads between `application/json` and `application/msgpack` based on request headers (`Accept`) and query parameters (`format`) [tools/server/api_utils.py:82-105](), [tools/server/api_utils.py:167-202]().

### Worker Architecture & Startup
Uvicorn runs workers using the `spawn` multiprocessing start method, ensuring isolated memory spaces across worker processes [tools/api_server.py:129-150]().

Sources: [tools/api_server.py:39-150](), [tools/server/api_utils.py:82-202]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_FLAGS.txt](API_FLAGS.txt)
- [fish_speech/content_sequence.py](fish_speech/content_sequence.py)
- [fish_speech/conversation.py](fish_speech/conversation.py)
- [fish_speech/inference_engine/reference_loader.py](fish_speech/inference_engine/reference_loader.py)
- [fish_speech/models/dac/inference.py](fish_speech/models/dac/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [fish_speech/tokenizer.py](fish_speech/tokenizer.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_visualization.py](tests/test_visualization.py)
- [tools/api_client.py](tools/api_client.py)

</details>



This page documents the command line tools and client utilities provided in the Fish Speech repository, including `tools/api_client.py`, batch testing scripts (`tools/tts_sample.py`, `tools/drama3_ref_test.py`), server flag presets (`API_FLAGS.txt`), and the interactive `inference.ipynb` workflow. These tools enable programmatic access, batch evaluation, and reference-based testing without requiring a web UI.

---

## 1. HTTP API Client (`tools/api_client.py`)

The `tools/api_client.py` script serves as the reference command-line client for interacting with a running Fish Speech API server (`tools/api_server.py`). It constructs typed requests, transmits payloads using `ormsgpack`, handles streaming or bulk audio responses, and optionally plays back synthesized output.

### Command-Line Arguments and Flags

The argument parser defines options for endpoint routing, text input, reference audio management, sampling parameters, and streaming control [tools/api_client.py:31-158]():

| Argument | Flag | Default | Description |
|---|---|---|---|
| `--url` | `-u` | `http://127.0.0.1:8080/v1/tts` | Target TTS server endpoint URL [tools/api_client.py:32-37]() |
| `--text` | `-t` | Required | Input text string to be synthesized [tools/api_client.py:38-40]() |
| `--reference_id` | `-id` | `None` | Pre-loaded reference voice directory name in `references/` [tools/api_client.py:41-47]() |
| `--reference_audio` | `-ra` | `None` | Path(s) to reference audio files for custom cloning [tools/api_client.py:48-55]() |
| `--reference_text` | `-rt` | `None` | Transcript text corresponding to `--reference_audio` [tools/api_client.py:56-63]() |
| `--reference_speaker` | `-rs` | `None` | Integer speaker ID (`0-15`) mapped to reference items [tools/api_client.py:64-72]() |
| `--output` | `-o` | `generated_audio` | Target path for saved audio output files [tools/api_client.py:73-79]() |
| `--play` | `--no-play` | `True` | Automatically play received audio via `pydub`/`pyaudio` [tools/api_client.py:80-85]() |
| `--format` | - | `wav` | Audio container format (`wav`, `pcm`, `mp3`, `opus`) [tools/api_client.py:86-88]() |
| `--max_new_tokens` | - | `None` | Maximum generation tokens per chunk (server default or model cap) [tools/api_client.py:97-104]() |
| `--single_chunk` | - | `False` | Drama 3 flag: generate full sequence in one pass [tools/api_client.py:106-109]() |
| `--streaming` | - | `False` | Enable chunked streaming responses from the server [tools/api_client.py:131-133]() |
| `--seed` | - | `None` | Random seed for generation (deterministic when set) [tools/api_client.py:146-150]() |

### Data Flow and Request Serialization

When executed, `tools/api_client.py` reads reference assets, packages them into `ServeReferenceAudio` schemas, and embeds them within a `ServeTTSRequest` payload [tools/api_client.py:161-199]().

Title: Client to Server Request Data Flow
```mermaid
graph TD
    CLI["tools/api_client.py"] --> Build["Build ServeTTSRequest & ServeReferenceAudio schemas"]
    Build --> MsgPack["Serialize payload via ormsgpack"]
    MsgPack --> HTTP["POST Request to /v1/tts"]
    HTTP --> Server["tools/api_server.py"]
    Server --> Engine["TTSInferenceEngine"]
    Engine --> Stream["Stream Audio Chunks / File Response"]
    Stream --> ClientPlay["Play Audio (pydub) / Save to Disk (-o)"]
```

Sources: [tools/api_client.py:16-199]()

---

## 2. Server Configuration Profiles (`API_FLAGS.txt`)

The `API_FLAGS.txt` file documents standard command-line launch flag combinations for hosting different model backends (`S2-Pro` and `Drama 3`) via `tools/api_server.py`.

### S2-Pro vs. Drama 3 Execution Flags

- **S2-Pro Profile**: Loads the standard LLaMA semantic model and DAC decoder checkpoint [API_FLAGS.txt:1-5]():
  ```bash
  python tools/api_server.py \
    --listen 0.0.0.0:8080 \
    --llama-checkpoint-path "checkpoints/s2-pro" \
    --decoder-checkpoint-path "checkpoints/s2-pro/codec.pth" \
    --decoder-config-name modded_dac_vq
  ```
- **Drama 3 Profile (CUDA-only)**: Utilizes the FishOmni architecture with FP8 expert sharding and CUDA graph decoding [API_FLAGS.txt:7-16]():
  - On modern architectures (SM89+ such as L40, H100, H20): experts remain in FP8 with CUDA-graph acceleration on a single GPU.
  - On legacy GPUs (V100, A100): experts are dequantized and distributed across multiple CUDA devices (`--device cuda:0,cuda:1,cuda:2,cuda:3`).
  - Controlled via environment variables `FISH_DRAMA3_FP8_EXPERTS` (`0`/`1`) and `FISH_DRAMA3_CUDA_GRAPH` (`0`/`1`).

Sources: [API_FLAGS.txt:1-16]()

---

## 3. Sample and Evaluation Tools (`tools/tts_sample.py`, `tools/drama3_ref_test.py`)

In addition to the main API client, the codebase includes specialized verification and testing scripts under `tools/`.

- **`tools/tts_sample.py`**: Automates multi-sample generation runs against local checkpoints or server endpoints, verifying text normalization, prosody tag parsing, and audio integrity.
- **`tools/drama3_ref_test.py`**: Targets Drama 3 reference audio integration tests, validating zero-shot voice cloning fidelity, prompt alignment, and chunked sequence generation across different reference lengths.

Sources: [tools/api_client.py:1-29](), [API_FLAGS.txt:1-16]()

---

## 4. Jupyter Notebook Workflow (`inference.ipynb`)

The `inference.ipynb` notebook provides an interactive tutorial workflow for environment setup, checkpoint downloads, API server spawning, and manual step-by-step pipeline execution.

### Notebook Workflow Stages

1. **Environment Initialization**: Sets UTF-8 encoding locales for Windows (`chcp 65001`) and Linux (`locale.setlocale`) [inference.ipynb:14-46]().
2. **Checkpoint Acquisition**: Downloads `fishaudio/s2-pro` from Hugging Face into `checkpoints/s2-pro/` [inference.ipynb:51-65]().
3. **API Server Launch**: Spawns `tools/api_server.py` on port `8080` with optional `--compile` kernel fusion [inference.ipynb:71-92]().
4. **Granular Pipeline Execution**: Demonstrates direct invocation of backend inference modules [inference.ipynb:97-192]().

Title: Notebook Workflow to Code Execution Mapping
```mermaid
graph TD
    Notebook["inference.ipynb Workflow"] --> Step1["1. VQ Extraction: fish_speech/models/dac/inference.py"]
    Notebook --> Step2["2. Semantic Generation: fish_speech/models/text2semantic/inference.py"]
    Notebook --> Step3["3. Audio Reconstruction: fish_speech/models/dac/inference.py"]
    
    Step1 -->|Outputs| FakeNPY["fake.npy"]
    FakeNPY --> Step2
    Step2 -->|Outputs| CodesN["codes_N.npy"]
    CodesN --> Step3
    Step3 -->|Outputs| FinalWav["fake.wav (IPython Audio Display)"]
```

Sources: [inference.ipynb:3-192]()

---

## 5. Granular CLI Inference Pipeline

For offline batch processing without a running HTTP server, the underlying model scripts in `fish_speech/models/` can be invoked directly from the command line.

### Stage 1: Reference VQ Token Extraction
Encodes reference audio into discrete Vector Quantized codes:
```bash
python fish_speech/models/dac/inference.py \
    -i "test.wav" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```
*Output*: `fake.npy` [inference.ipynb:104-131]()

### Stage 2: Text-to-Semantic Token Generation
Generates semantic tokens conditioned on prompt text and VQ tokens:
```bash
python fish_speech/models/text2semantic/inference.py \
    --text "hello world" \
    --prompt-text "Reference transcript" \
    --prompt-tokens "fake.npy" \
    --checkpoint-path "checkpoints/s2-pro" \
    --num-samples 2
```
*Output*: `codes_0.npy`, `codes_1.npy` [inference.ipynb:137-165]()

### Stage 3: Codec Audio Reconstruction
Decodes semantic tokens back into audible waveform audio:
```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```
*Output*: `fake.wav` [inference.ipynb:171-192]()

Sources: [fish_speech/models/dac/inference.py:50-125](), [inference.ipynb:97-192]()

---

# Page: Awesome WebUI

# Awesome WebUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome_webui/README.md](awesome_webui/README.md)
- [awesome_webui/package.json](awesome_webui/package.json)
- [awesome_webui/src/App.tsx](awesome_webui/src/App.tsx)
- [awesome_webui/src/components/ui/button.tsx](awesome_webui/src/components/ui/button.tsx)
- [awesome_webui/src/lib/utils.ts](awesome_webui/src/lib/utils.ts)
- [awesome_webui/vite.config.ts](awesome_webui/vite.config.ts)

</details>



The **Awesome WebUI** is a modern, high-performance frontend for Fish Speech located in `awesome_webui/`. Built with React, TypeScript, and Vite, it provides a responsive interface supporting advanced text-to-speech features like multi-speaker reference management, real-time streaming playback via `MediaSource`, and fine-grained control over generation sampling parameters.

---

## 1. Tech Stack, Project Structure, and Build Workflow

The project leverages a modern frontend toolchain configured for optimal production bundling and development ergonomics:

- **Framework**: React 19 (`react`, `react-dom`) [awesome_webui/package.json:26-27]()
- **UI Primitives**: Radix UI headless components (`@radix-ui/react-*`) [awesome_webui/package.json:13-21]()
- **Styling**: Tailwind CSS v4 (`tailwindcss`, `@tailwindcss/vite`) [awesome_webui/package.json:22-29]()
- **Icons**: Lucide React (`lucide-react`) [awesome_webui/package.json:25]()
- **Bundler**: Vite (`vite`, `@vitejs/plugin-react-swc`) [awesome_webui/package.json:36-43]()

### Build Configuration and Asset Inlining

The build configuration in `awesome_webui/vite.config.ts` defines path aliases (`@` mapping to `./src`), dev-server proxies redirecting `/v1`, `/v2`, and `/health` requests to the local API server (`http://localhost:8888`), and a custom Vite plugin named `inlineEntryAssets()` [awesome_webui/vite.config.ts:7-85, 91-112](). 

The `inlineEntryAssets` plugin ensures that all JavaScript chunks, CSS stylesheets, and module preload links generated during `npm run build` are bundled directly into a single standalone `index.html` file, simplifying deployment alongside the backend API server.

```mermaid
graph TB
    subgraph BuildPipeline["Vite Build Pipeline (vite.config.ts)"]
        ViteBuild["vite build<br/>Builds JS/CSS assets"]
        CustomPlugin["inlineEntryAssets()<br/>Custom Vite Plugin"]
        IndexHtml["dist/index.html<br/>Standalone Single File"]
    end
    
    subgraph DevServer["Development Server"]
        ViteDev["vite dev<br/>HMR Enabled"]
        ProxyRouter["proxy<br/>/v1 -> http://localhost:8888"]
    end

    ViteBuild --> CustomPlugin
    CustomPlugin --> IndexHtml
    ViteDev --> ProxyRouter
```

**Sources:** [awesome_webui/vite.config.ts:7-113](), [awesome_webui/package.json:6-11]()

---

## 2. Core Application State and UI Primitives (`App.tsx`)

The main application logic and state management reside in `awesome_webui/src/App.tsx`. It handles user text input, speaker reference audio groupings, sampling configurations, and streaming playback status.

### State Types and Data Structures

The application defines rigid TypeScript types for controls, server default fallback values, and reference speaker groups:

- `ControlsState`: Holds active sampling overrides like `chunkLength`, `maxNewTokens`, `temperature`, `topP`, `repetitionPenalty`, `normalize`, `format`, and `latency` [awesome_webui/src/App.tsx:54-63]().
- `ServerDefaults`: Represents configuration defaults fetched from `GET /v1/tts/defaults` [awesome_webui/src/App.tsx:72-80]().
- `ReferenceItem` & `SpeakerGroup`: Manage voice-cloning reference audio buffers (`ArrayBuffer`) and associated transcripts per speaker ID (up to `MAX_SPEAKERS = 16`) [awesome_webui/src/App.tsx:101-124]().

### UI Primitives and Styling Utilities

Reusable UI components are built on top of Radix UI primitives and styled via Tailwind CSS. For instance, the `Button` component uses `class-variance-authority` (`cva`) to handle variant and size styling matrices [awesome_webui/src/components/ui/button.tsx:8-31](). Class names are merged dynamically using the `cn` utility function which combines `clsx` and `tailwind-merge` [awesome_webui/src/lib/utils.ts:4-6]().

**Sources:** [awesome_webui/src/App.tsx:54-136](), [awesome_webui/src/components/ui/button.tsx:8-44](), [awesome_webui/src/lib/utils.ts:4-6]()

---

## 3. Request Construction and Data Flow

When a user initiates speech generation, the application packages the text input, speaker references, and active control parameters into a payload suitable for the `/v1/tts` endpoint. 

### Payload Construction Functions

- `arrayBufferToBase64`: Encodes raw binary audio buffers into Base64 strings for JSON transport [awesome_webui/src/App.tsx:149-156]().
- `buildReferencesPayload`: Iterates through `SpeakerGroup` items to construct the reference list with designated speaker indices [awesome_webui/src/App.tsx:167-181]().
- `buildRequestPayload`: Combines text, format options, normalization flags, binary reference audio, and customized sampling parameters into the final request object [awesome_webui/src/App.tsx:207-221]().

**Code Entity Mapping: UI Input to API Request**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language & UI State"]
        TextInput["inputText<br/>Prompt & Tags"]
        SpeakerGroups["speakerGroups<br/>SpeakerGroup[]"]
        Controls["controls<br/>ControlsState"]
    end
    
    subgraph CodeEntitySpace["Payload Builders (App.tsx)"]
        BuildRefs["buildReferencesPayload()<br/>Maps Speaker Groups"]
        Base64Enc["arrayBufferToBase64()<br/>Base64 Encoding"]
        BuildReq["buildRequestPayload()<br/>ServeTTSRequest Schema"]
    end
    
    subgraph APIServer["API Server Target"]
        TTSEndpoint["/v1/tts<br/>Inference Pipeline"]
    end

    TextInput --> BuildReq
    SpeakerGroups --> BuildRefs
    BuildRefs --> Base64Enc
    Base64Enc --> BuildReq
    Controls --> BuildReq
    BuildReq -- "JSON Payload" --> TTSEndpoint
```

**Sources:** [awesome_webui/src/App.tsx:149-181](), [awesome_webui/src/App.tsx:207-221]()

---

## 4. Bundling and Serving at `/ui`

The Awesome WebUI is integrated directly into the Python API server. During the backend build or packaging phase, the compiled static output from `awesome_webui/` (the standalone `index.html`) is served under the `/ui` route by the FastAPI/HTTP server router (`tools/server/views.py` or equivalent API route definitions).

### Workflow for Development and Production

1. **Development Mode**:
   Run the Vite development server locally while proxying API requests to the Python backend [awesome_webui/package.json:6-11](), [awesome_webui/vite.config.ts:106-112]():
   ```bash
   cd awesome_webui
   npm install
   npm run dev
   ```

2. **Production Build**:
   Compile the TypeScript and React code into the single-file bundle:
   ```bash
   npm run build
   ```
   The API server then mounts and serves this file at the `/ui` endpoint, providing an integrated user interface without requiring a separate frontend hosting container.

**Sources:** [awesome_webui/package.json:6-11](), [awesome_webui/vite.config.ts:7-85](), [awesome_webui/vite.config.ts:106-112]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page outlines the developer workflow, contribution standards, testing suites, CI/CD pipelines, and documentation infrastructure for Fish Speech. 

For deep dives into specific areas, refer to the following child pages:
- **[Testing](#6.1)**: Comprehensive breakdown of the test suite (`tests/`), covering active KV attention, Drama 3 chunking, FishOmni backbone and generation, server testing, and visualization scripts.
- **[CI/CD and GitHub Workflows](#6.2)**: Documentation of automated pipelines under `.github/workflows` (such as `build-docker-image.yml`, `docs.yml`, and `stale.yml`), alongside issue and PR templates.
- **[Documentation Site and Translations](#6.3)**: Guide to the MkDocs Material setup, internationalization plugin, per-language doc trees, and translated README workflows.
- **[Development Tools and Utilities](#6.4)**: Details on pre-commit hooks, type-checking configurations (`pyrightconfig.json`), project root markers, and utility modules in `fish_speech/utils/`.

---

## Development Workflow Overview

Fish Speech uses modern tooling to ensure code quality, type safety, and reproducible builds. Developers rely on pre-commit hooks to automate formatting and linting prior to committing code.

### Code Quality and Automation

The project enforces strict code style standards using `isort` and `black` configured via `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-25]().

```mermaid
graph TD
    subgraph "Local_Development"
        dev_code["Developer Code"] --> pc_run["pre-commit run"]
        pc_run --> isort_hook["isort --profile=black"]
        isort_hook --> black_hook["black formatter"]
        black_hook --> check_hooks["YAML/JSON/End-of-file Validators"]
        check_hooks --> size_hook["check-added-large-files (5MB limit)"]
    end

    subgraph "Codebase_Standards"
        isort_hook -.-> isort_cfg[".pre-commit-config.yaml:5-9"]
        black_hook -.-> black_cfg[".pre-commit-config.yaml:11-15"]
        size_hook -.-> size_cfg[".pre-commit-config.yaml:24-25"]
    end

    size_hook --> commit_success["Git Commit Success"]
```

Sources: [.pre-commit-config.yaml:1-25]()

For details on configuration markers and auxiliary utilities, see [Development Tools and Utilities](#6.4).

---

## Testing

The test suite validates individual model components, generation logic, and server integrations. 

For details on running the test suite and specific test modules, see [Testing](#6.1).

---

## CI/CD and GitHub Workflows

Automated pipelines handle multi-backend Docker image builds, documentation deployments, and issue hygiene. 

For details on workflow definitions and pull request templates, see [CI/CD and GitHub Workflows](#6.2).

---

## Documentation Site and Translations

The documentation is built with MkDocs Material and supports multi-language trees to serve a global community.

For details on localization workflows and site configuration, see [Documentation Site and Translations](#6.3).

Sources: [.pre-commit-config.yaml:1-25](), [.github/pull_request_template.md:1-7]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_FLAGS.txt](API_FLAGS.txt)
- [fish_speech/content_sequence.py](fish_speech/content_sequence.py)
- [fish_speech/conversation.py](fish_speech/conversation.py)
- [fish_speech/models/dac/inference.py](fish_speech/models/dac/inference.py)
- [fish_speech/tokenizer.py](fish_speech/tokenizer.py)
- [tests/test_active_kv_attention.py](tests/test_active_kv_attention.py)
- [tests/test_fish_omni_generate.py](tests/test_fish_omni_generate.py)
- [tests/test_server_drama3.py](tests/test_server_drama3.py)
- [tests/test_visualization.py](tests/test_visualization.py)
- [tools/drama3_ref_test.py](tools/drama3_ref_test.py)

</details>



## Purpose and Scope

This page documents the test suite located in the `tests/` directory of the Fish Speech codebase. The suite validates core subsystems including attention KV-caching optimizations, the Drama 3 / FishOmni generation pipeline, inference server request handling, and sequence visualization utilities. It acts as a reference for developers running, extending, or debugging automated tests.

Sources: `tests/test_active_kv_attention.py`, `tests/test_fish_omni_generate.py`, `tests/test_server_drama3.py`, `tests/test_visualization.py`

---

## Running the Test Suite

Tests are executed using `pytest` within the project's configured environment. To run the full test suite or specific modules, use the following commands:

```bash
# Run all tests
pytest

# Run specific test modules
pytest tests/test_active_kv_attention.py
pytest tests/test_fish_omni_generate.py
pytest tests/test_server_drama3.py
pytest tests/test_visualization.py
```

Sources: `tests/test_active_kv_attention.py`, `tests/test_fish_omni_generate.py`, `tests/test_server_drama3.py`, `tests/test_visualization.py`

---

## Test Suite Architecture & Coverage

The test suite exercises several discrete layers of the repository, ranging from low-level tensor operations in transformer blocks to high-level HTTP server payload validation.

```mermaid
graph TD
    subgraph "Test Modules"
        A["test_active_kv_attention.py"]
        B["test_fish_omni_generate.py"]
        C["test_server_drama3.py"]
        D["test_visualization.py"]
    end

    subgraph "Code Entities"
        E["Attention / KVCache"]
        F["FishOmniModel / build_drama3_prompt"]
        G["TTSInferenceEngine / ServeTTSRequest"]
        H["ContentSequence / Conversation"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping test modules to core codebase entities.*

Sources: `tests/test_active_kv_attention.py`, `tests/test_fish_omni_generate.py`, `tests/test_server_drama3.py`, `tests/test_visualization.py`

---

## Deep Dive: Core Test Modules

### 1. Active KV Attention and Caching (`tests/test_active_kv_attention.py`)
This module validates memory-efficient attention operations and key-value cache progression in the transformer layers.
* **`ActiveKVAttentionTest`**: Asserts that `Attention` layers pass only active key-value prefixes to PyTorch's scaled dot product attention (`F.scaled_dot_product_attention`), verifying output parity against masked full-cache baselines [tests/test_active_kv_attention.py:90-148].
* **`ActiveKVProgressionTest`**: Exercises `NaiveTransformer.forward_generate()` to enforce boundary constraints on `kv_len` and `input_pos` parameters, ensuring runtime safety during incremental decoding [tests/test_active_kv_attention.py:164-200].

```mermaid
graph TD
    NLP["Active Prefix Validation"] --> Code1["Attention.__call__"]
    Code1 --> Code2["KVCache"]
    Code2 --> Code3["F.scaled_dot_product_attention"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Attention execution path under test.*

Sources: `tests/test_active_kv_attention.py`

---

### 2. FishOmni Generation and Prompt Construction (`tests/test_fish_omni_generate.py`)
This module tests prompt formatting, multimodal token layout, and decoding logic for the Drama 3 / FishOmni architecture.
* **`Drama3PromptTest`**: Verifies `build_drama3_prompt()` correctly formats system/user/assistant turns, handles reference audio codes, and enforces speaker index constraints (`<|speaker:0|>` through `<|speaker:15|>`) [tests/test_fish_omni_generate.py:138-198].
* **Sampling Tests**: Validates top-k/top-p filtering, repetition-aware sampling (`RAS`), and fallback handling for audio codebooks [tests/test_fish_omni_generate.py:33-44].

Sources: `tests/test_fish_omni_generate.py`

---

### 3. Server and Sampling (`tests/test_server_drama3.py`)
This module checks HTTP server request parsing, inference engine initialization, and parameter resolution.
* **`SamplingDefaultsTest`**: Tests `TTSInferenceEngine.resolve_sampling()` against `ServeTTSRequest` objects, confirming default fallback parameters for both `"s2"` and `"drama3"` model families [tests/test_server_drama3.py:59-152].
* **`ReferenceSpeakerTest`**: Validates voice cloning reference audio parsing, sidecar transcript handling, and speaker-tag inheritance [tests/test_server_drama3.py:153-170].

Sources: `tests/test_server_drama3.py`

---

### 4. Tokenization and Visualization (`tests/test_visualization.py`)
This module tests textual representation and color-coded debugging visualization for multimodal sequences.
* **`FakeTokenizer`**: Implements mock vocabulary bindings for semantic begin/end IDs and audio padding tokens [tests/test_visualization.py:8-22].
* **Visualization Tests**: Verifies `ContentSequence.visualize()` and `Conversation.visualize()` correctly render plain text, merge semantic/audio tokens when requested, and forward options without raising exceptions [tests/test_visualization.py:36-95].

Sources: `tests/test_visualization.py`

---

# Page: CI/CD and GitHub Workflows

# CI/CD and GitHub Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-docker-image.yml](.github/workflows/build-docker-image.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [dockerfile.dev](dockerfile.dev)
- [docs/CNAME](docs/CNAME)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [pyrightconfig.json](pyrightconfig.json)

</details>



This page documents the automated pipelines, container configurations, and development infrastructure used by the Fish Speech project. The repository leverages GitHub Actions for continuous integration, automated multi-backend Docker image distribution, documentation deployment, static analysis configuration, and community management through structured issue templates and stale issue automation.

---

## 1. Workflow Architecture and Overview

The CI/CD infrastructure is coordinated through GitHub Actions workflow files located in `.github/workflows/`. These workflows automate container compilation, documentation publishing, and issue lifecycle tracking.

### Workflow to Code Entity Mapping

The following diagram bridges the high-level CI/CD pipeline concepts to their exact underlying configuration files and workflow targets within the repository structure.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NC_Docker["DockerMultiBackendBuilds"]
        NC_Docs["MkDocsDocumentationDeployment"]
        NC_Stale["IssueLifecycleAutomation"]
    end

    subgraph "CodeEntitySpace"
        CE_Build["build-docker-image.yml"]
        CE_Docs["docs.yml"]
        CE_Stale["stale.yml"]
        CE_DockerFile["docker/Dockerfile"]
        CE_DevFile["dockerfile.dev"]
        CE_MkDocs["mkdocs.yml"]
    end

    NC_Docker --> CE_Build
    NC_Build --> CE_DockerFile
    NC_Build --> CE_DevFile
    NC_Docs --> CE_Docs
    CE_Docs --> CE_MkDocs
    NC_Stale --> CE_Stale
```

**Sources:** [.github/workflows/build-docker-image.yml:1-71](), [.github/workflows/docs.yml:1-33](), [.github/workflows/stale.yml:1-25](), [dockerfile.dev:1-37]()

---

## 2. Docker Build Pipeline

The Docker build pipeline handles multi-backend image compilation (`cuda` and `cpu`) and targets the server application role [` .github/workflows/build-docker-image.yml:1-21`()].

### Build Matrix and Strategy
The workflow uses a GitHub Actions strategy matrix to build the server image across different hardware backends `[ .github/workflows/build-docker-image.yml:14-20 ]()`:
- **Target**: `server` [` .github/workflows/build-docker-image.yml:19 `]()
- **Backend**: `cuda`, `cpu` [` .github/workflows/build-docker-image.yml:20 `]()

### Implementation Details
- **Runner Instance**: Executes on `ubuntu-latest-16c64g` to ensure high memory and CPU allocation during compilation `[ .github/workflows/build-docker-image.yml:16 ]()`.
- **Versioning Logic**: Determines tag versions dynamically from Git references. Tags matching `v*` resolve to the release version, while pushes to `main` resolve to `nightly` `[ .github/workflows/build-docker-image.yml:27-35 ]()`.
- **Platform Targeting**: Configures multi-architecture compilation (`linux/amd64` and `linux/arm64`) for CPU builds, restricting CUDA builds to `linux/amd64` `[ .github/workflows/build-docker-image.yml:43-50 ]()`:.
- **Build Arguments & Optimization**: Passes `BACKEND` and `UV_EXTRA` (e.g., `cu126` for CUDA) to optimize Python dependencies via `uv` `[ .github/workflows/build-docker-image.yml:60-62 ]()`. It applies `zstd` compression (level 3) and registry-based caching (`type=registry`) `[ .github/workflows/build-docker-image.yml:68-70 ]()`.

### Docker Build and Registry Data Flow

```mermaid
sequenceDiagram
    participant GH as "GitHubRepository"
    participant WF as "build-docker-image.yml"
    participant BX as "DockerBuildx"
    participant DH as "DockerHub"

    GH->>WF: "TriggerPush(main or v*)"
    WF->>WF: "ResolveVersion(nightly|tag)"
    WF->>BX: "SetupBuildxAndLogin"
    BX->>BX: "BuildTarget(server, backend=cuda|cpu)"
    Note over BX: "BuildArgs: BACKEND, UV_EXTRA"
    BX->>DH: "PushImageTags(fishaudio/fish-speech)"
    WF->>DH: "UpdateReadmeDescription"
```

**Sources:** [.github/workflows/build-docker-image.yml:1-84]()

---

## 3. Documentation Deployment Pipeline

Project documentation is built and deployed automatically via `[ .github/workflows/docs.yml ]()` whenever changes occur in the documentation source tree or configuration `[ .github/workflows/docs.yml:1-9 ]()`.

### Deployment Pipeline Mechanics
- **Trigger Paths**: Monitors `docs/**` and `mkdocs.yml` `[ .github/workflows/docs.yml:4-8 ]()`.
- **Environment and Caching**: Installs Python 3.x, caches `mkdocs-material` dependencies weekly using a date-based cache key, and installs requirements from `docs/requirements.txt` `[ .github/workflows/docs.yml:22-32 ]()`.
- **Custom Domain & Styling**: Uses `docs/CNAME` to route traffic to `speech.fish.audio` `[ docs/CNAME:1-1 ]()` and applies `docs/stylesheets/extra.css` to set a grid layout max-width of `1440px` `[ docs/stylesheets/extra.css:1-3 ]()`.
- **Deployment Command**: Executes `mkdocs gh-deploy --force` to push generated static files to the repository's GitHub Pages branch `[ .github/workflows/docs.yml:33 ]()`.

**Sources:** [.github/workflows/docs.yml:1-33](), [docs/CNAME:1](), [docs/stylesheets/extra.css:1-3]()

---

## 4. Development Container Environment

The repository provides a development container specification in `dockerfile.dev` built on top of the base image `[ dockerfile.dev:1-4 ]()`.

### Development Tools and Utilities
The development image layers essential system packages and shell customizations over the base runtime:
- **Build Utilities**: Installs `build-essential`, `cmake`, `protobuf-compiler`, and `git` `[ dockerfile.dev:6-24 ]()`.
- **Audio Libraries**: Includes `libasound-dev`, `portaudio19-dev`, `libportaudio2`, `libportaudiocpp0`, and `ffmpeg` for local audio processing `[ dockerfile.dev:10, 20-23 ]()`.
- **Interactive Shell**: Configures `zsh` with `oh-my-zsh` as the default interactive shell environment `[ dockerfile.dev:32-37 ]()`.
- **Type Checking Configuration**: `pyrightconfig.json` defines exclusions for heavy data folders (`data`, `filelists`) during static analysis `[ pyrightconfig.json:1-6 ]()`.

**Sources:** [dockerfile.dev:1-37](), [pyrightconfig.json:1-6]()

---

## 5. Project Management and Issue Templates

Repository governance is managed through automated stale-issue handling and structured issue/PR templates.

### Automated Stale Issue Management
The `stale.yml` workflow runs daily at midnight (`0 0 * * *`) to flag and close inactive issues and pull requests `[ .github/workflows/stale.yml:1-4 ]()`:
- **Thresholds**: Issues and PRs receiving no interaction for 30 days are tagged with `stale` `[ .github/workflows/stale.yml:15, 20 ]()`.
- **Closure Rules**: Stale issues close after 14 additional inactive days; stale PRs close after 30 additional inactive days `[ .github/workflows/stale.yml:16, 21 ]()`.

### Structured Feedback and Contribution Templates
The repository enforces submission quality via YAML issue templates and markdown pull request guidelines:
- **Bug Reports (`bug_report.yml`)**: Mandates self-checks (documentation review, duplicate search, English language enforcement) and requires environment details like OS, Python version, PyTorch version, and CUDA version `[ .github/ISSUE_TEMPLATE/bug_report.yml:1-41 ]()`.
- **Feature Requests (`feature_request.yml`)**: Prompts contributors to describe their user challenge, propose a concrete solution, and indicate willingness to contribute `[ .github/ISSUE_TEMPLATE/feature_request.yml:1-60 ]()`.
- **Pull Request Template (`pull_request_template.md`)**: Requires PR classification (feature vs bug fix) and linkage to associated issues `[ .github/pull_request_template.md:1-8 ]()`.

**Sources:** [.github/workflows/stale.yml:1-25](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-63](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-64](), [.github/pull_request_template.md:1-7]()

---

# Page: Documentation Site and Translations

# Documentation Site and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/CNAME](docs/CNAME)
- [docs/README.ar.md](docs/README.ar.md)
- [docs/README.es.md](docs/README.es.md)
- [docs/README.ja.md](docs/README.ja.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.pt-BR.md](docs/README.pt-BR.md)
- [docs/README.zh.md](docs/README.zh.md)
- [docs/ar/index.md](docs/ar/index.md)
- [docs/ar/inference.md](docs/ar/inference.md)
- [docs/assets/logo.svg](docs/assets/logo.svg)
- [docs/es/index.md](docs/es/index.md)
- [docs/es/inference.md](docs/es/inference.md)
- [docs/ja/index.md](docs/ja/index.md)
- [docs/ja/inference.md](docs/ja/inference.md)
- [docs/ko/index.md](docs/ko/index.md)
- [docs/ko/inference.md](docs/ko/inference.md)
- [docs/pt/index.md](docs/pt/index.md)
- [docs/pt/inference.md](docs/pt/inference.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyrightconfig.json](pyrightconfig.json)

</details>



## Purpose and Scope

This page details the documentation site architecture and multilingual translation setup for Fish Speech, powered by MkDocs Material, the `mkdocs-static-i18n` plugin, and ReadTheDocs. It covers configuration files (`mkdocs.yml`, `.readthedocs.yaml`, `docs/requirements.txt`), custom assets (`CNAME`, stylesheets, logos), the per-language documentation directory trees (`en`, `zh`, `ja`, `ko`, `pt`, `es`, `ar`), translated README files, and the step-by-step process for contributing new language support.

Sources: [mkdocs.yml:1-150](), [docs/requirements.txt:1-3]()

---

## MkDocs Material Setup and Configuration

The documentation site is built using MkDocs with the `material` theme [mkdocs.yml:13-14](). The global configuration is defined in `mkdocs.yml`, which establishes site metadata, repository links, theme palette modes (auto/light/dark with primary black and Roboto Mono code fonts), and navigation structures.

### Internationalization and Search Plugins

Multilingual support is driven by the `i18n` plugin using a folder-based documentation structure (`docs_structure: folder`) [mkdocs.yml:74-75](). Search functionality is optimized across all localized scripts using a custom tokenization separator and multi-language index lists [mkdocs.yml:64-73]().

**Title: MkDocs Multilingual Routing and Search Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space"
        user_req["User Request<br/>(e.g., /ja/inference/)"]
        markdown_src["Markdown Files<br/>(docs/en/, docs/ja/, etc.)"]
    end

    subgraph "Code Entity Space"
        mkdocs_yml["mkdocs.yml<br/>(i18n & search plugins)"]
        i18n_plugin["mkdocs-static-i18n plugin<br/>(docs_structure: folder)"]
        search_plugin["search plugin<br/>(lang: [en, zh, ja, pt, es, ko, ar])"]
    end

    subgraph "Output Artifacts"
        static_site["Static HTML Site<br/>(site_url: https://speech.fish.audio)"]
    end

    user_req --> i18n_plugin
    markdown_src --> i18n_plugin
    mkdocs_yml --> i18n_plugin
    mkdocs_yml --> search_plugin
    i18n_plugin --> static_site
    search_plugin --> static_site
```

Sources: [mkdocs.yml:1-123]()

### Markdown Extensions and Styling

Advanced documentation features—such as code highlighting with line numbers, superfences, admonitions, details/collapsible blocks, attribute lists, and HTML-in-markdown parsing—are enabled via `markdown_extensions` [mkdocs.yml:124-138](). Custom CSS tweaks are injected through `extra_css` pointing to `stylesheets/extra.css` [mkdocs.yml:139-141]().

Sources: [mkdocs.yml:124-141]()

---

## Documentation Deployment and Environment

The documentation site is configured for automated builds on ReadTheDocs and standard static hosting platforms.

### Configuration Files

- **`.readthedocs.yaml`**: Defines the ReadTheDocs build environment, Python version, and dependency installation from `docs/requirements.txt`.
- **`docs/requirements.txt`**: Pins the required MkDocs dependencies, including `mkdocs-material`, `mkdocs-static-i18n`, and markdown extension plugins.
- **`docs/CNAME`**: Specifies the custom production domain (`speech.fish.audio`) [mkdocs.yml:3]().
- **`docs/assets/logo.svg`**: Serves as the site favicon and header logo [mkdocs.yml:15,28]().
- **`docs/stylesheets/extra.css`**: Provides custom style overrides for the MkDocs Material layout.

**Title: Documentation Build and Deployment Workflow**

```mermaid
graph LR
    subgraph "Repository Source"
        req_txt["docs/requirements.txt"]
        rt_yaml[".readthedocs.yaml"]
        docs_tree["docs/ (Markdown & Assets)"]
    end

    subgraph "Build Engine"
        rt_build["ReadTheDocs Environment"]
        mkdocs_build["mkdocs build"]
    end

    subgraph "Hosting & DNS"
        cname["docs/CNAME<br/>(speech.fish.audio)"]
        production["Production Static Site"]
    end

    rt_yaml --> rt_build
    req_txt --> rt_build
    docs_tree --> mkdocs_build
    rt_build --> mkdocs_build
    mkdocs_build --> cname
    cname --> production
```

Sources: [mkdocs.yml:3,15,28](), [docs/stylesheets/extra.css:1-3](), [docs/assets/logo.svg:1-10]()

---

## Per-Language Documentation Trees and Translated READMEs

Fish Speech maintains parallel documentation trees for each supported locale under the `docs/` directory. Each language folder contains localized versions of the core documentation pages (`index.md`, `install.md`, `inference.md`).

### Supported Language Locales

| Locale Code | Language Name | Documentation Directory | Navigation Key (`mkdocs.yml`) |
| :--- | :--- | :--- | :--- |
| `en` | English | `docs/en/` | `Introduction`, `Installation`, `Inference` [mkdocs.yml:58-60]() |
| `zh` | 简体中文 | `docs/zh/` | `介绍`, `安装`, `推理` [mkdocs.yml:84-87]() |
| `ja` | 日本語 | `docs/ja/` | `はじめに`, `インストール`, `推論` [mkdocs.yml:91-94]() |
| `pt` | Português (Brasil) | `docs/pt/` | `Introdução`, `Instalação`, `Inferência` [mkdocs.yml:98-101]() |
| `es` | Español | `docs/es/` | `Introducción`, `Instalación`, `Inferencia` [mkdocs.yml:105-108]() |
| `ko` | 한국어 | `docs/ko/` | `소개`, `설치`, `추론` [mkdocs.yml:112-115]() |
| `ar` | العربية | `docs/ar/` | `مقدمة`, `التثبيت`, `الاستنتاج` [mkdocs.yml:119-122]() |

Sources: [mkdocs.yml:57-123](), [docs/ja/index.md:1-20](), [docs/pt/index.md:1-20](), [docs/ko/index.md:1-20](), [docs/ar/index.md:1-20]()

### Translated README Files

In addition to the web documentation site, the repository root and `docs/` directory contain translated Markdown READMEs (`README.md`, `README.zh.md`, `README.ja.md`, `README.ko.md`, `README.pt-BR.md`, `README.ar.md`) that provide quick-start instructions, model specs (S2-Pro vs. Drama 3), benchmark summaries, and license notices across GitHub interfaces.

Sources: [docs/README.ja.md:1-60](), [docs/README.pt-BR.md:1-60](), [docs/README.zh.md:1-60](), [docs/README.ko.md:1-60](), [docs/README.ar.md:1-60]()

---

## Step-by-Step Guide: Adding a New Language

To contribute documentation support for a new language (e.g., French, `fr`), follow this workflow:

1. **Create the Documentation Tree**: Create a new directory under `docs/` named after the locale code (e.g., `docs/fr/`).
2. **Translate Core Pages**: Add translated markdown files inside the new directory (`index.md`, `install.md`, `inference.md`). Ensure relative image and link paths correctly resolve to shared assets (e.g., `../assets/totalability.png`).
3. **Update `mkdocs.yml`**:
   - Add the new locale block under `plugins -> i18n -> languages` [mkdocs.yml:76-123]().
   - Define localized navigation titles and set `build: true`.
   - Add the locale code to the `search` plugin language list so indexers tokenize the new script correctly [mkdocs.yml:64-73]().
4. **Add a Translated README (Optional)**: Create a corresponding `README.fr.md` and link it in the top navigation header of the root and localized README files.

**Title: Language Addition and Integration Workflow**

```mermaid
graph TD
    subgraph "File System"
        new_dir["docs/fr/<br/>(index.md, install.md, inference.md)"]
        new_readme["docs/README.fr.md"]
    end

    subgraph "Configuration"
        mkdocs_update["mkdocs.yml<br/>(Add locale: fr to i18n & search)"]
    end

    subgraph "Verification"
        local_serve["mkdocs serve<br/>(Local preview at localhost:8000)"]
    end

    new_dir --> mkdocs_update
    new_readme --> mkdocs_update
    mkdocs_update --> local_serve
```

Sources: [mkdocs.yml:64-123](), [docs/ja/index.md:1-10]()

---

# Page: Development Tools and Utilities

# Development Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/CNAME](docs/CNAME)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [fish_speech/utils/__init__.py](fish_speech/utils/__init__.py)
- [fish_speech/utils/context.py](fish_speech/utils/context.py)
- [fish_speech/utils/file.py](fish_speech/utils/file.py)
- [fish_speech/utils/utils.py](fish_speech/utils/utils.py)
- [pyrightconfig.json](pyrightconfig.json)

</details>



## Purpose and Scope

This document details the development tools, quality control systems, static analysis configurations, project root markers, and helper utilities used across the Fish Speech codebase. These components ensure code formatting consistency, correct type checking boundaries, and robust file and environment handling during development and execution.

Sources: [.pre-commit-config.yaml:1-25](), [pyrightconfig.json:1-6](), [fish_speech/utils/file.py:1-71](), [fish_speech/utils/utils.py:1-23](), [fish_speech/utils/context.py:1-13]()

---

## Pre-commit Hooks Configuration

The project utilizes `pre-commit` to automatically run code quality checks and formatting corrections prior to completing any git commit. The configuration is defined in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-25]().

### Configured Hooks and Parameters

- **`isort`**: Manages and sorts Python import statements using the `black` profile compatibility setting [.pre-commit-config.yaml:5-9]().
- **`black`**: Enforces strict code formatting style rules [.pre-commit-config.yaml:11-14]().
- **`end-of-file-fixer`**: Ensures all files terminate with a newline character [.pre-commit-config.yaml:16-19]().
- **`check-yaml` / `check-json`**: Validates syntactic correctness of YAML and JSON configuration files [.pre-commit-config.yaml:20-21]().
- **`mixed-line-ending`**: Normalizes line endings to Unix LF format (`--fix=lf`) [.pre-commit-config.yaml:22-23]().
- **`check-added-large-files`**: Prevents accidental commits of large binary weights or datasets exceeding the 5000 KB threshold (`--maxkb=5000`) [.pre-commit-config.yaml:24-25]().

### Pre-commit Execution Workflow

```mermaid
graph TD
    subgraph "Git Workflow"
        A["DeveloperCLI"] --> B["git commit"]
    end

    subgraph "Pre-commit Framework [.pre-commit-config.yaml:4-25]"
        B --> C["isort: Sort Imports [.pre-commit-config.yaml:8]"]
        B --> D["black: Format Code [.pre-commit-config.yaml:14]"]
        B --> E["end-of-file-fixer [.pre-commit-config.yaml:19]"]
        B --> F["check-yaml / check-json [.pre-commit-config.yaml:20-21]"]
        B --> G["mixed-line-ending --fix=lf [.pre-commit-config.yaml:22-23]"]
        B --> H["check-added-large-files --maxkb=5000 [.pre-commit-config.yaml:24-25]"]
    end

    C --> I{"Validation Check"}
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I

    I -->|Passed| J["Commit Successful"]
    I -->|Failed| K["Block Commit & Auto-format/Report"]
```

Sources: [.pre-commit-config.yaml:1-25]()

---

## Static Analysis and Project Markers

### Pyright Configuration (`pyrightconfig.json`)
Type checking in the workspace is governed by `pyrightconfig.json`, which excludes large dataset directories and filelist caches from static analysis scope to optimize type-checking performance [pyrightconfig.json:1-6](). Excluded directories include `data` and `filelists` [pyrightconfig.json:3-4]().

### Project Root Marker (`.project-root`)
The repository includes a `.project-root` marker file in the workspace root. This empty marker file allows workspace discovery utilities and path resolution logic to reliably locate the root directory of the `fish-speech` repository regardless of the current working directory from which scripts or servers are launched.

Sources: [pyrightconfig.json:1-6]()

---

## Utility Helpers (`fish_speech/utils/`)

The `fish_speech/utils/` package provides common file manipulation, hardware context management, and reproducibility primitives.

### File Operations (`file.py`)
The `fish_speech/utils/file.py` module defines constants and helper functions for handling audio/video files and reference texts:
- **Extensions**: Defines `AUDIO_EXTENSIONS` (`.mp3`, `.wav`, `.flac`, `.ogg`, etc.) [fish_speech/utils/file.py:6-17]() and `VIDEO_EXTENSIONS` (`.mp4`, `.avi`) [fish_speech/utils/file.py:19-22]().
- **`audio_to_bytes(file_path)`**: Safely reads audio files from disk into binary payloads [fish_speech/utils/file.py:25-30]().
- **`read_ref_text(ref_text)`**: Inspects whether `ref_text` points to an existing file path, reading its text content if true or returning the string directly if false [fish_speech/utils/file.py:33-38]().
- **`list_files(path, extensions, recursive, sort)`**: Scans directories using glob patterns, supporting natural sorting via `natsorted` [fish_speech/utils/file.py:41-71]().

### Hardware Context (`context.py`)
The `fish_speech/utils/context.py` module handles device-specific autocasting behavior:
- **`autocast_exclude_mps(device_type, dtype)`**: Returns a `nullcontext` if Apple Silicon MPS (`torch.backends.mps`) is active, or standard `torch.autocast` otherwise [fish_speech/utils/context.py:6-13]().

### Randomness and Reproducibility (`utils.py`)
The `fish_speech/utils/utils.py` module provides seed initialization:
- **`set_seed(seed: int)`**: Clamps and sets random seeds across `random`, `numpy`, `torch`, and CUDA engines while configuring cuDNN for determinism (`torch.backends.cudnn.deterministic = True`) [fish_speech/utils/utils.py:7-23]().

### Package Exports (`__init__.py`)
The package entry point `fish_speech/utils/__init__.py` exposes core utility functions for external module consumption:
- Exports `autocast_exclude_mps` and `set_seed` [fish_speech/utils/__init__.py:1-7]().

### Utility Architecture

```mermaid
graph TD
    subgraph "fish_speech/utils/"
        A["file.py: list_files()"] --> B["natsorted(files)"]
        C["file.py: read_ref_text()"] --> D["Path.open()"]
        E["context.py: autocast_exclude_mps()"] --> F["torch.backends.mps.is_available()"]
        G["utils.py: set_seed()"] --> H["torch.manual_seed()"]
        I["__init__.py"] --> E
        I --> G
    end
```

Sources: [fish_speech/utils/file.py:1-71](), [fish_speech/utils/context.py:1-13](), [fish_speech/utils/utils.py:1-23](), [fish_speech/utils/__init__.py:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/en/inference.md](docs/en/inference.md)
- [docs/zh/inference.md](docs/zh/inference.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/fish_omni/generate.py](fish_speech/models/text2semantic/fish_omni/generate.py)
- [fish_speech/models/text2semantic/fish_omni/tower.py](fish_speech/models/text2semantic/fish_omni/tower.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [fish_speech/utils/schema.py](fish_speech/utils/schema.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, architectural components, data structures, and evaluation metrics used throughout the Fish Speech project. It provides precise technical definitions alongside code pointers for onboarding and architectural reference.

---

## 1. Models and Architectures

### Drama 3
The new-generation flagship speech model (`35B-A3B`) featuring multi-turn director revision, fine-grained audio infilling, scene-style multi-speaker production, and stable long-dialogue generation `[README.md:75-98]()`. It operates via a single-pass `FishOmniModel` architecture `[fish_speech/models/text2semantic/inference.py:44-46]()`.

### S2-Pro
The previous-generation flagship 4B parameter speech model that uses a decoupled Dual-AR architecture for faster inference `[README.md:78-80]()`, `[README.md:120-121]()`.

### 35B-A3B
The parameter configuration of Drama 3, indicating a total parameter count of approximately 35 billion with 3 billion active parameters per token via Mixture of Experts (MoE) routing `[README.md:77]()`.

### FishOmniModel
The core neural model container for Drama 3, handling multimodal inputs, Mixture of Experts (MoE) towers, and unified sequence generation `[fish_speech/models/text2semantic/inference.py:44-46]()`.

### DualARTransformer
The transformer architecture used by S2-Pro, comprising a "Slow" autoregressive layer for semantic token prediction and a "Fast" autoregressive layer for acoustic detail refinement `[fish_speech/models/text2semantic/llama.py:82-88]`, `[fish_speech/models/text2semantic/llama.py:149-160]()`.

### Slow / Fast AR
* **Slow AR**: Operates along the time axis to predict primary semantic tokens (the first RVQ layer) `[fish_speech/models/text2semantic/llama.py:115-116]()`.
* **Fast AR**: Generates remaining residual codebooks conditioned on the semantic tokens to rebuild high-resolution acoustics `[fish_speech/models/text2semantic/llama.py:156-168]()`.

### DAC (Descript Audio Codec) & modded_dac
The high-fidelity audio codec and its modified variant (`modded_dac_vq`) tailored for residual vector quantization and autoregressive token alignment `[pyproject.toml:39]`, `[fish_speech/models/dac/modded_dac.py:10-15]()`.

### RVQ (Residual Vector Quantization)
A quantization method where an audio signal is decomposed into multiple hierarchical codebooks, where each subsequent codebook quantizes the residual error of the preceding layers `[fish_speech/models/text2semantic/llama.py:44-49]()`.

### MoE / FP8 Experts
Mixture of Experts layers inside Drama 3 that utilize FP8 precision optimizations or dynamic quantization routines to reduce memory footprint and increase inference throughput `[README.md:77]`, `[docs/zh/inference.md:189]()`.

### CUDA Graph Decoding
An optimization technique that captures and replays CUDA kernel execution graphs to eliminate launch overhead during autoregressive token generation `[docs/zh/inference.md:189]()`.

---
Sources: `[README.md:75-121]()`, `[fish_speech/models/text2semantic/llama.py:82-168]()`, `[fish_speech/models/text2semantic/inference.py:44-46]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`, `[docs/zh/inference.md:189]()`

---

## 2. Tokens and Data Representations

### VQ Tokens
Discrete integer codes produced by the audio codec encoder representing quantized acoustic representations `[fish_speech/utils/schema.py:15-18]()`.

### Semantic Tokens
The primary high-level discrete tokens (typically corresponding to the 1st RVQ codebook) that capture linguistic content and gross prosody `[fish_speech/models/text2semantic/llama.py:48-49]()`.

### Codebooks
The discrete embedding tables and layers used in RVQ. Fish Speech uses multiple codebooks (e.g., 4 to 10 layers) to balance semantic abstraction and acoustic fidelity `[fish_speech/models/text2semantic/llama.py:46]()`, `[fish_speech/models/text2semantic/fish_omni/tower.py:36-38]()`.

### ContentSequence
A high-level container structure that aggregates mixed modality parts (`TextPart`, `VQPart`, `AudioPart`) for multimodal model training and inference `[fish_speech/models/text2semantic/inference.py:24-27]()`.

### TextPart / VQPart / AudioPart
Modular payload types within a `ContentSequence` or API request representing raw text strings, VQ matrix code arrays, or raw audio bytes `[fish_speech/utils/schema.py:15-28]()`.

### Conversation / Message
Chat template structures used to format multi-turn dialogue instructions and speaker contexts for the models `[fish_speech/models/text2semantic/inference.py:28]()`.

### FishTokenizer
The specialized custom tokenizer managing vocabulary mappings, special control symbols, and token generation boundaries `[fish_speech/models/text2semantic/inference.py:60]()`.

### Speaker Tags `<|speaker:N|>`
Control tags prepended to prompts or transcripts to assign specific voice identities or speaker IDs (0–15) during multi-character scene generation `[docs/en/inference.md:159]()`.

### Inline Tags
Natural-language style control tags embedded within text (such as `[whisper]`, `[angry]`, `[laughing]`) to alter prosody and emotional expression dynamically `[README.md:98]()`.

---
Sources: `[fish_speech/models/text2semantic/inference.py:24-60]()`, `[fish_speech/utils/schema.py:15-28]()`, `[docs/en/inference.md:159]()`, `[README.md:98]()`

---

## 3. Attention and Sampling Mechanics

### KVCache
A memory buffer module storing precomputed Key and Value states across Transformer layers to avoid re-evaluating historical tokens during autoregressive generation `[fish_speech/models/text2semantic/llama.py:189-195]()`, `[fish_speech/models/dac/modded_dac.py:65-72]()`.

### RoPE (Rotary Positional Embedding)
A positional encoding technique that applies rotation matrices to query and key vectors, enhancing length extrapolation in Transformer self-attention `[fish_speech/models/text2semantic/llama.py:34-36]()`.

### SDPA (Scaled Dot-Product Attention)
An optimized native PyTorch attention implementation integrated with backend selection contexts (`sdpa_kernel`) for hardware-accelerated transformer execution `[fish_speech/models/text2semantic/llama.py:15]()`.

### RMSNorm
Root Mean Square Layer Normalization, providing a computationally efficient alternative to LayerNorm by normalizing scaling without mean centering `[fish_speech/models/dac/modded_dac.py:105]()`.

### RAS (Repetition Aware Sampling)
A specialized sampling strategy that detects token repetition within a sliding window and falls back to higher temperature or alternative sampling parameters to prevent infinite generation loops `[fish_speech/models/text2semantic/inference.py:85-88]`, `[fish_speech/models/text2semantic/fish_omni/tower.py:21-27]()`.

### Chunking
The automated process of splitting long input texts into manageable byte-budget or sentence-bound blocks (e.g., ~300 bytes per chunk) for streaming inference `[fish_speech/models/text2semantic/inference.py:30-34]()`, `[docs/en/inference.md:182]()`.

---
Sources: `[fish_speech/models/text2semantic/llama.py:15-189]()`, `[fish_speech/models/dac/modded_dac.py:65-105]()`, `[fish_speech/models/text2semantic/inference.py:30-88]`, `[fish_speech/models/text2semantic/fish_omni/tower.py:21-27]()`, `[docs/en/inference.md:182]()`

---

## 4. System Components and Engines

### ServeTTSRequest
A Pydantic validation schema defining server input arguments for TTS requests, including text formatting, references, streaming flags, and sampling hyperparameters `[fish_speech/utils/schema.py:76-119]()`.

### ModelManager
A service-level coordinator that handles loading, caching, device mapping, and hot-swapping of model checkpoints within the API server infrastructure `[README.md:80]()`.

### TTSInferenceEngine
The core orchestrator class that bundles tokenizers, reference loaders, VQ managers, and model runners into a unified text-to-speech execution pipeline `[docs/en/inference.md:148-152]()`.

### ReferenceLoader
A utility component responsible for loading, preprocessing, and caching reference audio files and transcripts used for in-context voice cloning `[docs/en/inference.md:158-160]()`.

### VQManager
Manages encoding raw audio into VQ token matrices and decoding tokens back into high-fidelity PCM audio via the DAC backend `[docs/en/inference.md:123-124]()`.

### msgpack
A high-performance binary serialization format (via `ormsgpack`) used for fast payload transmission across the HTTP API server `[pyproject.toml:35]`, `[docs/en/inference.md:120]()`.

### SGLang-Omni / vLLM-Omni
High-throughput production serving engines integrated with Fish Speech models to support advanced continuous batching, prefix caching, and distributed inference `[README.md:62-65]()`.

### Awesome WebUI
A modern React and TypeScript web interface bundled into server distributions for interactive voice cloning, generation preview, and server management `[README.md:175]`, `[docs/zh/inference.md:193-195]()`.

---
Sources: `[pyproject.toml:35]()`, `[fish_speech/utils/schema.py:76-119]()`, `[README.md:62-80]`, `[docs/en/inference.md:120-160]()`, `[docs/zh/inference.md:193-195]()`

---

## 5. Metrics and Licensing

### CER / WER / SIM
* **CER (Character Error Rate)** / **WER (Word Error Rate)**: Standard automatic speech recognition metrics used to evaluate transcription accuracy across cross-lingual voice cloning tests `[README.md:97]`, `[README.md:114]()`.
* **SIM**: Speaker Similarity score evaluating how closely generated voices match reference timbres.

### RTF (Real-Time Factor)
The ratio of model execution time to the total duration of the generated audio stream.

### TTFA (Time To First Audio)
The latency duration measured between receiving an inference request and streaming the first valid chunk of audio output.

### Fish Audio Community / Research License
The governing license terms under which the codebase and weights are distributed, restricting specific commercial deployments and establishing usage compliance rules `[README.md:47-49]()`.

---
Sources: `[README.md:47-114]()`

---

## 6. System Data Flow and Architecture Mapping

### Data Flow: Text to Audio Pipeline
The following diagram illustrates how textual inputs and reference assets flow through tokenizers and inference backends to produce final audio waveforms.

```mermaid
graph TD
    Req["ServeTTSRequest (fish_speech/utils/schema.py)"] --> Tok["FishTokenizer (fish_speech/models/text2semantic/inference.py)"]
    Tok --> Seq["ContentSequence (fish_speech/content_sequence.py)"]
    
    subgraph "Inference Backend"
        Seq --> Omni["FishOmniModel / DualARTransformer (fish_speech/models/text2semantic/inference.py)"]
        Omni --> Tokens["Semantic / VQ Tokens"]
    end
    
    Tokens --> Dec["DAC Decoder (fish_speech/models/dac/modded_dac.py)"]
    Dec --> Out["Audio Stream / File (.wav)"]
```
*Sources: `[fish_speech/utils/schema.py:76-119]()`, `[fish_speech/models/text2semantic/inference.py:24-46]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`*

### Logical Concept to Code Entity Mapping
This diagram maps abstract architectural concepts to their concrete classes and files within the codebase.

```mermaid
graph LR
    subgraph "Conceptual Space"
        C1["Dual-AR Architecture"]
        C2["Acoustic Codec"]
        C3["Repetition Control"]
    end

    subgraph "Code Entity Space"
        C1 --- E1["DualARTransformer (fish_speech/models/text2semantic/llama.py)"]
        C1 --- E2["FishOmniModel (fish_speech/models/text2semantic/inference.py)"]
        
        C2 --- E3["Snake1d (fish_speech/models/dac/modded_dac.py)"]
        C2 --- E4["VQManager (docs/en/inference.md)"]
        
        C3 --- E5["RAS_WIN_SIZE (fish_speech/models/text2semantic/inference.py)"]
        C3 --- E6["reference_sample (fish_speech/models/text2semantic/fish_omni/tower.py)"]
    end
```
*Sources: `[fish_speech/models/text2semantic/llama.py:82-160]()`, `[fish_speech/models/text2semantic/inference.py:44-88]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`, `[fish_speech/models/text2semantic/fish_omni/tower.py:116-143]()`*