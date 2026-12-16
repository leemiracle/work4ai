# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Nemotron Voice Agent system, a real-time conversational AI platform that combines three NVIDIA open-source models (ASR, LLM, and TTS) orchestrated through the Pipecat framework. This overview explains what the system does, its core components, deployment options, and key design principles.

The system is specifically optimized for NVIDIA hardware, including local workstations (RTX 5090), enterprise servers (DGX Spark), and cloud GPU infrastructure (Modal, Pipecat Cloud).

Sources: [README.md:1-15]()

## What is the Nemotron Voice Agent System?

The Nemotron Voice Agent system is a production-ready voice AI platform that enables natural, low-latency conversational interactions. It processes spoken user input through automatic speech recognition (ASR), generates intelligent responses using a large language model (LLM), and synthesizes natural-sounding speech through text-to-speech (TTS).

The platform leverages three high-performance open-source models from NVIDIA:
*   **Nemotron Speech ASR** (0.6B parameters): A streaming speech-to-text model optimized for low-latency transcription.
*   **Nemotron 3 Nano LLM** (30B parameters): A conversational language model with multiple quantization options (Q4/Q8/BF16) for different VRAM budgets.
*   **Magpie TTS** (357M parameters): A multilingual text-to-speech model capable of high-quality, expressive speech synthesis.

These models are connected through the **Pipecat framework**, a Python-based pipeline orchestration system that manages frame-by-frame processing, service integration, and real-time communication protocols like WebRTC.

Sources: [README.md:5-9](), [README.md:296-303](), [pyproject.toml:29-29]()

## Core System Architecture

The system follows a three-tier architecture where models are separated from services, and services are separated from bot orchestration logic. This design enables flexible deployment and independent scaling of compute-intensive components.

### Natural Language to Code Entity Space

The following diagram bridges the high-level functional blocks to the specific classes and files implemented in the codebase.

```mermaid
graph TB
    subgraph "NVIDIA Open Models (Model Space)"
        ASR_M["Nemotron Speech ASR<br/>0.6B Parameters"]
        LLM_M["Nemotron 3 Nano LLM<br/>30B Parameters"]
        TTS_M["Magpie TTS<br/>357M Parameters"]
    end
    
    subgraph "Service Layer (Process Space)"
        ASR_S["ASR Server<br/>src/nemotron_speech/server.py<br/>WebSocket Port 8080"]
        LLM_S["LLM Engine<br/>llama.cpp (Local) or vLLM (Cloud)<br/>HTTP Port 8000"]
        TTS_S["TTS Server<br/>src/nemotron_speech/modal/tts_server_modal.py<br/>WebSocket Port 8001"]
    end
    
    subgraph "Pipecat Bot Layer (Entity Space)"
        Bot1["bot_interleaved_streaming.py<br/>LlamaCppBufferedLLMService<br/>MagpieWebSocketTTSService"]
        Bot2["bot_vllm.py<br/>OpenAIChatService<br/>SentenceAggregator"]
        Bot3["bot_modal.py<br/>ModalServiceDiscovery"]
    end
    
    subgraph "Transport Layer"
        WebRTC["WebRTC<br/>localhost:7860"]
        Daily["DailyTransport<br/>Cloud rooms"]
        Twilio["TwilioTransport<br/>Telephony"]
    end
    
    ASR_M -.loaded by.-> ASR_S
    LLM_M -.loaded by.-> LLM_S
    TTS_M -.loaded by.-> TTS_S
    
    Bot1 --> ASR_S
    Bot1 --> LLM_S
    Bot1 --> TTS_S
    
    Bot2 --> ASR_S
    Bot2 --> LLM_S
    Bot2 --> TTS_S
    
    Bot1 -.uses.-> WebRTC
    Bot1 -.uses.-> Daily
    Bot1 -.uses.-> Twilio
```

Sources: [README.md:185-194](), [README.md:205-223](), [README.md:224-234]()

## Deployment Modes

The system supports three distinct deployment modes, each optimized for different hardware constraints and scaling requirements.

```mermaid
graph TB
    subgraph "Local Unified Deployment"
        DockerfileU["Dockerfile.unified"]
        Script["scripts/nemotron.sh"]
        Container["nemotron-unified:cuda13"]
        
        Script -->|manages| Container
        Container -->|runs| LocalServices["ASR + LLM + TTS<br/>Shared VRAM"]
    end
    
    subgraph "Modal Serverless Deployment"
        ASR_Mod["src/nemotron_speech/modal/asr_server_modal.py"]
        TTS_Mod["src/nemotron_speech/modal/tts_server_modal.py"]
        VLLM_Mod["src/nemotron_speech/modal/vllm_modal.py"]
        
        ASR_Mod -->|deploy| CloudASR["ASR Endpoint"]
        TTS_Mod -->|deploy| CloudTTS["TTS Endpoint"]
        VLLM_Mod -->|deploy| CloudLLM["vLLM Endpoint"]
    end
    
    subgraph "Pipecat Cloud Deployment"
        DockerfileB["Dockerfile.bot"]
        PCC_CLI["pipecat cloud deploy"]
        ManagedBot["Managed Bot Agent"]
        
        DockerfileB --> PCC_CLI
        PCC_CLI --> ManagedBot
    end
    
    BotLogic["pipecat_bots/*.py"]
    
    BotLogic -->|Connects to| LocalServices
    BotLogic -->|Connects to| CloudASR
    ManagedBot -->|Connects to| CloudASR
```

### Deployment Comparison Table

| Mode | Target Hardware | Best For | Deployment Tool |
| :--- | :--- | :--- | :--- |
| **Local** | DGX Spark / RTX 5090 | Low-latency dev, privacy | `scripts/nemotron.sh` |
| **Modal** | Cloud GPU (L40S/A100) | Scalable backend services | `modal deploy` |
| **Pipecat Cloud** | Managed Infrastructure | Production orchestration | `pipecat cloud deploy` |

Sources: [README.md:16-46](), [README.md:47-85](), [README.md:86-183]()

## Bot Variants and Orchestration

The repository provides several bot implementations, each using different Pipecat pipeline configurations to balance latency and quality.

| Bot File | LLM Service Class | Turn Detection | Use Case |
| :--- | :--- | :--- | :--- |
| `bot_interleaved_streaming.py` | `LlamaCppBufferedLLMService` | `LocalSmartTurnAnalyzerV3` | Optimized V2V latency on single GPU |
| `bot_vllm.py` | `OpenAIChatService` (vLLM) | `LocalSmartTurnAnalyzerV3` | Multi-GPU production quality |
| `bot_simple_vad.py` | `LlamaCppBufferedLLMService` | Fixed Silence Threshold | Simple environments |
| `bot_modal.py` | Service Discovery | `LocalSmartTurnAnalyzerV3` | Cloud-native execution |

Sources: [README.md:185-194](), [README.md:205-223]()

## Key Features and Design Principles

### Low-Latency Voice-to-Voice (V2V) Interaction
The system is architected to minimize the time from user speech completion to bot audio start.
*   **Streaming ASR**: Processes 160ms audio chunks with immediate partial transcripts.
*   **Buffered LLM Output**: The `LlamaCppBufferedLLMService` streams tokens immediately but segments them strategically for TTS.
*   **Adaptive TTS Streaming**: The Magpie TTS service supports a "fast-start" mode for the first audio segment to reduce Time-To-First-Byte (TTFB).

### Advanced Turn-Taking
The bots utilize `LocalSmartTurnAnalyzerV3` from Pipecat, which provides more intelligent turn-taking than simple silence detection, allowing for more natural interruptions and fewer false triggers.

### Quantization and VRAM Management
To support varying hardware, the LLM component supports multiple quantization levels:
*   **Q4_0**: ~16GB VRAM (Fits on RTX 5090).
*   **Q8_0**: ~32GB VRAM (Default for DGX Spark).
*   **BF16**: ~72GB VRAM (Requires multi-GPU/vLLM).

Sources: [README.md:296-312](), [README.md:224-234](), [pyproject.toml:29-29]()

## System Requirements

### Hardware Requirements
| Component | Minimum | Recommended |
| :--- | :--- | :--- |
| **GPU** | NVIDIA RTX 5090 (24GB) | NVIDIA DGX Spark (32GB+) |
| **CUDA** | 12.4+ | 13.1 (for Blackwell) |
| **Storage** | 50GB+ (Models + Docker) | 100GB+ |

### Software Requirements
*   **Docker**: For running the unified service container.
*   **Python 3.10 - 3.12**: For bot orchestration.
*   **uv**: Recommended package manager for handling complex dependencies.

Sources: [README.md:16-24](), [README.md:280-293](), [pyproject.toml:6-6]()

## Model Licensing and Downloads
All models used in this project are open-source NVIDIA models. While ASR and TTS models are often auto-downloaded by the services, the LLM GGUF files should be downloaded manually to the HuggingFace cache for local use.

*   **ASR**: `nvidia/nemotron-speech-streaming-en-0.6b`
*   **LLM**: `unsloth/Nemotron-3-Nano-30B-A3B-GGUF`
*   **TTS**: `nvidia/magpie_tts_multilingual_357m`

Sources: [README.md:294-312]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/setup_environment.sh](scripts/setup_environment.sh)

</details>



This document provides quick-start instructions for deploying and running the Nemotron Voice Agent system. It covers the three primary deployment modes (local, Modal cloud, and Pipecat Cloud), walks through the minimal steps to get a working voice bot, and verifies successful installation.

**Scope**: This page focuses on getting the system operational. For detailed hardware requirements and model downloads, see [Prerequisites and Dependencies](#2.1). For comprehensive local deployment configuration, see [Quick Start - Local Deployment](#2.2). For cloud-specific details, see [Quick Start - Cloud Deployment](#2.3).

## Deployment Mode Selection

The system supports three distinct deployment architectures, each optimized for different use cases:

**System Deployment Logic**
```mermaid
graph TB
    Start["Deployment Decision"]
    
    Hardware{"Hardware<br/>Available?"}
    CloudPref{"Prefer<br/>Managed<br/>Service?"}
    GPU{"GPU<br/>Capability?"}
    
    Local["Local Deployment<br/>./scripts/nemotron.sh<br/>Dockerfile.unified"]
    Modal["Modal Deployment<br/>asr_server_modal.py<br/>tts_server_modal.py<br/>vllm_modal.py"]
    PCC["Pipecat Cloud<br/>Dockerfile.bot<br/>pipecat cloud deploy"]
    
    Start --> Hardware
    Hardware -->|"DGX Spark / RTX 5090"| GPU
    Hardware -->|"No local GPU"| CloudPref
    
    GPU -->|"Single GPU"| Local
    GPU -->|"Multi-GPU"| Local
    
    CloudPref -->|"Yes"| PCC
    CloudPref -->|"No"| Modal
```

**Deployment Mode Comparison**

| Mode | Entry Point | Container | GPU Requirement | Cold Start | Best For |
|------|-------------|-----------|-----------------|------------|----------|
| Local | `./scripts/nemotron.sh` | `Dockerfile.unified` | DGX Spark or RTX 5090 | N/A (always warm) | Development, lowest latency |
| Modal | `modal deploy` | Per-service images | L40S, A100 (cloud) | 30s (ASR), 60s (TTS), 3min (vLLM) | Serverless scaling |
| Pipecat Cloud | `pipecat cloud deploy` | `Dockerfile.bot` | Managed | Depends on services | Production managed deployment |

Sources: [README.md:1-10](), [README.md:16-110](), [README.md:189-204]()

## Quick Start - Local Deployment

This path runs all services (ASR, LLM, TTS) in a single unified Docker container on your local GPU hardware.

### Architecture Overview

**Local Service Orchestration**
```mermaid
graph LR
    subgraph "Host System"
        Script["./scripts/nemotron.sh<br/>(Container Manager)"]
        HFCache["~/.cache/huggingface/"]
        BotRunner["uv run<br/>pipecat_bots/bot_*.py"]
    end
    
    subgraph "Docker Container: nemotron-unified:cuda13"
        StartScript["/workspace/scripts/<br/>start_unified.sh"]
        ASR["ASR Service<br/>:8080<br/>server.py"]
        LLM["LLM Service<br/>:8000<br/>llama.cpp / vLLM"]
        TTS["TTS Service<br/>:8001<br/>tts_server.py"]
        
        StartScript --> ASR
        StartScript --> LLM
        StartScript --> TTS
    end
    
    Script -->|"docker run --gpus all"| StartScript
    Script -->|"mount -v"| HFCache
    HFCache -.models.-> LLM
    
    BotRunner -->|"ws://localhost:8080"| ASR
    BotRunner -->|"http://localhost:8000"| LLM
    BotRunner -->|"http://localhost:8001"| TTS
```

Sources: [README.md:16-46](), [scripts/nemotron.sh:1-30]()

### Step 1: Build the Unified Container

```bash
docker build -f Dockerfile.unified -t nemotron-unified:cuda13 .
```

**Build time**: 2-3 hours. The build compiles PyTorch, NeMo, vLLM, and llama.cpp from source for CUDA 13.1 / Blackwell architecture.

Sources: [README.md:18-24]()

### Step 2: Start the Container

The `nemotron.sh` script manages the container lifecycle and environment variables like `NEMOTRON_CONTAINER_NAME` [scripts/nemotron.sh:115-115]().

```bash
# Start with default Q8 model (auto-detected from HF cache)
./scripts/nemotron.sh start

# Or specify an explicit model path
./scripts/nemotron.sh start --model ~/.cache/huggingface/hub/models--unsloth--Nemotron-3-Nano-30B-A3B-GGUF/snapshots/.../Q8_0.gguf

# Use vLLM instead of llama.cpp (requires ~72GB VRAM)
./scripts/nemotron.sh start --mode vllm
```

**Service startup time**: ASR and TTS models are auto-downloaded on first run if not present in `HF_CACHE_ASR` or `HF_CACHE_TTS` [scripts/nemotron.sh:56-58](). LLM (vLLM) takes several minutes on first startup due to model loading.

Sources: [README.md:26-37](), [scripts/nemotron.sh:7-31](), [scripts/nemotron.sh:143-187]()

### Step 3: Run a Voice Bot

Three bot variants are available for local execution:

```bash
# Optimized for voice-to-voice latency (single GPU)
uv run pipecat_bots/bot_interleaved_streaming.py

# Production multi-GPU with vLLM
uv run pipecat_bots/bot_vllm.py
```

Open `http://localhost:7860/client` in your browser to interact with the bot.

Sources: [README.md:39-45](), [README.md:189-194]()

## Quick Start - Cloud Deployment

This path deploys services independently to Modal for serverless scaling, and optionally deploys the bot to Pipecat Cloud.

### Architecture Overview

**Cloud Service Mapping**
```mermaid
graph TB
    subgraph "Developer Machine"
        CLI["modal deploy<br/>pipecat cloud deploy"]
        LocalBot["uv run -m<br/>pipecat_bots.modal.bot_modal"]
    end
    
    subgraph "Modal Cloud"
        ASRDeploy["asr_server_modal.py<br/>NemotronASRModel<br/>@modal.Cls"]
        TTSDeploy["tts_server_modal.py<br/>MagpieTTSServer<br/>@modal.Cls"]
        VLLMDeploy["vllm_modal.py<br/>serve<br/>@modal.Function"]
    end
    
    subgraph "Pipecat Cloud"
        PCCBot["Deployed Agent<br/>bot_vllm.py<br/>Dockerfile.bot"]
        Secrets["Secret Set<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
    end
    
    CLI -->|"modal deploy"| ASRDeploy
    CLI -->|"modal deploy"| TTSDeploy
    CLI -->|"modal deploy"| VLLMDeploy
    CLI -->|"pipecat cloud deploy"| PCCBot
    
    LocalBot -->|"modal.Cls.from_name"| ASRDeploy
    LocalBot -->|"modal.Function.from_name"| VLLMDeploy
    LocalBot -->|"modal.Cls.from_name"| TTSDeploy
    
    PCCBot --> Secrets
    Secrets -.->|"service URLs"| ASRDeploy
    Secrets -.->|"service URLs"| VLLMDeploy
    Secrets -.->|"service URLs"| TTSDeploy
```

Sources: [README.md:47-110]()

### Step 1: Install Dependencies and Authenticate

```bash
# Install Modal and Pipecat Cloud dependencies
uv sync --extra modal --extra bot

# Authenticate with Modal
modal setup
```

Sources: [README.md:51-63]()

### Step 2: Deploy Services to Modal

Deploy each service independently using the Modal CLI:

```bash
# Deploy ASR service
modal deploy -m src.nemotron_speech.modal.asr_server_modal

# Deploy TTS service
modal deploy -m src.nemotron_speech.modal.tts_server_modal

# Deploy vLLM service
modal deploy -m src.nemotron_speech.modal.vllm_modal
```

**Production Tip**: Deployment takes ~30s for ASR, ~60s for TTS, and ~3min for vLLM [README.md:77-78](). You can set `min_containers = 1` in the Modal decorators to eliminate cold starts.

Sources: [README.md:65-78]()

### Step 3: Deploy Bot to Pipecat Cloud

For production managed deployment of the bot agent:

```bash
# Login to Pipecat Cloud
pipecat cloud auth login

# Create secret set with service URLs
pipecat cloud secrets set gdx-spark-bot-secrets \
  NVIDIA_ASR_URL=wss://... \
  NVIDIA_LLM_URL=https://... \
  NVIDIA_TTS_URL=wss://...

# Build and push Docker image
docker build -f Dockerfile.bot -t gdx-spark-bot:latest .
docker push your-docker-repository/gdx-spark-bot:latest

# Deploy
pipecat cloud deploy
```

Sources: [README.md:86-167]()

## Verifying Your Installation

### Local Deployment Health Checks

Check service health using the `nemotron.sh` status command or direct logs:

```bash
# Check container and service status
./scripts/nemotron.sh status

# View service logs
./scripts/nemotron.sh logs asr
./scripts/nemotron.sh logs llm
```

Sources: [scripts/nemotron.sh:83-84](), [scripts/nemotron.sh:108-112]()

### Bot Connection Test

When running a bot, look for transport backend initialization. All bots support multiple transport backends via the `-t` flag [README.md:197-204]():

- `webrtc`: Native WebRTC (default)
- `daily`: Daily.co rooms
- `twilio`: Twilio WebSocket for telephony

Sources: [README.md:197-204]()

## Next Steps

- **Detailed Prerequisites**: See [Prerequisites and Dependencies](#2.1) for hardware requirements and model download procedures.
- **Local Configuration**: See [Quick Start - Local Deployment](#2.2) for advanced container management with `nemotron.sh`.
- **Cloud Configuration**: See [Quick Start - Cloud Deployment](#2.3) for Modal scaling and Pipecat Cloud secrets management.

Sources: [README.md:1-183]()

---

# Page: Prerequisites and Dependencies

# Prerequisites and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page details the hardware, software, and model requirements needed to build, deploy, and run the Nemotron Voice Agent system. It covers prerequisites for all three deployment modes: local unified container, Modal cloud deployment, and Pipecat Cloud deployment.

For step-by-step installation instructions, see [Quick Start - Local Deployment]() and [Quick Start - Cloud Deployment](). For detailed deployment configuration, see [Deployment Modes]().

---

## Hardware Requirements

The system supports multiple hardware configurations depending on the deployment mode and LLM quantization level. The primary constraint is GPU VRAM capacity and support for CUDA 13.x (Blackwell architecture).

### Supported GPU Configurations

| GPU Model | VRAM | Recommended LLM Mode | Deployment Type | Notes |
|-----------|------|---------------------|-----------------|-------|
| **NVIDIA DGX Spark** | 48-64GB | `llamacpp-q8` | Local Unified Container | ARM64 + Blackwell GB10 (sm_121), CUDA 13.1 [Dockerfile.unified:4-8]() |
| **NVIDIA RTX 5090** | 32GB | `llamacpp-q4` | Local Unified Container | x86_64 + Blackwell (sm_120), CUDA 13.0 [Dockerfile.unified:5-8]() |
| **Multi-GPU (2x+ GPUs)** | 72GB+ total | `vllm` | Local Unified Container | Full BF16 precision, requires `LLM_MODE=vllm` [Dockerfile.unified:28-36]() |
| **Modal L40S** | 48GB | ASR service | Cloud (Modal) | ~30s cold start [README.md:78-78]() |
| **Modal A100** | 80GB | vLLM, TTS services | Cloud (Modal) | ~3min cold start (vLLM), ~60s (TTS) [README.md:78-78]() |

### VRAM Requirements by Configuration

The following table shows memory requirements for each service and LLM mode:

| Component | Memory Required | Notes |
|-----------|----------------|-------|
| **ASR Service** | ~2.4GB | `nvidia/nemotron-speech-streaming-en-0.6b` [README.md:6-6]() |
| **TTS Service** | ~1.4GB | `nvidia/magpie_tts_multilingual_357m` [README.md:8-8]() |
| **LLM (Q4 Quantized)** | ~16GB | `unsloth/Nemotron-3-Nano-30B-A3B-GGUF` Q4_0 variant |
| **LLM (Q8 Quantized)** | ~32GB | `unsloth/Nemotron-3-Nano-30B-A3B-GGUF` Q8_0 variant [README.md:33-33]() |
| **LLM (BF16 Full Precision)** | ~72GB | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` for vLLM [README.md:36-36]() |

**Total VRAM Requirements:**
- **Minimum (RTX 5090, Q4 mode):** ~20GB (ASR + TTS + LLM-Q4)
- **Recommended (DGX Spark, Q8 mode):** ~36GB (ASR + TTS + LLM-Q8)
- **Production (Multi-GPU, vLLM mode):** ~76GB (ASR + TTS + LLM-BF16)

**Sources:** [README.md:16-37](), [Dockerfile.unified:1-37]()

---

## Software Dependencies

### Base System Requirements

```mermaid
graph TB
    subgraph "Host System"
        OS["Operating System<br/>Ubuntu 24.04 recommended"]
        Docker["Docker Engine<br/>with --gpus support"]
        NvidiaDriver["NVIDIA Driver<br/>CUDA 13.x Compatible"]
        Python["Python 3.10-3.12"]
        UV["uv Package Manager"]
    end
    
    subgraph "Optional Tools"
        HFCli["huggingface-cli<br/>Model Downloads"]
        ModalCli["modal<br/>Cloud Deployment"]
        PipecatCli["pipecat-ai-cli<br/>PCC Deployment"]
    end
    
    OS --> Docker
    OS --> Python
    Docker --> NvidiaDriver
    Python --> UV
    UV -.-> HFCli
    UV -.-> ModalCli
    UV -.-> PipecatCli
```

**Sources:** [Dockerfile.unified:46-48](), [pyproject.toml:6-6](), [README.md:58-62]()

### Core Dependencies

The following dependencies are required for all deployment modes and are defined in the project's dependency manifest:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| **Python** | `>=3.10,<3.13` | Runtime interpreter [pyproject.toml:6-6]() |
| **pipecat-ai** | `==0.0.98` | Bot orchestration framework [pyproject.toml:29-29]() |
| **websockets** | `>=12.0` | ASR/TTS WebSocket communication [pyproject.toml:24-24]() |
| **aiohttp** | `>=3.9.0` | HTTP client for LLM services [pyproject.toml:25-25]() |
| **numpy** | `>=1.26.0` | Audio processing [pyproject.toml:26-26]() |
| **nvidia-riva-client** | `>=2.16.0` | Local Riva TTS support [pyproject.toml:31-31]() |

**Sources:** [pyproject.toml:22-32]()

### Build-Time Dependencies (Unified Container)

The unified Docker container compiles several heavy components from source to support CUDA 13.1 and Blackwell:

```mermaid
graph LR
    subgraph "Dockerfile.unified Build Chain"
        CUDA["CUDA 13.1 Base<br/>Blackwell sm_121/sm_120"]
        PyTorch["PyTorch (Commit 32cb1da)<br/>Built from source"]
        NeMo["NeMo Toolkit >=2.6.0<br/>ASR + TTS"]
        vLLM["vLLM<br/>Multi-GPU support"]
        LlamaCpp["llama.cpp<br/>CUDA backend"]
    end
    
    CUDA --> PyTorch
    PyTorch --> NeMo
    PyTorch --> vLLM
    CUDA --> LlamaCpp
```

**Build Command:**
```bash
docker build -f Dockerfile.unified -t nemotron-unified:cuda13 .
```
The build process takes **2-3 hours** because it compiles PyTorch, NeMo, vLLM, and llama.cpp from source to ensure compatibility with the latest Blackwell architectures. [README.md:24-24]()

**Sources:** [Dockerfile.unified:153-186](), [README.md:20-24]()

---

## Optional Dependency Groups

The project uses `uv` for dependency management with optional groups for different deployment modes:

| Optional Group | Install Command | Components Included | Use Case |
|----------------|----------------|---------------------|----------|
| **nemo** | `uv sync --extra nemo` | `nemo_toolkit[asr]>=2.6.0` | Local ASR/TTS processing [pyproject.toml:36-38]() |
| **modal** | `uv sync --extra modal` | `modal>=1.3.0.post1` | Deploying services to Modal cloud [pyproject.toml:45-47]() |
| **bot** | `uv sync --extra bot` | `pipecat-ai-cli>=0.1.8` | Deploying bots to Pipecat Cloud [pyproject.toml:48-50]() |
| **dev** | `uv sync --extra dev` | `pytest`, `ruff`, `mypy`, `aiortc` | Development and testing [pyproject.toml:39-44]() |

**Sources:** [pyproject.toml:34-51]()

---

## Model Requirements

### Core Model Assets

The system utilizes three primary NVIDIA open models:

```mermaid
graph TB
    subgraph "Model Assets"
        ASR_Model["Nemotron Speech ASR<br/>0.6B Parameters"]
        LLM_Model["Nemotron 3 Nano LLM<br/>30B Parameters"]
        TTS_Model["Magpie TTS (Preview)<br/>357M Parameters"]
    end
    
    subgraph "Code Entity Mapping"
        ASR_Code["src.nemotron_speech.modal.asr_server_modal"]
        LLM_Code["pipecat_bots.bot_vllm"]
        TTS_Code["src.nemotron_speech.modal.tts_server_modal"]
    end
    
    ASR_Model --- ASR_Code
    LLM_Model --- LLM_Code
    TTS_Model --- TTS_Code
```

### Model Download Procedures

**ASR and TTS models** are typically auto-downloaded by the services on startup.

**LLM models** require specific selection based on the runtime mode:
- **llama.cpp mode:** Requires GGUF format (e.g., `Q8_0.gguf` or `Q4_K_M.gguf`). [README.md:33-33]()
- **vLLM mode:** Requires BF16 precision (e.g., `NVIDIA-Nemotron-3-Nano-30B-A3B-BF16`). [README.md:36-36]()

**Sources:** [README.md:5-10](), [README.md:29-37](), [Dockerfile.unified:23-34]()

---

## Installation Verification

### Checking Prerequisites

Before running the unified container, verify the environment supports CUDA 13:

```bash
# Verify Docker and NVIDIA Runtime
docker run --rm --gpus all nvidia/cuda:12.0.0-base-ubuntu22.04 nvidia-smi

# Check Python and uv
python3 --version
uv --version
```

### Service Availability

Once the container is started using `./scripts/nemotron.sh start`, the following services should be accessible:

| Service | Port | Endpoint Example |
|---------|------|------------------|
| **LLM (llama.cpp/vLLM)** | 8000 | `http://localhost:8000` [Dockerfile.unified:13-13]() |
| **TTS (Magpie)** | 8001 | `http://localhost:8001` [Dockerfile.unified:12-12]() |
| **ASR (Parakeet)** | 8080 | `ws://localhost:8080` [Dockerfile.unified:11-11]() |

**Sources:** [Dockerfile.unified:10-13](), [README.md:205-223]()

---

# Page: Quick Start - Local Deployment

# Quick Start - Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



## Purpose and Scope

This page provides step-by-step instructions for running the Nemotron voice agent system locally using the unified Docker container. This deployment mode packages all three AI services (ASR, LLM, TTS) into a single container managed by the `nemotron.sh` script, optimized for development and single-machine inference on NVIDIA DGX Spark or RTX 5090 hardware.

For hardware requirements and model download instructions, see [Prerequisites and Dependencies](2.1). For cloud deployment options, see [Quick Start - Cloud Deployment](2.3).

---

## Local Deployment Architecture

The local deployment uses a unified Docker container that includes all services compiled from source for CUDA 13.1/Blackwell architecture. The bot application runs on the host machine and connects to services inside the container via localhost ports.

**Local Deployment Component Map**

```mermaid
graph TB
    subgraph "Host System"
        User["Developer"]
        Script["scripts/nemotron.sh"]
        HFCache["~/.cache/huggingface/"]
        BotProcess["pipecat_bots/bot_interleaved_streaming.py"]
        Browser["localhost:7860/client"]
    end
    
    subgraph "Docker Container [nemotron-unified:cuda13]"
        StartScript["scripts/start_unified.sh"]
        
        ASRService["src/nemotron_speech/server.py<br/>(Port 8080)"]
        
        LLMService["llama-server / vllm<br/>(Port 8000)"]
        
        TTSService["src/nemotron_speech/tts_server.py<br/>(Port 8001)"]
        
        StartScript --> ASRService
        StartScript --> LLMService
        StartScript --> TTSService
    end
    
    subgraph "LLM Runtime Selection"
        Q8["llamacpp-q8<br/>(DEFAULT_Q8_MODEL)"]
        Q4["llamacpp-q4<br/>(DEFAULT_Q4_MODEL)"]
        VLLM["vllm<br/>(DEFAULT_VLLM_MODEL)"]
    end
    
    User --> Script
    Script -->|"docker run"| StartScript
    Script -->|"-v mount"| HFCache
    HFCache -.->|"model cache"| LLMService
    
    BotProcess -->|"ws://localhost:8080"| ASRService
    BotProcess -->|"http://localhost:8000"| LLMService
    BotProcess -->|"http://localhost:8001"| TTSService
    
    LLMService -.->|"LLM_MODE"| Q8
    LLMService -.->|"LLM_MODE"| Q4
    LLMService -.->|"LLM_MODE"| VLLM
```

**Sources:** [scripts/nemotron.sh:1-13](), [scripts/nemotron.sh:37-67](), [scripts/start_unified.sh:1-45]()

---

## Step 1: Build the Unified Container

The unified container must be built once before first use. This process compiles PyTorch, NeMo, vLLM, and llama.cpp from source for CUDA 13.1 and Blackwell (sm_121) architecture.

### Build Command

```bash
docker build -f Dockerfile.unified -t nemotron-unified:cuda13 .
```

**Build time:** 2-3 hours

**What gets compiled:**
- PyTorch with NVRTC support for runtime kernel compilation
- torchaudio for audio processing
- NeMo Toolkit (ASR and TTS modules from source)
- vLLM for multi-GPU inference
- llama.cpp with Blackwell optimizations

The container image name `nemotron-unified:cuda13` is the default used by `nemotron.sh`. To use a different name, set the `NEMOTRON_IMAGE` environment variable [scripts/nemotron.sh:38-38]().

**Sources:** [scripts/nemotron.sh:37-38](), [scripts/start_unified.sh:1-45]()

---

## Step 2: Start the Container

The `nemotron.sh` script provides a simplified interface for container lifecycle management. The script automatically detects available models in the HuggingFace cache and selects appropriate defaults [scripts/nemotron.sh:50-67]().

### Basic Start

```bash
./scripts/nemotron.sh start
```

This command:
1. Auto-detects Q8 or Q4 model from `~/.cache/huggingface/hub/` [scripts/nemotron.sh:50-55]().
2. Starts container in detached mode [scripts/nemotron.sh:48-48]().
3. Mounts HuggingFace cache for model access.
4. Exposes ports 8080 (ASR), 8000 (LLM), 8001 (TTS) [scripts/start_unified.sh:81-84]().
5. Waits for services to initialize using `wait_for_http_health` [scripts/start_unified.sh:146-176]().

**Sources:** [scripts/nemotron.sh:143-187](), [scripts/start_unified.sh:52-67]()

### Start Command Logic

```mermaid
graph LR
    Command["./scripts/nemotron.sh start"]
    
    Command --> ModeOpt["--mode MODE<br/>(llamacpp-q8, vllm, etc)"]
    Command --> ModelOpt["--model PATH<br/>(GGUF or HF ID)"]
    Command --> DisableOpts["--no-asr<br/>--no-tts<br/>--no-llm"]
    
    ModeOpt --> EnvVars["Env Vars:<br/>LLM_MODE"]
    ModelOpt --> EnvVars["Env Vars:<br/>LLAMA_MODEL / VLLM_MODEL"]
    DisableOpts --> EnvVars["Env Vars:<br/>ENABLE_ASR/TTS/LLM"]
    
    EnvVars --> StartUnified["scripts/start_unified.sh"]
    
    StartUnified --> ASR["Start ASR Service"]
    StartUnified --> TTS["Start TTS Service"]
    StartUnified --> LLM["Start LLM Service"]
```

**Sources:** [scripts/nemotron.sh:145-187](), [scripts/start_unified.sh:137-139]()

### Common Start Options

| Command | Description | VRAM Required |
|---------|-------------|---------------|
| `./scripts/nemotron.sh start` | Auto-detect Q8 or Q4 model [scripts/nemotron.sh:60-67]() | 32GB or 16GB |
| `./scripts/nemotron.sh start --mode llamacpp-q4` | Explicitly use Q4 quantization [scripts/nemotron.sh:89-89]() | ~16GB |
| `./scripts/nemotron.sh start --mode vllm` | Use vLLM with BF16 precision [scripts/nemotron.sh:102-102]() | ~72GB |
| `./scripts/nemotron.sh start --model /path/to/model.gguf` | Specify custom GGUF model [scripts/nemotron.sh:90-90]() | Varies |
| `./scripts/nemotron.sh start --no-llm` | ASR + TTS only, no LLM [scripts/nemotron.sh:93-93]() | ~4GB |

**Sources:** [scripts/nemotron.sh:88-106](), [scripts/start_unified.sh:52-67]()

---

## Step 3: Run the Bot

Once services are running, execute the bot on the host machine using `uv`. The bot will connect to the services running inside the container via `localhost`.

### Bot Startup Sequence

```mermaid
sequenceDiagram
    participant Bot as "bot_interleaved_streaming.py"
    participant ASR as "ASR Service (8080)"
    participant LLM as "LLM Service (8000)"
    participant TTS as "TTS Service (8001)"
    
    Note over Bot: uv run pipecat_bots/...
    Bot->>ASR: WebSocket Connection (ws://localhost:8080)
    Bot->>LLM: HTTP Health Check (/health)
    Bot->>TTS: HTTP Health Check (/health)
    
    ASR-->>Bot: Connected
    LLM-->>Bot: 200 OK
    TTS-->>Bot: 200 OK
    
    Note over Bot: Pipeline Started
```

**Sources:** [scripts/start_unified.sh:146-176](), [scripts/nemotron.sh:470-489]()

---

## Step 4: Verify Services

After starting the container, verify that all services are healthy before running the bot.

### Using the Status Command

```bash
./scripts/nemotron.sh status
```

This command checks the container status and performs health checks on all enabled services [scripts/nemotron.sh:443-497]().

**Sources:** [scripts/nemotron.sh:443-497]()

### Manual Health Check Endpoints

Each service exposes a `/health` endpoint for status verification:

| Service | Port | Endpoint |
|---------|------|----------|
| ASR | 8080 | `/health` |
| LLM | 8000 | `/health` |
| TTS | 8001 | `/health` |

**Sources:** [scripts/start_unified.sh:82-84](), [scripts/nemotron.sh:470-489]()

---

## Container Management Commands

The `nemotron.sh` script provides a complete container lifecycle management interface.

### Command Reference Table

| Command | Description | Options |
|---------|-------------|---------|
| `start` | Start the container [scripts/nemotron.sh:80-80]() | `--mode`, `--model`, `--no-asr`, etc. |
| `stop` | Stop the container [scripts/nemotron.sh:81-81]() | None |
| `restart` | Restart the container [scripts/nemotron.sh:82-82]() | Same as `start` |
| `status` | Show service status [scripts/nemotron.sh:83-83]() | None |
| `logs` | View service logs [scripts/nemotron.sh:84-84]() | `asr`, `tts`, `llm`, or all |
| `shell` | Open shell in container [scripts/nemotron.sh:85-85]() | None |

**Sources:** [scripts/nemotron.sh:79-86]()

### Log Viewing

Logs are written to `/var/log/nemotron/` inside the container [scripts/start_unified.sh:70-71](). You can view them from the host:

```bash
# View LLM logs
./scripts/nemotron.sh logs llm

# View all logs interleaved
./scripts/nemotron.sh logs
```

**Sources:** [scripts/nemotron.sh:502-543](), [scripts/start_unified.sh:86-86]()

---

## Environment Variables

The `start_unified.sh` script inside the container respects several configuration variables passed by `nemotron.sh`.

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_LLM` | `true` | Enable LLM server [scripts/start_unified.sh:52-52]() |
| `ENABLE_ASR` | `true` | Enable ASR server [scripts/start_unified.sh:53-53]() |
| `ENABLE_TTS` | `true` | Enable TTS server [scripts/start_unified.sh:54-54]() |
| `LLM_MODE` | `llamacpp-q8` | Selection of LLM runtime [scripts/start_unified.sh:55-55]() |
| `LLAMA_MODEL` | (none) | Path to GGUF model [scripts/start_unified.sh:15-15]() |
| `VLLM_MODEL` | (none) | Path to HF model dir [scripts/start_unified.sh:19-19]() |
| `SERVICE_TIMEOUT` | `60` / `900` | Startup wait time [scripts/start_unified.sh:57-61]() |

**Sources:** [scripts/start_unified.sh:52-67](), [scripts/nemotron.sh:37-67]()

---

# Page: Quick Start - Cloud Deployment

# Quick Start - Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)
- [src/nemotron_speech/modal/asr_server_modal.py](src/nemotron_speech/modal/asr_server_modal.py)
- [src/nemotron_speech/modal/tts_server_modal.py](src/nemotron_speech/modal/tts_server_modal.py)
- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)

</details>



This page provides a quick-start guide for deploying the Nemotron voice agent system to the cloud using Modal and Pipecat Cloud. Modal hosts the three AI services (ASR, TTS, vLLM) as serverless functions, while Pipecat Cloud hosts the bot orchestration layer. This deployment mode enables horizontal scaling and eliminates the need for local GPU hardware.

For detailed configuration, architecture, and troubleshooting, see [Cloud Deployment](). For local deployment instead, see [Quick Start - Local Deployment]().

## Deployment Overview

Cloud deployment separates the system into independent components:

```mermaid
graph TB
    subgraph "Local Machine"
        Dev["Developer"]
        ModalCLI["modal CLI"]
        PipecatCLI["pipecat CLI"]
        Docker["Docker"]
    end
    
    subgraph "Modal Platform"
        ASRDeploy["ASR Deployment<br/>asr_server_modal.py<br/>~30s cold start"]
        TTSDeploy["TTS Deployment<br/>tts_server_modal.py<br/>~60s cold start"]
        VLLMDeploy["vLLM Deployment<br/>vllm_modal.py<br/>~3min cold start"]
    end
    
    subgraph "Pipecat Cloud"
        BotAgent["Bot Agent<br/>bot_modal.py / bot_vllm.py<br/>Dockerfile.bot"]
        Secrets["Secret Set<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
    end
    
    subgraph "Alternative: Local Bot"
        LocalBot["bot_modal.py<br/>modal.Cls.from_name()<br/>modal.Function.from_name()"]
    end
    
    Dev -->|"modal deploy"| ModalCLI
    ModalCLI --> ASRDeploy
    ModalCLI --> TTSDeploy
    ModalCLI --> VLLMDeploy
    
    Dev -->|"docker build"| Docker
    Docker --> BotAgent
    
    Dev -->|"pipecat cloud deploy"| PipecatCLI
    PipecatCLI --> BotAgent
    
    BotAgent --> Secrets
    Secrets -.->|"wss://"| ASRDeploy
    Secrets -.->|"https://"| VLLMDeploy
    Secrets -.->|"wss://"| TTSDeploy
    
    LocalBot -.->|"queries endpoints"| ASRDeploy
    LocalBot -.->|"queries endpoints"| VLLMDeploy
    LocalBot -.->|"queries endpoints"| TTSDeploy
```

**Sources:** [pipecat_bots/modal/bot_modal.py:3-12](), [src/nemotron_speech/modal/asr_server_modal.py:1-12](), [src/nemotron_speech/modal/tts_server_modal.py:1-9](), [src/nemotron_speech/modal/vllm_modal.py:1-7]()

## Prerequisites

### Required Accounts and Tools

| Requirement | Purpose | Setup Link |
|-------------|---------|------------|
| Modal account | Host AI services | https://www.modal.com |
| Pipecat Cloud account (optional) | Host bot agent | https://pipecat.daily.co/ |
| Docker | Build bot image | https://docker.com |
| `uv` package manager | Install dependencies | https://github.com/astral-sh/uv |

### Install Dependencies

```bash
# Install Modal and bot dependencies
uv sync --extra modal --extra bot

# Authenticate with Modal
modal setup

# Authenticate with Pipecat Cloud (if using)
pipecat cloud auth login
```

## Modal Service Deployment

Deploy the three AI services to Modal as independent serverless functions. Each service will receive a unique HTTPS/WSS endpoint.

### Deploy ASR Service

```bash
modal deploy -m src.nemotron_speech.modal.asr_server_modal
```

This deploys `NemotronASRModel` as a Modal class with WebSocket support [src/nemotron_speech/modal/asr_server_modal.py:142-143](). The deployment name is `nemotron-asr-server` [src/nemotron_speech/modal/asr_server_modal.py:25]().

**Cold start time:** ~30 seconds  
**GPU:** L40S [src/nemotron_speech/modal/asr_server_modal.py:138]()  
**Model:** `nvidia/nemotron-speech-streaming-en-0.6b` [src/nemotron_speech/modal/asr_server_modal.py:31]()

### Deploy TTS Service

```bash
modal deploy -m src.nemotron_speech.modal.tts_server_modal
```

This deploys `MagpieTTSServer` as a Modal class [src/nemotron_speech/modal/tts_server_modal.py:231](). The deployment name is `magpie-tts-server` [src/nemotron_speech/modal/tts_server_modal.py:23]().

**Cold start time:** ~60 seconds  
**GPU:** A100 [src/nemotron_speech/modal/tts_server_modal.py:227]()  
**Model:** `nvidia/magpie_tts_multilingual_357m` [src/nemotron_speech/modal/tts_server_modal.py:234]()

### Deploy vLLM Service

```bash
modal deploy -m src.nemotron_speech.modal.vllm_modal
```

This deploys the `serve` function as a Modal function with an OpenAI-compatible API [src/nemotron_speech/modal/vllm_modal.py:58-59](). The deployment name is `nemotron-nano-vllm` [src/nemotron_speech/modal/vllm_modal.py:34]().

**Cold start time:** ~3 minutes  
**GPU:** B200 (default config) [src/nemotron_speech/modal/vllm_modal.py:46]()  
**Model:** `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` [src/nemotron_speech/modal/vllm_modal.py:9]()

### Service Deployment Summary

| Service | Module Path | Deployment Name | Class/Function | Endpoint Pattern | GPU |
|---------|-------------|-----------------|----------------|------------------|-----|
| ASR | `src.nemotron_speech.modal.asr_server_modal` | `nemotron-asr-server` | `NemotronASRModel` | `wss://` | L40S |
| TTS | `src.nemotron_speech.modal.tts_server_modal` | `magpie-tts-server` | `MagpieTTSServer` | `wss://` | A100 |
| vLLM | `src.nemotron_speech.modal.vllm_modal` | `nemotron-nano-vllm` | `serve` | `https://` | B200 |

**Sources:** [src/nemotron_speech/modal/asr_server_modal.py:25-142](), [src/nemotron_speech/modal/tts_server_modal.py:23-231](), [src/nemotron_speech/modal/vllm_modal.py:34-59]()

## Testing with bot_modal.py

Once services are deployed, test the complete system using `bot_modal.py`, which runs locally but connects to Modal services:

```bash
uv run pipecat_bots/modal/bot_modal.py
```

### How bot_modal.py Discovers Endpoints

```mermaid
graph LR
    BotModal["bot_modal.py"]
    
    subgraph "Dynamic Endpoint Discovery"
        ASRQuery["modal.Cls.from_name()<br/>'nemotron-asr-server'<br/>'NemotronASRModel'"]
        TTSQuery["modal.Cls.from_name()<br/>'magpie-tts-server'<br/>'MagpieTTSServer'"]
        VLLMQuery["modal.Function.from_name()<br/>'nemotron-nano-vllm'<br/>'serve'"]
    end
    
    subgraph "Environment Variable Override"
        ASREnv["NVIDIA_ASR_URL"]
        LLMEnv["NVIDIA_LLM_URL"]
        TTSEnv["NVIDIA_TTS_URL"]
    end
    
    BotModal --> ASRQuery
    BotModal --> TTSQuery
    BotModal --> VLLMQuery
    
    ASREnv -.->|"if set"| BotModal
    LLMEnv -.->|"if set"| BotModal
    TTSEnv -.->|"if set"| BotModal
    
    ASRQuery -->|"api.get_web_url()"| ASRURL["wss://..."]
    TTSQuery -->|"api.get_web_url()"| TTSURL["wss://..."]
    VLLMQuery -->|"get_web_url() + '/v1'"| LLMURL["https://.../v1"]
```

The bot automatically queries Modal for deployed endpoints at runtime using `modal.Cls.from_name()` and `modal.Function.from_name()` [pipecat_bots/modal/bot_modal.py:54-64](). Environment variables can override these for testing or production configurations [pipecat_bots/modal/bot_modal.py:7-12]().

**Key Code Segments:**

```python
# Dynamic ASR endpoint discovery
asr_instance = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")()
NVIDIA_ASR_URL = os.getenv("NVIDIA_ASR_URL", asr_instance.api.get_web_url().replace("https://", "wss://"))

# Dynamic vLLM endpoint discovery
llm_instance = modal.Function.from_name("nemotron-nano-vllm", "serve")
NVIDIA_LLM_URL = os.getenv("NVIDIA_LLM_URL", llm_instance.get_web_url() + "/v1")

# Dynamic TTS endpoint discovery
tts_instance = modal.Cls.from_name("magpie-tts-server", "MagpieTTSServer")()
NVIDIA_TTS_URL = os.getenv("NVIDIA_TTS_URL", tts_instance.api.get_web_url())
```

**Sources:** [pipecat_bots/modal/bot_modal.py:54-64]()

## Pipecat Cloud Bot Deployment

Pipecat Cloud hosts the complete bot agent as a managed container. This approach is suitable for production deployments where you want the bot orchestration layer to scale automatically.

### Step 1: Create Secret Set

Store service URLs and API keys as secrets. These are used by `bot_modal.py` to connect to your Modal services [pipecat_bots/modal/bot_modal.py:54-64]().

```bash
pipecat cloud secrets set gdx-spark-bot-secrets \
  NVIDIA_ASR_URL=wss://your-modal-asr-endpoint \
  NVIDIA_LLM_URL=https://your-modal-vllm-endpoint/v1 \
  NVIDIA_TTS_URL=wss://your-modal-tts-endpoint
```

### Step 2: Build and Push Docker Image

Build the bot container using `Dockerfile.bot`. This image includes the necessary Pipecat components and custom services like `NVidiaWebSocketSTTService` [pipecat_bots/modal/bot_modal.py:45]() and `MagpieWebSocketTTSService` [pipecat_bots/modal/bot_modal.py:46]().

```bash
# Build image
docker build -f Dockerfile.bot -t gdx-spark-bot:latest .

# Tag and push to your registry
docker tag gdx-spark-bot:latest your-docker-repository/gdx-spark-bot:latest
docker push your-docker-repository/gdx-spark-bot:latest
```

### Step 3: Deploy to Pipecat Cloud

Deploy the bot to Pipecat Cloud, referencing the secret set and the pushed image.

```bash
pipecat cloud deploy gdx-spark-bot your-docker-repository/gdx-spark-bot:latest \
  --secrets gdx-spark-bot-secrets \
  --profile agent-1x
```

## Deployment Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Modal as "Modal Platform"
    participant Docker as "Docker Registry"
    participant PCC as "Pipecat Cloud"
    participant Client as "End User"
    
    Note over Dev,Modal: Phase 1: Deploy Services
    Dev->>Modal: modal deploy asr_server_modal
    Modal-->>Dev: ASR endpoint (wss)
    Dev->>Modal: modal deploy tts_server_modal
    Modal-->>Dev: TTS endpoint (wss)
    Dev->>Modal: modal deploy vllm_modal
    Modal-->>Dev: vLLM endpoint (https)
    
    Note over Dev,PCC: Phase 2: Deploy Bot
    Dev->>PCC: pipecat cloud secrets set
    Dev->>Docker: docker build & push
    Dev->>PCC: pipecat cloud deploy
    
    Note over Dev,Client: Phase 3: Start Session
    Dev->>PCC: pipecat cloud agent start
    PCC-->>Dev: Session URL
    Client->>PCC: Connect to session
    PCC->>Modal: Request ASR (WSS)
    PCC->>Modal: Request vLLM (HTTPS)
    PCC->>Modal: Request TTS (WSS)
```

**Sources:** [pipecat_bots/modal/bot_modal.py:54-179](), [src/nemotron_speech/modal/asr_server_modal.py:1-12]()

## Configuration Summary

### Environment Variables for bot_modal.py

| Variable | Default | Purpose |
|----------|---------|---------|
| `NVIDIA_ASR_URL` | Queried from Modal | ASR WebSocket endpoint [pipecat_bots/modal/bot_modal.py:55]() |
| `NVIDIA_LLM_URL` | Queried from Modal | vLLM API endpoint (with `/v1` suffix) [pipecat_bots/modal/bot_modal.py:57]() |
| `NVIDIA_LLM_MODEL` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | Model name/path [pipecat_bots/modal/bot_modal.py:58-61]() |
| `NVIDIA_LLM_API_KEY` | `not-needed` | API key for vLLM authentication [pipecat_bots/modal/bot_modal.py:62]() |
| `NVIDIA_TTS_URL` | Queried from Modal | TTS WebSocket endpoint [pipecat_bots/modal/bot_modal.py:64]() |

**Sources:** [pipecat_bots/modal/bot_modal.py:54-64]()

### Next Steps

- For detailed Modal configuration, see [Modal Deployment Overview]().
- For individual service architecture, see [ASR Service on Modal](), [TTS Service on Modal](), and [vLLM Service on Modal]().
- To understand bot pipeline architecture, see [Bot Implementations]().

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/streaming-pipeline-architecture.md](docs/streaming-pipeline-architecture.md)

</details>



This page provides a high-level overview of the Nemotron Voice Agent system architecture, including the three-tier design (models, services, bots), core components, and deployment modes. It establishes the conceptual framework for understanding how the system operates.

For detailed information about specific subsystems, see:
- System Architecture details: [System Architecture](#3.1)
- Model specifications and capabilities: [Core Models](#3.2)
- Deployment configurations: [Deployment Modes](#3.3)
- Service implementation details: [Services Deep Dive](#6)
- Bot implementations: [Bot Implementations](#7)

## Three-Tier Architecture

The system follows a three-tier architecture that separates concerns between model hosting, service APIs, and application orchestration:

```mermaid
graph TB
    subgraph "Tier 3: Bot Layer (Pipecat Framework)"
        bot_interleaved["bot_interleaved_streaming.py"]
        bot_vllm["bot_vllm.py"]
        bot_simple["bot_simple_vad.py"]
    end
    
    subgraph "Tier 2: Service Layer"
        asr_service["ASR Service<br/>Port 8080<br/>server.py"]
        llm_service["LLM Service<br/>Port 8000<br/>llama.cpp or vLLM"]
        tts_service["TTS Service<br/>Port 8001<br/>tts_server.py"]
    end
    
    subgraph "Tier 1: Model Layer"
        asr_model["Nemotron Speech ASR<br/>nemotron-speech-streaming-en-0.6b<br/>~2.4GB"]
        llm_model["Nemotron 3 Nano LLM<br/>30B Parameters<br/>Q4/Q8/BF16"]
        tts_model["Magpie TTS<br/>magpie_tts_multilingual_357m<br/>~1.4GB"]
    end
    
    bot_interleaved --> asr_service
    bot_interleaved --> llm_service
    bot_interleaved --> tts_service
    
    bot_vllm --> asr_service
    bot_vllm --> llm_service
    bot_vllm --> tts_service
    
    bot_simple --> asr_service
    bot_simple --> llm_service
    bot_simple --> tts_service
    
    asr_service --> asr_model
    llm_service --> llm_model
    tts_service --> tts_model
```

**Tier 1: Model Layer** - Three NVIDIA open-source models provide the core AI capabilities. The ASR model converts speech to text, the LLM generates conversational responses, and the TTS model synthesizes speech output. Models are loaded from HuggingFace and can be quantized (Q4, Q8) or full precision (BF16).

**Tier 2: Service Layer** - Each model is wrapped in a service that provides network APIs. Services handle protocol details, streaming, batching, and resource management. They expose WebSocket or HTTP endpoints that isolate bot code from model implementation details.

**Tier 3: Bot Layer** - The Pipecat framework orchestrates interactions between services through a pipeline of processors. Bots handle conversation flow, context management, turn-taking, and metrics collection. Three bot variants optimize for different hardware configurations and latency requirements.

**Sources:** [README.md:5-8](), [README.md:185-193](), [docs/streaming-pipeline-architecture.md:18-21]()

## Core Components and Code Entities

The following diagram maps high-level components to their primary code entities:

```mermaid
graph LR
    subgraph "ASR Components"
        asr_server["src/nemotron_speech/server.py<br/>NemotronASRServer"]
        asr_client["pipecat_bots/nvidia_stt.py<br/>NVidiaWebSocketSTTService"]
        asr_modal["src/nemotron_speech/modal/<br/>asr_server_modal.py<br/>NemotronASRModel"]
    end
    
    subgraph "LLM Components"
        llm_buffered["pipecat_bots/<br/>llama_cpp_buffered_llm.py<br/>LlamaCppBufferedLLMService"]
        llm_vllm["src/nemotron_speech/modal/<br/>vllm_modal.py<br/>serve()"]
        sentence_buffer["pipecat_bots/<br/>sentence_buffer.py<br/>SentenceBuffer"]
    end
    
    subgraph "TTS Components"
        tts_server["src/nemotron_speech/tts_server.py<br/>MagpieTTSServer"]
        tts_client["pipecat_bots/<br/>magpie_websocket_tts.py<br/>MagpieWebSocketTTSService"]
        tts_modal["src/nemotron_speech/modal/<br/>tts_server_modal.py"]
    end
    
    subgraph "Pipeline Components"
        vad["SileroVADAnalyzer"]
        smart_turn["LocalSmartTurnAnalyzerV3"]
        context["LLMContextAggregatorPair"]
        v2v["pipecat_bots/v2v_metrics.py<br/>V2VMetricsProcessor"]
    end
    
    subgraph "Container Management"
        nemotron_sh["scripts/nemotron.sh"]
        start_unified["scripts/start_unified.sh"]
        dockerfile["Dockerfile.unified"]
    end
    
    asr_client --> asr_server
    asr_client --> asr_modal
    
    llm_buffered --> sentence_buffer
    
    tts_client --> tts_server
```

**Sources:** [docs/streaming-pipeline-architecture.md:7-21](), [README.md:68-76](), [README.md:206-222]()

## Service Communication Protocols

Each service tier uses a different communication protocol optimized for its specific requirements:

| Service | Protocol | Port | Client Class | Server Class |
|---------|----------|------|-------------|--------------|
| ASR | WebSocket | 8080 | `NVidiaWebSocketSTTService` | `NemotronASRServer` |
| LLM | HTTP (llamacpp) / HTTP (vLLM) | 8000 | `LlamaCppBufferedLLMService` / OpenAI client | llama.cpp server / vLLM |
| TTS | WebSocket | 8001 | `MagpieWebSocketTTSService` | `MagpieTTSServer` |

**ASR Protocol**: Bidirectional WebSocket streaming. Audio flows as 16-bit PCM at 16kHz from bot to service. Transcripts return as JSON with `{"type": "transcript", "text": "...", "is_final": bool}`. Control messages include soft reset (`finalize=False`) and hard reset (`finalize=True`) for state management. [docs/streaming-pipeline-architecture.md:58-62]()

**LLM Protocol**: HTTP with streaming responses. In llamacpp mode, uses custom `/completion` endpoint with buffered output (24 tokens first segment, 32 tokens subsequent). In vLLM mode, uses OpenAI-compatible `/v1/chat/completions` endpoint. Both support Server-Sent Events for token-by-token streaming. [docs/streaming-pipeline-architecture.md:33-35]()

**TTS Protocol**: WebSocket with adaptive mode control. Supports initialization messages, text submission with `mode: "stream"/"batch"`, and binary audio chunk delivery at 16-bit PCM 22kHz. Status messages include `segment_complete` with timing information. [docs/streaming-pipeline-architecture.md:37-39]()

**Sources:** [README.md:206-222](), [docs/streaming-pipeline-architecture.md:58-135]()

## Deployment Architecture

The system supports three deployment modes, each with different trade-offs:

```mermaid
graph TB
    subgraph "Local Deployment"
        unified["Unified Docker Container<br/>nemotron-unified:cuda13"]
        nemotron_script["scripts/nemotron.sh<br/>Container Manager"]
        start_script["scripts/start_unified.sh<br/>Service Launcher"]
        
        nemotron_script --> unified
        unified --> start_script
        start_script --> local_asr["ASR: 8080"]
        start_script --> local_llm["LLM: 8000<br/>Q8/Q4/vLLM modes"]
        start_script --> local_tts["TTS: 8001"]
    end
    
    subgraph "Modal Cloud Deployment"
        modal_asr["modal.Cls<br/>asr_server_modal.py<br/>~30s cold start"]
        modal_vllm["modal.Function<br/>vllm_modal.py<br/>~3min cold start"]
        modal_tts["modal.Cls<br/>tts_server_modal.py<br/>~60s cold start"]
    end
    
    subgraph "Pipecat Cloud Deployment"
        pcc_image["Dockerfile.bot<br/>Bot Container"]
        pcc_secrets["Secret Set<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
        pcc_agent["pipecat cloud deploy<br/>Managed Agent"]
        
        pcc_image --> pcc_agent
        pcc_secrets --> pcc_agent
    end
    
    bot_local["bot_interleaved_streaming.py<br/>Local Execution"]
    bot_modal["pipecat_bots/modal/bot_modal.py"]
    
    bot_local --> local_asr
    bot_local --> local_llm
    bot_local --> local_tts
    
    bot_modal --> modal_asr
    bot_modal --> modal_vllm
    bot_modal --> modal_tts
    
    pcc_agent --> modal_asr
    pcc_agent --> modal_vllm
    pcc_agent --> modal_tts
```

**Local Deployment**: All services run in a single Docker container (`nemotron-unified:cuda13`) managed by [scripts/nemotron.sh](). Built for CUDA 13.1/Blackwell with PyTorch, NeMo, vLLM, and llama.cpp compiled from source. Build time is 2-3 hours. Supports three LLM modes: `llamacpp-q8` (32GB VRAM), `llamacpp-q4` (16GB VRAM for RTX 5090), and `vllm` (72GB VRAM for multi-GPU). [README.md:16-45]()

**Modal Cloud Deployment**: Services deployed as independent Modal functions/classes. Each service has its own GPU allocation and cold-start characteristics. ASR uses L40S with ~30s cold start, TTS uses A100 with ~60s cold start, vLLM uses A100 with ~3min cold start. [README.md:47-83]()

**Pipecat Cloud Deployment**: Entire bot packaged as a managed agent using [Dockerfile.bot](). Service URLs stored in secret sets. Supports scaling configuration with `min_agents` parameter. Deployed via `pipecat cloud deploy` command. [README.md:86-183]()

**Sources:** [README.md:16-183](), [README.md:280-292]()

## Pipeline Data Flow

The Pipecat pipeline processes audio frames through sequential processors:

```mermaid
graph LR
    audio_in["Audio Input<br/>User Speech"]
    transport["Transport<br/>Daily/Twilio/WebRTC"]
    
    rtvi["RTVIProcessor"]
    vad["SileroVADAnalyzer<br/>stop_secs: 0.2"]
    smart_turn["LocalSmartTurnAnalyzerV3"]
    stt["NVidiaWebSocketSTTService"]
    
    context_user["LLMContextAggregator<br/>.user()"]
    timing["ContextTimingWrapper"]
    llm["LlamaCppBufferedLLMService<br/>or OpenAI (vLLM)"]
    
    sentence["SentenceBuffer<br/>or SentenceAggregator"]
    tts["MagpieWebSocketTTSService"]
    v2v["V2VMetricsProcessor"]
    context_asst["LLMContextAggregator<br/>.assistant()"]
    
    audio_out["Audio Output<br/>Bot Speech"]
    
    audio_in --> transport
    transport --> rtvi
    rtvi --> vad
    vad --> smart_turn
    smart_turn --> stt
    stt --> context_user
    context_user --> timing
    timing --> llm
    llm --> sentence
    sentence --> tts
    tts --> v2v
    v2v --> context_asst
    context_asst --> audio_out
```

The pipeline implements a linear frame-processing architecture where each processor transforms or augments data frames:

1. **Transport Layer** - Handles WebRTC, Daily.co, or Twilio connections [README.md:195-203]()
2. **RTVIProcessor** - Manages client protocol communication
3. **SileroVADAnalyzer** - Detects voice activity with 0.2s silence threshold [docs/streaming-pipeline-architecture.md:111]()
4. **LocalSmartTurnAnalyzerV3** - Determines when user has finished speaking
5. **NVidiaWebSocketSTTService** - Streams audio to ASR service, returns transcripts [docs/streaming-pipeline-architecture.md:10]()
6. **LLMContextAggregator.user()** - Adds user message to conversation history
7. **ContextTimingWrapper** - Logs when messages reach LLM for latency tracking
8. **LlamaCppBufferedLLMService** - Generates response with KV cache reuse [docs/streaming-pipeline-architecture.md:11]()
9. **SentenceBuffer/SentenceAggregator** - Extracts complete sentences at boundaries [docs/streaming-pipeline-architecture.md:12]()
10. **MagpieWebSocketTTSService** - Synthesizes speech with adaptive streaming [docs/streaming-pipeline-architecture.md:13]()
11. **V2VMetricsProcessor** - Measures voice-to-voice latency [docs/streaming-pipeline-architecture.md:15]()
12. **LLMContextAggregator.assistant()** - Updates history with bot response

**Sources:** [docs/streaming-pipeline-architecture.md:7-21](), [README.md:224-234]()

## Model Quantization and Variants

The system supports multiple LLM quantization levels for different hardware configurations:

| Model Variant | File Extension | VRAM Required | Use Case | Mode Flag |
|---------------|---------------|---------------|----------|-----------|
| Q4 Quantization | `Q4_0.gguf` | ~16GB | RTX 5090 single-GPU | `--mode llamacpp-q4` |
| Q8 Quantization | `Q8_0.gguf` | ~32GB | DGX Spark, default | `--mode llamacpp-q8` |
| BF16 Full Precision | HF model path | ~72GB | Multi-GPU cloud | `--mode vllm` |

**Q4/Q8 Models**: Loaded from HuggingFace repository `unsloth/Nemotron-3-Nano-30B-A3B-GGUF`. Used with llama.cpp server in single-slot mode for 100% KV cache reuse. [README.md:294-311]()

**BF16 Model**: Loaded from HuggingFace repository `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16`. Used with vLLM server for OpenAI-compatible API. [README.md:220]()

**Sources:** [README.md:294-311](), [README.md:26-37]()

## Bot Variants and Use Cases

Three bot implementations optimize for different scenarios:

| Bot File | LLM Mode | Sentence Extraction | VAD | Use Case |
|----------|----------|-------------------|-----|----------|
| `bot_interleaved_streaming.py` | `LlamaCppBufferedLLMService` | `SentenceBuffer` | SmartTurn | Lowest latency single-GPU |
| `bot_simple_vad.py` | `LlamaCppBufferedLLMService` | `SentenceBuffer` | Fixed threshold | Simple VAD alternative |
| `bot_vllm.py` | OpenAI client (vLLM) | `SentenceAggregator` | SmartTurn | Production multi-GPU |

**bot_interleaved_streaming.py**: Optimized for voice-to-voice latency. Uses buffered LLM with 100% KV cache reuse. First sentence triggers TTS immediately with fast TTFB (~370ms). Achieves ~500-700ms V2V latency. [docs/streaming-pipeline-architecture.md:27-54]()

**bot_vllm.py**: Production variant for multi-GPU deployments. Generates complete response with vLLM, then splits into sentences with `SentenceAggregator`. [README.md:193]()

**Sources:** [README.md:185-222](), [docs/streaming-pipeline-architecture.md:25-54]()

## Container and Build Architecture

The local deployment uses a comprehensive build process:

```mermaid
graph TB
    subgraph "Dockerfile.unified"
        base["Base: CUDA 13.1<br/>Blackwell sm_121"]
        pytorch["PyTorch + NVRTC<br/>Compiled from source"]
        torchaudio["torchaudio"]
        nemo["NeMo Toolkit<br/>ASR/TTS"]
        vllm_build["vLLM<br/>Multi-GPU support"]
        llamacpp_build["llama.cpp<br/>Quantized models"]
        
        base --> pytorch
        pytorch --> torchaudio
        pytorch --> nemo
        pytorch --> vllm_build
        pytorch --> llamacpp_build
    end
    
    subgraph "Runtime: scripts/start_unified.sh"
        asr_start["ASR Service<br/>python server.py"]
        llm_start["LLM Service<br/>llama.cpp or vllm"]
        tts_start["TTS Service<br/>python tts_server.py"]
    end
    
    subgraph "Management: scripts/nemotron.sh"
        start_cmd["start [--mode MODE]"]
        stop_cmd["stop"]
        status_cmd["status"]
        logs_cmd["logs [SERVICE]"]
        shell_cmd["shell"]
    end
    
    nemo --> asr_start
    llamacpp_build --> llm_start
    vllm_build --> llm_start
    nemo --> tts_start
    
    start_cmd --> asr_start
    start_cmd --> llm_start
    start_cmd --> tts_start
```

**Build Phase**: [Dockerfile.unified]() compiles all dependencies from source for CUDA 13.1 and Blackwell architecture (sm_121). Takes 2-3 hours. [README.md:24]()

**Runtime Phase**: [scripts/start_unified.sh]() launches services based on flags. Mounts HuggingFace cache for model storage. [README.md:280-292]()

**Management Interface**: [scripts/nemotron.sh]() provides unified control plane with commands for start, stop, restart, status, logs, and shell. [README.md:236-269]()

**Sources:** [README.md:16-45](), [README.md:236-269](), [README.md:280-292]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/streaming-pipeline-architecture.md](docs/streaming-pipeline-architecture.md)
- [pipecat_bots/__init__.py](pipecat_bots/__init__.py)

</details>



This document explains the overall system architecture of the Nemotron Voice Agent, describing how the three-tier design (models, services, bots) interacts through the Pipecat framework. For deployment-specific details, see [Deployment Modes](#3.3). For deep dives into individual services, see [Services Deep Dive](#6). For bot implementation patterns, see [Bot Implementations](#7).

## Overview

The Nemotron Voice Agent implements a **three-tier architecture** that separates AI model inference, service APIs, and conversation orchestration into distinct layers. This separation enables flexible deployment strategies while maintaining a consistent programming model.

**Sources:** [README.md:1-22](), [README.md:314-316]()

## Three-Tier Architecture

The system consists of three distinct tiers that communicate via network protocols:

```mermaid
graph TB
    subgraph "Tier 1: Model Layer"
        ASR_Model["Nemotron Speech ASR<br/>0.6B parameters<br/>~2.4GB"]
        LLM_Model["Nemotron 3 Nano LLM<br/>30B parameters<br/>Q4/Q8/BF16 variants"]
        TTS_Model["Magpie TTS<br/>357M parameters<br/>~1.4GB"]
    end
    
    subgraph "Tier 2: Service Layer"
        ASR_Server["ASR Service<br/>src/nemotron_speech/server.py<br/>WebSocket :8080<br/>/health endpoint"]
        LLM_Server["LLM Service<br/>llama.cpp or vLLM<br/>HTTP :8000<br/>/completion or /v1/chat/completions"]
        TTS_Server["TTS Service<br/>src/nemotron_speech/tts_server.py<br/>WebSocket :8001<br/>/ws/tts/stream"]
    end
    
    subgraph "Tier 3: Bot Layer (Pipecat Framework)"
        Pipeline["Pipeline<br/>Sequential frame processors"]
        Transport["Transport<br/>Daily/Twilio/WebRTC"]
        
        subgraph "Core Processors"
            STT["NVidiaWebSocketSTTService<br/>pipecat_bots/nvidia_stt.py"]
            LLM_Client["LlamaCppBufferedLLMService<br/>or OpenAILLMService<br/>pipecat_bots/llama_cpp_buffered_llm.py"]
            TTS_Client["MagpieWebSocketTTSService<br/>pipecat_bots/magpie_websocket_tts.py"]
            VAD["SileroVADAnalyzer<br/>Detects speech boundaries"]
            SmartTurn["LocalSmartTurnAnalyzerV3<br/>Turn-taking logic"]
            Context["LLMContextAggregatorPair<br/>Conversation history"]
        end
        
        Transport --> Pipeline
        Pipeline --> STT
        Pipeline --> VAD
        Pipeline --> SmartTurn
        Pipeline --> Context
        Pipeline --> LLM_Client
        Pipeline --> TTS_Client
    end
    
    ASR_Model -.loads.-> ASR_Server
    LLM_Model -.loads.-> LLM_Server
    TTS_Model -.loads.-> TTS_Server
    
    STT -->|"WebSocket<br/>16-bit PCM audio"| ASR_Server
    LLM_Client -->|"HTTP POST<br/>JSON prompt"| LLM_Server
    TTS_Client -->|"WebSocket<br/>JSON text"| TTS_Server
```

**Tier 1 (Model Layer):** Three NVIDIA open-source models provide AI capabilities. Models are loaded into GPU memory by service processes.

**Tier 2 (Service Layer):** HTTP and WebSocket servers expose model inference via network APIs. Services run as independent processes, either in Docker containers, Modal serverless functions, or cloud deployments.

**Tier 3 (Bot Layer):** Pipecat framework orchestrates conversation flow by connecting services through a pipeline of frame processors. Each bot variant implements a different pipeline configuration optimized for specific use cases.

**Sources:** [README.md:1-10](), [README.md:185-194](), [README.md:224-235](), [README.md:272-279](), [docs/streaming-pipeline-architecture.md:10-21]()

## Service Layer Architecture

The service layer wraps AI models with network-accessible APIs. Each service runs independently and can scale horizontally:

| Service | Protocol | Default Port | Implementation | Purpose |
|---------|----------|--------------|----------------|---------|
| ASR | WebSocket | 8080 | `src/nemotron_speech/server.py` | Streaming speech-to-text |
| TTS | WebSocket + HTTP | 8001 | `src/nemotron_speech/tts_server.py` | Text-to-speech synthesis |
| LLM | HTTP | 8000 | llama.cpp or vLLM | Text generation |

### Service Communication Patterns

```mermaid
sequenceDiagram
    participant Bot as "Bot (Pipecat Pipeline)"
    participant ASR as "ASR Service<br/>src/nemotron_speech/server.py"
    participant LLM as "LLM Service<br/>llama.cpp/vLLM"
    participant TTS as "TTS Service<br/>src/nemotron_speech/tts_server.py"
    
    Note over Bot,TTS: "Audio input arrives from user"
    
    Bot->>ASR: "WebSocket: binary audio chunks<br/>16-bit PCM @ 16kHz"
    
    loop "Continuous transcription"
        ASR-->>Bot: "JSON: {type: transcript,<br/>text: ..., is_final: false}"
    end
    
    Bot->>ASR: "JSON: {type: reset,<br/>finalize: true}"
    ASR-->>Bot: "JSON: {type: transcript,<br/>is_final: true}"
    
    Bot->>LLM: "HTTP POST /completion<br/>or /v1/chat/completions<br/>JSON: {prompt: ..., stream: true}"
    
    loop "Token generation"
        LLM-->>Bot: "SSE: data: {content: token}"
    end
    
    Bot->>TTS: "WebSocket: JSON: {type: init,<br/>voice: aria, language: en}"
    Bot->>TTS: "JSON: {type: text,<br/>text: ..., mode: stream}"
    
    loop "Audio synthesis"
        TTS-->>Bot: "Binary: audio chunks<br/>16-bit PCM @ 22kHz"
    end
    
    TTS-->>Bot: "JSON: {type: segment_complete}"
```

The service layer uses distinct protocols optimized for each task:
- **ASR:** Bidirectional WebSocket for low-latency audio streaming and transcript delivery. It uses `shift_frames` of 16 (160ms) for inference [docs/streaming-pipeline-architecture.md:100]().
- **LLM:** HTTP with Server-Sent Events for token-by-token streaming responses.
- **TTS:** WebSocket for adaptive streaming with mode switching (fast TTFB first chunk, quality subsequent) [docs/streaming-pipeline-architecture.md:37-39]().

**Sources:** [README.md:272-279](), [docs/streaming-pipeline-architecture.md:18-21](), [docs/streaming-pipeline-architecture.md:60-62]()

## Bot Layer Architecture

The bot layer uses Pipecat's frame-based pipeline architecture to orchestrate services. Each bot implements a `Pipeline` containing sequential `FrameProcessor` instances:

```mermaid
graph LR
    Input["Transport.input()<br/>Audio/control frames"]
    RTVI["RTVIProcessor<br/>Client protocol"]
    STT["NVidiaWebSocketSTTService<br/>pipecat_bots/nvidia_stt.py"]
    ContextUser["LLMContextAggregatorPair.user()<br/>Add user message"]
    LLM["LlamaCppBufferedLLMService<br/>or OpenAILLMService"]
    TTS["MagpieWebSocketTTSService<br/>pipecat_bots/magpie_websocket_tts.py"]
    V2V["V2VMetricsProcessor<br/>pipecat_bots/v2v_metrics.py"]
    Output["Transport.output()<br/>Audio playback"]
    ContextAsst["LLMContextAggregatorPair.assistant()<br/>Add bot response"]
    
    Input --> RTVI
    RTVI --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> TTS
    TTS --> V2V
    V2V --> Output
    Output --> ContextAsst
```

### Frame Processing Flow

Pipecat processes data as **frames** flowing through the pipeline. Key frame types defined in `pipecat_bots/frames.py` and standard Pipecat:

| Frame Type | Purpose | Generated By |
|------------|---------|--------------|
| `AudioRawFrame` | Raw audio data | Transport input, TTS service |
| `TranscriptionFrame` | Transcribed text | STT service |
| `LLMMessagesFrame` | Conversation context | Context aggregators |
| `TextFrame` | Generated text tokens | LLM service |
| `TTSAudioRawFrame` | Synthesized audio | TTS service |
| `ChunkedLLMContinueGenerationFrame` | Signal for buffered LLM generation | `pipecat_bots/frames.py` |

Processors intercept frames, perform operations, and push modified/new frames downstream. This design enables modular composition and easy substitution of components.

**Sources:** [docs/streaming-pipeline-architecture.md:14-16](), [docs/streaming-pipeline-architecture.md:31]()

## Pipeline Processor Components

The bot layer combines standard Pipecat processors with custom implementations:

### Standard Pipecat Processors

```mermaid
graph TB
    subgraph "Audio Analysis"
        VAD["SileroVADAnalyzer<br/>Voice activity detection<br/>stop_secs: 0.2"]
        SmartTurn["LocalSmartTurnAnalyzerV3<br/>Sophisticated turn-taking"]
    end
    
    subgraph "Context Management"
        LLMContext["LLMContext<br/>Message history storage"]
        Aggregator["LLMContextAggregatorPair<br/>.user() + .assistant()<br/>Update conversation"]
    end
    
    subgraph "Monitoring"
        RTVI["RTVIProcessor<br/>Client protocol"]
        Metrics["V2VMetricsProcessor<br/>Voice-to-voice latency<br/>pipecat_bots/v2v_metrics.py"]
        AudioBuffer["AudioBufferProcessor<br/>Optional recording"]
    end
    
    VAD --> SmartTurn
    SmartTurn -.triggers.-> Aggregator
    LLMContext --> Aggregator
    Metrics --> AudioBuffer
```

### Custom Service Integrations

```mermaid
graph TB
    subgraph "Custom Services (pipecat_bots/)"
        STT["NVidiaWebSocketSTTService<br/>nvidia_stt.py<br/>WebSocket client<br/>Soft/hard reset support"]
        
        LLM_Buffered["LlamaCppBufferedLLMService<br/>llama_cpp_buffered_llm.py<br/>Single-slot operation<br/>Sentence-boundary streaming"]
        
        TTS_WS["MagpieWebSocketTTSService<br/>magpie_websocket_tts.py<br/>Adaptive mode switching"]
        
        SentenceBuffer["SentenceBuffer<br/>sentence_buffer.py<br/>Extract complete sentences<br/>Enable early TTS start"]
    end
    
    STT --> LLM_Buffered
    LLM_Buffered --> SentenceBuffer
    SentenceBuffer --> TTS_WS
```

**Sources:** [docs/streaming-pipeline-architecture.md:10-15](), [docs/streaming-pipeline-architecture.md:33-35](), [docs/streaming-pipeline-architecture.md:108-112]()

## Bot Variants

Three bot implementations provide different optimization strategies:

| Bot | File | LLM Strategy | TTS Mode | Use Case |
|-----|------|--------------|----------|----------|
| Interleaved Streaming | `pipecat_bots/bot_interleaved_streaming.py` | `LlamaCppBufferedLLMService`<br/>Single-slot, 100% KV cache reuse | `MagpieWebSocketTTSService`<br/>Adaptive (streaming → batch) | Single-GPU latency optimization<br/>~500-700ms V2V |
| vLLM Production | `pipecat_bots/bot_vllm.py` | `OpenAILLMService`<br/>vLLM backend<br/>BF16 multi-GPU | `MagpieWebSocketTTSService`<br/>Batch mode | Production multi-GPU cloud deployment |
| Simple VAD | `pipecat_bots/bot_simple_vad.py` | Same as Interleaved | Same as Interleaved | Fixed VAD threshold |

### Bot Configuration Mapping

```mermaid
graph TB
    subgraph "bot_interleaved_streaming.py"
        Config1["Environment Variables:<br/>NVIDIA_ASR_URL=ws://localhost:8080<br/>NVIDIA_LLAMA_CPP_URL=http://localhost:8000<br/>NVIDIA_TTS_URL=http://localhost:8001"]
        
        Services1["Service Instances:<br/>NVidiaWebSocketSTTService<br/>LlamaCppBufferedLLMService<br/>MagpieWebSocketTTSService"]
        
        Params1["Optimization Parameters:<br/>100% KV cache reuse<br/>Adaptive TTS mode<br/>Sentence boundary streaming"]
    end
    
    Config1 --> Services1
    Services1 --> Params1
```

The key architectural difference between bot variants is the **LLM service configuration**:
- `bot_interleaved_streaming.py` uses `LlamaCppBufferedLLMService` for single-slot operation with sentence-boundary streaming [docs/streaming-pipeline-architecture.md:11]().
- `bot_vllm.py` uses standard `OpenAILLMService` with vLLM backend for multi-GPU inference [README.md:193]().
- Both integrate the same ASR and TTS services with identical protocols.

**Sources:** [README.md:185-194](), [README.md:205-223](), [docs/streaming-pipeline-architecture.md:27-40]()

## Deployment Architecture Mapping

The three-tier architecture maps to different deployment configurations:

```mermaid
graph TB
    subgraph "Local Deployment (Unified Container)"
        Container["Docker Container<br/>nemotron-unified:cuda13<br/>Dockerfile.unified"]
        
        ASR_Local["ASR Service Process<br/>Port 8080<br/>src/nemotron_speech/server.py"]
        LLM_Local["LLM Service Process<br/>Port 8000<br/>llama.cpp or vLLM"]
        TTS_Local["TTS Service Process<br/>Port 8001<br/>src/nemotron_speech/tts_server.py"]
        
        Container --> ASR_Local
        Container --> LLM_Local
        Container --> TTS_Local
    end
    
    subgraph "Bot Process (Host)"
        BotLocal["uv run pipecat_bots/bot_*.py<br/>Connects to localhost services"]
    end
    
    BotLocal -->|"ws://localhost:8080"| ASR_Local
    BotLocal -->|"http://localhost:8000"| LLM_Local
    BotLocal -->|"http://localhost:8001"| TTS_Local
```

```mermaid
graph TB
    subgraph "Modal Cloud Deployment"
        ASR_Modal["modal.Cls: NemotronASRModel<br/>src/nemotron_speech/modal/asr_server_modal.py"]
        
        LLM_Modal["modal.Function: serve<br/>src/nemotron_speech/modal/vllm_modal.py"]
        
        TTS_Modal["modal.Cls: MagpieTTSServer<br/>src/nemotron_speech/modal/tts_server_modal.py"]
    end
    
    subgraph "Bot Execution Options"
        BotModalLocal["Local: pipecat_bots/modal/bot_modal.py<br/>Connects to Modal services"]
        
        BotPCC["Pipecat Cloud Agent<br/>Dockerfile.bot<br/>Secret set with service URLs"]
    end
    
    BotModalLocal -.queries.-> ASR_Modal
    BotModalLocal -.queries.-> LLM_Modal
    BotModalLocal -.queries.-> TTS_Modal
    
    BotPCC -->|"HTTPS/WSS"| ASR_Modal
    BotPCC -->|"HTTPS"| LLM_Modal
    BotPCC -->|"HTTPS/WSS"| TTS_Modal
```

### Deployment Mode Characteristics

| Aspect | Local Unified | Modal Serverless | Pipecat Cloud |
|--------|--------------|------------------|---------------|
| Service Packaging | Single container | Independent Modal functions | Bot in container, services separate |
| Service Discovery | Fixed localhost ports | Modal internal routing | Environment variables (secrets) |
| Scaling | Single machine | Serverless per-service | Bot scales, services external |
| Management | `./scripts/nemotron.sh` | `modal deploy` | `pipecat cloud deploy` |

**Sources:** [README.md:16-46](), [README.md:47-84](), [README.md:86-183](), [README.md:236-270]()

## Summary

The Nemotron Voice Agent implements a clean three-tier architecture:

1. **Model Layer:** NVIDIA open-source models (ASR 0.6B, LLM 30B, TTS 357M).
2. **Service Layer:** Network-accessible inference servers (WebSocket for ASR/TTS, HTTP for LLM).
3. **Bot Layer:** Pipecat frame-processing pipelines orchestrating service calls.

This separation enables:
- **Flexible deployment:** Services can run in unified containers, serverless functions, or managed cloud environments.
- **Independent scaling:** Each service scales based on its resource requirements.
- **Modular development:** Bot implementations can be swapped without changing service APIs.
- **Protocol standardization:** WebSocket for streaming, HTTP for request/response.

The architecture achieves voice-to-voice latencies of ~500-700ms through careful optimization of service communication patterns, frame processing pipelines, and adaptive streaming modes.

**Sources:** [README.md:1-22](), [README.md:185-194](), [docs/streaming-pipeline-architecture.md:27-40]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



## Purpose and Scope

This page describes the three NVIDIA open-source models that power the voice agent system: **Nemotron Speech ASR**, **Nemotron 3 Nano LLM**, and **Magpie TTS**. It covers model characteristics, parameters, memory requirements, quantization variants, and acquisition methods.

The system is designed to run these models in a low-latency pipeline, either locally using a unified container or distributed via Modal/Pipecat Cloud.

## Model Architecture Overview

The voice agent system uses three specialized models in a sequential pipeline. The flow transitions from audio PCM to text tokens and back to audio PCM.

### Data Flow and Entity Mapping

The following diagram bridges the logical model space to the specific code entities and repositories used in the project.

```mermaid
graph LR
    subgraph "Input [16kHz PCM]"
        UserAudio["Audio Stream"]
    end
    
    subgraph "ASR: Nemotron Speech"
        ASR_Server["ASRServer<br/>(src/nemotron_speech/server.py)"]
        ASR_Model["nvidia/nemotron-speech-streaming-en-0.6b"]
        ASR_Server --> ASR_Model
    end
    
    subgraph "LLM: Nemotron 3 Nano"
        LLM_Service["LlamaCppBufferedLLMService<br/>OR<br/>vLLM (Modal)"]
        LLM_Weights["unsloth/Nemotron-3-Nano-30B-A3B-GGUF<br/>(Q4/Q8)"]
        LLM_Service --> LLM_Weights
    end
    
    subgraph "TTS: Magpie"
        TTS_Service["MagpieWebSocketTTSService<br/>(pipecat_bots/magpie_websocket_tts.py)"]
        TTS_Model["nvidia/magpie_tts_multilingual_357m"]
        TTS_Service --> TTS_Model
    end
    
    subgraph "Output [22kHz PCM]"
        BotAudio["Audio Stream"]
    end
    
    UserAudio --> ASR_Server
    ASR_Server -->|"Text transcript"| LLM_Service
    LLM_Service -->|"Generated response"| TTS_Service
    TTS_Service --> BotAudio
```

**Sources:** [README.md:5-8](), [src/nemotron_speech/server.py:27-28](), [pipecat_bots/magpie_websocket_tts.py:180-188](), [README.md:296-303]()

## Model Comparison Table

| Model | Parameters | Size on Disk | Primary Capability | Language Support | Auto-Download |
|-------|------------|--------------|-------------------|------------------|---------------|
| Nemotron Speech ASR | 0.6B | ~2.4GB | Streaming speech-to-text | English | Yes |
| Nemotron 3 Nano LLM (Q4) | 30B | ~16GB | Text generation | Multilingual | No |
| Nemotron 3 Nano LLM (Q8) | 30B | ~32GB | Text generation | Multilingual | No |
| Nemotron 3 Nano LLM (BF16) | 30B | ~72GB | Text generation | Multilingual | No |
| Magpie TTS | 357M | ~1.4GB | Text-to-speech | Multilingual | Yes |

**Sources:** [README.md:296-303]()

## Nemotron Speech ASR (0.6B)

### Model Specifications

The Nemotron Speech ASR model is a 0.6 billion parameter streaming automatic speech recognition model optimized for real-time inference with low latency. It is implemented in the `ASRServer` class [src/nemotron_speech/server.py:73-74]().

| Property | Value |
|----------|-------|
| Parameters | 0.6B |
| Model Size | ~2.4GB |
| Architecture | Encoder-decoder with cache management |
| Input Format | 16-bit PCM audio at 16kHz [src/nemotron_speech/server.py:88-89]() |
| Latency Target | ~160ms chunks (recommended) [src/nemotron_speech/server.py:32-33]() |

### Key Implementation Details

The model uses a specific attention context for streaming. In `load_model()`, the system configures the `att_context_size` to `[70, right_context]`, where `right_context` defaults to 1 for ~160ms latency [src/nemotron_speech/server.py:131-132]().

It also enforces **greedy decoding** to ensure compatibility with Blackwell GPUs and deterministic output [src/nemotron_speech/server.py:134-145]().

**Sources:** [src/nemotron_speech/server.py:27-35](), [src/nemotron_speech/server.py:107-150]()

## Nemotron 3 Nano LLM (30B)

### Model Specifications

The Nemotron 3 Nano LLM is a 30 billion parameter language model. The system supports two primary backends: `llama.cpp` for quantized local execution and `vLLM` for full precision or cloud execution.

| Property | Value |
|----------|-------|
| Parameters | 30B |
| Architecture | Decoder-only transformer |
| Context Length | 16,384 tokens |
| Quantization | Q4_0, Q8_0 (GGUF), or BF16 (Full) |

### Quantization and VRAM Mapping

The project maps specific hardware targets to model variants to ensure the 30B parameter model fits in VRAM.

```mermaid
graph TB
    subgraph "VRAM Allocation & Entities"
        RTX5090["RTX 5090 (24GB)<br/>Q4_0.gguf<br/>~16GB VRAM"]
        DGXSpark["DGX Spark (32GB+)<br/>Q8_0.gguf<br/>~32GB VRAM"]
        CloudGPU["Cloud (A100/H100)<br/>BF16 Weights<br/>~72GB VRAM"]
    end
    
    subgraph "Backend Classes"
        LlamaCpp["LlamaCppBufferedLLMService<br/>(Single-Slot KV Cache)"]
        VLLM["vLLM Service<br/>(Tensor Parallelism)"]
    end
    
    RTX5090 --> LlamaCpp
    DGXSpark --> LlamaCpp
    CloudGPU --> VLLM
```

**Sources:** [README.md:29-37](), [README.md:296-303](), [README.md:243]()

### Backend Differences

- **llama.cpp**: Used for `llamacpp-q4` and `llamacpp-q8` modes. It utilizes a custom buffered implementation to manage sentence boundaries [README.md:191-193]().
- **vLLM**: Used for the `vllm` mode, typically requiring ~72GB VRAM. It is the preferred choice for multi-GPU setups and Modal deployments [README.md:35-37]().

## Magpie TTS (357M)

### Model Specifications

The Magpie TTS model is a 357 million parameter multilingual model. It is integrated via the `MagpieWebSocketTTSService` [pipecat_bots/magpie_websocket_tts.py:147-148]().

| Property | Value |
|----------|-------|
| Parameters | 357M |
| Sample Rate | 22kHz (22000Hz) [pipecat_bots/magpie_websocket_tts.py:59-59]() |
| Architecture | Acoustic model + HiFi-GAN vocoder |
| Languages | en, es, de, fr, vi, it, zh [pipecat_bots/magpie_websocket_tts.py:195-195]() |

### Adaptive Streaming Logic

The TTS service implements an **Adaptive Mode** to balance latency and quality:
1. **First Segment**: Uses "streaming" mode for ultra-fast Time-to-First-Byte (TTFB) (~370ms) [pipecat_bots/magpie_websocket_tts.py:158-158]().
2. **Subsequent Segments**: Switches to "batch" mode for higher audio quality once the initial response has started [pipecat_bots/magpie_websocket_tts.py:159-159]().

The service also handles text sanitization, removing emojis and normalizing special characters before synthesis [pipecat_bots/magpie_websocket_tts.py:81-99]().

**Sources:** [pipecat_bots/magpie_websocket_tts.py:157-168](), [pipecat_bots/magpie_websocket_tts.py:180-200]()

## Model Acquisition and Caching

### Cache Structure

All models are stored in the HuggingFace hub cache. When running in Docker, this directory is mounted to ensure persistence.

```mermaid
graph TD
    subgraph "Host File System"
        HFCache["~/.cache/huggingface/hub/"]
    end
    
    subgraph "Models"
        ASR_Cache["models--nvidia--nemotron-speech-streaming-en-0.6b"]
        TTS_Cache["models--nvidia--magpie_tts_multilingual_357m"]
        LLM_Cache["models--unsloth--Nemotron-3-Nano-30B-A3B-GGUF"]
    end
    
    HFCache --> ASR_Cache
    HFCache --> TTS_Cache
    HFCache --> LLM_Cache
```

### Download Procedures

- **ASR & TTS**: Downloaded automatically by the `ASRServer` and `MagpieTTSServer` during the first initialization [README.md:304-312]().
- **LLM**: Must be manually downloaded using `huggingface-cli` to select the correct GGUF or BF16 variant [README.md:33-34]().

**Sources:** [README.md:28-37](), [src/nemotron_speech/server.py:124-127]()

---

# Page: Deployment Modes

# Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [README.md](README.md)
- [scripts/start_unified.sh](scripts/start_unified.sh)
- [src/nemotron_speech/modal/asr_server_modal.py](src/nemotron_speech/modal/asr_server_modal.py)

</details>



This document compares and contrasts the three deployment options for the Nemotron Voice Agent system: local unified container, Modal serverless, and Pipecat Cloud. Each mode offers different trade-offs in terms of infrastructure management, scalability, cold-start latency, and operational complexity.

## Deployment Architecture Overview

The system supports three distinct deployment architectures, each optimizing for different operational requirements:

```mermaid
graph TB
    subgraph Local["Local Deployment"]
        LocalContainer["nemotron-unified:cuda13<br/>Unified Container"]
        LocalScript["./scripts/nemotron.sh<br/>Container Manager"]
        LocalASR["ASR Service :8080"]
        LocalLLM["LLM Service :8000<br/>llamacpp-q8/q4/vllm"]
        LocalTTS["TTS Service :8001"]
        LocalBot["Bot Process<br/>bot_interleaved_streaming.py<br/>bot_simple_vad.py"]
        
        LocalScript -->|"docker run"| LocalContainer
        LocalContainer --> LocalASR
        LocalContainer --> LocalLLM
        LocalContainer --> LocalTTS
        LocalBot -->|"localhost ports"| LocalASR
        LocalBot -->|"localhost ports"| LocalLLM
        LocalBot -->|"localhost ports"| LocalTTS
    end
    
    subgraph Modal["Modal Deployment"]
        ModalASR["modal.Cls<br/>NemotronASRModel<br/>asr_server_modal.py"]
        ModalVLLM["modal.Function<br/>serve()<br/>vllm_modal.py"]
        ModalTTS["modal.Cls<br/>MagpieTTSServer<br/>tts_server_modal.py"]
        ModalBot["Local Bot Process<br/>bot_modal.py"]
        
        ModalBot -->|"modal.Cls.from_name()"| ModalASR
        ModalBot -->|"modal.Function.from_name()"| ModalVLLM
        ModalBot -->|"modal.Cls.from_name()"| ModalTTS
    end
    
    subgraph PCC["Pipecat Cloud"]
        PCCImage["Docker Image<br/>Dockerfile.bot"]
        PCCSecrets["Secret Set<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
        PCCAgent["Deployed Agent<br/>bot_vllm.py"]
        
        PCCImage --> PCCAgent
        PCCSecrets --> PCCAgent
        PCCAgent -->|"HTTPS/WSS"| ModalASR
        PCCAgent -->|"HTTPS"| ModalVLLM
        PCCAgent -->|"HTTPS/WSS"| ModalTTS
    end
    
    Hardware["Hardware<br/>DGX Spark / RTX 5090"] -.->|"runs"| LocalContainer
    Cloud["Modal Cloud Platform"] -.->|"hosts"| ModalASR
    Cloud -.->|"hosts"| ModalVLLM
    Cloud -.->|"hosts"| ModalTTS
    PCCloud["Pipecat Cloud Platform"] -.->|"hosts"| PCCAgent
```

**Deployment Mode Comparison**

| Aspect | Local Unified Container | Modal Serverless | Pipecat Cloud |
|--------|------------------------|------------------|---------------|
| **Infrastructure** | Single Docker container on local GPU | Three independent Modal deployments | Managed agent platform + Modal services |
| **Management** | `./scripts/nemotron.sh` | `modal deploy` CLI | `pipecat cloud` CLI |
| **Service Coupling** | All services in one container | Services independently deployed | Bot independent from services |
| **Scaling** | Vertical (GPU upgrade) | Horizontal (auto-scaling per service) | Horizontal (agent instances) |
| **Cold Start** | 0s (always-on) | 30s-3min per service | Depends on service cold starts |
| **Hardware Required** | DGX Spark / RTX 5090 | None (cloud GPUs) | None (cloud infrastructure) |
| **Use Case** | Development, single-GPU inference | Production, independent service scaling | Production, managed bot hosting |
| **Bot Location** | Host machine (`uv run`) | Host machine (`uv run -m`) | Pipecat Cloud (deployed container) |

Sources: [README.md:10-183](), [Dockerfile.unified:1-13](), [scripts/start_unified.sh:1-45]()

## Local Deployment - Unified Container

Local deployment bundles all three services (ASR, TTS, LLM) into a single Docker container. This mode is optimized for development and single-machine inference on high-end NVIDIA GPUs like the DGX Spark or RTX 5090.

### Container Architecture

The `Dockerfile.unified` builds a comprehensive environment supporting both ARM64 (Blackwell GB10) and x86_64 architectures [Dockerfile.unified:3-8](). It compiles PyTorch, NeMo, vLLM, and llama.cpp from source to ensure compatibility with CUDA 13.x [Dockerfile.unified:24-24]().

```mermaid
graph TB
    subgraph Host["Host System"]
        Script["nemotron.sh"]
        HFCache["~/.cache/huggingface/<br/>Model Storage"]
        BotProc["Bot Process<br/>uv run pipecat_bots/"]
    end
    
    subgraph Container["Docker Container: nemotron-unified:cuda13"]
        StartScript["start_unified.sh"]
        
        subgraph Services["Service Layer"]
            ASR["ASR Service<br/>Port 8080"]
            TTS["TTS Service<br/>Port 8001"]
            LLM["LLM Service<br/>Port 8000"]
        end
        
        subgraph Backends["Implementation Backends"]
            LlamaCpp["llama.cpp (GGUF)<br/>Single-slot KV Cache"]
            VLLM["vLLM (BF16)<br/>Multi-GPU support"]
        end
        
        StartScript -->|"ENABLE_ASR=true"| ASR
        StartScript -->|"ENABLE_TTS=true"| TTS
        StartScript -->|"ENABLE_LLM=true"| LLM
        LLM -.->|"LLM_MODE=llamacpp-*"| LlamaCpp
        LLM -.->|"LLM_MODE=vllm"| VLLM
    end
    
    Script -->|"docker run"| StartScript
    BotProc -->|"localhost:8080"| ASR
    BotProc -->|"localhost:8000"| LLM
    BotProc -->|"localhost:8001"| TTS
```

Sources: [Dockerfile.unified:1-36](), [scripts/start_unified.sh:1-45](), [README.md:16-46]()

### Service Configuration and Resource Management

The `scripts/start_unified.sh` script orchestrates service startup. Notably, ASR and TTS are started before the LLM to ensure they secure necessary GPU memory before the LLM (especially vLLM) attempts to claim the remaining VRAM [scripts/start_unified.sh:6-6]().

**Key Configuration Variables:**
- `LLM_MODE`: Supports `llamacpp-q8`, `llamacpp-q4`, `vllm`, and `vllm-fp8` [scripts/start_unified.sh:14-14]().
- `VLLM_GPU_MEMORY_UTILIZATION`: Defaults to `0.60` to leave room for ASR/TTS [scripts/start_unified.sh:65-65]().
- `LLAMA_PARALLEL`: Defaults to `1` to enable 100% KV cache reuse in buffered mode [scripts/start_unified.sh:62-62]().

Sources: [scripts/start_unified.sh:52-67](), [scripts/start_unified.sh:99-131]()

## Modal Deployment

Modal deployment provides a serverless alternative where each component is isolated. This is ideal for users without local high-end GPUs or those requiring independent scaling of speech and language components.

### Modal Service Components

| Service | Modal Entity | GPU Type | File Reference |
|---------|--------------|----------|----------------|
| **ASR** | `NemotronASRModel` (Cls) | L40S | [src/nemotron_speech/modal/asr_server_modal.py:133-142]() |
| **TTS** | `MagpieTTSServer` (Cls) | A100 | [README.md:72-72]() |
| **vLLM** | `serve` (Function) | A100 | [README.md:75-75]() |

### ASR Modal Implementation Details

The `NemotronASRModel` on Modal uses a `modal.Volume` for model caching [src/nemotron_speech/modal/asr_server_modal.py:28-29](). It implements a FastAPI/WebSocket server within the container to handle real-time streaming [src/nemotron_speech/modal/asr_server_modal.py:128-131]().

**Resource Settings:**
- **GPU**: Uses `L40S` for high-throughput inference [src/nemotron_speech/modal/asr_server_modal.py:138-138]().
- **Caching**: Mounts `nemotron-speech` volume to `/cache` [src/nemotron_speech/modal/asr_server_modal.py:135-137]().
- **Warm Starts**: Users can uncomment `min_containers=1` to eliminate cold starts [src/nemotron_speech/modal/asr_server_modal.py:140-140]().

Sources: [src/nemotron_speech/modal/asr_server_modal.py:24-63](), [README.md:65-78]()

## Pipecat Cloud Deployment

Pipecat Cloud focuses on deploying the **Bot Agent** (the orchestrator), while the heavy model inference typically remains on Modal or local hardware.

### Deployment Workflow

1. **Image Preparation**: Uses `Dockerfile.bot` to build a lightweight container containing the Pipecat pipeline logic [README.md:143-143]().
2. **Secret Management**: API keys and service URLs (e.g., `NVIDIA_ASR_URL`) are stored in Pipecat Cloud "Secret Sets" [README.md:103-109]().
3. **Registry Authentication**: Uses `image-pull-secret` to allow Pipecat Cloud to pull the bot image from private registries [README.md:123-124]().
4. **Orchestration**: The `pipecat cloud deploy` command pushes the configuration to the managed platform [README.md:158-166]().

### PCC Deployment Diagram

```mermaid
graph LR
    subgraph PCC["Pipecat Cloud"]
        Agent["Bot Agent Instance<br/>(bot_vllm.py)"]
        Secrets["Secret Set<br/>(URLs & Keys)"]
    end
    
    subgraph Modal["Modal / Remote"]
        ASR["ASR Endpoint"]
        LLM["vLLM Endpoint"]
        TTS["TTS Endpoint"]
    end
    
    subgraph Client["End User"]
        Daily["Daily.co WebRTC Room"]
    end
    
    Agent -->|"1. Fetch"| Secrets
    Agent -->|"2. Connect"| ASR
    Agent -->|"2. Connect"| LLM
    Agent -->|"2. Connect"| TTS
    Agent <-->|"3. Media Stream"| Daily
```

Sources: [README.md:86-139](), [README.md:153-182]()

## Summary of Bot Compatibility

The choice of deployment mode often dictates which bot variant is most appropriate:

| Bot Variant | Recommended Deployment | LLM Strategy |
|-------------|------------------------|--------------|
| `bot_interleaved_streaming.py` | **Local Unified** | Buffered llama.cpp (Single GPU) |
| `bot_vllm.py` | **Modal / Pipecat Cloud** | vLLM (Multi-GPU / Serverless) |
| `bot_modal.py` | **Hybrid** | Local orchestration + Modal services |

Sources: [README.md:185-194](), [README.md:205-222]()

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



## Purpose and Scope

This page covers the comprehensive guide for running the Nemotron Voice Agent system locally using Docker and the unified container architecture. Local deployment is optimized for single-machine inference on hardware such as NVIDIA DGX Spark or RTX 5090, bundling all three services (ASR, TTS, LLM) into a single Docker container for simplified management.

For cloud-based serverless deployment, see [Cloud Deployment](#5). For details on the individual service implementations, see [Services Deep Dive](#6). For bot implementation details, see [Bot Implementations](#7).

**Sources:** [README.md:1-332]()

---

## Overview

Local deployment uses a unified Docker container approach where all services run within a single container instance. The container is built from source for CUDA 13.1/Blackwell architecture (`sm_121` for DGX Spark or `sm_120` for RTX 5090) and includes:

- **Nemotron Speech ASR** streaming service on port 8080 [Dockerfile.unified:11]()
- **Magpie TTS** adaptive streaming service on port 8001 [Dockerfile.unified:12]()
- **LLM service** on port 8000 (llama.cpp or vLLM) [Dockerfile.unified:13]()

The host-side management script `nemotron.sh` provides a simplified interface for container lifecycle operations (start, stop, restart, status, logs, shell access). Bot processes run on the host machine and connect to services via localhost ports.

**Key characteristics:**
- **Build time:** 2-3 hours (one-time compilation from source) [Dockerfile.unified:15]()
- **Runtime startup:** ~30-60 seconds (or longer for first-run model downloads) [scripts/start_unified.sh:56-61]()
- **VRAM requirements:** 16GB minimum (Q4), 32GB recommended (Q8), 72GB for vLLM [README.md:294-303]()
- **Network mode:** `--network=host` for vLLM (to avoid HuggingFace DNS issues), standard port mapping otherwise [scripts/nemotron.sh:310-312]()

**Sources:** [README.md:16-46](), [scripts/nemotron.sh:1-595](), [Dockerfile.unified:1-37]()

---

## Container Architecture

The unified container architecture compiles all dependencies from source and runs three independent services managed by a startup script.

### Unified System Diagram

```mermaid
graph TB
    subgraph Host["Host System"]
        User["Developer/User"]
        Script["nemotron.sh"]
        HFCache["$HOME/.cache/huggingface/"]
    end
    
    subgraph Container["Docker Container: nemotron-unified:cuda13"]
        subgraph Build["Build Phase: Dockerfile.unified"]
            PyTorch["PyTorch (CUDA 13.1, sm_121/120)"]
            NeMo["NeMo Toolkit (ASR/TTS)"]
            vLLM_Build["vLLM (Multi-GPU)"]
            LlamaCpp["llama.cpp (GGUF)"]
        end
        
        subgraph Runtime["Runtime: start_unified.sh"]
            ASR_Srv["ASR Server (Port 8080)<br/>src/nemotron_speech/server.py"]
            TTS_Srv["TTS Server (Port 8001)<br/>src/nemotron_speech/magpie_tts_server.py"]
            LLM_Srv["LLM Server (Port 8000)"]
        end
        
        subgraph LLM_Modes["LLM_MODE Configuration"]
            Q8["llamacpp-q8 (Default)"]
            Q4["llamacpp-q4"]
            VLLM_Mode["vllm / vllm-fp8"]
        end
    end
    
    subgraph BotHost["Local Bot Execution"]
        BotRunner["pipecat_bots/bot_*.py"]
        Browser["WebRTC Client (Port 7860)"]
    end
    
    User -->|"nemotron.sh start"| Script
    Script -->|"docker run"| Runtime
    Script -->|"-v mount"| HFCache
    
    Runtime --> ASR_Srv
    Runtime --> LLM_Srv
    Runtime --> TTS_Srv
    
    LLM_Srv -.-> Q8
    LLM_Srv -.-> Q4
    LLM_Srv -.-> VLLM_Mode
    
    BotRunner -->|"ws://localhost:8080"| ASR_Srv
    BotRunner -->|"http://localhost:8000"| LLM_Srv
    BotRunner -->|"http://localhost:8001"| TTS_Srv
    BotRunner <-->|"WebRTC"| Browser
```

### Build Components

The `Dockerfile.unified` compiles the following from source:

| Component | Purpose | Source/Commit |
|-----------|---------|---------------|
| PyTorch | Deep learning with CUDA 13.1 support | `32cb1dac...` [Dockerfile.unified:157]() |
| NeMo | ASR (Parakeet) and TTS (Magpie) | `main` branch [Dockerfile.unified:232]() |
| vLLM | Multi-GPU inference engine | `v0.7.2` [Dockerfile.unified:278]() |
| llama.cpp | Quantized GGUF inference | `b4484` [Dockerfile.unified:320]() |

### Runtime Startup

The container entrypoint `scripts/start_unified.sh` reads environment variables and launches enabled services [scripts/start_unified.sh:52-67]():

- `ENABLE_ASR`, `ENABLE_TTS`, `ENABLE_LLM` - Service toggles (default: `true`).
- `LLM_MODE` - Backend selection: `llamacpp-q8`, `llamacpp-q4`, `vllm`, or `vllm-fp8`.
- `LLAMA_MODEL` / `VLLM_MODEL` - Paths to model weights.

**Sources:** [Dockerfile.unified:1-340](), [scripts/start_unified.sh:1-132]()

---

## Unified Container

For details on the build process and internal architecture, see [Unified Container](#4.1).

This section covers the specialized Docker image designed for NVIDIA Blackwell GPUs. It uses a multi-stage build to incorporate specific CUDA 13.1 libraries (cuDNN and NCCL) from the NGC PyTorch container to ensure compatibility with `sm_121` and `sm_120` architectures [Dockerfile.unified:96-104]().

**Sources:** [Dockerfile.unified:38-127]()

---

## Container Management with nemotron.sh

For details on all script commands and options, see [Container Management with nemotron.sh](#4.2).

The `nemotron.sh` script automates the complex `docker run` commands required for GPU pass-through, volume mounting, and environment configuration. It includes logic to auto-detect GGUF models in the standard HuggingFace cache directory [scripts/nemotron.sh:51-54]().

| Command | Function |
|---------|----------|
| `start` | Launches the container with selected `LLM_MODE` [scripts/nemotron.sh:143]() |
| `stop` | Stops and removes the `nemotron` container [scripts/nemotron.sh:400]() |
| `status` | Checks HTTP health endpoints for all services [scripts/nemotron.sh:444]() |
| `logs` | Tails `/var/log/nemotron/{asr,tts,llm}.log` [scripts/nemotron.sh:502]() |

**Sources:** [scripts/nemotron.sh:72-118]()

---

## LLM Modes and Model Selection

For details on performance trade-offs and VRAM usage, see [LLM Modes and Model Selection](#4.3).

The system supports three primary modes for the 30B Nemotron-3 Nano model:

1.  **llamacpp-q8 (Default):** High-quality 8-bit quantization. Requires ~32GB VRAM. Uses `LlamaCppBufferedLLMService` [scripts/nemotron.sh:62]().
2.  **llamacpp-q4:** 4-bit quantization for lower memory overhead (~16GB). Suitable for RTX 5090 [scripts/nemotron.sh:63-64]().
3.  **vllm:** Full BF16 precision. Requires multi-GPU setup (~72GB VRAM). Uses OpenAI-compatible API [scripts/start_unified.sh:114-123]().

**Sources:** [scripts/start_unified.sh:100-130](), [README.md:294-303]()

---

## Service Configuration

For details on ports, environment variables, and service flags, see [Service Configuration](#4.4).

### Service Connectivity Diagram

```mermaid
graph LR
    subgraph Services["Unified Container Services"]
        ASR["ASR Service<br/>server.py"]
        TTS["TTS Service<br/>magpie_tts_server.py"]
        LLM["LLM Service<br/>llama.cpp / vLLM"]
    end

    subgraph Config["Environment Variables (start_unified.sh)"]
        E_ASR["ENABLE_ASR"]
        E_TTS["ENABLE_TTS"]
        E_LLM["ENABLE_LLM"]
        M_LLM["LLM_MODE"]
    end

    E_ASR --> ASR
    E_TTS --> TTS
    E_LLM --> LLM
    M_LLM --> LLM

    ASR --- P8080["Port 8080 (WS)"]
    TTS --- P8001["Port 8001 (HTTP/WS)"]
    LLM --- P8000["Port 8000 (HTTP)"]
```

### Key Configuration Variables
- **Memory Management:** `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` is set to prevent fragmentation [scripts/nemotron.sh:350]().
- **Timeouts:** `SERVICE_TIMEOUT` defaults to 60s for llama.cpp but increases to 900s for vLLM to allow for kernel ahead-of-time (AOT) compilation [scripts/start_unified.sh:57-61]().

**Sources:** [scripts/start_unified.sh:49-71](), [scripts/nemotron.sh:340-360]()

---

# Page: Unified Container

# Unified Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [docs/unified-container-plan.md](docs/unified-container-plan.md)

</details>



## Purpose and Scope

This page describes the unified Docker container architecture for local deployment of the Nemotron Voice Agent system. The unified container bundles all three core services (ASR, TTS, LLM) into a single Docker image with components compiled from source for CUDA 13.0/13.1 and Blackwell architecture (`sm_120`/`sm_121`).

The unified container solves the issues of separate CUDA contexts and resource overhead found in multi-container setups by providing a shared environment where all services can optimally share GPU memory and communicate via localhost.

**Sources:** [Dockerfile.unified:1-13](), [docs/unified-container-plan.md:57-62](), [docs/unified-container-plan.md:85-91]()

---

## Container Architecture Overview

The unified container follows a single-stage build architecture to produce a runtime image containing all necessary components. The image is typically tagged as `nemotron-unified:cuda13`.

### Container Layers and Components

```mermaid
graph TB
    subgraph "Host System"
        HostUser["Developer"]
        NemotronScript["scripts/nemotron.sh"]
        HFCache["~/.cache/huggingface/"]
        ProjectDir["Project Directory<br/>/workspace mount"]
    end
    
    subgraph "Docker Image: nemotron-unified:cuda13"
        subgraph "Base Layer"
            CUDABase["nvidia/cuda:13.x-devel-ubuntu24.04<br/>CUDA + cuDNN + NCCL"]
            BuildTools["Build Tools<br/>python3.12, cmake, ninja, uv"]
        end
        
        subgraph "Build Phase (2-3 hours)"
            PyTorchBuild["PyTorch (Main Branch)<br/>sm_120/121 (Blackwell)"]
            TorchAudioBuild["torchaudio (Main Branch)"]
            NeMoBuild["NeMo Toolkit<br/>ASR + TTS modules"]
            VLLMBuild["vLLM<br/>Flash Attention kernels"]
            LlamaCppBuild["llama.cpp<br/>CUDA kernels<br/>GGUF support"]
        end
        
        subgraph "Runtime Services"
            StartScript["scripts/start_unified.sh<br/>Service orchestrator"]
            ASRServer["src/nemotron_speech/server.py<br/>Port 8080"]
            TTSServer["src/nemotron_speech/tts_server.py<br/>Port 8001"]
            LLMServer["llama-server OR vLLM<br/>Port 8000"]
        end
    end
    
    NemotronScript -->|"docker run --gpus all"| StartScript
    NemotronScript -->|"mount -v"| ProjectDir
    NemotronScript -->|"mount -v"| HFCache
    
    StartScript --> ASRServer
    StartScript --> TTSServer
    StartScript --> LLMServer
```

**Sources:** [Dockerfile.unified:45-82](), [Dockerfile.unified:155-245](), [docs/unified-container-plan.md:66-83]()

---

## Build Process and Compilation

The build process compiles all major dependencies from source to ensure compatibility with CUDA 13.1 (for ARM64/DGX Spark) or CUDA 13.0 (for x86_64/RTX 5090).

### Platform Support and Base Selection
The Dockerfile uses BuildKit's `TARGETARCH` to select the appropriate base image and CUDA version:
- **ARM64 (DGX Spark):** Uses `nvidia/cuda:13.1.0-devel-ubuntu24.04` and targets `sm_121`.
- **AMD64 (RTX 5090):** Uses `nvidia/cuda:13.0.0-devel-ubuntu24.04` and targets `sm_120`.

**Sources:** [Dockerfile.unified:41-48](), [Dockerfile.unified:107-112](), [Dockerfile.unified:171-171]()

### Compilation Targets

| Component | Repository | Purpose | Build Time |
|-----------|------------|---------|------------|
| **PyTorch** | `pytorch/pytorch` | Core tensor ops; CUDA 13.1 support | ~60-90 min |
| **torchaudio** | `pytorch/audio` | Audio I/O for NeMo ASR | ~15-20 min |
| **NeMo** | `NVIDIA/NeMo` | ASR (Parakeet) and TTS (Magpie) logic | ~10-15 min |
| **vLLM** | `vllm-project/vllm` | BF16 multi-GPU inference | ~20-30 min |
| **llama.cpp** | `ggerganov/llama.cpp` | GGUF quantized inference | ~5-10 min |

**Sources:** [Dockerfile.unified:155-245](), [docs/unified-container-plan.md:124-155]()

### Reproducibility via Pinned Commits
To ensure stability across the 2-3 hour build process, all major components are pinned to specific git SHAs:
- **PyTorch:** `32cb1dac896fe212d77073a4a53fee840c13442f` (2025-12-26)
- **torchaudio:** `0764cfdedb769e63f3ab8b90bc06541a6a2c0b73` (2025-12-20)
- **NeMo:** `644201898480ec8c8d0a637f0c773825509ac4dc` (2025-12-23)
- **vLLM:** `bb80f69bc98cbf062bf030cb11185f7ba526e28a` (2025-12-21)
- **llama.cpp:** `c18428423018ed214c004e6ecaedb0cbdda06805` (2025-12-24)

**Sources:** [Dockerfile.unified:157-157](), [Dockerfile.unified:202-202](), [Dockerfile.unified:218-218](), [Dockerfile.unified:232-232](), [Dockerfile.unified:241-241](), [docs/unified-container-plan.md:96-102]()

---

## Runtime Architecture

At runtime, the container exposes three independent services on dedicated ports. These are orchestrated by `scripts/start_unified.sh`.

### Service Process Layout

```mermaid
graph TB
    subgraph "Container Runtime"
        Orchestrator["scripts/start_unified.sh"]
        
        Orchestrator --> ASR["ASR Server<br/>src/nemotron_speech/server.py<br/>Port 8080"]
        Orchestrator --> TTS["TTS Server<br/>src/nemotron_speech/tts_server.py<br/>Port 8001"]
        Orchestrator --> LLM["LLM Selection"]
        
        LLM --> LlamaCpp["llama-server<br/>(GGUF Mode)<br/>Port 8000"]
        LLM --> VLLM["vLLM OpenAI API<br/>(BF16 Mode)<br/>Port 8000"]
    end
    
    subgraph "GPU Resource (Blackwell)"
        Context["Shared CUDA Context"]
        ASR_VRAM["ASR: ~3GB"]
        TTS_VRAM["TTS: ~2GB"]
        LLM_VRAM["LLM: ~16GB-72GB"]
    end
    
    ASR --> Context
    TTS --> Context
    LlamaCpp --> Context
    VLLM --> Context
```

**Sources:** [Dockerfile.unified:11-13](), [docs/unified-container-plan.md:77-81](), [scripts/start_unified.sh:1-50]()

### Startup Sequence and Health Checks
The `start_unified.sh` script performs the following steps:
1. **Warmup:** The ASR server includes a GPU warmup phase to claim memory before the LLM initializes.
2. **Parallel Start:** Services are started as background processes.
3. **Health Monitoring:** The script polls health endpoints (e.g., `http://localhost:8080/health`) for each enabled service.
4. **Model Download:** If models are missing from the HF cache, they are downloaded during this phase.

**Sources:** [docs/unified-container-plan.md:11-13](), [scripts/start_unified.sh:65-110]()

---

## Configuration and Environment

The container's behavior is primarily controlled via environment variables passed during `docker run`.

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_MODE` | Choice of `llamacpp` or `vllm` | `llamacpp` |
| `LLAMA_MODEL` | Path to the GGUF model file | N/A |
| `VLLM_MODEL` | Path or HF ID for BF16 model | N/A |
| `HUGGINGFACE_ACCESS_TOKEN` | Required for gated Magpie TTS model | N/A |
| `ENABLE_ASR` | Toggle ASR service | `true` |
| `ENABLE_TTS` | Toggle TTS service | `true` |

**Sources:** [Dockerfile.unified:18-36](), [docs/unified-container-plan.md:24-27](), [scripts/start_unified.sh:15-30]()

### Filesystem Mounts
The container expects two primary mounts:
1. **/workspace:** The root of the repository, containing `src/` and `scripts/`.
2. **/root/.cache/huggingface:** (or `/hf_cache`) To persist downloaded models across container restarts.

**Sources:** [Dockerfile.unified:19-21](), [scripts/nemotron.sh:315-329]()

---

# Page: Container Management with nemotron.sh

# Container Management with nemotron.sh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)

</details>



This document provides a comprehensive reference for the `nemotron.sh` script, which manages the lifecycle of the unified Docker container for local Nemotron deployments. The script provides a user-friendly command-line interface for starting, stopping, monitoring, and debugging the container and its services (ASR, TTS, LLM).

For details about the unified container architecture and build process, see [Unified Container](). For LLM mode selection and model configuration, see [LLM Modes and Model Selection](). For advanced service configuration, see [Service Configuration]().

**Sources:** [scripts/nemotron.sh:1-118]()

## Overview

The `nemotron.sh` script is a host-side management tool that orchestrates Docker container operations. It handles model path resolution, service enablement flags, network configuration, and provides convenient access to logs and status information.

### Command Summary

| Command | Purpose | Options |
|---------|---------|---------|
| `start [OPTIONS]` | Create and start container | `--mode`, `--model`, `--no-asr`, `--no-tts`, `--no-llm`, `--detach/-d`, `--foreground/-f` |
| `stop` | Stop and remove container | None |
| `restart [OPTIONS]` | Stop then start with new options | Same as `start` |
| `status` | Check container and service health | None |
| `logs [SERVICE]` | View service logs | `asr`, `tts`, `llm`, or `all` (default) |
| `shell` | Open interactive bash shell | None |
| `help` | Display usage information | None |

**Sources:** [scripts/nemotron.sh:79-95]()

### Script Architecture

```mermaid
graph TB
    subgraph "Host Environment"
        User["User Terminal"]
        Script["nemotron.sh"]
        HFCache["~/.cache/huggingface/"]
        ProjectDir["Project Directory"]
    end
    
    subgraph "Script Functions"
        Main["Main Command Router<br/>(lines 562-594)"]
        CmdStart["cmd_start()<br/>(lines 143-404)"]
        CmdStop["cmd_stop()<br/>(lines 409-430)"]
        CmdStatus["cmd_status()<br/>(lines 444-497)"]
        CmdLogs["cmd_logs()<br/>(lines 502-543)"]
        CmdShell["cmd_shell()<br/>(lines 548-558)"]
        CmdRestart["cmd_restart()<br/>(lines 435-439)"]
        
        CheckDocker["check_docker()<br/>(lines 129-138)"]
        IsRunning["is_container_running()<br/>(lines 121-123)"]
        IsExists["is_container_exists()<br/>(lines 125-127)"]
    end
    
    subgraph "Docker Operations"
        DockerRun["docker run --gpus all<br/>--name CONTAINER_NAME"]
        DockerStop["docker stop + docker rm"]
        DockerExec["docker exec"]
        DockerInspect["docker inspect"]
        HealthChecks["curl health endpoints<br/>:8080, :8001, :8000"]
    end
    
    subgraph "Container"
        Container["nemotron-unified:cuda13"]
        StartUnified["start_unified.sh"]
        Services["ASR/TTS/LLM Services"]
        LogFiles["/var/log/nemotron/<br/>asr.log, tts.log, llm.log"]
    end
    
    User -->|"./nemotron.sh COMMAND"| Script
    Script --> Main
    Main --> CmdStart
    Main --> CmdStop
    Main --> CmdStatus
    Main --> CmdLogs
    Main --> CmdShell
    Main --> CmdRestart
    
    CmdStart --> CheckDocker
    CmdStart --> IsRunning
    CmdStart --> IsExists
    CmdStart --> DockerRun
    
    CmdStop --> DockerStop
    CmdStatus --> DockerInspect
    CmdStatus --> HealthChecks
    CmdLogs --> DockerExec
    CmdShell --> DockerExec
    CmdRestart --> CmdStop
    CmdRestart --> CmdStart
    
    DockerRun -->|"mount volumes<br/>set env vars"| Container
    HFCache -.->|"-v mount"| Container
    ProjectDir -.->|"-v /workspace"| Container
    
    Container --> StartUnified
    StartUnified --> Services
    Services --> LogFiles
    
    DockerExec --> LogFiles
    HealthChecks -.->|"HTTP GET"| Services
```

**Sources:** [scripts/nemotron.sh:32-594]()

## Container Lifecycle Management

### Starting the Container

The `start` command creates and launches the Docker container with specified configuration. The script performs several operations:

1. **Validation**: Checks Docker availability and container state [scripts/nemotron.sh:144-207]().
2. **Model Resolution**: Auto-detects model files or validates user-provided paths [scripts/nemotron.sh:209-261]().
3. **Configuration**: Builds Docker arguments based on mode and flags [scripts/nemotron.sh:306-387]().
4. **Launch**: Executes `docker run` with appropriate settings [scripts/nemotron.sh:390-403]().

#### Start Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "nemotron.sh<br/>cmd_start()"
    participant Docker
    participant Container as "nemotron-unified:cuda13"
    participant StartScript as "start_unified.sh"
    
    User->>Script: "./nemotron.sh start --mode MODE"
    
    Script->>Script: "Parse command options<br/>(lines 147-187)"
    Script->>Script: "check_docker()<br/>Verify Docker available"
    Script->>Script: "is_container_running()<br/>Check for conflicts"
    
    alt Container exists
        Script->>Docker: "docker rm CONTAINER_NAME"
        Docker-->>Script: "Removed"
    end
    
    Script->>Script: "Validate LLM mode<br/>(lines 209-261)"
    
    alt llamacpp-q8 or llamacpp-q4
        Script->>Script: "Auto-detect GGUF in HF cache<br/>DEFAULT_Q8_MODEL / DEFAULT_Q4_MODEL<br/>(lines 51-52)"
        Script->>Script: "Resolve absolute path<br/>(lines 224-247)"
    else vllm
        Script->>Script: "Use VLLM_MODEL<br/>DEFAULT_VLLM_MODEL<br/>(line 53)"
    end
    
    Script->>Script: "Check for first-run downloads<br/>(lines 263-291)"
    
    alt Models not cached
        Script->>Script: "Set SERVICE_TIMEOUT=600s<br/>for model downloads"
    end
    
    Script->>Script: "Build docker args array<br/>DOCKER_ARGS<br/>(lines 306-387)"
    
    alt vLLM mode
        Note over Script: "Use --network=host<br/>(lines 308-321)"
    else llama.cpp mode
        Note over Script: "Port mapping<br/>-p 8000:8000<br/>-p 8001:8001<br/>-p 8080:8080<br/>(lines 330-332)"
    end
    
    Script->>Docker: "docker run DOCKER_ARGS[]"
    Docker->>Container: "Create and start"
    Container->>StartScript: "bash start_unified.sh"
    
    alt Detached mode (default)
        Docker-->>Script: "Container ID"
        Script-->>User: "Container started in background"
    else Foreground mode (-f)
        Note over Container: "Attached to terminal"
    end
```

**Sources:** [scripts/nemotron.sh:143-404]()

### Starting Options

The `start` command accepts multiple options to control container behavior:

#### Mode Selection

The `--mode` flag determines the LLM backend [scripts/nemotron.sh:149-152]():

```bash
# Default: Q8 quantized llama.cpp (32GB VRAM)
./scripts/nemotron.sh start --mode llamacpp-q8

# Q4 quantized llama.cpp (16GB VRAM, for RTX 5090)
./scripts/nemotron.sh start --mode llamacpp-q4

# Full precision vLLM multi-GPU (72GB VRAM)
./scripts/nemotron.sh start --mode vllm
```

**Sources:** [scripts/nemotron.sh:17, 89, 149-152, 210-260]()

#### Model Path Configuration

The `--model` flag specifies the model file or HuggingFace identifier [scripts/nemotron.sh:153-160]():

```bash
# Explicit GGUF file for llama.cpp modes
./scripts/nemotron.sh start --model ~/.cache/huggingface/.../Q8_0.gguf

# HuggingFace model ID for vLLM mode
./scripts/nemotron.sh start --mode vllm --model nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16
```

If `--model` is omitted, the script auto-detects models using these defaults [scripts/nemotron.sh:51-54]():

| Mode | Default Source | Variable |
|------|----------------|----------|
| `llamacpp-q8` | `~/.cache/huggingface/hub/models--unsloth--Nemotron-3-Nano-30B-A3B-GGUF/*Q8*.gguf` | `DEFAULT_Q8_MODEL` |
| `llamacpp-q4` | `~/.cache/huggingface/hub/models--unsloth--Nemotron-3-Nano-30B-A3B-GGUF/*Q4*.gguf` | `DEFAULT_Q4_MODEL` |
| `vllm` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | `DEFAULT_VLLM_MODEL` |

**Sources:** [scripts/nemotron.sh:18, 43-53, 153-160, 212-254]()

#### Service Enablement Flags

Services can be selectively disabled:

```bash
# ASR and TTS only (no LLM)
./scripts/nemotron.sh start --no-llm

# LLM and TTS only (no ASR)
./scripts/nemotron.sh start --no-asr

# ASR only (for testing speech recognition)
./scripts/nemotron.sh start --no-tts --no-llm
```

These flags control environment variables passed to the container [scripts/nemotron.sh:317-319, 333-336]():

| Flag | Environment Variable | Default |
|------|---------------------|---------|
| `--no-asr` | `ENABLE_ASR=false` | `true` |
| `--no-tts` | `ENABLE_TTS=false` | `true` |
| `--no-llm` | `ENABLE_LLM=false` | `true` |

**Sources:** [scripts/nemotron.sh:19-21, 45-47, 161-172, 317-319, 333-336]()

#### Run Mode

By default, the container runs detached (in background). The `--foreground` flag attaches the terminal [scripts/nemotron.sh:173-180]():

```bash
# Background (default, allows terminal to be used for other commands)
./scripts/nemotron.sh start --detach

# Foreground (blocks terminal, useful for debugging)
./scripts/nemotron.sh start --foreground
```

In foreground mode, the container is also configured with `--rm` to auto-remove on exit [scripts/nemotron.sh:377-381]().

**Sources:** [scripts/nemotron.sh:22-23, 48, 173-180, 377-381]()

### Model Path Resolution

The script performs sophisticated path resolution for GGUF models:

```mermaid
graph TB
    Start["cmd_start() invoked<br/>with --mode llamacpp-*"]
    
    CheckModel{"LLAMA_MODEL<br/>specified?"}
    
    AutoDetect["Auto-detect from HF cache<br/>DEFAULT_Q8_MODEL or DEFAULT_Q4_MODEL<br/>(lines 51-52)"]
    
    ExpandTilde["Expand ~ to $HOME<br/>(lines 224, 243)"]
    
    MakeAbsolute["Convert to absolute path<br/>cd dirname + basename<br/>(lines 225, 244)"]
    
    CheckExists{"File exists?"}
    
    WarnMissing["Print WARNING<br/>(lines 227, 246)"]
    
    DetermineMount{"Path in<br/>HF cache?"}
    
    UseHFMount["Map to /root/.cache/huggingface<br/>CONTAINER_MODEL_PATH<br/>(lines 359-361)"]
    
    CreateMount["Mount directory as /models<br/>-v MODEL_DIR:/models:ro<br/>(lines 363-367)"]
    
    SetEnv["Set LLAMA_MODEL env var<br/>(line 368)"]
    
    DockerRun["docker run<br/>with LLAMA_MODEL"]
    
    Start --> CheckModel
    CheckModel -->|"No"| AutoDetect
    CheckModel -->|"Yes"| ExpandTilde
    AutoDetect --> ExpandTilde
    
    ExpandTilde --> MakeAbsolute
    MakeAbsolute --> CheckExists
    
    CheckExists -->|"No"| WarnMissing
    CheckExists -->|"Yes"| DetermineMount
    WarnMissing --> DetermineMount
    
    DetermineMount -->|"$HOME/.cache/huggingface/*"| UseHFMount
    DetermineMount -->|"Other path"| CreateMount
    
    UseHFMount --> SetEnv
    CreateMount --> SetEnv
    SetEnv --> DockerRun
```

**Sources:** [scripts/nemotron.sh:212-247, 354-368]()

### First-Run Model Downloads

The script detects if ASR or TTS models need to be downloaded on first run [scripts/nemotron.sh:263-291]():

```mermaid
graph LR
    CheckASR{"ASR enabled<br/>& not cached?"}
    CheckTTS{"TTS enabled<br/>& not cached?"}
    
    CheckASR -->|"Yes"| AddASR["MODELS_TO_DOWNLOAD += 'ASR'"]
    CheckTTS -->|"Yes"| AddTTS["MODELS_TO_DOWNLOAD += 'TTS'"]
    
    AddASR --> SetTimeout
    AddTTS --> SetTimeout
    
    SetTimeout["SERVICE_TIMEOUT = 600s<br/>(10 minutes)<br/>(line 280)"]
    
    SetTimeout --> DisplayBanner["Display download banner<br/>(lines 281-290)"]
    
    DisplayBanner --> PassToDocker["docker run -e SERVICE_TIMEOUT=600<br/>(line 347)"]
```

The script checks for model cache directories:
- ASR: `~/.cache/huggingface/hub/models--nvidia--nemotron-speech-streaming-en-0.6b` [scripts/nemotron.sh:57]()
- TTS: `~/.cache/huggingface/hub/models--nvidia--magpie_tts_multilingual_357m` [scripts/nemotron.sh:58]()

If either is missing, `SERVICE_TIMEOUT` is increased from 60s to 600s to accommodate downloads [scripts/nemotron.sh:280]().

**Sources:** [scripts/nemotron.sh:56-58, 263-291, 347]()

### Network Configuration

The script uses different Docker network modes depending on LLM mode:

| LLM Mode | Network Mode | Reason |
|----------|--------------|--------|
| `vllm` | `--network=host` | Avoids DNS resolution issues when vLLM downloads models from HuggingFace [scripts/nemotron.sh:313]() |
| `llamacpp-q8`, `llamacpp-q4` | Bridge (default) | Standard port mapping `-p 8000:8000 -p 8001:8001 -p 8080:8080` [scripts/nemotron.sh:330-332]() |

**vLLM network configuration:**
```bash
# Host network for vLLM (lines 308-321)
docker run \
  --name nemotron \
  --gpus all \
  --network=host \
  --ipc=host \
  ...
```

**llama.cpp network configuration:**
```bash
# Bridge network with port mapping (lines 323-337)
docker run \
  --name nemotron \
  --gpus all \
  --ipc=host \
  -p 8000:8000 \
  -p 8001:8001 \
  -p 8080:8080 \
  ...
```

**Sources:** [scripts/nemotron.sh:308-338]()

### Volume Mounts

The script mounts two primary volumes [scripts/nemotron.sh:315-316, 328-329]():

```bash
# Project directory (read-write)
-v "$PROJECT_DIR:/workspace"

# HuggingFace cache (read-write for model downloads)
-v "$HOME/.cache/huggingface:/root/.cache/huggingface"
```

For GGUF models outside the HuggingFace cache, an additional read-only mount is created [scripts/nemotron.sh:363-367]():

```bash
# External model directory (read-only)
-v "$MODEL_DIR:/models:ro"
```

**Sources:** [scripts/nemotron.sh:315-316, 328-329, 363-367]()

### Stopping the Container

The `stop` command performs cleanup [scripts/nemotron.sh:409-430]():

```mermaid
graph TB
    StopCmd["./nemotron.sh stop"]
    
    CheckDocker["check_docker()<br/>Verify Docker available"]
    
    CheckRunning{"is_container_running()?"}
    
    CheckExists{"is_container_exists()?"}
    
    RemoveStopped["docker rm CONTAINER_NAME<br/>(line 416)"]
    
    NotRunning["Print: Not running<br/>(line 418)"]
    
    StopContainer["docker stop CONTAINER_NAME<br/>(line 424)"]
    
    RemoveContainer["docker rm CONTAINER_NAME<br/>(line 427)"]
    
    Success["Print: Stopped and removed<br/>(line 429)"]
    
    StopCmd --> CheckDocker
    CheckDocker --> CheckRunning
    
    CheckRunning -->|"No"| CheckExists
    CheckRunning -->|"Yes"| StopContainer
    
    CheckExists -->|"Yes"| RemoveStopped
    CheckExists -->|"No"| NotRunning
    
    RemoveStopped --> NotRunning
    
    StopContainer --> RemoveContainer
    RemoveContainer --> Success
```

The stop command ensures complete cleanup by both stopping and removing the container. This prevents "container name already in use" errors on subsequent starts.

**Sources:** [scripts/nemotron.sh:409-430]()

### Restarting the Container

The `restart` command is a convenience wrapper [scripts/nemotron.sh:435-439]():

```bash
./scripts/nemotron.sh restart [OPTIONS]
```

Internally, it executes:
1. `cmd_stop()` - Stop and remove existing container
2. `cmd_start "$@"` - Start with new options

This allows changing configuration without manual stop/start.

**Sources:** [scripts/nemotron.sh:435-439]()

## Status Monitoring

The `status` command provides comprehensive container and service health information [scripts/nemotron.sh:444-497]():

```bash
./scripts/nemotron.sh status
```

### Status Check Flow

```mermaid
graph TB
    StatusCmd["./nemotron.sh status"]
    
    CheckExists{"is_container_exists()?"}
    
    NotFound["Display: NOT FOUND<br/>(lines 452-455)"]
    
    CheckRunning{"is_container_running()?"}
    
    Stopped["Display: STOPPED<br/>(lines 491-493)"]
    
    GetInfo["docker inspect<br/>Get StartedAt time<br/>(lines 463-465)"]
    
    CheckASR["curl http://localhost:8080/health<br/>(line 471)"]
    CheckTTS["curl http://localhost:8001/health<br/>(line 478)"]
    CheckLLM["curl http://localhost:8000/health<br/>(line 485)"]
    
    DisplayASR["Display: ASR UP or DOWN<br/>(lines 472-474)"]
    DisplayTTS["Display: TTS UP or DOWN<br/>(lines 479-481)"]
    DisplayLLM["Display: LLM UP or DOWN<br/>(lines 486-488)"]
    
    StatusCmd --> CheckExists
    
    CheckExists -->|"No"| NotFound
    CheckExists -->|"Yes"| CheckRunning
    
    CheckRunning -->|"No"| Stopped
    CheckRunning -->|"Yes"| GetInfo
    
    GetInfo --> CheckASR
    CheckASR --> DisplayASR
    DisplayASR --> CheckTTS
    CheckTTS --> DisplayTTS
    DisplayTTS --> CheckLLM
    CheckLLM --> DisplayLLM
```

**Sources:** [scripts/nemotron.sh:444-497]()

### Health Check Endpoints

Each service exposes a `/health` HTTP endpoint for status verification:

| Service | Port | Endpoint | Success Response |
|---------|------|----------|------------------|
| ASR | 8080 | `GET /health` | 200 OK [scripts/nemotron.sh:471]() |
| TTS | 8001 | `GET /health` | 200 OK [scripts/nemotron.sh:478]() |
| LLM | 8000 | `GET /health` | 200 OK [scripts/nemotron.sh:485]() |

**Sources:** [scripts/nemotron.sh:471-489]()

## Log Access

The `logs` command provides access to service logs within the container [scripts/nemotron.sh:502-543]():

```bash
# View all logs (interleaved with service labels)
./scripts/nemotron.sh logs

# View specific service logs
./scripts/nemotron.sh logs asr
./scripts/nemotron.sh logs tts
./scripts/nemotron.sh logs llm
```

### Log Architecture

```mermaid
graph TB
    subgraph "Container: /var/log/nemotron/"
        ASRLog["asr.log"]
        TTSLog["tts.log"]
        LLMLog["llm.log"]
    end
    
    subgraph "Scripts"
        LogsCmd["./nemotron.sh logs SERVICE"]
        
        ParseService["Parse SERVICE argument<br/>default: 'all'<br/>(line 510)"]
        
        CaseSwitch{"SERVICE<br/>value?"}
        
        TailASR["docker exec tail -f asr.log<br/>(line 515)"]
        TailTTS["docker exec tail -f tts.log<br/>(line 519)"]
        TailLLM["docker exec tail -f llm.log<br/>(line 523)"]
        
        TailAll["docker exec bash -c<br/>tail -f all logs with labels<br/>(lines 530-535)"]
    end
    
    subgraph "Services"
        ASRService["ASR Service<br/>writes to"]
        TTSService["TTS Service<br/>writes to"]
        LLMService["LLM Service<br/>writes to"]
    end
    
    ASRService --> ASRLog
    TTSService --> TTSLog
    LLMService --> LLMLog
    
    LogsCmd --> ParseService
    ParseService --> CaseSwitch
    
    CaseSwitch -->|"asr"| TailASR
    CaseSwitch -->|"tts"| TailTTS
    CaseSwitch -->|"llm"| TailLLM
    CaseSwitch -->|"all"| TailAll
    
    TailASR -.reads.-> ASRLog
    TailTTS -.reads.-> TTSLog
    TailLLM -.reads.-> LLMLog
    
    TailAll -.reads.-> ASRLog
    TailAll -.reads.-> TTSLog
    TailAll -.reads.-> LLMLog
```

**Sources:** [scripts/nemotron.sh:502-543]()

### Interleaved Log Format

When viewing all logs, each line is prefixed with a service label [scripts/nemotron.sh:530-535]():

```bash
# Executed command
docker exec nemotron bash -c '
    tail -f /var/log/nemotron/asr.log 2>/dev/null | sed "s/^/[ASR] /" &
    tail -f /var/log/nemotron/tts.log 2>/dev/null | sed "s/^/[TTS] /" &
    tail -f /var/log/nemotron/llm.log 2>/dev/null | sed "s/^/[LLM] /" &
    wait
'
```

**Sources:** [scripts/nemotron.sh:525-535]()

## Shell Access

The `shell` command opens an interactive bash session inside the running container [scripts/nemotron.sh:548-558]():

```bash
./scripts/nemotron.sh shell
```

This is equivalent to `docker exec -it nemotron bash` [scripts/nemotron.sh:557]().

**Sources:** [scripts/nemotron.sh:548-558]()

## Environment Variables

### Container Configuration Variables

The script passes environment variables to control container behavior:

| Variable | Purpose | Set By | Values |
|----------|---------|--------|--------|
| `ENABLE_ASR` | Enable/disable ASR service | `--no-asr` flag | `true` (default), `false` [scripts/nemotron.sh:317]() |
| `ENABLE_TTS` | Enable/disable TTS service | `--no-tts` flag | `true` (default), `false` [scripts/nemotron.sh:318]() |
| `ENABLE_LLM` | Enable/disable LLM service | `--no-llm` flag | `true` (default), `false` [scripts/nemotron.sh:319]() |
| `LLM_MODE` | LLM backend selection | `--mode` flag | `llamacpp-q8`, `llamacpp-q4`, `vllm` [scripts/nemotron.sh:339]() |
| `LLAMA_MODEL` | Path to GGUF file | `--model` flag | Absolute path in container [scripts/nemotron.sh:368]() |
| `VLLM_MODEL` | HuggingFace model ID | `--model` flag | Model identifier or path [scripts/nemotron.sh:371]() |
| `SERVICE_TIMEOUT` | Service startup timeout | Auto-detected | `60` (cached), `600` (first-run) [scripts/nemotron.sh:347]() |
| `PYTORCH_CUDA_ALLOC_CONF` | PyTorch memory allocator | Always set | `expandable_segments:True` [scripts/nemotron.sh:348]() |
| `HUGGINGFACE_ACCESS_TOKEN` | HuggingFace authentication | Environment | Token string [scripts/nemotron.sh:349]() |

**Sources:** [scripts/nemotron.sh:317-350, 368-372]()

### Host Configuration Variables

These environment variables affect the script's behavior on the host:

| Variable | Purpose | Default |
|----------|---------|---------|
| `NEMOTRON_CONTAINER_NAME` | Container name | `nemotron` [scripts/nemotron.sh:37]() |
| `NEMOTRON_IMAGE` | Docker image name | `nemotron-unified:cuda13` [scripts/nemotron.sh:38]() |
| `HUGGINGFACE_ACCESS_TOKEN` | HF token for gated models | (none) [scripts/nemotron.sh:117]() |

**Sources:** [scripts/nemotron.sh:37-38, 112-117]()

## Usage Examples

```bash
# Start with defaults (Q8 if available)
./scripts/nemotron.sh start

# Start Q4 mode for RTX 5090
./scripts/nemotron.sh start --mode llamacpp-q4

# Start vLLM for multi-GPU
./scripts/nemotron.sh start --mode vllm --model nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16

# ASR and TTS only (no LLM)
./scripts/nemotron.sh start --no-llm

# Check status
./scripts/nemotron.sh status

# Watch LLM logs
./scripts/nemotron.sh logs llm

# Debug inside container
./scripts/nemotron.sh shell

# Clean shutdown
./scripts/nemotron.sh stop
```

**Sources:** [scripts/nemotron.sh:25-30, 98-112]()

---

# Page: LLM Modes and Model Selection

# LLM Modes and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



## Purpose and Scope

This document explains the three LLM inference modes available in the local unified container deployment, their VRAM requirements, and how to select between them. It covers model selection, auto-detection logic, and the trade-offs between quantized (llama.cpp) and full-precision (vLLM) inference.

For detailed information about the container management commands, see [4.2 Container Management with nemotron.sh](). For architectural details about the LLM service implementations, see [6.3 LLM Service Architecture]().

---

## Available LLM Modes

The unified container supports three distinct LLM inference modes, each optimized for different hardware configurations and use cases:

| Mode | Backend | Model Format | VRAM Required | Target Hardware | KV Cache Reuse |
|------|---------|--------------|---------------|-----------------|----------------|
| `llamacpp-q8` | llama.cpp | Q8_0 GGUF | ~32GB | DGX Spark, A100 | 100% (single-slot) |
| `llamacpp-q4` | llama.cpp | Q4 GGUF | ~16GB | RTX 5090 | 100% (single-slot) |
| `vllm` | vLLM | BF16 safetensors | ~72GB | Multi-GPU, A100 | Multi-request batching |
| `vllm-fp8` | vLLM | FP8 quantized | ~40GB | Single/Multi-GPU | Multi-request batching |

**Sources:** [scripts/nemotron.sh:17-18](), [scripts/nemotron.sh:51-54](), [scripts/start_unified.sh:14-22]()

---

## Mode Selection Architecture

The `nemotron.sh` script acts as the entry point, resolving model paths and setting environment variables before launching the `start_unified.sh` script inside the container.

```mermaid
graph TB
    subgraph "Host Environment [scripts/nemotron.sh]"
        CLI["nemotron.sh start --mode MODE"]
        AutoDetect["Auto-detect Logic [line 61-67]"]
        
        CheckQ8["Check for Q8 model in HF cache"]
        CheckQ4["Check for Q4 model in HF cache"]
        
        AutoDetect --> CheckQ8
        CheckQ8 -->|found| SetQ8["LLM_MODE=llamacpp-q8"]
        CheckQ8 -->|not found| CheckQ4
        CheckQ4 -->|found| SetQ4["LLM_MODE=llamacpp-q4"]
        
        CLI --> ResolvePath["Resolve LLAMA_MODEL or VLLM_MODEL"]
    end
    
    subgraph "Container Startup [scripts/start_unified.sh]"
        StartScript["start_unified.sh [line 99-131]"]
        
        LlamaStart["Launch llama-box [line 211-248]"]
        VLLMStart["Launch vLLM server [line 249-261]"]
        
        StartScript -->|llamacpp-q8/q4| LlamaStart
        StartScript -->|vllm/vllm-fp8| VLLMStart
    end
    
    subgraph "Inference Services"
        LlamaBox["llama-box (Port 8000)<br/>Endpoint: /completion"]
        VLLMServer["vLLM (Port 8000)<br/>Endpoint: /v1/chat/completions"]
        
        LlamaStart --> LlamaBox
        VLLMStart --> VLLMServer
    end
    
    ResolvePath --> StartScript
    SetQ8 --> StartScript
    SetQ4 --> StartScript
```

**Diagram: LLM Mode Selection and Service Initialization Flow**

**Sources:** [scripts/nemotron.sh:61-67](), [scripts/nemotron.sh:143-187](), [scripts/start_unified.sh:99-131]()

---

## Mode-Specific Configuration

### llamacpp-q8 Mode (Default)

This mode uses 8-bit quantization for optimal quality-to-memory ratio on systems with at least 32GB VRAM.

**Model Requirements:**
- **Format:** GGUF with Q8_0 quantization.
- **Source:** `unsloth/Nemotron-3-Nano-30B-A3B-GGUF`.
- **Auto-detection:** Searches for files matching `*Q8*.gguf` in the HuggingFace cache [scripts/nemotron.sh:51]().

**Service Configuration:**
- **Parallel slots:** `LLAMA_PARALLEL=1` by default to ensure 100% KV cache reuse for the active conversation [scripts/start_unified.sh:62]().
- **Context size:** `LLAMA_CTX_SIZE=16384` [scripts/start_unified.sh:63]().

**Sources:** [scripts/nemotron.sh:51](), [scripts/start_unified.sh:62-63]()

---

### llamacpp-q4 Mode

Optimized for consumer GPUs (e.g., RTX 5090) or systems where VRAM must be shared heavily with other services.

**Key Features:**
- **VRAM:** Requires ~16GB for the LLM alone.
- **Reasoning Budget:** Supports an optional reasoning budget for "thinking" models via `LLAMA_REASONING_BUDGET` [scripts/start_unified.sh:18]().
- **Auto-detection:** Searches for files matching `*Q4*.gguf` [scripts/nemotron.sh:52]().

**Sources:** [scripts/nemotron.sh:52](), [scripts/start_unified.sh:18](), [scripts/start_unified.sh:64]()

---

### vLLM Mode (`vllm` and `vllm-fp8`)

This mode uses the vLLM engine for high-throughput, multi-GPU, or full-precision (BF16) inference.

**Configuration Parameters:**
- **GPU Memory Utilization:** `VLLM_GPU_MEMORY_UTILIZATION` (default: 0.60) [scripts/start_unified.sh:65]().
- **Attention Backend:** `VLLM_ATTENTION_BACKEND` (default: `TRITON_ATTN`) [scripts/start_unified.sh:67]().
- **Startup Timeout:** vLLM requires a significantly longer timeout (~15 mins) for model loading and kernel compilation [scripts/start_unified.sh:57-61]().

**Sources:** [scripts/start_unified.sh:57-67](), [scripts/start_unified.sh:114-124]()

---

## Model File Resolution and Mounting

The `nemotron.sh` script handles the complexity of mounting local model files into the Docker container environment.

```mermaid
graph LR
    subgraph "Host Filesystem"
        HFCache["$HOME/.cache/huggingface"]
        CustomModel["/path/to/custom/model.gguf"]
    end
    
    subgraph "nemotron.sh Logic [line 354-368]"
        IsHFCache{Is path in HF Cache?}
        MapHF["Map to /root/.cache/huggingface"]
        MapCustom["Mount parent dir to /models"]
    end
    
    subgraph "Container [Unified]"
        ContModel["LLAMA_MODEL environment variable"]
    end
    
    HFCache --> IsHFCache
    CustomModel --> IsHFCache
    IsHFCache -->|Yes| MapHF
    IsHFCache -->|No| MapCustom
    MapHF --> ContModel
    MapCustom --> ContModel
```

**Diagram: Model Path Mapping to Code Entities**

**Sources:** [scripts/nemotron.sh:354-368]()

---

## Mode Comparison and Selection Guide

### Decision Matrix

| Metric | llamacpp (Q8/Q4) | vLLM (BF16/FP8) |
|--------|------------------|-----------------|
| **Startup Time** | Fast (~60s) | Slow (~900s) |
| **API Type** | Custom `/completion` | OpenAI `/v1/chat/completions` |
| **Concurrency** | Single-slot (Optimized) | Multi-request batching |
| **VRAM Management** | Fixed allocation | Dynamic (`gpu_memory_utilization`) |

**Sources:** [scripts/start_unified.sh:57-61](), [scripts/start_unified.sh:100-131]()

---

## Performance and Memory Management

### VRAM Allocation Optimization
To prevent memory fragmentation, especially on 32GB cards running Q8 models, the system configures PyTorch:
- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` is injected into the container environment [scripts/nemotron.sh:350]().

### Service Sequencing
To ensure ASR and TTS (which have smaller, fixed footprints) successfully claim their required VRAM, the startup script initializes them before the LLM:
1. **ASR** starts first [scripts/start_unified.sh:184]().
2. **TTS** starts second [scripts/start_unified.sh:201]().
3. **LLM** starts last, consuming the remaining allocated VRAM [scripts/start_unified.sh:211]().

**Sources:** [scripts/nemotron.sh:350](), [scripts/start_unified.sh:184-211]()

---

## Troubleshooting Mode Selection

- **Model Not Found:** If `nemotron.sh` cannot find a model in the default HF paths and none is provided via `--model`, it will fallback to `llamacpp-q8` but may fail inside the container if the file is missing [scripts/nemotron.sh:61-67]().
- **vLLM Timeout:** If the LLM service fails to start within the default timeout, increase `SERVICE_TIMEOUT` in your environment before running the start command [scripts/start_unified.sh:57-61]().
- **Gated Models:** For NVIDIA-hosted models on HuggingFace, ensure `HUGGINGFACE_ACCESS_TOKEN` is exported on the host [scripts/nemotron.sh:117]().

**Sources:** [scripts/nemotron.sh:61-67](), [scripts/nemotron.sh:117](), [scripts/start_unified.sh:57-61]()

---

# Page: Service Configuration

# Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



This page documents how to configure the three core services (ASR, TTS, LLM) when running in the local unified Docker container. It covers service enablement flags, port mappings, model path configuration, environment variables, and advanced options that control service behavior and resource allocation.

For information about the container management commands that use these configurations, see [4.2 Container Management with nemotron.sh](). For LLM-specific model selection and mode configuration, see [4.3 LLM Modes and Model Selection](). For cloud deployment configuration, see [5. Cloud Deployment]().

## Configuration Architecture

The unified container's configuration flows from the host script through Docker runtime parameters to the services running inside the container. The `scripts/nemotron.sh` script acts as the configuration interface, translating command-line options into Docker environment variables and volume mounts.

**Configuration Flow: Host to Service**

```mermaid
graph TB
    Host["Host: scripts/nemotron.sh"]
    DockerArgs["Docker Runtime Arguments"]
    ContainerEnv["Container Environment Variables"]
    StartScript["scripts/start_unified.sh"]
    
    subgraph Services["Service Processes"]
        ASR["ASR Service<br/>(src/nemotron_speech/server.py)<br/>Port 8080"]
        TTS["TTS Service<br/>(src/nemotron_speech/tts_server.py)<br/>Port 8001"]
        LLM["LLM Service<br/>(llama.cpp or vLLM)<br/>Port 8000"]
    end
    
    Host -->|"--mode, --model, --no-asr"| DockerArgs
    DockerArgs -->|"-e ENABLE_ASR=true<br/>-e LLM_MODE=llamacpp-q8"| ContainerEnv
    ContainerEnv --> StartScript
    StartScript -->|"Checks ENABLE_ASR"| ASR
    StartScript -->|"Checks ENABLE_TTS"| TTS
    StartScript -->|"Checks ENABLE_LLM"| LLM
    
    VolumeMounts["Docker Volume Mounts"]
    HFCache["/root/.cache/huggingface"]
    ProjectDir["/workspace"]
    
    Host -->|"-v ~/.cache/huggingface"| VolumeMounts
    Host -->|"-v $PROJECT_DIR"| VolumeMounts
    VolumeMounts --> HFCache
    VolumeMounts --> ProjectDir
    
    HFCache -.->|"Model Weights"| Services
    ProjectDir -.->|"Source Code"| StartScript
```

Sources: [scripts/nemotron.sh:37-66](), [scripts/nemotron.sh:306-387](), [scripts/start_unified.sh:52-55]()

## Service Enablement Flags

Each service can be independently enabled or disabled using command-line flags passed to `nemotron.sh`. This allows running subsets of services for specialized use cases (e.g., ASR+TTS only without LLM).

| Flag | Environment Variable | Default | Effect |
|------|---------------------|---------|--------|
| `--no-asr` | `ENABLE_ASR=false` | `true` | Disables ASR service, port 8080 not exposed |
| `--no-tts` | `ENABLE_TTS=false` | `true` | Disables TTS service, port 8001 not exposed |
| `--no-llm` | `ENABLE_LLM=false` | `true` | Disables LLM service, port 8000 not exposed |

**Service Startup Logic**

```mermaid
graph LR
    Start["scripts/start_unified.sh"]
    
    CheckASR{"ENABLE_ASR<br/>== 'true'?"}
    CheckTTS{"ENABLE_TTS<br/>== 'true'?"}
    CheckLLM{"ENABLE_LLM<br/>== 'true'?"}
    
    ASRProc["Launch ASR<br/>python src/nemotron_speech/server.py"]
    TTSProc["Launch TTS<br/>python src/nemotron_speech/tts_server.py"]
    LLMProc["Launch LLM<br/>(LlamaCpp or vLLM)"]
    
    Start --> CheckASR
    CheckASR -->|"Yes"| ASRProc
    
    Start --> CheckTTS
    CheckTTS -->|"Yes"| TTSProc
    
    Start --> CheckLLM
    CheckLLM -->|"Yes"| LLMProc
```

The `scripts/start_unified.sh` script inside the container reads these environment variables to determine which services to launch. Each service runs as a separate background process with its logs redirected to `/var/log/nemotron/{asr,tts,llm}.log`.

Sources: [scripts/nemotron.sh:161-172](), [scripts/start_unified.sh:52-54](), [scripts/start_unified.sh:81-84]()

## Port Configuration and Network Modes

The container exposes three service ports that map to localhost on the host machine. Port mapping behavior differs between LLM modes due to networking requirements.

**Service Ports**

| Service | Container Port | Host Port | Protocol | Health Endpoint |
|---------|---------------|-----------|----------|-----------------|
| ASR | 8080 | 8080 | WebSocket + HTTP | `GET /health` |
| TTS | 8001 | 8001 | WebSocket + HTTP | `GET /health` |
| LLM | 8000 | 8000 | HTTP | `GET /health` |

**Network Mode Selection**

```mermaid
graph TB
    LLMMode{"LLM_MODE"}
    
    LlamaCpp["llamacpp-q8<br/>or llamacpp-q4"]
    VLLM["vllm<br/>or vllm-fp8"]
    
    BridgeNetwork["Bridge Network<br/>-p 8000:8000<br/>-p 8001:8001<br/>-p 8080:8080"]
    
    HostNetwork["Host Network<br/>--network=host<br/>--ipc=host"]
    
    LLMMode -->|"llamacpp-*"| LlamaCpp
    LLMMode -->|"vllm-*"| VLLM
    
    LlamaCpp --> BridgeNetwork
    VLLM --> HostNetwork
```

The `vllm` modes use `--network=host` to avoid DNS resolution issues when downloading models from HuggingFace and to provide the high-performance IPC required for multi-GPU inference.

Sources: [scripts/nemotron.sh:306-338](), [scripts/start_unified.sh:81-84]()

## Model Path Configuration

Model paths are configured differently for each LLM mode. The `--model` flag behavior changes based on the selected `--mode`.

### llama.cpp Mode Configuration

For `llamacpp-q8` and `llamacpp-q4` modes, the `--model` flag expects a filesystem path to a GGUF file. The script auto-detects models in the HuggingFace cache if not explicitly specified.

**Auto-detection Logic**

```mermaid
graph TB
    Start["nemotron.sh start"]
    
    CheckMode{"LLM_MODE"}
    CheckModel{"--model<br/>specified?"}
    
    Q8Mode["llamacpp-q8"]
    Q4Mode["llamacpp-q4"]
    
    FindQ8["find ~/.cache/huggingface/.../Q8*.gguf"]
    FindQ4["find ~/.cache/huggingface/.../Q4*.gguf"]
    
    UseSpecified["Use specified path"]
    UseDefault["Use auto-detected path"]
    
    ConvertPath["Convert host path to container path<br/>(~/.cache -> /root/.cache)"]
    
    SetLLAMA_MODEL["LLAMA_MODEL=/root/.cache/..."]
    
    Start --> CheckMode
    CheckMode -->|"llamacpp-q8"| Q8Mode
    CheckMode -->|"llamacpp-q4"| Q4Mode
    
    Q8Mode --> CheckModel
    Q4Mode --> CheckModel
    
    CheckModel -->|"Yes"| UseSpecified
    CheckModel -->|"No"| FindQ8
    CheckModel -->|"No"| FindQ4
    
    UseSpecified --> ConvertPath
    UseDefault --> ConvertPath
    ConvertPath --> SetLLAMA_MODEL
```

Sources: [scripts/nemotron.sh:50-66](), [scripts/nemotron.sh:209-248](), [scripts/start_unified.sh:101-113]()

### vLLM Mode Configuration

For `vllm` modes, the `--model` flag expects a HuggingFace model identifier or a local path.

| Parameter | Environment Variable | Default | Format |
|-----------|---------------------|---------|--------|
| `--model` | `VLLM_MODEL` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | HF model ID or path |

Sources: [scripts/nemotron.sh:53-54](), [scripts/nemotron.sh:249-254](), [scripts/start_unified.sh:114-124]()

## Environment Variables Reference

The following variables control service configuration inside the container.

**Core Configuration Variables**

| Variable | Purpose | Set By | Default |
|----------|---------|--------|---------|
| `ENABLE_ASR` | Enable ASR service | `--no-asr` flag | `true` |
| `ENABLE_TTS` | Enable TTS service | `--no-tts` flag | `true` |
| `ENABLE_LLM` | Enable LLM service | `--no-llm` flag | `true` |
| `LLM_MODE` | LLM backend selection | `--mode` flag | `llamacpp-q8` |
| `LLAMA_MODEL` | GGUF model path | `--model` flag | Auto-detected |
| `VLLM_MODEL` | HF model ID | `--model` flag | `nvidia/...BF16` |
| `SERVICE_TIMEOUT` | Startup timeout | Auto-set | `60` (vLLM: `900`) |

**Advanced Configuration Variables**

| Variable | Purpose | Default |
|----------|---------|---------|
| `LLAMA_PARALLEL` | llama.cpp parallel slots | `1` |
| `LLAMA_CTX_SIZE` | llama.cpp context size | `16384` |
| `VLLM_GPU_MEMORY_UTILIZATION` | vLLM VRAM fraction | `0.60` |
| `VLLM_MAX_MODEL_LEN` | vLLM max model length | `16384` |
| `PYTORCH_CUDA_ALLOC_CONF` | PyTorch memory config | `expandable_segments:True` |

Sources: [scripts/nemotron.sh:341-350](), [scripts/start_unified.sh:52-67]()

## Advanced Configuration Options

### Service Startup Timeouts

The `SERVICE_TIMEOUT` variable controls how long `scripts/start_unified.sh` waits for a service's `/health` endpoint to return success. This is automatically increased for vLLM modes as model loading and KV cache allocation can take several minutes.

```mermaid
graph TB
    CheckMode{"LLM_MODE"}
    
    VLLM["vllm or vllm-fp8"]
    LlamaCpp["llamacpp-q8 or q4"]
    
    LongTimeout["SERVICE_TIMEOUT=900<br/>(15 minutes)"]
    ShortTimeout["SERVICE_TIMEOUT=60<br/>(1 minute)"]
    
    CheckMode --> VLLM
    CheckMode --> LlamaCpp
    VLLM --> LongTimeout
    LlamaCpp --> ShortTimeout
```

Sources: [scripts/start_unified.sh:57-61](), [scripts/start_unified.sh:146-175]()

### PyTorch Memory Allocator

The container sets `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` to reduce memory fragmentation. This is critical for the ASR and TTS services which run alongside the LLM on the same GPU, ensuring that the LLM's large static allocations don't prevent the ASR/TTS from allocating smaller, dynamic buffers.

Sources: [scripts/nemotron.sh:350]()

### Volume Mount Configuration

The container requires two primary volume mounts for persistent data and source code access.

| Host Path | Container Path | Purpose | Mode |
|-----------|---------------|---------|------|
| `$PROJECT_DIR` | `/workspace` | Source code and scripts | RW |
| `~/.cache/huggingface` | `/root/.cache/huggingface` | Model weight cache | RW |

If an explicit `--model` path is provided that is outside the HuggingFace cache, the script automatically mounts the parent directory of that model to `/models` inside the container.

Sources: [scripts/nemotron.sh:315-316](), [scripts/nemotron.sh:362-366]()

## Configuration Examples

### Example 1: Multi-GPU vLLM Setup

```bash
# Start with vLLM using all available GPUs via host network
./scripts/nemotron.sh start --mode vllm
```

### Example 2: Lightweight ASR/TTS Development

```bash
# Disable LLM to save VRAM for ASR/TTS development
./scripts/nemotron.sh start --no-llm
```

### Example 3: Custom Quantization Model

```bash
# Run with a specific GGUF model located outside the HF cache
./scripts/nemotron.sh start --mode llamacpp-q4 --model /path/to/my_model.gguf
```

Sources: [scripts/nemotron.sh:98-112](), [scripts/start_unified.sh:31-45]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)
- [src/nemotron_speech/modal/asr_server_modal.py](src/nemotron_speech/modal/asr_server_modal.py)
- [src/nemotron_speech/modal/tts_server_modal.py](src/nemotron_speech/modal/tts_server_modal.py)
- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)

</details>



## Purpose and Scope

This page covers deploying the Nemotron Voice Agent system to cloud infrastructure using two complementary platforms: **Modal** for hosting AI services (ASR, TTS, LLM) as serverless functions, and **Pipecat Cloud** for deploying the bot orchestration layer as a managed agent. This enables scalable, production-ready voice agents without managing hardware infrastructure.

For local deployment using Docker containers, see [Local Deployment](#4). For details on individual service architectures, see [Services Deep Dive](#6). For bot implementation details, see [Bot Implementations](#7).

---

## Cloud Deployment Architecture

The cloud deployment strategy separates concerns into two layers:

1. **Service Layer (Modal)**: Individual AI services (ASR, TTS, LLM) deployed as independent Modal functions with isolated scaling, monitoring, and resource management.
2. **Bot Layer (Pipecat Cloud or Local)**: Orchestration logic that coordinates services and manages WebRTC connections to end users.

### System Deployment Overview
```mermaid
graph TB
    subgraph "Modal Platform - Service Layer"
        ASR["ASR Service<br/>modal.Cls: NemotronASRModel<br/>L40S GPU"]
        LLM["vLLM Service<br/>modal.Function: serve<br/>B200 GPU"]
        TTS["TTS Service<br/>modal.Cls: MagpieTTSServer<br/>L40S/A100 GPU"]
    end
    
    subgraph "Bot Layer - Two Options"
        subgraph "Option A: Pipecat Cloud"
            PCCBot["Deployed Agent<br/>Docker: Dockerfile.bot<br/>Managed Infrastructure"]
            PCCSecrets["Secret Set<br/>Service URLs + Keys"]
        end
        
        subgraph "Option B: Local Development"
            LocalBot["Local Bot Process<br/>bot_modal.py<br/>Dynamic Endpoint Discovery"]
        end
    end
    
    subgraph "End Users"
        Users["Browser/Phone Clients<br/>WebRTC/Telephony"]
    end
    
    PCCBot -->|"WSS"| ASR
    PCCBot -->|"HTTPS"| LLM
    PCCBot -->|"WSS"| TTS
    PCCSecrets -.->|"configure"| PCCBot
    
    LocalBot -->|"modal.Cls.from_name()"| ASR
    LocalBot -->|"modal.Function.from_name()"| LLM
    LocalBot -->|"modal.Cls.from_name()"| TTS
    
    Users <-->|"WebRTC"| PCCBot
    Users <-->|"WebRTC"| LocalBot
```
**Sources:** [pipecat_bots/modal/bot_modal.py:53-64](), [src/nemotron_speech/modal/asr_server_modal.py:133-142](), [src/nemotron_speech/modal/vllm_modal.py:44-59]()

---

## Modal Service Deployment

### Overview

Modal provides serverless GPU infrastructure with automatic scaling and persistent model caching via Volumes. Each service is defined in its own file and deployed as a standalone app.

**Key Modal Concepts:**
- `modal.Cls`: Class-based deployment for stateful services like `NemotronASRModel` [src/nemotron_speech/modal/asr_server_modal.py:142-142]() and `MagpieTTSServer`.
- `modal.Function`: Function-based deployment for services like the vLLM `serve` function [src/nemotron_speech/modal/vllm_modal.py:59-59]().
- `modal.Volume`: Persistent storage for model caching (e.g., `nemotron-speech` [src/nemotron_speech/modal/asr_server_modal.py:28-28]()).

### Deployment Commands

Deploy the three core services using the Modal CLI:

```bash
# Deploy ASR service
modal deploy -m src.nemotron_speech.modal.asr_server_modal

# Deploy TTS service
modal deploy -m src.nemotron_speech.modal.tts_server_modal

# Deploy vLLM service
modal deploy -m src.nemotron_speech.modal.vllm_modal
```
**Sources:** [src/nemotron_speech/modal/asr_server_modal.py:5-12](), [src/nemotron_speech/modal/tts_server_modal.py:5-9]()

### Service Infrastructure Mapping
```mermaid
graph LR
    subgraph "ASR Deployment"
        ASR_Code["asr_server_modal.py"]
        ASR_Class["NemotronASRModel"]
        ASR_Vol["Volume: nemotron-speech"]
        ASR_GPU["GPU: L40S"]
        
        ASR_Code --> ASR_Class
        ASR_Vol -.-> ASR_Class
        ASR_GPU --- ASR_Class
    end
    
    subgraph "TTS Deployment"
        TTS_Code["tts_server_modal.py"]
        TTS_Class["MagpieTTSServer"]
        TTS_Vol["Volume: magpie-tts-model-cache"]
        
        TTS_Code --> TTS_Class
        TTS_Vol -.-> TTS_Class
    end
    
    subgraph "vLLM Deployment"
        LLM_Code["vllm_modal.py"]
        LLM_Func["serve()"]
        LLM_GPU["GPU: B200:1"]
        
        LLM_Code --> LLM_Func
        LLM_GPU --- LLM_Func
    end
```
**Sources:** [src/nemotron_speech/modal/asr_server_modal.py:28-142](), [src/nemotron_speech/modal/tts_server_modal.py:23-25](), [src/nemotron_speech/modal/vllm_modal.py:34-59]()

---

## Pipecat Cloud Bot Deployment

Pipecat Cloud manages the bot orchestration layer. For detailed steps on Docker builds and secret management, see [Pipecat Cloud Deployment](#5.5).

### Secret Configuration
The bot requires several environment variables to connect to Modal services. When deploying to Pipecat Cloud, these are typically set via a secret set.

| Variable | Description | Source in Code |
|----------|-------------|----------------|
| `NVIDIA_ASR_URL` | WebSocket URL for ASR | [pipecat_bots/modal/bot_modal.py:55-55]() |
| `NVIDIA_LLM_URL` | vLLM API URL | [pipecat_bots/modal/bot_modal.py:57-57]() |
| `NVIDIA_TTS_URL` | Magpie TTS server URL | [pipecat_bots/modal/bot_modal.py:64-64]() |

---

## Using Modal Services with Local Bot

### bot_modal.py Overview

The `bot_modal.py` script is specifically designed to run locally while consuming services hosted on Modal. It performs dynamic discovery of the Modal endpoints.

### Dynamic Endpoint Discovery
The bot uses the Modal client to look up the public URLs of the deployed services:

```python
# Discovery of ASR service
asr_instance = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")()
NVIDIA_ASR_URL = asr_instance.api.get_web_url().replace("https://", "wss://")

# Discovery of vLLM service
llm_instance = modal.Function.from_name("nemotron-nano-vllm", "serve")
NVIDIA_LLM_URL = llm_instance.get_web_url() + "/v1"
```
**Sources:** [pipecat_bots/modal/bot_modal.py:54-57]()

### Running the Bot
```bash
uv run pipecat_bots/modal/bot_modal.py
```
**Sources:** [pipecat_bots/modal/bot_modal.py:14-14]()

---

## Service Deployment Details

### ASR Service (Modal)
The ASR service uses the `NemotronASRModel` class, which initializes the `nemo_asr.models.ASRModel` from the `nvidia/nemotron-speech-streaming-en-0.6b` checkpoint [src/nemotron_speech/modal/asr_server_modal.py:142-152](). It runs on an **L40S** GPU [src/nemotron_speech/modal/asr_server_modal.py:138-138](). For more details, see [ASR Service on Modal](#5.2).

### TTS Service (Modal)
The TTS service hosts the `MagpieTTSServer` class. It utilizes `nemo_toolkit[tts]` and supports adaptive streaming modes [src/nemotron_speech/modal/tts_server_modal.py:51-54](). For more details, see [TTS Service on Modal](#5.3).

### vLLM Service (Modal)
The vLLM service deploys the `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` model [src/nemotron_speech/modal/vllm_modal.py:9-9](). It is configured to run on a **B200** GPU by default [src/nemotron_speech/modal/vllm_modal.py:46-46](). It serves an OpenAI-compatible API at `/v1/chat/completions` [src/nemotron_speech/modal/vllm_modal.py:128-129](). For more details, see [vLLM Service on Modal](#5.4).

---

## Child Pages

- [Modal Deployment Overview](#5.1) — Detailed workflow and platform introduction.
- [ASR Service on Modal](#5.2) — Technical configuration of the streaming ASR container.
- [TTS Service on Modal](#5.3) — Adaptive streaming and vocoder artifact handling on Modal.
- [vLLM Service on Modal](#5.4) — Multi-GPU vLLM deployment for high-throughput LLM inference.
- [Pipecat Cloud Deployment](#5.5) — Complete guide to deploying the bot container and managing secrets.

---

# Page: Modal Deployment Overview

# Modal Deployment Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/modal/asr_server_modal.py](src/nemotron_speech/modal/asr_server_modal.py)
- [src/nemotron_speech/modal/tts_server_modal.py](src/nemotron_speech/modal/tts_server_modal.py)
- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)

</details>



This document introduces the Modal cloud deployment platform and explains how the Nemotron Voice Agent services are deployed as serverless functions. It covers the deployment workflow, cold-start characteristics, and service discovery patterns.

## Modal Platform Overview

Modal is a serverless compute platform that provides GPU-accelerated containers for AI workloads. In this system, Modal serves as the cloud deployment target for the three core inference services (ASR, TTS, and vLLM). Each service is deployed as an independent Modal app with its own GPU allocation, caching strategy, and scaling configuration.

### Why Modal for Voice Agents

Modal provides several advantages for voice agent deployments:

| Feature | Benefit |
|---------|---------|
| **GPU Autoscaling** | Services scale to zero when idle, reducing costs. |
| **Independent Scaling** | ASR, LLM, and TTS scale independently based on load. |
| **Persistent Volumes** | Model weights cached across container restarts via `modal.Volume`. |
| **Cold-Start Optimization** | Warm container options (`min_containers`) for production use. |
| **WebSocket Support** | Native support for streaming protocols required by ASR and TTS. |

Sources: [src/nemotron_speech/modal/asr_server_modal.py:25-28](), [src/nemotron_speech/modal/tts_server_modal.py:23-25](), [src/nemotron_speech/modal/vllm_modal.py:29-34]()

## Deployment Architecture

The following diagram shows how the three services are deployed to Modal and how they are accessed from bot implementations.

### Service Entity Mapping

```mermaid
graph TB
    subgraph "Modal_Cloud"
        subgraph "ASR_Deployment"
            ASR_Cls["@app.cls<br/>NemotronASRModel<br/>L40S GPU"]
            ASR_Vol["modal.Volume<br/>nemotron-speech"]
            ASR_WS["WebSocket Server<br/>FastAPI /ws"]
            ASR_Cls --> ASR_WS
            ASR_Vol -.->|"/cache"| ASR_Cls
        end
        
        subgraph "vLLM_Deployment"
            LLM_Func["@app.function<br/>serve<br/>B200 GPU"]
            LLM_HF_Vol["modal.Volume<br/>huggingface-cache"]
            LLM_V_Vol["modal.Volume<br/>vllm-cache"]
            LLM_API["vLLM OpenAI API<br/>/v1/chat/completions"]
            LLM_Func --> LLM_API
            LLM_HF_Vol -.->|"/root/.cache/huggingface"| LLM_Func
            LLM_V_Vol -.->|"/root/.cache/vllm"| LLM_Func
        end
        
        subgraph "TTS_Deployment"
            TTS_Cls["@app.cls<br/>MagpieTTSServer<br/>A100 GPU"]
            TTS_Vol["modal.Volume<br/>magpie-tts-model-cache"]
            TTS_WS["WebSocket + REST<br/>/ws/tts/stream"]
            TTS_Cls --> TTS_WS
            TTS_Vol -.->|"/tts-model"| TTS_Cls
        end
    end
    
    subgraph "Bot_Implementations"
        BotModal["bot_modal.py"]
    end
    
    BotModal -->|"modal.Cls.from_name"| ASR_Cls
    BotModal -->|"modal.Function.from_name"| LLM_Func
    BotModal -->|"modal.Cls.from_name"| TTS_Cls
```

Sources: [src/nemotron_speech/modal/asr_server_modal.py:133-142](), [src/nemotron_speech/modal/tts_server_modal.py:231-237](), [src/nemotron_speech/modal/vllm_modal.py:44-59]()

## Deployment Workflow

### Deploying Services

Each service is deployed independently using the `modal deploy` command. The codebase uses `modal.App` to define the environment and resources.

| Service | Deployment Command | Primary GPU | Module Path |
|---------|-------------------|-------------|-------------|
| **ASR** | `modal deploy src/nemotron_speech/modal/asr_server_modal.py` | L40S | [src/nemotron_speech/modal/asr_server_modal.py:138]() |
| **TTS** | `modal deploy src/nemotron_speech/modal/tts_server_modal.py` | A100 | [src/nemotron_speech/modal/tts_server_modal.py:234]() |
| **vLLM** | `modal deploy src/nemotron_speech/modal/vllm_modal.py` | B200 | [src/nemotron_speech/modal/vllm_modal.py:46]() |

**Deployment Names**:
- ASR: `nemotron-asr-server` [src/nemotron_speech/modal/asr_server_modal.py:25]()
- TTS: `magpie-tts-server` [src/nemotron_speech/modal/tts_server_modal.py:23]()
- vLLM: `nemotron-nano-vllm` [src/nemotron_speech/modal/vllm_modal.py:34]()

### Container Initialization

The services use specific Modal life-cycle hooks to manage heavy resources:
1. **`modal.Image`**: Defines the system dependencies (CUDA 13, NeMo, vLLM).
2. **`modal.Volume`**: Mounts persistent storage for models to avoid re-downloading on every boot.
3. **`@modal.enter()`**: Used in `NemotronASRModel` and `MagpieTTSServer` to load model weights into GPU memory once per container start.

Sources: [src/nemotron_speech/modal/asr_server_modal.py:145-147](), [src/nemotron_speech/modal/tts_server_modal.py:239-241]()

## Cold-Start Characteristics

Cold-start time is the duration from receiving the first request to when the service is ready for inference. 

### Cold-Start Time Breakdown

| Service | Model Size | Primary Cause of Delay | Implementation Detail |
|---------|------------|-------------------------|-----------------------|
| **ASR** | 0.6B | Model Loading | `nemo_asr.models.ASRModel.from_pretrained` [src/nemotron_speech/modal/asr_server_modal.py:152]() |
| **TTS** | 357M | Loading + JIT | Loading Magpie and Vocoder weights [src/nemotron_speech/modal/tts_server_modal.py:245-250]() |
| **vLLM** | 30B | Weight Loading + Graph Capture | `vllm serve` with `--no-enforce-eager` (default) [src/nemotron_speech/modal/vllm_modal.py:84]() |

**Optimization Strategies**:
- **vLLM Fast Boot**: Setting `FAST_BOOT = True` in `vllm_modal.py` enables `--enforce-eager`, which skips CUDA graph capture to speed up the initial boot at the cost of slightly higher inference latency [src/nemotron_speech/modal/vllm_modal.py:32-84]().
- **Persistent Caching**: vLLM uses two volumes (`huggingface-cache` and `vllm-cache`) to store both weights and compiled artifacts [src/nemotron_speech/modal/vllm_modal.py:49-52]().

## Service Interaction and Data Flow

The following diagram illustrates how a client request flows through the Modal-deployed infrastructure.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as WebRTC/WebSocket Client
    participant Bot as bot_modal.py
    participant ASR as NemotronASRModel (Modal)
    participant LLM as vLLM (Modal)
    participant TTS as MagpieTTSServer (Modal)

    Client->>Bot: Audio Stream
    Bot->>ASR: Binary Audio Chunks (WSS)
    Note over ASR: load_model() on cold start
    ASR-->>Bot: JSON Transcripts
    Bot->>LLM: Prompt (HTTP /v1/chat/completions)
    Note over LLM: serve() subprocess starts
    LLM-->>Bot: Text Stream (SSE)
    Bot->>TTS: Text Segments (WSS)
    Note over TTS: load_model() on cold start
    TTS-->>Bot: Binary Audio (WSS)
    Bot->>Client: Audio Output
```

Sources: [src/nemotron_speech/modal/asr_server_modal.py:25-31](), [src/nemotron_speech/modal/tts_server_modal.py:23-27](), [src/nemotron_speech/modal/vllm_modal.py:34-38]()

## Volume Management

Modal Volumes are critical for managing the large model weights used in this project.

| Service | Volume Name | Mount Path | Purpose |
|---------|-------------|------------|---------|
| ASR | `nemotron-speech` | `/cache` | Stores Nemotron-Speech 0.6B weights. [src/nemotron_speech/modal/asr_server_modal.py:28-29]() |
| TTS | `magpie-tts-model-cache` | `/tts-model` | Stores Magpie TTS and HiFi-GAN weights. [src/nemotron_speech/modal/tts_server_modal.py:25-26]() |
| vLLM | `huggingface-cache` | `/root/.cache/huggingface` | Stores the 30B LLM weights. [src/nemotron_speech/modal/vllm_modal.py:29-50]() |
| vLLM | `vllm-cache` | `/root/.cache/vllm` | Stores vLLM compiled kernels and configs. [src/nemotron_speech/modal/vllm_modal.py:30-51]() |

Sources: [src/nemotron_speech/modal/asr_server_modal.py:28-29](), [src/nemotron_speech/modal/tts_server_modal.py:25-26](), [src/nemotron_speech/modal/vllm_modal.py:29-31]()

---

# Page: ASR Service on Modal

# ASR Service on Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/modal/asr_server_modal.py](src/nemotron_speech/modal/asr_server_modal.py)

</details>



## Purpose and Scope

This page documents the Modal deployment of the Nemotron Streaming ASR service, which provides real-time speech-to-text transcription via WebSocket. The deployment packages the `nvidia/nemotron-speech-streaming-en-0.6b` model in a serverless Modal container with L40S GPU support, enabling true incremental streaming transcription with ~30 second cold start time [src/nemotron_speech/modal/asr_server_modal.py:1-12]().

For general Modal deployment concepts and cold-start characteristics across all services, see [5.1 Modal Deployment Overview](). For ASR service internals and the streaming inference algorithm, see [6.1 ASR Service Architecture](). For local ASR deployment using the unified container, see [4 Local Deployment]().

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:1-12]()

---

## Modal Deployment Architecture

### App and Image Configuration

The ASR service is deployed as a Modal App named `nemotron-asr-server` [src/nemotron_speech/modal/asr_server_modal.py:25]() with a custom container image built from `nvidia/cuda:13.0.1-cudnn-devel-ubuntu22.04` [src/nemotron_speech/modal/asr_server_modal.py:35-37](). The image includes:

- **NeMo Toolkit**: Installed from source at commit `644201898480ec8c8d0a637f0c773825509ac4dc` with ASR extensions [src/nemotron_speech/modal/asr_server_modal.py:56-57]().
- **PyTorch**: Base CUDA 13.0.1 support for GPU inference [src/nemotron_speech/modal/asr_server_modal.py:46]().
- **FastAPI**: WebSocket server framework with standard extensions [src/nemotron_speech/modal/asr_server_modal.py:53-54]().
- **HuggingFace Hub**: Model downloading with `hf_transfer` acceleration enabled [src/nemotron_speech/modal/asr_server_modal.py:43-44]().

The deployment uses a persistent Modal Volume named `nemotron-speech` mounted at `/cache` for model caching [src/nemotron_speech/modal/asr_server_modal.py:28-29]().

```mermaid
graph TB
    subgraph "Modal App: nemotron-asr-server"
        subgraph "Container Image"
            BaseImage["nvidia/cuda:13.0.1-cudnn-devel-ubuntu22.04<br/>Python 3.11"]
            SysPackages["System Packages<br/>git, libsndfile1, ffmpeg"]
            PyPackages["Python Packages<br/>torch, aiohttp, loguru<br/>fastapi[standard], websockets"]
            NeMo["NeMo Toolkit ASR<br/>commit 64420189"]
            
            BaseImage --> SysPackages
            SysPackages --> PyPackages
            PyPackages --> NeMo
        end
        
        subgraph "Runtime Resources"
            Volume["Modal Volume<br/>nemotron-speech<br/>/cache"]
            GPU["L40S GPU<br/>~30s cold start"]
            Timeout["timeout=3600s<br/>1 hour max"]
        end
        
        subgraph "NemotronASRModel Class"
            LoadModel["@modal.enter()<br/>load_model()"]
            API["@modal.asgi_app()<br/>api()"]
            
            LoadModel --> ModelInstance["self.model<br/>ASRModel.from_pretrained()"]
            LoadModel --> InferenceLock["self.inference_lock<br/>asyncio.Lock()"]
            LoadModel --> Sessions["self.sessions<br/>dict[str, ASRSession]"]
            
            API --> FastAPIApp["FastAPI()<br/>WebSocket endpoints"]
        end
        
        Volume -.cache.-> ModelInstance
        GPU --> LoadModel
        Timeout --> LoadModel
    end
    
    subgraph "Endpoints"
        Health["GET /health<br/>Health check"]
        WebSocket["WS /<br/>Streaming ASR"]
    end
    
    FastAPIApp --> Health
    FastAPIApp --> WebSocket
```

**Diagram: Modal Deployment Structure with Container Image, Resources, and Endpoints**

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:24-63](), [src/nemotron_speech/modal/asr_server_modal.py:133-142]()

---

### NemotronASRModel Class

The `NemotronASRModel` class is the main Modal class decorated with `@app.cls()` [src/nemotron_speech/modal/asr_server_modal.py:133-142](). It manages model lifecycle, inference execution, and WebSocket connections:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **Model Loading** | Initialize ASR model on container startup | `load_model()` [src/nemotron_speech/modal/asr_server_modal.py:146]() |
| **Session Management** | Track per-connection state | `self.sessions` dict [src/nemotron_speech/modal/asr_server_modal.py:225]() |
| **Inference Lock** | Serialize GPU access for thread safety | `self.inference_lock` asyncio.Lock [src/nemotron_speech/modal/asr_server_modal.py:222]() |
| **WebSocket Server** | Expose FastAPI/WebSocket endpoints | `api()` [src/nemotron_speech/modal/asr_server_modal.py:629]() |

The `@modal.enter()` decorator on `load_model()` ensures the model is loaded once per container, with warmup inference to pre-allocate GPU memory [src/nemotron_speech/modal/asr_server_modal.py:218-220]().

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:133-225]()

---

## Session State Management

### ASRSession Dataclass

Each WebSocket connection creates an `ASRSession` instance that maintains all state required for true incremental streaming transcription [src/nemotron_speech/modal/asr_server_modal.py:85-116]():

```mermaid
graph LR
    subgraph "ASRSession Dataclass"
        ID["id: str<br/>8-char UUID"]
        WS["websocket: WebSocket<br/>Connection handle"]
        
        subgraph "Audio State"
            AccAudio["accumulated_audio<br/>np.ndarray<br/>All audio received"]
            EmittedFrames["emitted_frames: int<br/>Mel frames sent to encoder"]
            OverlapBuffer["overlap_buffer<br/>np.ndarray<br/>~90ms context for resets"]
        end
        
        subgraph "Encoder Cache"
            CacheChannel["cache_last_channel"]
            CacheTime["cache_last_time"]
            CacheLen["cache_last_channel_len"]
        end
        
        subgraph "Decoder State"
            PrevHyp["previous_hypotheses<br/>Beam search state"]
            PredOut["pred_out_stream<br/>CTC predictions"]
        end
        
        subgraph "Text Tracking"
            CurrentText["current_text: str<br/>Model's cumulative output"]
            LastEmitted["last_emitted_text: str<br/>For deduplication"]
        end
    end
    
    AccAudio --> EmittedFrames
    EmittedFrames --> CacheChannel
    EmittedFrames --> CacheTime
    EmittedFrames --> CacheLen
    
    CacheChannel --> PrevHyp
    CacheTime --> PrevHyp
    CacheLen --> PrevHyp
    
    PrevHyp --> PredOut
    PredOut --> CurrentText
    CurrentText --> LastEmitted
```

**Diagram: ASRSession State Components for Incremental Streaming**

The session preserves encoder and decoder caches across audio chunks, enabling the model to maintain acoustic and linguistic context without reprocessing previous audio. The `overlap_buffer` stores the last ~90ms of audio (calculated as `pre_encode_cache_size * hop_samples`) to provide left-context when resetting mid-utterance [src/nemotron_speech/modal/asr_server_modal.py:113-116](), [src/nemotron_speech/modal/asr_server_modal.py:206-210]().

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:84-116](), [src/nemotron_speech/modal/asr_server_modal.py:206-216]()

---

## WebSocket Protocol

### Endpoints

The FastAPI app exposes two endpoints [src/nemotron_speech/modal/asr_server_modal.py:633-646]():

1. **`GET /health`**: Returns server status and model configuration.
2. **`WS /`**: WebSocket streaming ASR endpoint.

### Message Protocol

The WebSocket protocol supports bidirectional streaming with JSON control messages and binary audio data [src/nemotron_speech/modal/asr_server_modal.py:648-728]():

```mermaid
sequenceDiagram
    participant Client
    participant Server as "NemotronASRModel"
    
    Client->>Server: Connect WS /
    Server->>Server: Create ASRSession<br/>_init_session()
    Server->>Client: {"type": "ready"}
    
    loop Streaming Audio
        Client->>Server: Binary: 16-bit PCM @ 16kHz
        Server->>Server: _handle_audio()<br/>Accumulate & process chunks
        Server->>Client: {"type": "transcript",<br/>"text": "...",<br/>"is_final": false}
    end
    
    Note over Client,Server: Soft Reset (VAD threshold)
    Client->>Server: {"type": "reset",<br/>"finalize": false}
    Server->>Server: Return current_text<br/>~0ms latency
    Server->>Client: {"type": "transcript",<br/>"text": "...",<br/>"is_final": true,<br/>"finalize": false}
    
    Note over Client,Server: Hard Reset (User done speaking)
    Client->>Server: {"type": "reset",<br/>"finalize": true}
    Server->>Server: Add padding<br/>keep_all_outputs=True<br/>Reset state
    Server->>Client: {"type": "transcript",<br/>"text": "delta_text",<br/>"is_final": true,<br/>"finalize": true}
    
    Client->>Server: Disconnect
    Server->>Server: Cleanup session
```

**Diagram: WebSocket Message Flow for ASR Streaming and Reset Operations**

#### Message Types

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Server → Client | `ready` | JSON | Signals server is initialized and ready for audio [src/nemotron_speech/modal/asr_server_modal.py:660]() |
| Client → Server | Audio | Binary | Raw 16-bit PCM audio at 16kHz, mono [src/nemotron_speech/modal/asr_server_modal.py:672]() |
| Server → Client | `transcript` | JSON | Transcription result with `text`, `is_final`, `finalize` fields [src/nemotron_speech/modal/asr_server_modal.py:401]() |
| Client → Server | `reset` or `end` | JSON | Trigger reset with `finalize: bool` flag [src/nemotron_speech/modal/asr_server_modal.py:680-692]() |
| Server → Client | `error` | JSON | Error message with `message` field [src/nemotron_speech/modal/asr_server_modal.py:721]() |

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:648-728](), [src/nemotron_speech/modal/asr_server_modal.py:413-543]()

---

## Streaming Inference Pipeline

### Audio Processing Flow

The streaming inference pipeline processes audio incrementally using mel spectrogram frames [src/nemotron_speech/modal/asr_server_modal.py:299-411]():

```mermaid
graph TB
    subgraph "Audio Accumulation"
        RawAudio["16-bit PCM bytes @ 16kHz<br/>Client sends ~100ms chunks"]
        Convert["np.frombuffer()<br/>Convert to float32<br/>Normalize by 32768.0"]
        Accumulate["Concatenate to<br/>session.accumulated_audio"]
        
        RawAudio --> Convert
        Convert --> Accumulate
    end
    
    subgraph "Mel Spectrogram Generation"
        Preprocess["model.preprocessor()<br/>Generate mel frames<br/>hop_length=10ms"]
        CheckFrames["available_frames =<br/>mel.shape[-1] - 1<br/>Exclude edge frame"]
        NeedMore{"new_frames >= shift_frames<br/>(16 frames = 160ms)"}
        
        Accumulate --> Preprocess
        Preprocess --> CheckFrames
        CheckFrames --> NeedMore
        NeedMore -->|No| WaitMore["Wait for more audio"]
        NeedMore -->|Yes| ExtractChunk
    end
    
    subgraph "Chunk Extraction"
        ExtractChunk["Extract chunk with<br/>pre_encode_cache_size<br/>(9 frames = 90ms)"]
        FirstChunk{"emitted_frames == 0?"}
        SubsequentChunk["chunk_start = emitted_frames - 9<br/>chunk_end = emitted_frames + 16<br/>drop_extra = 8"]
        InitialChunk["chunk_start = 0<br/>chunk_end = 16<br/>drop_extra = 0"]
        
        ExtractChunk --> FirstChunk
        FirstChunk -->|Yes| InitialChunk
        FirstChunk -->|No| SubsequentChunk
    end
    
    subgraph "Streaming Inference"
        StreamStep["model.conformer_stream_step()<br/>with caches"]
        UpdateCache["Update cache_last_channel,<br/>cache_last_time,<br/>cache_last_channel_len"]
        UpdateDecoder["Update previous_hypotheses,<br/>pred_out_stream"]
        IncrementFrames["emitted_frames += 16"]
        ExtractText["Extract transcription<br/>from hypotheses"]
        
        InitialChunk --> StreamStep
        SubsequentChunk --> StreamStep
        StreamStep --> UpdateCache
        UpdateCache --> UpdateDecoder
        UpdateDecoder --> IncrementFrames
        IncrementFrames --> ExtractText
    end
    
    subgraph "Transcript Emission"
        CheckChange{"text != current_text?"}
        UpdateCurrent["current_text = text"]
        SendInterim["Send WebSocket<br/>is_final=false"]
        
        ExtractText --> CheckChange
        CheckChange -->|Yes| UpdateCurrent
        UpdateCurrent --> SendInterim
        CheckChange -->|No| Skip["Skip duplicate"]
    end
    
    SendInterim --> WaitMore
```

**Diagram: Incremental Audio Processing Pipeline with Frame-Based Streaming**

### Key Parameters

The streaming configuration is calculated from the model's preprocessor and encoder settings [src/nemotron_speech/modal/asr_server_modal.py:182-216]():

- **`hop_length`**: 10ms (0.01s window stride) - converts samples to mel frames [src/nemotron_speech/modal/asr_server_modal.py:184-187]().
- **`shift_frames`**: 16 frames = 160ms audio chunks for encoder [src/nemotron_speech/modal/asr_server_modal.py:189]().
- **`pre_encode_cache_size`**: 9 frames = 90ms left-context overlap [src/nemotron_speech/modal/asr_server_modal.py:192-193]().
- **`drop_extra`**: 8 frames dropped from cache overlap on subsequent chunks [src/nemotron_speech/modal/asr_server_modal.py:196]().
- **`right_context`**: 1 frame = ~80ms lookahead (configurable via `RIGHT_CONTEXT` constant) [src/nemotron_speech/modal/asr_server_modal.py:118]().

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:182-216](), [src/nemotron_speech/modal/asr_server_modal.py:299-411]()

---

## Reset Mechanisms

### Soft vs Hard Reset

The ASR service implements a two-phase reset mechanism critical for optimizing voice-to-voice latency [src/nemotron_speech/modal/asr_server_modal.py:413-543]():

```mermaid
graph TB
    subgraph "Soft Reset: finalize=False"
        SoftTrigger["VADUserStoppedSpeakingFrame<br/>~0.2s silence threshold"]
        SoftReturn["Return session.current_text<br/>No processing<br/>~0ms latency"]
        SoftState["Preserve all state:<br/>- Decoder hypotheses<br/>- Encoder cache<br/>- Audio buffer<br/>- Emitted frames"]
        SoftEmit["Send transcript<br/>is_final=true<br/>finalize=false"]
        
        SoftTrigger --> SoftReturn
        SoftReturn --> SoftState
        SoftState --> SoftEmit
    end
    
    subgraph "Hard Reset: finalize=True"
        HardTrigger["UserStoppedSpeakingFrame<br/>SmartTurn confirms done"]
        AddPadding["Add silence padding<br/>(right_context + 1) * shift_frames<br/>= 320ms for right_context=1"]
        FinalChunk["Process with<br/>keep_all_outputs=True<br/>Capture trailing words"]
        Deduplicate["Server-side deduplication<br/>delta = new_text - last_emitted_text"]
        HardEmit["Send delta only<br/>is_final=true<br/>finalize=true"]
        ResetState["Reset all state:<br/>- _init_session()<br/>- Clear audio buffer<br/>- Reset decoder<br/>- Re-init encoder cache<br/>- Clear overlap_buffer"]
        
        HardTrigger --> AddPadding
        AddPadding --> FinalChunk
        FinalChunk --> Deduplicate
        Deduplicate --> HardEmit
        HardEmit --> ResetState
    end
    
    SoftEmit -.SmartTurn decision.-> HardTrigger
```

**Diagram: Soft vs Hard Reset State Transitions and Processing**

### Soft Reset (finalize=False)

Soft reset provides instant feedback for UI updates by returning the model's current cumulative transcription without any processing [src/nemotron_speech/modal/asr_server_modal.py:433-455]():

1. **Trigger**: VAD detects 0.2s silence.
2. **Processing**: None - just return `session.current_text`.
3. **Latency**: ~0ms (immediate response).
4. **State**: All state preserved (decoder, encoder, audio).
5. **Use case**: Fast preliminary transcription for SmartTurn decision-making.

### Hard Reset (finalize=True)

Hard reset performs complete finalization with trailing word capture [src/nemotron_speech/modal/asr_server_modal.py:457-543]():

1. **Trigger**: SmartTurn confirms user finished speaking.
2. **Processing**: 
   - Append `(RIGHT_CONTEXT + 1) * shift_frames` of silence padding (320ms for `RIGHT_CONTEXT=1`) [src/nemotron_speech/modal/asr_server_modal.py:469-472]().
   - Run `conformer_stream_step()` with `keep_all_outputs=True` to force decoder finalization [src/nemotron_speech/modal/asr_server_modal.py:483]().
   - Extract delta text to avoid downstream duplication [src/nemotron_speech/modal/asr_server_modal.py:510-517]().
3. **Latency**: ~50-100ms (model processing time).
4. **State**: Complete reset via `_init_session()` to prevent memory accumulation [src/nemotron_speech/modal/asr_server_modal.py:525-541]().
5. **Use case**: Final transcription for LLM context.

### Memory Bounding

Hard reset performs a complete state reset to prevent unbounded memory growth [src/nemotron_speech/modal/asr_server_modal.py:525-541]():

- **Audio buffer**: Cleared entirely (no carryover between turns).
- **Decoder state**: Reset fresh to prevent hypothesis accumulation.
- **Encoder cache**: Re-initialized (no leftover cache tensors).
- **Overlap buffer**: Cleared (prevents duplicate transcriptions).

This ensures each conversational turn starts with bounded memory regardless of conversation length.

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:413-543](), [src/nemotron_speech/modal/asr_server_modal.py:545-627]()

---

## Configuration Options

### Right Context Configuration

The `RIGHT_CONTEXT` global variable controls the encoder's lookahead window [src/nemotron_speech/modal/asr_server_modal.py:118](), trading latency for accuracy [src/nemotron_speech/modal/asr_server_modal.py:68-74]():

| Value | Lookahead | Latency Impact | Description |
|-------|-----------|----------------|-------------|
| `0` | ~80ms | Ultra-low | Minimum latency, lower accuracy |
| `1` | ~160ms | Low (recommended) | Default, good balance |
| `6` | ~560ms | Balanced | Higher accuracy |
| `13` | ~1.12s | Highest accuracy | Maximum lookahead |

The encoder's attention context is set via `model.encoder.set_default_att_context_size([70, RIGHT_CONTEXT])` [src/nemotron_speech/modal/asr_server_modal.py:159](), where 70 is the fixed left context.

### GPU Selection

The deployment specifies `gpu="L40S"` [src/nemotron_speech/modal/asr_server_modal.py:138](), providing sufficient VRAM (~24GB) for the 0.6B parameter model with streaming caches.

### Debug Logging

Set `DEBUG_ASR = True` [src/nemotron_speech/modal/asr_server_modal.py:66]() to enable verbose logging of audio chunk hashes and mel frame counts [src/nemotron_speech/modal/asr_server_modal.py:77-81]().

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:68-74](), [src/nemotron_speech/modal/asr_server_modal.py:118](), [src/nemotron_speech/modal/asr_server_modal.py:138]()

---

## Deployment and Testing

### Deploy to Modal

Deploy the service using the Modal CLI:

```bash
modal deploy src/nemotron_speech/modal/asr_server_modal.py
```

### Local Testing

Test the deployed service locally using the built-in test script [src/nemotron_speech/modal/asr_server_modal.py:733-880]():

```bash
python -m src.nemotron_speech.modal.asr_server_modal
```

This script:
1. Discovers the deployed API URL via `modal.Cls.from_name()` [src/nemotron_speech/modal/asr_server_modal.py:741]().
2. Loads a test audio file [src/nemotron_speech/modal/asr_server_modal.py:754]().
3. Streams audio in 100ms chunks to the WebSocket endpoint [src/nemotron_speech/modal/asr_server_modal.py:794-814]().
4. Prints transcripts and calculates Real-Time Factor (RTF) [src/nemotron_speech/modal/asr_server_modal.py:825-871]().

### Health Check

Query the health endpoint to verify deployment [src/nemotron_speech/modal/asr_server_modal.py:633-646]():

```bash
curl https://<modal-url>/health
```

Expected response includes `status: "healthy"` and `model_loaded: true`.

### Bot Integration

Bots connect to the Modal ASR service using the `NVidiaWebSocketSTTService` from Pipecat. The service URL is obtained dynamically:

```python
ASRClass = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")
asr_url = ASRClass().api.web_url
```

**Sources**: [src/nemotron_speech/modal/asr_server_modal.py:733-880](), [src/nemotron_speech/modal/asr_server_modal.py:639-646]()

---

# Page: TTS Service on Modal

# TTS Service on Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/modal/tts_server_modal.py](src/nemotron_speech/modal/tts_server_modal.py)

</details>



This document details the Modal deployment of the Magpie TTS service, including container configuration, adaptive streaming modes, and WebSocket protocol implementation. For the local TTS service implementation, see [TTS Service Architecture](). For other Modal service deployments, see [ASR Service on Modal]() and [vLLM Service on Modal]().

## Overview

The TTS service on Modal provides serverless deployment of the NVIDIA Magpie TTS model (357M parameters) with GPU acceleration on A100 hardware. The deployment implements adaptive streaming that switches between fast Time-To-First-Byte (TTFB) for initial segments and high-quality batch processing for subsequent segments. The service exposes both an OpenAI-compatible HTTP API and a full-duplex WebSocket interface for streaming synthesis.

Key deployment characteristics:
- **Cold start time**: ~60 seconds (model loading + warmup)
- **GPU**: A100 (configurable) [src/nemotron_speech/modal/tts_server_modal.py:311]()
- **Sample rate**: 22kHz mono 16-bit PCM [src/nemotron_speech/modal/tts_server_modal.py:58]()
- **Streaming TTFB**: ~370ms (conservative preset), ~185ms (aggressive preset) [src/nemotron_speech/modal/tts_server_modal.py:437-442]()
- **Model cache**: Persistent Modal Volume at `/tts-model` [src/nemotron_speech/modal/tts_server_modal.py:25-26]()

Sources: [src/nemotron_speech/modal/tts_server_modal.py:1-66]()

## Modal Deployment Architecture

The deployment uses `modal.App` to define the service and `modal.Cls` decorator to create a persistent class instance. The container image is built from NVIDIA CUDA 13.0.1 base with NeMo Toolkit compiled from source. Model weights are cached in a persistent `modal.Volume` that survives container restarts, eliminating repeated downloads.

```mermaid
graph TB
    subgraph "Modal Infrastructure"
        App["modal.App('magpie-tts-server')"]
        Volume["modal.Volume('magpie-tts-model-cache')"]
        Image["Container Image<br/>CUDA 13.0.1 + Python 3.12"]
        
        App --> Deploy["@app.cls"]
        Deploy --> Class["MagpieTTSServer"]
        
        Volume -->|"/tts-model"| Class
        Image -->|runtime| Class
    end
    
    subgraph "MagpieTTSServer Class"
        Enter["@modal.enter()<br/>load_model()"]
        ASGI["@modal.asgi_app()<br/>api()"]
        
        Enter --> Model["self.model<br/>MagpieTTSModel.from_pretrained()"]
        ASGI --> FastAPI["FastAPI Application"]
    end
    
    subgraph "FastAPI Endpoints"
        FastAPI --> Health["/health<br/>GET"]
        FastAPI --> Config["/v1/audio/config<br/>GET"]
        FastAPI --> Speech["/v1/audio/speech<br/>POST"]
        FastAPI --> WS["/ws/tts/stream<br/>WebSocket"]
    end
    
    subgraph "Synthesis Modes"
        Speech --> Batch["_synthesize_batch()<br/>Full generation"]
        WS --> Streaming["_generate_streaming_with_preset()<br/>Chunked output"]
        
        Batch --> Fade["_apply_fade_out()"]
        Streaming --> Overlap["_overlap_add()<br/>Chunk blending"]
        Streaming --> Crossfade["_crossfade_to_silence()<br/>End artifact removal"]
    end
    
    Deploy -.config.-> GPU["gpu='A100'<br/>timeout=3600s"]
    Volume -.mount.-> CachePath["/tts-model<br/>HF_HOME / TORCH_HOME"]
```

**Modal Deployment Architecture**

The `MagpieTTSServer` class manages the lifecycle of the model and the API. The `@modal.enter()` method ensures the model is loaded and warmed up before any requests are served.

Sources: [src/nemotron_speech/modal/tts_server_modal.py:19-56](), [src/nemotron_speech/modal/tts_server_modal.py:307-330](), [src/nemotron_speech/modal/tts_server_modal.py:576-600]()

## Container Image Configuration

The image is built in layers to optimize caching. Environment variables configure HuggingFace transfer acceleration and model cache location. NeMo Toolkit is compiled from source at a pinned commit to ensure compatibility with the Magpie model architecture.

```mermaid
graph TB
    subgraph "Base Image"
        CUDA["nvidia/cuda:13.0.1-cudnn-devel-ubuntu22.04<br/>Python 3.12"]
    end
    
    subgraph "Environment Variables"
        Env1["HF_HUB_ENABLE_HF_TRANSFER=1"]
        Env2["HF_HOME=/tts-model"]
        Env3["TORCH_HOME=/tts-model"]
    end
    
    subgraph "System Packages"
        APT["apt_install()<br/>git, libsndfile1, ffmpeg, cmake, clang"]
    end
    
    subgraph "Python Dependencies"
        UV1["uv_pip_install()<br/>hf_transfer, huggingface_hub<br/>fastapi, loguru, numpy<2.0.0<br/>omegaconf, hydra-core"]
        UV2["uv_pip_install()<br/>nemo_toolkit[tts]<br/>--no-cache"]
    end
    
    CUDA --> Env1
    CUDA --> Env2
    CUDA --> Env3
    CUDA --> APT
    APT --> UV1
    UV1 --> UV2
    UV2 --> Image["Final Image"]
```

**Container Image Build Pipeline**

| Component | Version/Source | Purpose |
|-----------|---------------|---------|
| Base Image | `nvidia/cuda:13.0.1-cudnn-devel-ubuntu22.04` | CUDA runtime and development tools [src/nemotron_speech/modal/tts_server_modal.py:30-31]() |
| Python | 3.12 | Runtime environment [src/nemotron_speech/modal/tts_server_modal.py:31]() |
| NeMo Toolkit | `git@644201898480ec8c` | TTS model loading and inference [src/nemotron_speech/modal/tts_server_modal.py:52]() |
| FastAPI | Latest with `[standard]` | WebSocket and HTTP server [src/nemotron_speech/modal/tts_server_modal.py:45]() |
| HF Transfer | 0.1.9 | Accelerated model downloads [src/nemotron_speech/modal/tts_server_modal.py:42]() |

Sources: [src/nemotron_speech/modal/tts_server_modal.py:29-55]()

## Model Loading and Warmup

The `@modal.enter()` lifecycle hook loads the model once per container startup and performs comprehensive warmup to pre-allocate GPU memory and JIT-compile CUDA kernels.

```mermaid
sequenceDiagram
    participant Modal as Modal Runtime
    participant Enter as load_model()
    participant NeMo as MagpieTTSModel
    participant CUDA as GPU Memory
    participant Batch as do_tts()
    participant Stream as StreamingMagpieTTS
    
    Modal->>Enter: Container startup
    Enter->>NeMo: from_pretrained("nvidia/magpie_tts_multilingual_357m")
    NeMo->>CUDA: Load model weights to GPU
    NeMo-->>Enter: self.model
    
    Note over Enter,Stream: Warmup Phase (batch + streaming)
    
    Enter->>Batch: do_tts(warmup_text, 180 chars)
    Batch->>CUDA: Allocate peak memory
    Batch->>CUDA: JIT compile CUDA kernels
    
    Enter->>Stream: synthesize_streaming(warmup_text)
    Stream->>CUDA: Compile streaming path kernels
    Stream->>CUDA: Enable CFG forward pass
    
    Enter->>CUDA: torch.cuda.empty_cache()
    Enter-->>Modal: Ready for inference
```

**Model Loading and Warmup Sequence**

The warmup process uses a 180-character text that matches the longest expected inputs to allocate peak GPU memory during startup rather than during user requests. Both batch and streaming paths are warmed to ensure all CUDA kernels are compiled.

Sources: [src/nemotron_speech/modal/tts_server_modal.py:319-368]()

### Warmup Configuration

```python
# Warmup text length matches longest expected input (~180 chars)
warmup_text = (
    "I just finished reading a fascinating book about the history of computing. "
    "It discussed how early computers filled entire rooms. "
    "Tell me more about the evolution of computer hardware."
)

# Batch path allocates peak memory
self.model.do_tts(warmup_text, language="en", speaker_index=2, apply_TN=False)

# Streaming path with CFG enabled
config = StreamingConfig(
    min_first_chunk_frames=8,
    chunk_size_frames=16,
    overlap_frames=12,
    use_cfg=True,
)
streamer = StreamingMagpieTTS(self.model, config)
```

Sources: [src/nemotron_speech/modal/tts_server_modal.py:335-361]()

## FastAPI Endpoints

The service exposes four endpoints through a FastAPI application created by the `@modal.asgi_app()` decorator:

### Endpoint Summary

| Endpoint | Method | Purpose | Response Format |
|----------|--------|---------|-----------------|
| `/health` | GET | Health check and model status | JSON [src/nemotron_speech/modal/tts_server_modal.py:602-610]() |
| `/v1/audio/config` | GET | TTS configuration details | JSON [src/nemotron_speech/modal/tts_server_modal.py:612-621]() |
| `/v1/audio/speech` | POST | OpenAI-compatible synthesis | 16-bit PCM bytes [src/nemotron_speech/modal/tts_server_modal.py:623-669]() |
| `/ws/tts/stream` | WebSocket | Adaptive streaming synthesis | Binary + JSON messages [src/nemotron_speech/modal/tts_server_modal.py:671-974]() |

### HTTP Speech Endpoint

The `/v1/audio/speech` endpoint implements OpenAI's speech synthesis API using the `SpeechRequest` model [src/nemotron_speech/modal/tts_server_modal.py:580-586]().

Response headers provide audio metadata such as `X-Sample-Rate` (22000) and `X-Encoding` (pcm_s16le) [src/nemotron_speech/modal/tts_server_modal.py:660-664]().

### Configuration Endpoint

The `/v1/audio/config` endpoint returns service configuration including available voices and languages.

Voice names map to speaker indices defined in `SPEAKERS` constant [src/nemotron_speech/modal/tts_server_modal.py:59-65]():

| Voice | Index | Description |
|-------|-------|-------------|
| john | 0 | Male voice |
| sofia | 1 | Female voice |
| aria | 2 | Female voice (default) |
| jason | 3 | Male voice |
| leo | 4 | Male voice |

Sources: [src/nemotron_speech/modal/tts_server_modal.py:59-66](), [src/nemotron_speech/modal/tts_server_modal.py:612-621]()

## Adaptive Streaming Modes

The TTS service implements adaptive streaming that switches between two synthesis modes based on segment position in the stream:

```mermaid
graph TB
    subgraph "Client Request Flow"
        Init["WebSocket Init<br/>{'type': 'init', 'voice': 'aria'}"]
        Text1["First Text Segment<br/>{'type': 'text', 'mode': 'stream', 'preset': 'conservative'}"]
        Text2["Subsequent Segments<br/>{'type': 'text', 'mode': 'batch'}"]
        Close["Stream Close<br/>{'type': 'close'}"]
        
        Init --> Text1
        Text1 --> Text2
        Text2 --> Close
    end
    
    subgraph "Server Processing"
        StreamMode["_generate_streaming_with_preset()<br/>First segment: streaming mode"]
        BatchMode["_synthesize_batch()<br/>Subsequent segments: batch mode"]
        
        StreamMode --> FastTTFB["Fast TTFB<br/>~370ms (conservative)<br/>~280ms (balanced)<br/>~185ms (aggressive)"]
        BatchMode --> HighQuality["Higher Quality<br/>Full generation<br/>No chunking overhead"]
    end
    
    subgraph "Audio Post-Processing"
        FastTTFB --> Overlap["_overlap_add()<br/>80ms COLA blending"]
        HighQuality --> Fade["_apply_fade_out()<br/>20ms fade"]
        
        Overlap --> Crossfade["_crossfade_to_silence()<br/>40ms raised cosine"]
        Fade --> Output["16-bit PCM @ 22kHz"]
        Crossfade --> Output
    end
    
    Text1 --> StreamMode
    Text2 --> BatchMode
```

**Adaptive Streaming Mode Selection**

Streaming mode uses chunked generation with overlap-add to enable fast TTFB for initial audio, while batch mode synthesizes complete segments for subsequent audio with higher quality.

Sources: [src/nemotron_speech/modal/tts_server_modal.py:401-575](), [src/nemotron_speech/modal/tts_server_modal.py:671-974]()

### Streaming Presets

Streaming mode uses presets from `STREAMING_PRESETS` [src/nemotron_speech/modal/tts_server_modal.py:437-442]() to control TTFB vs quality tradeoff:

| Preset | TTFB | Configuration |
|--------|------|---------------|
| `aggressive` | ~185ms | `min_first_chunk_frames=4`, `chunk_size_frames=8` |
| `balanced` | ~280ms | `min_first_chunk_frames=6`, `chunk_size_frames=12` |
| `conservative` | ~370ms | `min_first_chunk_frames=8`, `chunk_size_frames=16` |

### Batch Mode Processing

Batch mode uses the full model forward pass via `self.model.do_tts()` without chunking [src/nemotron_speech/modal/tts_server_modal.py:382-387](). It applies a 20ms fade-out to mask end artifacts [src/nemotron_speech/modal/tts_server_modal.py:398]().

Sources: [src/nemotron_speech/modal/tts_server_modal.py:370-399]()

## Audio Post-Processing Pipeline

The service implements sophisticated audio post-processing to handle HiFi-GAN vocoder artifacts and ensure smooth audio boundaries.

```mermaid
graph TB
    subgraph "Streaming Path: Chunk Boundary Handling"
        Chunk1["Chunk N<br/>Tail: 80ms overlap"]
        Chunk2["Chunk N+1<br/>Head: 80ms overlap"]
        
        Chunk1 --> Correlation["Measure Correlation<br/>np.corrcoef(a1, a2)"]
        Chunk2 --> Correlation
        
        Correlation --> HighCorr{"corr > 0.5?"}
        
        HighCorr -->|Yes| Hann["Hann Overlap-Add<br/>w1 = 0.5*(1+cos(πt))<br/>w2 = 0.5*(1-cos(πt))<br/>COLA constraint"]
        HighCorr -->|No| EqualPower["Equal-Power Crossfade<br/>w1 = cos(πt/2)<br/>w2 = sin(πt/2)<br/>w1² + w2² = 1"]
        
        Hann --> Blended["Blended Overlap<br/>a1*w1 + a2*w2"]
        EqualPower --> Blended
    end
    
    subgraph "End-of-Stream Processing"
        LastChunk["Last Audio Buffer<br/>80ms tail"]
        LastChunk --> Artifact["Detect Whoosh Artifact<br/>Silence-then-energy pattern"]
        
        Artifact --> Truncate["Truncate at Silence Point"]
        Truncate --> RaisedCosine["Raised Cosine Fade<br/>0.5*(1+cos(πt))<br/>40ms duration"]
        RaisedCosine --> Zero["Force Last 5 Samples to 0"]
    end
    
    subgraph "Batch Path: Simple Fade"
        BatchAudio["Complete Audio"]
        BatchAudio --> LinearFade["Linear Fade-Out<br/>20ms duration"]
    end
```

**Audio Post-Processing Pipeline**

The streaming path uses adaptive blending based on chunk correlation to handle HiFi-GAN's non-causal behavior. End-of-stream processing detects and removes "whoosh" artifacts by analyzing RMS patterns in the final 80ms buffer.

Sources: [src/nemotron_speech/modal/tts_server_modal.py:99-232](), [src/nemotron_speech/modal/tts_server_modal.py:241-289]()

### Overlap-Add Implementation

The `_overlap_add()` function handles chunk boundary blending using either Hann overlap-add (for high correlation) or equal-power crossfade (for low correlation) [src/nemotron_speech/modal/tts_server_modal.py:234-289](). The overlap duration is 80ms [src/nemotron_speech/modal/tts_server_modal.py:236]().

### Artifact Detection and Removal

The `_crossfade_to_silence()` function detects and removes decoder artifacts by finding the last silence point before a trailing energy spike and applying a raised cosine fade [src/nemotron_speech/modal/tts_server_modal.py:151-232]().

## WebSocket Protocol

The `/ws/tts/stream` endpoint provides full-duplex communication for streaming synthesis.

```mermaid
sequenceDiagram
    participant Client as WebSocket Client
    participant Server as TTS Server
    participant Queue as Segment Queue
    participant Gen as Audio Generator
    participant Model as StreamingMagpieTTS
    
    Client->>Server: {"type": "init", "voice": "aria", "language": "en"}
    Server->>Server: Create TTSStream
    Server->>Gen: Start send_audio() task
    Server-->>Client: {"type": "stream_created", "stream_id": "..."}
    
    Client->>Server: {"type": "text", "text": "Hello", "mode": "stream", "preset": "conservative"}
    Server->>Queue: Enqueue segment
    Server->>Gen: Signal queue_event
    
    Gen->>Queue: Dequeue segment
    Gen->>Model: _generate_streaming_with_preset()
    
    loop Chunk Generation
        Model->>Gen: yield audio_chunk
        Gen->>Gen: process_chunk() with overlap-add
        Gen-->>Client: Binary: audio chunk
    end
    
    Gen-->>Client: {"type": "segment_complete", "audio_ms": 1200}
    
    Client->>Server: {"type": "text", "text": "World", "mode": "batch"}
    Server->>Queue: Enqueue segment
    Gen->>Gen: _synthesize_batch()
    Gen-->>Client: Binary: audio chunks
    Gen-->>Client: {"type": "segment_complete", "audio_ms": 800}
    
    Client->>Server: {"type": "close"}
    Server->>Gen: Set stream.state = CLOSED
    Gen->>Gen: Drain queue
    Gen-->>Client: {"type": "done", "total_audio_ms": 2000}
```

**WebSocket Message Flow**

The protocol uses JSON control messages and binary audio data. The server maintains a segment queue and processes segments asynchronously in the `send_audio()` background task [src/nemotron_speech/modal/tts_server_modal.py:724-846]().

Sources: [src/nemotron_speech/modal/tts_server_modal.py:671-974]()

## Deployment and Testing

### Deploying to Modal

Deploy the service using the Modal CLI:

```bash
modal deploy src.nemotron_speech.modal.tts_server_modal
```

Sources: [src/nemotron_speech/modal/tts_server_modal.py:1-9]()

### Testing Deployed Service

The module includes a local entrypoint for testing that queries the Modal URL and runs both HTTP and WebSocket tests [src/nemotron_speech/modal/tts_server_modal.py:978-1214]().

| Metric | Value | Notes |
|--------|-------|-------|
| Cold Start | ~60s | Model loading + warmup [src/nemotron_speech/modal/tts_server_modal.py:319-368]() |
| Streaming TTFB | 185-370ms | Depends on preset [src/nemotron_speech/modal/tts_server_modal.py:437-442]() |
| Chunk Size | ~4KB | ~46ms audio per chunk [src/nemotron_speech/modal/tts_server_modal.py:437-442]() |
| Overlap Duration | 80ms | 1760 samples at 22kHz [src/nemotron_speech/modal/tts_server_modal.py:236]() |

Sources: [src/nemotron_speech/modal/tts_server_modal.py:307-368](), [src/nemotron_speech/modal/tts_server_modal.py:437-442]()

---

# Page: vLLM Service on Modal

# vLLM Service on Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)

</details>



This page documents the vLLM service deployment on Modal for serving the Nemotron-3-Nano-30B model. The implementation utilizes a multi-GPU configuration (where applicable) and full BF16 precision to provide high-fidelity reasoning and conversational capabilities via an OpenAI-compatible API.

For general Modal deployment concepts, see [Modal Deployment Overview](#5.1). For the alternative single-GPU LLM approach using llama.cpp, see [Buffered LLM with llama.cpp](#6.3.1).

---

## Architecture Overview

The vLLM service on Modal is implemented as a serverless web server. Unlike the ASR and TTS services which use stateful WebSockets, the vLLM service uses `modal.web_server` to expose a standard HTTP interface.

**Modal vLLM Code Entity Map**

```mermaid
graph TB
    subgraph "Modal Cloud"
        App["modal.App('nemotron-nano-vllm')"]
        Func["@app.function<br/>serve()"]
        VImage["vllm_image<br/>(CUDA 12.8 + vLLM)"]
        
        subgraph "Storage"
            HVol["hf_cache_vol<br/>'huggingface-cache'"]
            VVol["vllm_cache_vol<br/>'vllm-cache'"]
        end

        subgraph "Runtime Process"
            VLLM["vllm serve<br/>--dtype bfloat16"]
            GPU["NVIDIA B200 GPU"]
        end
    end

    subgraph "Client Space"
        Req["_run_request()"]
        Session["aiohttp.ClientSession"]
    end

    App --> Func
    Func --> VImage
    Func --> HVol
    Func --> VVol
    Func --> VLLM
    VLLM --> GPU
    Session -->|"/v1/chat/completions"| VLLM
    Req --> Session

    style Func fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VLLM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:9-34](), [src/nemotron_speech/modal/vllm_modal.py:44-59]()

---

## Implementation Details

### Environment and Image
The service is built on a specialized container image `vllm_image` derived from `nvidia/cuda:12.8.0-devel-ubuntu22.04` [src/nemotron_speech/modal/vllm_modal.py:11-12](). It installs `vllm>=0.12.0` and `flashinfer-cubin` for optimized attention kernels [src/nemotron_speech/modal/vllm_modal.py:14-19]().

Key environment variables configured in the image:
* `VLLM_WORKER_MULTIPROC_METHOD`: Set to `spawn` for stable multi-GPU initialization [src/nemotron_speech/modal/vllm_modal.py:24]().
* `HF_XET_HIGH_PERFORMANCE`: Enabled for faster model downloads [src/nemotron_speech/modal/vllm_modal.py:21]().

### Hardware and Scaling
The function is configured to run on high-performance Blackwell GPUs (`B200`) [src/nemotron_speech/modal/vllm_modal.py:46](). 

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gpu` | `B200:1` | Requesting 1 B200 GPU (configurable via `N_GPU`) [src/nemotron_speech/modal/vllm_modal.py:46]() |
| `scaledown_window` | 15 Minutes | Idle time before container termination [src/nemotron_speech/modal/vllm_modal.py:47]() |
| `max_inputs` | 32 | Concurrent requests per replica [src/nemotron_speech/modal/vllm_modal.py:56]() |
| `timeout` | 60 Minutes | Maximum wait time for container/model setup [src/nemotron_speech/modal/vllm_modal.py:48]() |

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:36-58]()

---

## The `serve()` Function

The `serve()` function initializes the environment and launches the vLLM subprocess.

### Server Initialization
Before starting the server, the function sets `torch.set_float32_matmul_precision('high')` to optimize matrix multiplications [src/nemotron_speech/modal/vllm_modal.py:61](). It then constructs a command to run `vllm serve` with the following critical flags:

* **Model**: `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` [src/nemotron_speech/modal/vllm_modal.py:9,67]().
* **Precision**: `--dtype bfloat16` for full precision inference [src/nemotron_speech/modal/vllm_modal.py:72-73]().
* **Optimization**: `--enable-prefix-caching` is enabled to speed up multi-turn conversations [src/nemotron_speech/modal/vllm_modal.py:78]().
* **Context**: `--max-model-len 100000` to support long-context windows [src/nemotron_speech/modal/vllm_modal.py:76-77]().

### Boot Modes
The implementation supports a `FAST_BOOT` toggle [src/nemotron_speech/modal/vllm_modal.py:32]():
* If `FAST_BOOT` is `True`: Uses `--enforce-eager` to skip CUDA graph capture, resulting in faster startup but slightly slower inference [src/nemotron_speech/modal/vllm_modal.py:84]().
* If `FAST_BOOT` is `False`: Uses `--no-enforce-eager` (default) for maximum inference performance [src/nemotron_speech/modal/vllm_modal.py:84]().

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:63-91]()

---

## Data Flow: Request Handling

The service provides an OpenAI-compatible interface. The internal test utility `_run_request` demonstrates the expected interaction pattern.

**vLLM Request/Response Sequence**

```mermaid
sequenceDiagram
    participant Client as "aiohttp.ClientSession"
    participant Modal as "Modal Web Server (vLLM)"
    participant GPU as "B200 GPU"

    Client->>Modal: GET /health
    Modal-->>Client: 200 OK
    
    Note over Client: Prepare Payload (enable_thinking: False)
    Client->>Modal: POST /v1/chat/completions
    
    Modal->>GPU: Compute BF16 Tensors
    
    loop Streaming SSE
        GPU-->>Modal: Token generated
        Modal-->>Client: data: {"choices": [...]}
    end
    
    Modal-->>Client: data: [DONE]
```

### Request Payload
Clients send a JSON payload containing:
* `messages`: The conversation history in OpenAI format [src/nemotron_speech/modal/vllm_modal.py:119]().
* `model`: The model identifier [src/nemotron_speech/modal/vllm_modal.py:120]().
* `chat_template_kwargs`: Specifically `{"enable_thinking": False}` to bypass reasoning tokens for lower latency [src/nemotron_speech/modal/vllm_modal.py:122]().

### Response Processing
The server returns Server-Sent Events (SSE). The client iterates over the response content, stripping the `data: ` prefix and parsing the JSON chunks to extract the generated text [src/nemotron_speech/modal/vllm_modal.py:130-143]().

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:114-144]()

---

## Persistence and Caching

To minimize cold-start times (which can be significant for a 30B model), the deployment uses two Modal Volumes:

1.  **`huggingface-cache`**: Mounted at `/root/.cache/huggingface`. This stores the downloaded model weights so they do not need to be re-downloaded on every container start [src/nemotron_speech/modal/vllm_modal.py:29,50]().
2.  **`vllm-cache`**: Mounted at `/root/.cache/vllm`. This stores compiled kernels and vLLM-specific metadata [src/nemotron_speech/modal/vllm_modal.py:30,51]().

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:29-31](), [src/nemotron_speech/modal/vllm_modal.py:49-52]()

---

# Page: Pipecat Cloud Deployment

# Pipecat Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.bot](Dockerfile.bot)
- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)
- [pipecat_bots/sentence_aggregator.py](pipecat_bots/sentence_aggregator.py)

</details>



## Purpose and Scope

This page documents how to deploy complete voice agent bots to Pipecat Cloud, a managed platform for running Pipecat-based conversational AI applications. Pipecat Cloud handles the bot orchestration layer while connecting to backend AI services (ASR, TTS, LLM) deployed elsewhere.

**Scope**: This page covers Docker image creation, secrets management, deployment workflow, and agent lifecycle management. For deploying the backend AI services to Modal, see [Modal Deployment Overview](#5.1), [ASR Service on Modal](#5.2), [TTS Service on Modal](#5.3), and [vLLM Service on Modal](#5.4). For local deployment alternatives, see [Local Deployment](#4).

**Key Distinction**: Pipecat Cloud deploys the **bot layer** (Pipecat pipeline orchestration), not the AI model services. The bot connects to externally deployed services via URLs stored in secrets.

## Pipecat Cloud Architecture

```mermaid
graph TB
    subgraph "Pipecat Cloud Platform"
        subgraph "Bot Container Deployment"
            Agent["Deployed Agent<br/>gdx-spark-bot"]
            DockerImage["Docker Image<br/>Dockerfile.bot"]
            BotCode["Bot Code<br/>bot_vllm.py"]
            SecretSet["Secret Set<br/>gdx-spark-bot-secrets"]
            ImagePullSecret["Image Pull Secret<br/>gdx-spark-bot-pull-secret"]
            
            Agent -->|"uses"| DockerImage
            DockerImage -->|"contains"| BotCode
            Agent -->|"mounts"| SecretSet
            Agent -->|"authenticates with"| ImagePullSecret
        end
        
        subgraph "Active Session"
            Session["Agent Session<br/>WebRTC/Daily Room"]
            Transport["Transport Layer<br/>Daily.co or WebRTC"]
            
            Session -->|"connects via"| Transport
        end
        
        subgraph "Agent Profile"
            Profile["agent-1x<br/>Compute Resources"]
            Scaling["Scaling Config<br/>min_agents, max_agents"]
            
            Agent -->|"configured with"| Profile
            Agent -->|"scales per"| Scaling
        end
    end
    
    subgraph "External Services (Modal)"
        ASR["ASR Service<br/>Modal Deployment<br/>wss://...--asr-server-modal.modal.run"]
        LLM["vLLM Service<br/>Modal Function<br/>https://...--vllm-serve.modal.run"]
        TTS["TTS Service<br/>Modal Deployment<br/>wss://...--tts-server-modal.modal.run"]
    end
    
    subgraph "Client"
        Browser["Browser Client<br/>WebRTC Connection"]
        User["End User<br/>Voice Input/Output"]
        
        User -->|"interacts"| Browser
    end
    
    SecretSet -.->|"NVIDIA_ASR_URL"| ASR
    SecretSet -.->|"NVIDIA_LLM_URL"| LLM
    SecretSet -.->|"NVIDIA_TTS_URL"| TTS
    
    BotCode -->|"HTTP/WebSocket"| ASR
    BotCode -->|"HTTP"| LLM
    BotCode -->|"WebSocket"| TTS
    
    Browser <-->|"WebRTC/Daily"| Transport
```

**Diagram: Pipecat Cloud Deployment Architecture**

This architecture separates concerns:
- **Pipecat Cloud** manages bot container orchestration, scaling, and WebRTC/Daily transport.
- **Modal** (or other cloud providers) host the AI model services.
- **Secrets** bridge the two by storing service URLs as environment variables.
- **Image Pull Secrets** authenticate with private Docker registries.

Sources: [Dockerfile.bot:1-19]()

## Building the Bot Docker Image

### Dockerfile.bot Structure

```mermaid
graph LR
    BaseImage["dailyco/pipecat-base:latest<br/>Base image with Pipecat"]
    Lock["uv.lock<br/>Dependency lockfile"]
    PyProject["pyproject.toml<br/>Project config"]
    BotCode["pipecat_bots/<br/>Bot implementations"]
    FinalImage["gdx-spark-bot:latest<br/>Deployable image"]
    
    BaseImage -->|"FROM"| FinalImage
    Lock -->|"uv sync --locked"| FinalImage
    PyProject -->|"dependencies"| FinalImage
    BotCode -->|"COPY ./pipecat_bots ."| FinalImage
    BotCode -->|"cp bot_vllm.py bot.py"| FinalImage
```

**Diagram: Dockerfile.bot Build Process**

The [Dockerfile.bot:1-19]() uses a streamlined approach for Pipecat agents:

1.  **Base Image**: `dailyco/pipecat-base:latest` provides the environment [Dockerfile.bot:1]().
2.  **Bytecode Optimization**: `UV_COMPILE_BYTECODE=1` is enabled for faster startup [Dockerfile.bot:4]().
3.  **Dependency Installation**: Uses `uv sync` with the lockfile to ensure environment consistency [Dockerfile.bot:10-13]().
4.  **Code Copy**: The entire `pipecat_bots` directory is copied into the image [Dockerfile.bot:16]().
5.  **Entry Point**: `bot_vllm.py` is copied to `bot.py` as the default execution target [Dockerfile.bot:19]().

Sources: [Dockerfile.bot:1-19]()

### Bot Implementation Details

The bots deployed to Pipecat Cloud typically utilize specialized aggregators and services to handle cloud latency and model behavior.

#### Sentence Aggregator
Pipecat Cloud deployments use a custom `SentenceAggregator` to ensure text is flushed to the TTS service correctly even when trailing punctuation is missing from the LLM response [pipecat_bots/sentence_aggregator.py:19-26]().

- **LLM Response End**: It specifically handles `LLMFullResponseEndFrame` to flush remaining text [pipecat_bots/sentence_aggregator.py:43-48]().
- **Punctuation Matching**: Uses `match_endofsentence` to determine when to push a `TextFrame` to the TTS service [pipecat_bots/sentence_aggregator.py:40-42]().

#### Modal Bot Configuration
The `bot_modal.py` script demonstrates how to dynamically resolve Modal service endpoints if environment variables are not explicitly provided [pipecat_bots/modal/bot_modal.py:53-64]().

- **ASR**: Connects via `NVidiaWebSocketSTTService` [pipecat_bots/modal/bot_modal.py:102-105]().
- **TTS**: Uses `MagpieWebSocketTTSService` in adaptive mode [pipecat_bots/modal/bot_modal.py:108-117]().
- **LLM**: Uses `OpenAILLMService` to interface with vLLM, disabling thinking mode for reduced latency [pipecat_bots/modal/bot_modal.py:121-135]().

Sources: [pipecat_bots/sentence_aggregator.py:19-55](), [pipecat_bots/modal/bot_modal.py:53-135]()

## Secrets Management

### How Secrets Map to Bot Code

```mermaid
graph LR
    SecretSet["Secret Set<br/>gdx-spark-bot-secrets"]
    EnvVar1["NVIDIA_ASR_URL"]
    EnvVar2["NVIDIA_LLM_URL"]
    EnvVar3["NVIDIA_TTS_URL"]
    
    BotCode["bot_modal.py / bot_vllm.py"]
    ASRService["NVidiaWebSocketSTTService"]
    LLMService["OpenAILLMService"]
    TTSService["MagpieWebSocketTTSService"]
    
    SecretSet -->|"injected as"| EnvVar1
    SecretSet -->|"injected as"| EnvVar2
    SecretSet -->|"injected as"| EnvVar3
    
    EnvVar1 -->|"os.getenv"| BotCode
    EnvVar2 -->|"os.getenv"| BotCode
    EnvVar3 -->|"os.getenv"| BotCode
    
    BotCode -->|"instantiates"| ASRService
    BotCode -->|"instantiates"| LLMService
    BotCode -->|"instantiates"| TTSService
```

**Diagram: Secret-to-Service Mapping**

The bot code reads secrets via `os.getenv()` and passes them to service constructors. In `bot_modal.py`, these variables default to Modal lookup calls if the environment variables are missing [pipecat_bots/modal/bot_modal.py:54-64]().

| Secret Key | Code Reference | Purpose |
|------------|----------------|---------|
| `NVIDIA_ASR_URL` | `os.getenv("NVIDIA_ASR_URL", ...)` | WebSocket URL for ASR [pipecat_bots/modal/bot_modal.py:55]() |
| `NVIDIA_LLM_URL` | `os.getenv("NVIDIA_LLM_URL", ...)` | HTTP URL for vLLM [pipecat_bots/modal/bot_modal.py:57]() |
| `NVIDIA_TTS_URL` | `os.getenv("NVIDIA_TTS_URL", ...)` | WebSocket URL for TTS [pipecat_bots/modal/bot_modal.py:64]() |

Sources: [pipecat_bots/modal/bot_modal.py:53-65]()

## Pipeline Configuration

The Pipecat pipeline in a cloud deployment orchestrates the flow between the transport and the AI services.

```mermaid
sequenceDiagram
    participant T_In as Transport Input
    participant RTVI as RTVIProcessor
    participant STT as NVidiaWebSocketSTTService
    participant LLM as OpenAILLMService
    participant SA as SentenceAggregator
    participant TTS as MagpieWebSocketTTSService
    participant V2V as V2VMetricsProcessor
    participant T_Out as Transport Output

    T_In->>RTVI: Audio Frames
    RTVI->>STT: Audio Frames
    STT->>LLM: User Context (Text)
    LLM->>SA: Text Stream
    SA->>TTS: Complete Sentences
    TTS->>V2V: Audio Chunks
    V2V->>T_Out: Final Audio
```

**Diagram: Cloud Bot Pipeline Flow**

The pipeline is defined in `run_bot` [pipecat_bots/modal/bot_modal.py:166-179](). It includes:
1.  **Transport**: Handles WebRTC or Daily communication [pipecat_bots/modal/bot_modal.py:168, 176]().
2.  **STT**: `NVidiaWebSocketSTTService` converts speech to text [pipecat_bots/modal/bot_modal.py:170]().
3.  **LLM**: `OpenAILLMService` generates responses [pipecat_bots/modal/bot_modal.py:172]().
4.  **Aggregation**: `SentenceAggregator` buffers LLM output into full sentences for TTS [pipecat_bots/modal/bot_modal.py:173]().
5.  **TTS**: `MagpieWebSocketTTSService` converts text back to speech [pipecat_bots/modal/bot_modal.py:174]().
6.  **Metrics**: `V2VMetricsProcessor` tracks voice-to-voice latency [pipecat_bots/modal/bot_modal.py:175]().

Sources: [pipecat_bots/modal/bot_modal.py:166-179]()

---

# Page: Services Deep Dive

# Services Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This page provides detailed technical documentation of the three core services that power the Nemotron voice agent: **ASR (Automatic Speech Recognition)**, **TTS (Text-to-Speech)**, and **LLM (Large Language Model)**. Each service runs as an independent server with its own communication protocol, state management, and optimization strategies.

For information about deploying these services locally or to the cloud, see [Local Deployment](#4) and [Cloud Deployment](#5). For information about how bots connect to and orchestrate these services, see [Bot Implementations](#7).

---

## 6.1 ASR Service Architecture

The ASR service implements a WebSocket-based streaming server that transcribes audio in real-time using the Nemotron Speech model. The server is implemented in the `ASRServer` class, which manages multiple concurrent client connections, each with independent state.

### Core Components

```mermaid
graph TB
    subgraph "ASRServer Class"
        Server["ASRServer<br/>src/nemotron_speech/server.py:73-686"]
        Model["NeMo ASR Model<br/>nvidia/nemotron-speech-streaming-en-0.6b"]
        Lock["inference_lock<br/>asyncio.Lock"]
        Sessions["sessions: dict[str, ASRSession]"]
        
        Server --> Model
        Server --> Lock
        Server --> Sessions
    end
    
    subgraph "Per-Connection State"
        Session["ASRSession<br/>src/nemotron_speech/server.py:38-71"]
        AudioBuffer["accumulated_audio<br/>np.ndarray"]
        EncoderCache["cache_last_channel<br/>cache_last_time<br/>cache_last_channel_len"]
        DecoderState["previous_hypotheses<br/>pred_out_stream"]
        Metadata["emitted_frames: int<br/>current_text: str<br/>last_emitted_text: str<br/>overlap_buffer"]
        
        Session --> AudioBuffer
        Session --> EncoderCache
        Session --> DecoderState
        Session --> Metadata
    end
    
    subgraph "Request Handlers"
        WS["websocket_handler<br/>line 272"]
        HandleAudio["_handle_audio<br/>line 335"]
        ProcessChunk["_process_chunk<br/>line 367"]
        Reset["_reset_session<br/>line 452"]
        ProcessFinal["_process_final_chunk<br/>line 576"]
        
        WS --> HandleAudio
        HandleAudio --> ProcessChunk
        WS --> Reset
        Reset --> ProcessFinal
    end
    
    Sessions --> Session
    WS --> Session
```

**Sources:** [src/nemotron_speech/server.py:1-717]()

### Model Configuration

The ASR server loads the Nemotron Speech model with streaming-specific configuration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model` | `nvidia/nemotron-speech-streaming-en-0.6b` | HuggingFace model name or local `.nemo` file path |
| `right_context` | `1` | Right context frames: `0`=80ms, `1`=160ms, `6`=560ms, `13`=1.12s |
| `att_context_size` | `[70, right_context]` | Attention context for encoder: 70 left frames, variable right frames |
| `sample_rate` | `16000` | Audio sampling rate (16kHz PCM) |

The model is configured with greedy decoding for Blackwell GPU compatibility [src/nemotron_speech/server.py:135-146]():

```python
self.model.change_decoding_strategy(
    decoding_cfg=OmegaConf.create({
        'strategy': 'greedy',
        'greedy': {
            'max_symbols': 10,
            'loop_labels': False,
            'use_cuda_graph_decoder': False,
        }
    })
)
```

**Sources:** [src/nemotron_speech/server.py:76-103](), [src/nemotron_speech/server.py:107-149]()

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant WS as "websocket_handler"
    participant Session as "ASRSession"
    participant Init as "_init_session"
    
    Client->>WS: Connect WebSocket
    WS->>Session: Create new ASRSession(id, websocket)
    WS->>Init: Initialize session
    Init->>Session: Set cache = get_initial_cache_state()
    Init->>Session: accumulated_audio = []
    Init->>Session: emitted_frames = 0
    Init->>Session: Reset decoder state
    WS->>Client: {"type": "ready"}
    
    Note over Client,Session: Session is ready for audio streaming
    
    loop Until disconnect
        Client->>WS: Binary audio chunks OR<br/>JSON control messages
        WS->>Session: Update state
    end
    
    Client->>WS: Disconnect
    WS->>Session: Delete session from registry
```

Each WebSocket connection gets a unique `ASRSession` object [src/nemotron_speech/server.py:38-71]() that maintains:

- **Audio accumulation**: All received audio since last hard reset [src/nemotron_speech/server.py:46]()
- **Encoder cache**: Streaming state for incremental mel processing [src/nemotron_speech/server.py:51-54]()
- **Decoder state**: Hypothesis and prediction stream for text generation [src/nemotron_speech/server.py:57-58]()
- **Frame tracking**: Count of mel frames already processed [src/nemotron_speech/server.py:49]()
- **Text tracking**: Current cumulative transcript and last emitted text [src/nemotron_speech/server.py:61-65]()

**Sources:** [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:239-271]()

---

## 6.1.1 Streaming Inference and Chunking

The ASR service processes audio incrementally using a sophisticated streaming pipeline that extracts new mel spectrogram frames from accumulated audio and feeds them to the model.

### Audio Processing Pipeline

```mermaid
graph LR
    subgraph "Audio Accumulation"
        Raw["Raw Audio Bytes<br/>16-bit PCM @ 16kHz"]
        Normalize["Normalize to float32<br/>÷ 32768.0"]
        Accumulate["Append to<br/>accumulated_audio"]
        
        Raw --> Normalize
        Normalize --> Accumulate
    end
    
    subgraph "Frame Extraction"
        Preprocess["Preprocessor<br/>mel, mel_len = model.preprocessor()"]
        FrameCheck["available_frames =<br/>mel.shape[-1] - 1"]
        NewFrames["new_frame_count =<br/>available - emitted_frames"]
        ExtractChunk["Extract chunk with<br/>pre_encode_cache"]
        
        Accumulate --> Preprocess
        Preprocess --> FrameCheck
        FrameCheck --> NewFrames
        NewFrames --> ExtractChunk
    end
    
    subgraph "Streaming Inference"
        StreamStep["conformer_stream_step<br/>keep_all_outputs=False"]
        UpdateCache["Update encoder cache<br/>Update decoder state"]
        UpdateFrames["emitted_frames += shift_frames"]
        ExtractText["Extract text from hypotheses"]
        
        ExtractChunk --> StreamStep
        StreamStep --> UpdateCache
        UpdateCache --> UpdateFrames
        StreamStep --> ExtractText
    end
```

**Sources:** [src/nemotron_speech/server.py:335-366](), [src/nemotron_speech/server.py:367-450]()

### Mel Spectrogram Chunking Strategy

The streaming approach processes audio in overlapping chunks to maintain continuous context:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `shift_frames` | 16 | New frames to process per chunk (~160ms at 10ms hop) [src/nemotron_speech/server.py:161]() |
| `pre_encode_cache_size` | 9 | Left-context frames for encoder (~90ms) [src/nemotron_speech/server.py:165]() |
| `hop_samples` | 160 | Audio samples per mel frame (10ms stride) [src/nemotron_speech/server.py:158]() |
| `drop_extra` | Config-driven | Pre-encoded frames to skip in encoder [src/nemotron_speech/server.py:168]() |

The chunking algorithm [src/nemotron_speech/server.py:389-408]():

1. **First chunk** (when `emitted_frames == 0`):
   - Extract frames `[0:shift_frames]` (no cache)
   - Set `drop_extra = 0`

2. **Subsequent chunks**:
   - Extract frames `[emitted_frames - pre_encode_cache_size : emitted_frames + shift_frames]`
   - Include `pre_encode_cache_size` left-context frames
   - Set `drop_extra = drop_extra_pre_encoded` to skip already-encoded cache frames

**Sources:** [src/nemotron_speech/server.py:152-189](), [src/nemotron_speech/server.py:389-433]()

---

## 6.1.2 Reset Mechanisms (Soft vs Hard)

The ASR service implements two distinct reset modes that provide different latency-quality tradeoffs.

### Reset Mode Comparison

| Aspect | Soft Reset (`finalize=False`) | Hard Reset (`finalize=True`) |
|--------|-------------------------------|------------------------------|
| **Latency** | ~0ms | ~50-100ms |
| **Audio Processing** | None | Adds padding + processes final chunk |
| **Decoder State** | Preserved | Reset completely |
| **Use Case** | Interim UI feedback | Turn-taking completion |

Soft reset implementation [src/nemotron_speech/server.py:485-502]() returns `current_text` immediately. Hard reset implementation [src/nemotron_speech/server.py:504-574]() adds silence padding and runs `conformer_stream_step` with `keep_all_outputs=True` [src/nemotron_speech/server.py:630]() to capture trailing words.

For details, see [ASR Service Architecture](#6.1).

**Sources:** [src/nemotron_speech/server.py:452-574]()

---

## 6.2 TTS Service Architecture

The TTS (Text-to-Speech) service synthesizes speech using the Magpie TTS model. It implements `MagpieWebSocketTTSService` which follows a token-by-token streaming pattern [pipecat_bots/magpie_websocket_tts.py:1-16]().

### Adaptive Mode Switching

The service optimizes latency by switching modes between segments [pipecat_bots/magpie_websocket_tts.py:157-160]():
- **First segment**: Uses `streaming` mode for fast TTFB (~370ms).
- **Subsequent segments**: Uses `batch` mode for higher audio quality.

### Audio Post-Processing

The service handles 22kHz audio [pipecat_bots/magpie_websocket_tts.py:59]() and performs text sanitization to remove emojis and normalize special characters [pipecat_bots/magpie_websocket_tts.py:81-99]().

For details, see [TTS Service Architecture](#6.2).

**Sources:** [pipecat_bots/magpie_websocket_tts.py:147-200]()

---

## 6.3 LLM Service Architecture

The system supports two LLM implementations: a buffered `llama.cpp` service for single-GPU setups and a `vLLM` service for multi-GPU production environments.

### Buffered LLM with llama.cpp

The `LlamaCppBufferedLLMService` connects directly to `llama.cpp`'s HTTP API [pipecat_bots/llama_cpp_buffered_llm.py:3-6](). It uses a `SentenceBuffer` [pipecat_bots/llama_cpp_buffered_llm.py:61]() to extract text at sentence boundaries while achieving ~100% KV cache reuse via single-slot operation [pipecat_bots/llama_cpp_buffered_llm.py:144]().

### KV Cache Management

The service tracks cache hit ratios through `LLMSlotMetricsFrame` [pipecat_bots/llama_cpp_buffered_llm.py:78-131](). By operating in a single slot, it avoids race conditions and ensures the context history remains cached for subsequent turns.

### vLLM Integration

For multi-GPU deployments, the system utilizes `vLLM` for high-throughput inference with BF16 precision. This implementation typically uses the standard OpenAI-compatible adapter in Pipecat.

For details, see [LLM Service Architecture](#6.3).

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-170](), [pipecat_bots/llama_cpp_buffered_llm.py:1-31]()

---

# Page: ASR Service Architecture

# ASR Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)
- [src/nemotron_speech/stt_service.py](src/nemotron_speech/stt_service.py)

</details>



## Purpose and Scope

This document describes the architecture and implementation of the Automatic Speech Recognition (ASR) service, which provides real-time streaming speech-to-text transcription via WebSocket. The service uses the NVIDIA Nemotron Speech model with true incremental processing and per-connection state isolation.

**Related Documentation:**
- For details on audio chunking and mel spectrogram processing, see [Streaming Inference and Chunking](#6.1.1)
- For the soft/hard reset finalization mechanisms, see [Reset Mechanisms (Soft vs Hard)](#6.1.2)
- For the WebSocket message protocol specification, see [ASR WebSocket Protocol](#6.1.3)
- For deployment configurations (local and Modal), see [Local Deployment](#4) and [Cloud Deployment](#5)

---

## Architecture Overview

The ASR service is implemented as an asynchronous WebSocket server that maintains isolated state for each connected client. The core architecture consists of three layers:

1. **Server Layer**: `ASRServer` class managing model lifecycle, inference locking, and session registry.
2. **Session Layer**: Per-connection `ASRSession` objects maintaining audio buffers and model caches.
3. **Processing Layer**: Audio preprocessing, mel spectrogram extraction, and streaming inference execution.

### System Entity Mapping

The following diagram bridges the high-level architecture to specific code entities in `src/nemotron_speech/server.py`.

```mermaid
graph TB
    subgraph "ASRServer_Class [src/nemotron_speech/server.py]"
        ModelInstance["self.model: ASRModel<br/>(NeMo Conformer-CTC)"]
        InferenceLock["self.inference_lock: asyncio.Lock<br/>(Global Inference Lock)"]
        SessionRegistry["self.sessions: dict[str, ASRSession]"]
        HealthEndpoint["health_handler()<br/>(HTTP GET /health)"]
        WSEndpoint["websocket_handler()<br/>(WebSocket /)"]
    end
    
    subgraph "Client_Session_1 [ASRSession Instance]"
        Session1["ASRSession<br/>(id: uuid1)"]
        AudioBuffer1["accumulated_audio: np.ndarray"]
        EncoderCache1["cache_last_channel<br/>cache_last_time<br/>cache_last_channel_len"]
        DecoderState1["previous_hypotheses<br/>pred_out_stream"]
        TextState1["current_text: str<br/>last_emitted_text: str"]
    end
    
    subgraph "Client_Session_2 [ASRSession Instance]"
        Session2["ASRSession<br/>(id: uuid2)"]
        AudioBuffer2["accumulated_audio: np.ndarray"]
        EncoderCache2["cache_last_channel<br/>cache_last_time<br/>cache_last_channel_len"]
        DecoderState2["previous_hypotheses<br/>pred_out_stream"]
        TextState2["current_text: str<br/>last_emitted_text: str"]
    end
    
    Client1["WebSocket Client 1"] --> WSEndpoint
    Client2["WebSocket Client 2"] --> WSEndpoint
    
    WSEndpoint --> Session1
    WSEndpoint --> Session2
    
    SessionRegistry --> Session1
    SessionRegistry --> Session2
    
    Session1 --> AudioBuffer1
    Session1 --> EncoderCache1
    Session1 --> DecoderState1
    Session1 --> TextState1
    
    Session2 --> AudioBuffer2
    Session2 --> EncoderCache2
    Session2 --> DecoderState2
    Session2 --> TextState2
    
    InferenceLock -.serializes.-> ModelInstance
    
    Session1 -.inference.-> InferenceLock
    Session2 -.inference.-> InferenceLock
```

**Sources:** [src/nemotron_speech/server.py:39-71](), [src/nemotron_speech/server.py:73-106]()

---

## Server Architecture (ASRServer)

The `ASRServer` class provides the top-level service infrastructure. It is responsible for model lifecycle management, global inference coordination, and WebSocket connection handling.

### Model Loading and Configuration

The server supports loading models from two sources:
- **HuggingFace Hub**: Auto-downloads models like `nvidia/nemotron-speech-streaming-en-0.6b` [src/nemotron_speech/server.py:27]().
- **Local Files**: Loads pre-downloaded `.nemo` checkpoint files [src/nemotron_speech/server.py:113-122]().

Model configuration includes:
- **Attention Context**: Configurable right context for streaming latency control via `set_default_att_context_size([70, right_context])` [src/nemotron_speech/server.py:131-132]().
- **Greedy Decoding**: Required for Blackwell GPU compatibility with `use_cuda_graph_decoder=False` [src/nemotron_speech/server.py:135-145]().
- **Deterministic Preprocessing**: `dither=0.0` for reproducible mel spectrogram generation [src/nemotron_speech/server.py:149]().

```mermaid
graph LR
    LoadModel["ASRServer.load_model()"]
    
    DetectSource{"Model source?"}
    
    LocalFile["ASRModel.restore_from()<br/>(local .nemo file)"]
    HuggingFace["ASRModel.from_pretrained()<br/>(HuggingFace)"]
    
    ConfigureModel["Configure Model"]
    
    SetContext["encoder.set_default_att_context_size([70, right_context])"]
    SetDecoding["change_decoding_strategy(greedy)"]
    DisableDither["preprocessor.featurizer.dither = 0.0"]
    
    Warmup["_warmup()<br/>(conformer_stream_step)"]
    
    LoadModel --> DetectSource
    DetectSource -->|".nemo or exists"| LocalFile
    DetectSource -->|"HF model name"| HuggingFace
    
    LocalFile --> ConfigureModel
    HuggingFace --> ConfigureModel
    
    ConfigureModel --> SetContext
    ConfigureModel --> SetDecoding
    ConfigureModel --> DisableDither
    
    ConfigureModel --> Warmup
```

**Key Parameters Calculated from Model Config:**

| Parameter | Description | Typical Value | Source |
|-----------|-------------|---------------|--------|
| `shift_frames` | Frames per chunk | 16 (~160ms) | [src/nemotron_speech/server.py:161]() |
| `pre_encode_cache_size` | Left context frames | 9 (~90ms) | [src/nemotron_speech/server.py:164-165]() |
| `hop_samples` | Samples per mel frame | 160 | [src/nemotron_speech/server.py:157-158]() |
| `final_padding_frames` | Silence for finalization | `(right_context + 1) * shift_frames` | [src/nemotron_speech/server.py:174]() |
| `overlap_samples` | Audio overlap buffer | `pre_encode_cache_size * hop_samples` | [src/nemotron_speech/server.py:180-181]() |

**Sources:** [src/nemotron_speech/server.py:107-192]()

### Warmup Inference

The `_warmup()` method executes a complete streaming inference pass using 1 second of silence plus padding to compile CUDA kernels upfront and claim GPU memory [src/nemotron_speech/server.py:194-237]().

**Important**: Warmup uses `conformer_stream_step()` (streaming API) instead of `model.transcribe()` (batch API) because the batch API can corrupt internal model state [src/nemotron_speech/server.py:214-220]().

**Sources:** [src/nemotron_speech/server.py:194-237]()

### Inference Locking and Concurrency

The server uses a single global `asyncio.Lock` to serialize all model inference operations [src/nemotron_speech/server.py:91](). The NeMo model is not thread-safe for concurrent inference; while each session maintains isolated state, the model's forward pass must execute atomically. The lock is acquired around synchronous model operations executed in a thread pool executor [src/nemotron_speech/server.py:350-353](), [src/nemotron_speech/server.py:519-526]().

**Sources:** [src/nemotron_speech/server.py:91](), [src/nemotron_speech/server.py:350-353](), [src/nemotron_speech/server.py:519-526]()

---

## Per-Connection State (ASRSession)

Each WebSocket connection has an isolated `ASRSession` dataclass instance that maintains all state required for incremental streaming inference [src/nemotron_speech/server.py:39-71]().

### Session State Components

| Category | Field Name | Purpose |
|----------|------------|---------|
| **Identity** | `id`, `websocket` | Connection identification and communication. |
| **Audio** | `accumulated_audio`, `emitted_frames` | Tracks total audio received and frames processed. |
| **Encoder Cache** | `cache_last_channel`, `cache_last_time`, `cache_last_channel_len` | Conformer attention and convolution caches. |
| **Decoder State** | `previous_hypotheses`, `pred_out_stream` | Partial hypotheses for CTC decoding continuity. |
| **Text State** | `current_text`, `last_emitted_text` | Cumulative transcription and server-side deduplication. |

**Sources:** [src/nemotron_speech/server.py:38-71]()

### Audio Buffer Management

The session maintains `accumulated_audio` which grows as new audio chunks arrive [src/nemotron_speech/server.py:45-46](). The `emitted_frames` integer tracks how many mel frames have already been processed by the encoder, allowing the system to extract only new frames from the buffer on each chunk [src/nemotron_speech/server.py:48-49]().

**Sources:** [src/nemotron_speech/server.py:45-49](), [src/nemotron_speech/server.py:568-570]()

---

## Audio Processing Flow

The following diagram traces the processing of audio data through the server components.

```mermaid
sequenceDiagram
    participant Client as "WebSocket Client"
    participant Handler as "websocket_handler()"
    participant Audio as "_handle_audio()"
    participant Process as "_process_chunk()"
    participant Model as "NeMo ASRModel"
    
    Note over Client,Model: Connection Establishment
    Client->>Handler: Connect (WebSocket)
    Handler->>Handler: Create ASRSession
    Handler->>Handler: _init_session(session)
    Note over Handler: Initialize encoder cache [247-250]<br/>Reset audio/decoder state [252-269]
    Handler->>Client: {"type": "ready"}
    
    Note over Client,Model: Streaming Audio Processing
    loop Continuous Audio Streaming
        Client->>Handler: Binary audio chunk (16-bit PCM)
        Handler->>Audio: _handle_audio(session, audio_bytes)
        Audio->>Audio: Append to accumulated_audio [344]
        
        alt Enough frames available
            Audio->>Audio: Acquire inference_lock [350]
            Audio->>Process: _process_chunk(session)
            Process->>Model: preprocessor(accumulated_audio) [388]
            Note over Process,Model: Generate mel spectrogram
            Process->>Process: Extract new frames [405-412]
            Process->>Model: conformer_stream_step() [415-422]
            Note over Model: Encoder: process frames<br/>Decoder: update hypotheses
            Model-->>Process: transcribed_texts, updated_caches
            Process->>Process: Update emitted_frames [443]
            Process->>Process: Update current_text [447]
            Process-->>Audio: Return new text
            Audio->>Client: {"type": "transcript", "text": text, "is_final": false}
        end
    end
```

**Sources:** [src/nemotron_speech/server.py:239-270](), [src/nemotron_speech/server.py:335-365](), [src/nemotron_speech/server.py:367-450]()

---

## Session Initialization and Reset

The `_init_session()` method establishes fresh state for a session or resets state after a hard finalization [src/nemotron_speech/server.py:239-270]().

- **Encoder Cache**: Initialized via `model.encoder.get_initial_cache_state(batch_size=1)` [src/nemotron_speech/server.py:247-250]().
- **Audio Buffer**: Reset to empty array or overlap buffer [src/nemotron_speech/server.py:252-264]().
- **Text State**: Clears `current_text` and `last_emitted_text` [src/nemotron_speech/server.py:255-256]().

**Sources:** [src/nemotron_speech/server.py:239-270]()

---

## Memory Bounding Strategy

The service implements aggressive memory bounding through complete state reset after hard finalization to prevent unbounded growth during long conversations [src/nemotron_speech/server.py:558-574]().

**Reset Scope on Hard Reset**:
- **Audio Buffer**: Cleared completely [src/nemotron_speech/server.py:568]().
- **Decoder State**: Fresh initialization [src/nemotron_speech/server.py:571]().
- **Encoder Cache**: Re-initialized to initial state [src/nemotron_speech/server.py:574]().

**Sources:** [src/nemotron_speech/server.py:558-574]()

---

## Configuration Parameters

The `ASRServer` accepts the following initialization parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `nvidia/nemotron-speech-streaming-en-0.6b` | Model name or local path [src/nemotron_speech/server.py:27](). |
| `right_context` | `int` | `1` | Right context frames for latency control [src/nemotron_speech/server.py:30-35](). |

**Latency Trade-offs**:
- **0 frames**: ~80ms ultra-low latency.
- **1 frame**: ~160ms low latency (recommended).
- **13 frames**: ~1.12s highest accuracy.

**Sources:** [src/nemotron_speech/server.py:30-35](), [src/nemotron_speech/server.py:86](), [src/nemotron_speech/server.py:688-711]()

---

## Debug Logging

Detailed debug logging is controlled by the `DEBUG_ASR` environment variable [src/nemotron_speech/server.py:17]().

- **Audio Hashing**: Uses `_hash_audio()` to log MD5 hashes of audio arrays for determinism verification without printing large buffers [src/nemotron_speech/server.py:20-24]().
- **Trace Details**: Includes mel spectrogram hashes, frame counts, and session state transitions [src/nemotron_speech/server.py:374-386]().

**Sources:** [src/nemotron_speech/server.py:17](), [src/nemotron_speech/server.py:20-24](), [src/nemotron_speech/server.py:374-386]()

---

# Page: Streaming Inference and Chunking

# Streaming Inference and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/adaptive_stream.py](src/nemotron_speech/adaptive_stream.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



## Purpose and Scope

This page details the streaming inference architecture of the ASR service, focusing on how raw audio is accumulated, converted to mel spectrograms, chunked for processing, and fed through the encoder/decoder pipeline. Topics covered include audio buffering, mel frame extraction, pre-encode caching, and the incremental inference loop. For information about the two-phase reset mechanism and state management, see [Reset Mechanisms (Soft vs Hard)](6.1.2). For the WebSocket protocol and message formats, see [ASR WebSocket Protocol](6.1.3).

## Audio Accumulation and Processing Loop

The ASR service maintains a per-connection `ASRSession` object that accumulates all incoming audio into a single buffer. Audio arrives as binary WebSocket messages containing 16-bit PCM samples at 16kHz, which are converted to float32 normalized values and appended to the `accumulated_audio` buffer.

The processing strategy is incremental: the server maintains a counter `emitted_frames` tracking how many mel spectrogram frames have already been processed. When enough new audio arrives to produce `shift_frames` worth of new mel frames (typically 16 frames = 160ms), the system triggers chunk processing.

### Audio Data Flow and Chunking Logic

The following diagram illustrates the path from raw PCM input to the streaming inference step within `ASRServer`.

```mermaid
sequenceDiagram
    participant WS as "WebSocket Client"
    participant Handler as "ASRServer._handle_audio()"
    participant Buffer as "ASRSession.accumulated_audio"
    participant Process as "ASRServer._process_chunk()"
    participant Preprocessor as "model.preprocessor"
    participant Encoder as "model.conformer_stream_step"
    
    WS->>Handler: "Binary audio chunk (16-bit PCM)"
    Handler->>Handler: "Convert to float32 / 32768.0"
    Handler->>Buffer: "np.concatenate([accumulated_audio, audio_np])"
    
    Handler->>Handler: "Check: len(accumulated_audio) >= min_audio_for_chunk?"
    Note over Handler: "min_audio_for_chunk = (emitted_frames + shift_frames + 1) * hop_samples"
    
    alt "Enough audio for new chunk"
        Handler->>Process: "async run_in_executor()"
        Process->>Preprocessor: "preprocess ALL accumulated audio"
        Preprocessor-->>Process: "mel spectrogram, shape [B, C, T]"
        
        Process->>Process: "Extract chunk: [emitted_frames:emitted_frames+shift_frames]"
        Note over Process: "Include pre_encode_cache_size frames before if not first chunk"
        
        Process->>Encoder: "conformer_stream_step(chunk_mel, cache_state)"
        Encoder-->>Process: "transcription, updated caches"
        
        Process->>Handler: "Return text"
        Handler->>WS: "{'type': 'transcript', 'is_final': false}"
    else "Not enough audio yet"
        Handler->>Handler: "Wait for more audio"
    end
```

**Sources:** [src/nemotron_speech/server.py:335-366](), [src/nemotron_speech/server.py:381-450]()

The key insight is that the server always preprocesses the **entire** accumulated audio buffer, not just the new audio. This ensures deterministic mel spectrogram generation because the preprocessing window straddles chunk boundaries. The server then extracts only the newly available frames from the mel spectrogram.

## Session State Management

The `ASRSession` dataclass maintains all state required for incremental streaming:

| Field | Type | Purpose |
|-------|------|---------|
| `accumulated_audio` | `np.ndarray` | Complete audio buffer from session start, grows with each chunk |
| `emitted_frames` | `int` | Count of mel frames already sent to encoder |
| `cache_last_channel` | `torch.Tensor` | Encoder channel-wise attention cache |
| `cache_last_time` | `torch.Tensor` | Encoder temporal attention cache |
| `cache_last_channel_len` | `torch.Tensor` | Cache length metadata |
| `previous_hypotheses` | `Any` | Decoder beam search state |
| `pred_out_stream` | `Any` | Decoder streaming output state |
| `current_text` | `str` | Model's cumulative transcription output |

**Sources:** [src/nemotron_speech/server.py:38-71]()

The encoder caches store attention key-value pairs from previous chunks, enabling the model to maintain acoustic context across chunk boundaries. The decoder state tracks the beam search hypotheses and streaming prediction history, allowing the model to generate coherent text across multiple inference steps.

## Mel Spectrogram Generation and Frame Extraction

### Preprocessing Configuration

The ASR model uses a mel-filterbank preprocessor with the following characteristics derived from model configuration in `load_model()`:

- **Window stride:** 0.01 seconds (10ms hop between frames)
- **Sample rate:** 16kHz
- **Hop samples:** `hop_samples = int(window_stride * sample_rate)` = 160 samples/frame
- **Dither disabled:** `model.preprocessor.featurizer.dither = 0.0` for deterministic output

The preprocessing always operates on the full `accumulated_audio` buffer to ensure consistent feature extraction across chunk boundaries. The mel spectrogram tensor has shape `[batch=1, channels=80, time_frames]`.

**Sources:** [src/nemotron_speech/server.py:147-159]()

### Edge Frame Handling

A critical detail: the mel spectrogram generation produces one extra "edge frame" at the end that represents incomplete windowing. The streaming inference logic accounts for this by excluding the final frame when counting available frames in `_process_chunk()`:

```python
# Extract from _process_chunk()
available_frames = mel.shape[-1] - 1  # Exclude edge frame
new_frame_count = available_frames - session.emitted_frames

if new_frame_count < self.shift_frames:
    return session.current_text  # Not enough new frames
```

This ensures the server only processes complete, stable mel frames. The `min_audio_for_chunk` calculation includes the `+1` to account for this:

```python
min_audio_for_chunk = (session.emitted_frames + self.shift_frames + 1) * self.hop_samples
```

**Sources:** [src/nemotron_speech/server.py:388-393](), [src/nemotron_speech/server.py:347]()

## Chunk Extraction Strategy

The system uses different extraction strategies for the first chunk versus subsequent chunks to manage the pre-encode cache:

```mermaid
graph TB
    subgraph "First Chunk Processing"
        FirstCheck["emitted_frames == 0?"]
        FirstExtract["Extract [0 : shift_frames]<br/>chunk_start=0, chunk_end=16<br/>drop_extra=0"]
    end
    
    subgraph "Subsequent Chunk Processing"
        SubCheck["emitted_frames > 0?"]
        SubExtract["Extract [emitted_frames - pre_encode_cache_size : emitted_frames + shift_frames]<br/>chunk_start=emitted-9, chunk_end=emitted+16<br/>drop_extra=drop_extra (from model config)"]
    end
    
    FirstCheck -->|"Yes"| FirstExtract
    SubCheck -->|"Yes"| SubExtract
    
    FirstExtract --> Inference["conformer_stream_step()"]
    SubExtract --> Inference
    
    Inference --> UpdateFrames["emitted_frames += shift_frames"]
    
    style FirstExtract fill:#f9f9f9
    style SubExtract fill:#f9f9f9
```

**Sources:** [src/nemotron_speech/server.py:396-408]()

### Pre-Encode Cache Mechanism

The `pre_encode_cache_size` (typically 9 frames = 90ms) provides left-context for the encoder's convolutional layers. Subsequent chunks include these overlapping frames, but the encoder is configured with `drop_extra_pre_encoded` to skip redundant computation on these frames. This balances context preservation with computational efficiency.

The streaming configuration is derived from the model at initialization:

```python
# From load_model()
scfg = self.model.encoder.streaming_cfg
self.shift_frames = scfg.shift_size[1]  # Typically 16 frames
pre_cache = scfg.pre_encode_cache_size
self.pre_encode_cache_size = pre_cache[1]  # Typically 9 frames
self.drop_extra = scfg.drop_extra_pre_encoded
```

**Sources:** [src/nemotron_speech/server.py:151-168]()

## Streaming Inference Step

The core of the incremental processing is the `conformer_stream_step()` method, which takes a mel chunk and cache state, produces a transcription update, and returns updated cache state.

### Code-to-System Mapping: conformer_stream_step

The following diagram maps the high-level inference step to the specific code entities in `ASRServer._process_chunk()`.

```mermaid
flowchart LR
    subgraph Inputs
        ChunkMel["chunk_mel<br/>[1, 80, chunk_frames]"]
        CacheChannel["ASRSession.cache_last_channel"]
        CacheTime["ASRSession.cache_last_time"]
        CacheLen["ASRSession.cache_last_channel_len"]
        PrevHyp["ASRSession.previous_hypotheses"]
        PrevPred["ASRSession.pred_out_stream"]
    end
    
    subgraph "ASRModel.conformer_stream_step()"
        Encoder["Encoder:<br/>Conformer blocks with<br/>cached attention"]
        Decoder["Decoder:<br/>RNNT streaming decoder<br/>with hypothesis tracking"]
    end
    
    subgraph Outputs
        PredOut["ASRSession.pred_out_stream (updated)"]
        TransText["transcribed_texts (new hypothesis)"]
        NewCacheChannel["ASRSession.cache_last_channel (updated)"]
        NewCacheTime["ASRSession.cache_last_time (updated)"]
        NewCacheLen["ASRSession.cache_last_channel_len (updated)"]
        NewHyp["ASRSession.previous_hypotheses (updated)"]
    end
    
    ChunkMel --> Encoder
    CacheChannel --> Encoder
    CacheTime --> Encoder
    CacheLen --> Encoder
    
    Encoder --> Decoder
    PrevHyp --> Decoder
    PrevPred --> Decoder
    
    Decoder --> PredOut
    Decoder --> TransText
    Encoder --> NewCacheChannel
    Encoder --> NewCacheTime
    Encoder --> NewCacheLen
    Decoder --> NewHyp
```

**Sources:** [src/nemotron_speech/server.py:411-429]()

The method signature from the actual invocation in `_process_chunk()`:

```python
(
    session.pred_out_stream,           # Updated decoder state
    transcribed_texts,                  # List of hypotheses
    session.cache_last_channel,        # Updated encoder cache
    session.cache_last_time,
    session.cache_last_channel_len,
    session.previous_hypotheses,       # Updated beam state
) = self.model.conformer_stream_step(
    processed_signal=chunk_mel,
    processed_signal_length=chunk_len,
    cache_last_channel=session.cache_last_channel,
    cache_last_time=session.cache_last_time,
    cache_last_channel_len=session.cache_last_channel_len,
    keep_all_outputs=False,            # True only for final chunk
    previous_hypotheses=session.previous_hypotheses,
    previous_pred_out=session.pred_out_stream,
    drop_extra_pre_encoded=drop_extra,
    return_transcription=True,
)
```

The `keep_all_outputs` parameter controls whether the decoder emits all accumulated text (used during finalization) or continues incremental output. For regular streaming chunks, this is `False`.

**Sources:** [src/nemotron_speech/server.py:411-429]()

## Frame Timing and Latency Parameters

The streaming latency is determined by several interrelated parameters:

| Parameter | Typical Value | Calculation | Duration |
|-----------|---------------|-------------|----------|
| `hop_samples` | 160 samples | `window_stride * sample_rate` | 10ms per frame |
| `shift_frames` | 16 frames | `scfg.shift_size[1]` | 160ms per chunk |
| `pre_encode_cache_size` | 9 frames | `scfg.pre_encode_cache_size[1]` | 90ms left context |
| `right_context` | 1 frame (default) | Command-line arg | 80-1120ms lookahead |

**Sources:** [src/nemotron_speech/server.py:156-161]()

### Right Context Options

The `right_context` parameter controls the encoder's attention lookahead window and directly affects latency:

```python
RIGHT_CONTEXT_OPTIONS = {
    0: "~80ms ultra-low latency",
    1: "~160ms low latency (recommended)",
    6: "~560ms balanced",
    13: "~1.12s highest accuracy",
}
```

At initialization, this is configured via `self.model.encoder.set_default_att_context_size([70, self.right_context])`.

**Sources:** [src/nemotron_speech/server.py:29-35](), [src/nemotron_speech/server.py:131-132]()

The default value of `1` (160ms) provides the recommended balance between latency and accuracy for conversational AI applications.

## Processing Timeline Example

Here's a concrete example showing frame processing over time with typical parameters:

```mermaid
gantt
    title "Frame Processing Timeline (shift_frames=16, pre_encode_cache=9)"
    dateFormat X
    axisFormat %L
    
    section "Accumulated Audio (in frames)"
    "Frames 0-17 (audio arrives)" :0, 17
    "Process chunk [0:16]" :done, 0, 16
    "Edge frame 17 excluded" :crit, 16, 17
    
    section "After First Chunk"
    "emitted_frames = 16" :milestone, 16, 16
    "Frames 0-33 (more audio)" :17, 33
    "Process chunk [7:32] (includes 9-frame cache)" :done, 7, 32
    "Edge frame 33 excluded" :crit, 32, 33
    
    section "After Second Chunk"
    "emitted_frames = 32" :milestone, 32, 32
    "Frames 0-49 (more audio)" :33, 49
    "Process chunk [23:48] (includes 9-frame cache)" :done, 23, 48
    "Edge frame 49 excluded" :crit, 48, 49
```

Each processing step:
1. Waits for `(emitted_frames + shift_frames + 1) * hop_samples` audio samples.
2. Preprocesses the entire accumulated buffer via `model.preprocessor`.
3. Extracts the relevant mel frame range (with pre-encode cache overlap).
4. Runs `conformer_stream_step()` with cached state.
5. Increments `emitted_frames` by `shift_frames`.
6. Returns the updated transcription.

**Sources:** [src/nemotron_speech/server.py:347-366](), [src/nemotron_speech/server.py:396-432]()

## Final Chunk Processing

When a hard reset occurs (e.g., end of utterance), the `_process_final_chunk()` method handles remaining audio differently:

1. **Padding:** Silence padding of `(right_context + 1) * shift_frames` is added to ensure the model has sufficient lookahead to finalize trailing words.
2. **Full Extraction:** The chunk includes ALL remaining mel frames, not just `shift_frames`.
3. **keep_all_outputs=True:** Forces the decoder to emit all accumulated hypotheses.

```python
# Extract final chunk with all remaining frames
if session.emitted_frames == 0:
    chunk_start = 0
else:
    chunk_start = session.emitted_frames - self.pre_encode_cache_size

chunk_mel = mel[:, :, chunk_start:]  # To end, not chunk_start:chunk_end
```

The `keep_all_outputs=True` flag ensures complete transcription output, capturing words that would otherwise remain in the decoder's internal buffer.

**Sources:** [src/nemotron_speech/server.py:576-635]()

---

# Page: Reset Mechanisms (Soft vs Hard)

# Reset Mechanisms (Soft vs Hard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/stt-truncation-debugging.md](docs/stt-truncation-debugging.md)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



## Purpose and Scope

This document explains the two-phase reset mechanism used by the ASR service to finalize speech transcription. The ASR server supports both **soft resets** (fast, state-preserving) and **hard resets** (complete, with padding and state cleanup). Understanding these mechanisms is critical for optimizing voice-to-voice latency while maintaining transcription accuracy.

For broader ASR service architecture, see [6.1 ASR Service Architecture](). For the WebSocket protocol details, see [6.1.3 ASR WebSocket Protocol]().

---

## Overview

The ASR service processes audio in a streaming manner, accumulating audio buffers and emitting interim transcripts as speech progresses. When the user stops speaking, the system must finalize the transcription. The two-phase reset mechanism addresses competing requirements:

| Requirement | Solution |
|-------------|----------|
| **Fast UI response** | Soft reset returns current text immediately (~0ms latency) |
| **Complete transcription** | Hard reset adds padding to capture trailing words (~50-100ms latency) |
| **State consistency** | Hard reset clears decoder state to prevent corruption |
| **Memory bounding** | Hard reset clears all accumulated state between turns |

The bot pipeline triggers a **soft reset** when Voice Activity Detection (VAD) detects silence, then a **hard reset** when turn-taking logic confirms the user has finished speaking.

**Sources:** [src/nemotron_speech/server.py:485-575](), [pipecat_bots/nvidia_stt.py:186-211]()

---

## Soft Reset (finalize=False)

### Characteristics

A soft reset returns the current accumulated transcription without additional processing:

- **Latency:** ~0ms (no inference, just returns stored text).
- **Completeness:** Returns `current_text` as-is from streaming inference.
- **State Preservation:** All state remains intact (decoder, encoder cache, audio buffer).
- **Use Case:** Provides quick feedback for UI updates and turn-taking decisions.

### Implementation

When the client sends `{"type": "reset", "finalize": false}`, the server immediately returns the current cumulative text without any processing:

```python
# server.py lines 485-502
if not finalize:
    # SOFT RESET: Return current text without processing
    text = session.current_text
    
    await session.websocket.send_str(json.dumps({
        "type": "transcript",
        "text": text,
        "is_final": True,
        "finalize": False  # Tell client this was soft reset
    }))
    
    # Keep all state intact - decoder, encoder, audio buffer
    return
```

The `current_text` is already cumulative—it contains all transcribed text from the session start. The server does **not** process additional audio or finalize the decoder output.

### When Used

Soft resets are triggered by `VADUserStoppedSpeakingFrame` in the bot pipeline (typically after ~340ms silence configured via `stop_secs`):

```python
# nvidia_stt.py lines 205-211
if isinstance(frame, VADUserStoppedSpeakingFrame):
    self._waiting_for_final = True
    await self._send_reset(finalize=False)  # Soft reset
```

This allows the pipeline to get stable text quickly for turn-taking decisions without waiting for complete finalization.

**Sources:** [src/nemotron_speech/server.py:485-502](), [pipecat_bots/nvidia_stt.py:205-211](), [docs/stt-truncation-debugging.md:161-161]()

---

## Hard Reset (finalize=True)

### Characteristics

A hard reset performs complete finalization with padding and state cleanup:

- **Latency:** ~50-100ms (requires inference with padding).
- **Completeness:** Captures trailing words using `keep_all_outputs=True`.
- **State Management:** Resets decoder state to prevent corruption from multiple resets.
- **Memory Bounding:** Clears all accumulated state to prevent unbounded growth.

### Padding Mechanism

Hard resets add silence padding to the audio buffer before final processing. The padding duration is calculated as:

```
padding_frames = (right_context + 1) * shift_frames
```

With `right_context=1` (default) and `shift_frames=16`, this equals `(1+1) * 16 = 32 frames = 320ms` of silence.

```python
# server.py lines 509-513
padding_samples = self.final_padding_frames * self.hop_samples
silence_padding = np.zeros(padding_samples, dtype=np.float32)
session.accumulated_audio = np.concatenate([session.accumulated_audio, silence_padding])
```

This padding provides:
1. **Right context** for the encoder to process the final audio frames [docs/stt-truncation-debugging.md:23-23]().
2. **Decoder finalization** time to gain confidence and emit buffered hypotheses [docs/stt-truncation-debugging.md:24-24]().

### Processing with keep_all_outputs

After padding, the server processes the final chunk with `keep_all_outputs=True`, which forces the RNN-T decoder to emit all remaining hypotheses, including trailing words [src/nemotron_speech/server.py:630-630]().

### State Cleanup

After emitting the final transcript, hard reset clears all session state via `_init_session(session)` [src/nemotron_speech/server.py:574-574](). This prevents:
- **Memory growth** from accumulating audio across multiple turns.
- **Decoder corruption** from repeated hard resets on the same decoder state.
- **Hypothesis accumulation** that could cause confusion in multi-turn conversations.

### When Used

Hard resets are triggered by `UserStoppedSpeakingFrame` after turn-taking logic confirms the user has finished:

```python
# nvidia_stt.py lines 186-196
if isinstance(frame, UserStoppedSpeakingFrame):
    if self._waiting_for_final:
        # Hold this frame until final transcript arrives from hard reset
        self._pending_user_stopped_frame = frame
        # Send HARD reset to capture trailing words
        await self._send_reset(finalize=True)
        return  # Don't pass through yet
```

**Sources:** [src/nemotron_speech/server.py:504-575](), [pipecat_bots/nvidia_stt.py:186-196](), [docs/stt-truncation-debugging.md:13-26]()

---

## Reset Flow in Bot Pipeline

### Timing Sequence

The following diagram shows how the two resets are coordinated during a typical turn:

```mermaid
sequenceDiagram
    participant User
    participant VAD as "SileroVADAnalyzer"
    participant STT as "NVidiaWebSocketSTTService"
    participant ASR as "ASRServer"
    participant Turn as "LocalSmartTurnAnalyzerV3"
    
    Note over User: Speaking...
    User->>ASR: Audio stream (via WebSocket)
    ASR-->>STT: Interim transcripts
    
    Note over User: Stops speaking
    User->>VAD: Silence (340ms)
    VAD->>STT: VADUserStoppedSpeakingFrame
    
    Note over STT: Set _waiting_for_final = True
    STT->>ASR: {"type": "reset", "finalize": false}
    
    Note over ASR: Return current_text<br/>~0ms latency
    ASR-->>STT: {"is_final": true, "finalize": false, "text": "..."}
    
    Note over STT: Push InterimTranscriptionFrame
    
    STT->>Turn: Process for turn decision
    Turn->>STT: UserStoppedSpeakingFrame
    
    Note over STT: Hold UserStoppedSpeakingFrame
    STT->>ASR: {"type": "reset", "finalize": true}
    
    Note over ASR: Add 320ms padding<br/>keep_all_outputs=True
    ASR-->>STT: {"is_final": true, "finalize": true, "text": "delta"}
    
    Note over STT: Push TranscriptionFrame<br/>Release UserStoppedSpeakingFrame
    STT->>Turn: UserStoppedSpeakingFrame
```

### Frame Ordering

The `NVidiaWebSocketSTTService` holds `UserStoppedSpeakingFrame` until the hard reset response arrives [pipecat_bots/nvidia_stt.py:186-196](). This ensures proper frame ordering at downstream aggregators, ensuring the final transcript is received before the turn-end signal.

**Sources:** [pipecat_bots/nvidia_stt.py:186-299](), [docs/stt-truncation-debugging.md:98-112]()

---

## Server-Side Deduplication

### Delta Emission

The server tracks `last_emitted_text` to avoid sending duplicate text on hard resets:

```python
# server.py lines 529-543
# Server-side deduplication: only send the delta (new portion)
if final_text.startswith(session.last_emitted_text):
    delta_text = final_text[len(session.last_emitted_text):].lstrip()
else:
    # ASR corrected earlier text - send full text
    delta_text = final_text
    
# Update tracking state before sending
session.last_emitted_text = final_text

# Send only the delta to client
await session.websocket.send_str(json.dumps({
    "type": "transcript",
    "text": delta_text,
    "is_final": True,
    "finalize": True
}))
```

### Example

```
Session start:
- User speaks: "hello there"
- Streaming inference: current_text = "hello there"

Soft reset (VAD):
- Returns: "hello there"
- last_emitted_text = "" (soft reset doesn't update this)

Hard reset (turn end):
- User said: "hello there and"
- Padding captures: "and"
- final_text = "hello there and"
- Delta: "and"
- Emits: "and"
- Updates: last_emitted_text = "hello there and"
```

**Sources:** [src/nemotron_speech/server.py:529-556]()

---

## State Comparison

| State Component | Soft Reset | Hard Reset |
|----------------|------------|------------|
| `accumulated_audio` | Preserved | Cleared |
| `emitted_frames` | Preserved | Reset to 0 |
| `cache_last_channel` | Preserved | Re-initialized |
| `cache_last_time` | Preserved | Re-initialized |
| `cache_last_channel_len` | Preserved | Re-initialized |
| `previous_hypotheses` | Preserved | Reset to None |
| `pred_out_stream` | Preserved | Reset to None |
| `current_text` | Preserved | Reset to "" |
| `last_emitted_text` | Unchanged | Reset to "" |
| `overlap_buffer` | Unchanged | Reset to None |

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> SessionInit: _init_session()
    
    SessionInit --> Streaming: Audio arrives
    state Streaming {
        [*] --> AccumulatingAudio
        AccumulatingAudio --> ProcessingChunk: shift_frames available
        ProcessingChunk --> AccumulatingAudio: Update current_text
    }
    
    Streaming --> SoftReset: VAD silence (finalize=False)
    SoftReset --> Streaming: State preserved
    
    Streaming --> HardReset: Turn end (finalize=True)
    state HardReset {
        [*] --> AddPadding
        AddPadding --> ProcessFinal
        ProcessFinal --> EmitDelta
        EmitDelta --> ClearState
    }
    
    HardReset --> SessionInit: _init_session()
```

**Sources:** [src/nemotron_speech/server.py:239-271](), [src/nemotron_speech/server.py:452-575]()

---

## Protocol Messages

### Client to Server

#### Soft Reset Request
```json
{
  "type": "reset",
  "finalize": false
}
```

#### Hard Reset Request
```json
{
  "type": "reset",
  "finalize": true
}
```

### Server to Client

#### Soft Reset Response
```json
{
  "type": "transcript",
  "text": "hello there",
  "is_final": true,
  "finalize": false
}
```

#### Hard Reset Response
```json
{
  "type": "transcript",
  "text": "and",
  "is_final": true,
  "finalize": true
}
```

**Sources:** [pipecat_bots/nvidia_stt.py:213-240](), [src/nemotron_speech/server.py:301-309]()

---

## Measured Performance

From bot metrics in typical conversations:

| Reset Type | Latency | Use Case |
|-----------|---------|----------|
| Soft Reset | 0-5ms | Quick UI feedback, turn-taking input |
| Hard Reset | 50-100ms | Complete transcription with trailing words |

The soft reset provides near-instant feedback for responsive UI updates, while the hard reset ensures accuracy at the cost of additional latency by processing the `final_padding_frames` [src/nemotron_speech/server.py:174-174]().

**Sources:** [src/nemotron_speech/server.py:452-527](), [pipecat_bots/nvidia_stt.py:450-462](), [docs/stt-truncation-debugging.md:109-112]()

---

# Page: ASR WebSocket Protocol

# ASR WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/websocket_debugging_plan.md](docs/websocket_debugging_plan.md)
- [pipecat_bots/nvidia_stt.py](pipecat_bots/nvidia_stt.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This document specifies the WebSocket communication protocol between the ASR client (typically a Pipecat bot using `NVidiaWebSocketSTTService`) and the Nemotron Speech ASR server. It covers message formats, audio streaming requirements, and the two-phase reset mechanism designed for low-latency conversational AI.

For details on the ASR service's internal streaming architecture and chunk processing, see [Streaming Inference and Chunking](6.1.1). For the client-side implementation in the bot pipeline, see [Pipeline Components](7.5).

---

## Connection Lifecycle

The ASR WebSocket protocol follows a lifecycle consisting of a handshake, a continuous streaming phase, and a graceful shutdown involving state finalization.

### System Interaction Diagram

This diagram maps the high-level data flow to the specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant Client as "NVidiaWebSocketSTTService"
    participant WS as "WebSocket Connection"
    participant Server as "ASRServer.websocket_handler"
    participant Session as "ASRSession"
    
    Note over Client,Server: Connection Phase
    Client->>WS: websockets.connect(url) [pipecat_bots/nvidia_stt.py:304]
    WS->>Server: HTTP Upgrade to WS [src/nemotron_speech/server.py:272]
    Server->>Session: Create ASRSession(id, websocket) [src/nemotron_speech/server.py:286]
    Server->>Server: _init_session(session) [src/nemotron_speech/server.py:289]
    Server->>Client: {"type": "ready"} [src/nemotron_speech/server.py:291]
    Note over Client: _ready = True [pipecat_bots/nvidia_stt.py:343]
    
    Note over Client,Server: Streaming Phase
    loop Audio Streaming
        Client->>Server: Binary(16-bit PCM @ 16kHz) [pipecat_bots/nvidia_stt.py:158]
        Server->>Session: Accumulate in accumulated_audio [src/nemotron_speech/server.py:343]
        Server->>Server: _process_chunk(session) [src/nemotron_speech/server.py:350]
        Server-->>Client: {"type": "transcript", "is_final": false} [src/nemotron_speech/server.py:362]
    end
    
    Note over Client,Server: Finalization Phase
    Client->>Server: {"type": "reset", "finalize": false} [pipecat_bots/nvidia_stt.py:211]
    Server-->>Client: {"type": "transcript", "is_final": true, "finalize": false} [src/nemotron_speech/server.py:502]
    Client->>Server: {"type": "reset", "finalize": true} [pipecat_bots/nvidia_stt.py:199]
    Server->>Server: _process_final_chunk(session) [src/nemotron_speech/server.py:535]
    Server-->>Client: {"type": "transcript", "is_final": true, "finalize": true} [src/nemotron_speech/server.py:573]
    
    Note over Client,Server: Disconnect Phase
    Client->>WS: close() [pipecat_bots/nvidia_stt.py:326]
    Server->>Server: Cleanup session [src/nemotron_speech/server.py:330]
```

Sources: [src/nemotron_speech/server.py:272-333](), [pipecat_bots/nvidia_stt.py:91-117](), [pipecat_bots/nvidia_stt.py:300-327]()

---

## Message Types

### Client to Server

The client sends two types of messages to the server.

| Message Type | Format | Purpose | Code Reference |
|--------------|--------|---------|----------------|
| **Audio Stream** | Binary | Raw 16-bit PCM audio samples | [pipecat_bots/nvidia_stt.py:145-162]() |
| **Reset Command** | JSON | Triggers transcription finalization (Soft or Hard) | [pipecat_bots/nvidia_stt.py:213-240]() |

#### Audio Stream Message

Binary message containing raw audio data:
- **Format**: 16-bit signed PCM (little-endian) [src/nemotron_speech/server.py:335-343]()
- **Sample Rate**: 16000 Hz [src/nemotron_speech/server.py:88]()
- **Channels**: 1 (mono) [pipecat_bots/nvidia_stt.py:44]()

The server accumulates this audio in `ASRSession.accumulated_audio` [src/nemotron_speech/server.py:46]() and processes it incrementally whenever the buffer contains enough samples to form a new mel frame chunk.

#### Reset Command Message

JSON message triggering transcription finalization:

```json
{
  "type": "reset",
  "finalize": true
}
```

**Fields:**
- `type`: Must be `"reset"` or `"end"` [src/nemotron_speech/server.py:302-309]().
- `finalize`: Boolean controlling the reset depth.
  - `true`: Hard reset. Adds padding and performs a complete transcription with decoder finalization [src/nemotron_speech/server.py:504-574]().
  - `false`: Soft reset. Returns current transcript without adding padding or clearing caches [src/nemotron_speech/server.py:485-502]().

Sources: [src/nemotron_speech/server.py:302-309](), [pipecat_bots/nvidia_stt.py:213-240]()

---

### Server to Client

The server sends JSON messages to indicate status and return transcription results.

| Message Type | When Sent | Purpose | Code Reference |
|--------------|-----------|---------|----------------|
| **ready** | After connection | Signals server is ready for audio | [src/nemotron_speech/server.py:291-292]() |
| **transcript** | During streaming | Partial or final transcription text | [src/nemotron_speech/server.py:358-362]() |
| **error** | On failure | Error notification and description | [src/nemotron_speech/server.py:323-327]() |

#### Transcript Message

```json
{
  "type": "transcript",
  "text": "recognized text",
  "is_final": false,
  "finalize": false
}
```

**Fields:**
- `text`: The recognized text.
- `is_final`: Indicates if the segment is finalized.
- `finalize`: Indicates if the finalization was a "hard" reset (true) or "soft" reset (false).

**Server-Side Deduplication:**
To prevent downstream duplication when the client receives multiple "final" transcripts (one from soft reset, one from hard reset), the server tracks `ASRSession.last_emitted_text` [src/nemotron_speech/server.py:65](). During a hard reset, the server calculates the delta [src/nemotron_speech/server.py:549-552]() and only sends the new portion of the text.

Sources: [src/nemotron_speech/server.py:529-556](), [pipecat_bots/nvidia_stt.py:392-476]()

---

## Audio Format and Normalization

The `ASRServer` expects raw binary data which it then converts into a format suitable for the `nemo_asr` model.

```mermaid
graph LR
    Input["Client Audio<br/>(PCM 16-bit)"]
    WS["WebSocket Binary Message"]
    Server["ASRServer.websocket_handler"]
    Normalize["Normalization<br/>(float32 / 32768.0)"]
    Model["Nemotron Speech Model"]
    
    Input --> WS
    WS --> Server
    Server -->|"np.frombuffer(dtype=int16)"| Normalize
    Normalize -->|"torch.from_numpy"| Model
    
    subgraph "src/nemotron_speech/server.py"
    Server
    Normalize
    end
```

The server normalizes `int16` samples to `float32` in the range `[-1.0, 1.0]` before inference [src/nemotron_speech/server.py:343]().

Sources: [src/nemotron_speech/server.py:335-343](), [src/nemotron_speech/server.py:88](), [pipecat_bots/nvidia_stt.py:43-49]()

---

## Reset Mechanisms: Soft vs Hard

The protocol implements a two-phase reset mechanism optimized for low-latency voice interactions.

### Soft Reset (`finalize=false`)
Triggered when VAD detects silence (e.g., `VADUserStoppedSpeakingFrame`) [pipecat_bots/nvidia_stt.py:205-211]().
- **Behavior**: Returns the `current_text` immediately without adding padding [src/nemotron_speech/server.py:496]().
- **Latency**: Near zero.
- **State**: Preserves encoder and decoder caches for potential continuation.

### Hard Reset (`finalize=true`)
Triggered when the conversation turn is confirmed complete (e.g., `UserStoppedSpeakingFrame`) [pipecat_bots/nvidia_stt.py:185-199]().
- **Behavior**: Adds `final_padding_frames` (silence) to the audio buffer [src/nemotron_speech/server.py:515-520](). This allows the model's lookahead (right context) to process the very last words spoken.
- **Latency**: ~50-100ms (time to process padding).
- **State**: Fully resets the `ASRSession` caches and buffers [src/nemotron_speech/server.py:568-571]().

Sources: [src/nemotron_speech/server.py:485-574](), [pipecat_bots/nvidia_stt.py:185-211]()

---

## Frame Ordering and Synchronization

The `NVidiaWebSocketSTTService` manages a critical synchronization problem: ensuring the `TranscriptionFrame` reaches the LLM aggregator before the `UserStoppedSpeakingFrame`.

### Frame Ordering Logic

If the `UserStoppedSpeakingFrame` arrives first, the aggregator might time out (500ms) waiting for text that hasn't arrived yet. The client solves this by holding the frame:

1. **On `UserStoppedSpeakingFrame`**: The client holds the frame in `_pending_user_stopped_frame` [pipecat_bots/nvidia_stt.py:188]() and sends a Hard Reset to the server [pipecat_bots/nvidia_stt.py:199]().
2. **On Transcript Receipt**: When the server responds with the final transcript, the client first pushes the `TranscriptionFrame` [pipecat_bots/nvidia_stt.py:461]() and then releases the held frame via `_release_pending_frame()` [pipecat_bots/nvidia_stt.py:472]().
3. **Fallback**: A 500ms timeout `_pending_frame_timeout_task` ensures the frame is released even if the network fails [pipecat_bots/nvidia_stt.py:254-270]().

Sources: [pipecat_bots/nvidia_stt.py:164-203](), [pipecat_bots/nvidia_stt.py:254-270](), [pipecat_bots/nvidia_stt.py:392-476]()

---

## Protocol State Management

The `ASRSession` class maintains the per-connection state required for incremental streaming.

| Attribute | Role | Code Reference |
|-----------|------|----------------|
| `accumulated_audio` | Buffer for all audio received in the current turn | [src/nemotron_speech/server.py:46]() |
| `emitted_frames` | Tracks how many mel frames have been sent to the encoder | [src/nemotron_speech/server.py:49]() |
| `cache_last_channel` | KV Cache / state for the model's encoder layers | [src/nemotron_speech/server.py:52]() |
| `previous_hypotheses` | Decoder state for greedy search | [src/nemotron_speech/server.py:57]() |
| `last_emitted_text` | Stores text from previous "final" messages for deduplication | [src/nemotron_speech/server.py:65]() |
| `overlap_buffer` | Preserves left-context audio for mid-utterance continuity | [src/nemotron_speech/server.py:70]() |

Sources: [src/nemotron_speech/server.py:38-71]()

---

# Page: TTS Service Architecture

# TTS Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/streaming_tts.py](src/nemotron_speech/streaming_tts.py)
- [src/nemotron_speech/tts_server.py](src/nemotron_speech/tts_server.py)

</details>



## Purpose and Scope

This page documents the architecture of the Magpie TTS service, which provides text-to-speech synthesis using NVIDIA's Magpie TTS multilingual model (357M parameters). The service implements an adaptive streaming strategy that optimizes for both low latency (fast Time-To-First-Byte) and high audio quality through WebSocket-based communication.

For details on the specific streaming transition logic, see [Adaptive Streaming Modes](#6.2.1). For details on the audio processing algorithms, see [Overlap-Add Audio Processing](#6.2.2). For WebSocket protocol message schemas, see [TTS WebSocket Protocol](#6.2.3).

---

## System Overview

The TTS service consists of three layers:

| Layer | Component | Location | Purpose |
|-------|-----------|----------|---------|
| **Model** | `MagpieTTSModel` | NVIDIA model hub | 357M parameter multilingual TTS model |
| **Server** | `MagpieTTSServer` | Modal/Local container | WebSocket server, streaming orchestration |
| **Client** | `MagpieWebSocketTTSService` | Pipecat bot | Frame processor, protocol handler |

The service supports:
- **5 voices**: john (0), sofia (1), aria (2), jason (3), leo (4) [src/nemotron_speech/tts_server.py:44-50]()
- **7 languages**: en, es, de, fr, vi, it, zh [src/nemotron_speech/tts_server.py:53-53]()
- **Sample rate**: 22kHz mono, 16-bit PCM [pipecat_bots/magpie_websocket_tts.py:59-59]()
- **Two synthesis modes**: streaming (fast TTFB) and batch (high quality) [src/nemotron_speech/streaming_tts.py:7-19]()

Sources: [pipecat_bots/magpie_websocket_tts.py:58-60](), [src/nemotron_speech/tts_server.py:43-54](), [src/nemotron_speech/streaming_tts.py:1-37]()

---

## Architecture Diagram

The following diagram maps the logical flow of text-to-audio conversion to the specific code entities responsible for each stage.

```mermaid
graph TB
    subgraph "Pipecat Bot Process"
        Pipeline["Pipeline<br/>LLM → TTS → Transport"]
        MagpieClient["MagpieWebSocketTTSService<br/>(pipecat_bots/magpie_websocket_tts.py)"]
        RunTTS["run_tts(text)<br/>split_into_sentences()"]
        ReceiveTask["_receive_task_handler()<br/>_receive_messages()"]
        
        Pipeline --> MagpieClient
        MagpieClient --> RunTTS
        MagpieClient --> ReceiveTask
    end
    
    subgraph "WebSocket Connection"
        WSClient["websockets.asyncio.client"]
        WSMessages["JSON Control Messages<br/>+ Binary Audio"]
    end
    
    subgraph "TTS Server (Modal/Local)"
        MagpieServer["MagpieTTSServer<br/>(tts_server.py)"]
        FastAPI["FastAPI<br/>/v1/audio/speech"]
        StreamManager["StreamManager<br/>get_stream_manager()"]
        TTSStream["TTSStream<br/>state: StreamState"]
        
        FastAPI --> StreamManager
        StreamManager --> TTSStream
    end
    
    subgraph "Generation Layer"
        BatchGen["_synthesize_batch()<br/>model.do_tts()"]
        StreamGen["StreamingMagpieTTS<br/>(streaming_tts.py)"]
        
        MagpieServer --> BatchGen
        MagpieServer --> StreamGen
    end
    
    subgraph "Model Inference"
        MagpieModel["MagpieTTSModel<br/>nvidia/magpie_tts_multilingual_357m"]
        BatchPath["do_tts()<br/>Full Generation"]
        StreamPath["synthesize_streaming()"]
        
        BatchGen --> BatchPath
        StreamGen --> StreamPath
        BatchPath --> MagpieModel
        StreamPath --> MagpieModel
    end
    
    RunTTS -->|"JSON: {type: text, text: ...}"| WSClient
    WSClient --> FastAPI
    
    StreamGen -->|Binary Audio Chunks| WSMessages
    WSMessages --> ReceiveTask
    ReceiveTask -->|TTSAudioRawFrame| Pipeline
```

**Key Architecture Patterns:**

1. **Persistent WebSocket**: Connection remains open for pipeline lifetime, eliminating reconnection overhead [pipecat_bots/magpie_websocket_tts.py:147-156]()
2. **Dual-Mode Generation**: Adaptive switching between streaming (fast) and batch (quality) modes [pipecat_bots/magpie_websocket_tts.py:157-160]()
3. **Sentence-Level Splitting**: Text is split at boundaries to prevent GPU OOM on long utterances [pipecat_bots/magpie_websocket_tts.py:106-144]()
4. **Overlap-Add Processing**: `StreamingMagpieTTS` handles boundary artifacts with crossfading [src/nemotron_speech/streaming_tts.py:55-64]()

Sources: [pipecat_bots/magpie_websocket_tts.py:147-200](), [src/nemotron_speech/streaming_tts.py:48-95](), [src/nemotron_speech/tts_server.py:66-94]()

---

## Model Configuration and Warmup

### Model Loading

The `MagpieTTSModel` is loaded from NVIDIA's model hub during container startup via the `load_model` function:

```python
# src/nemotron_speech/tts_server.py:84-86
model = MagpieTTSModel.from_pretrained(model_id)
model = model.cuda()
model.eval()
```

### Warmup Strategy

The server performs dual-path warmup to JIT-compile CUDA kernels and pre-allocate GPU memory within the `lifespan` context manager:

| Path | Text Length | Purpose |
|------|-------------|---------|
| **Batch** | ~180 chars | Allocate peak memory for long utterances [src/nemotron_speech/tts_server.py:112-122]() |
| **Streaming** | ~180 chars | JIT-compile streaming kernels with CFG enabled [src/nemotron_speech/tts_server.py:125-135]() |

After warmup, `torch.cuda.empty_cache()` releases cached intermediates while keeping model weights loaded [src/nemotron_speech/tts_server.py:140-141]().

Sources: [src/nemotron_speech/tts_server.py:66-94](), [src/nemotron_speech/tts_server.py:97-152]()

---

## Adaptive Streaming Modes

The TTS service implements a two-phase adaptive strategy to optimize both latency and quality. For details, see [Adaptive Streaming Modes](#6.2.1).

### Streaming Mode (First Segment)

**Purpose**: Minimize Time-To-First-Byte for responsive conversation start.
**Mechanism**: Uses `StreamingMagpieTTS` with chunked mel spectrogram generation.

**Configuration Presets** (`STREAMING_PRESETS`):
- `aggressive`: ~185ms TTFB target [src/nemotron_speech/streaming_tts.py:78-82]()
- `balanced`: ~280ms TTFB target [src/nemotron_speech/streaming_tts.py:84-88]()
- `conservative`: ~370ms TTFB target [src/nemotron_speech/streaming_tts.py:90-94]()

### Batch Mode (Subsequent Segments)

**Purpose**: Maximize audio quality when latency is less critical.
**Mechanism**: Full mel spectrogram generation followed by single-pass vocoding via `model.do_tts()` [src/nemotron_speech/tts_server.py:121-122]().

Sources: [src/nemotron_speech/streaming_tts.py:75-95](), [pipecat_bots/magpie_websocket_tts.py:157-160]()

---

## Audio Processing Pipeline

The TTS service implements sophisticated audio post-processing to handle HiFi-GAN vocoder artifacts. For details, see [Overlap-Add Audio Processing](#6.2.2).

### Overlap-Add and Crossfading

Streaming generation yields audio chunks that may have uncorrelated waveforms at boundaries. The system uses a `PRESERVE_OVERLAP_SAMPLES` of 80ms (1760 samples at 22kHz) to provide smooth transitions [src/nemotron_speech/streaming_tts.py:103-106]().

```mermaid
graph LR
    subgraph "StreamingMagpieTTS Pipeline"
        A["Generate Frames"] --> B["Accumulate chunk_size_frames"]
        B --> C["Overlap frames (overlap_frames)"]
        C --> D["Crossfade (crossfade_samples)"]
        D --> E["Output PCM bytes"]
    end
```

### Artifact Removal

The pipeline includes logic to detect and remove "whoosh" artifacts—bursts of energy after silence—by applying raised cosine fades and truncating at detected silence points.

Sources: [src/nemotron_speech/streaming_tts.py:48-66](), [src/nemotron_speech/streaming_tts.py:101-106]()

---

## WebSocket Protocol and State Management

The `MagpieWebSocketTTSService` manages a persistent connection to the TTS server. For details, see [TTS WebSocket Protocol](#6.2.3).

### Interruption Handling

To handle user interruptions, the client uses a generation counter (`_gen`). When an `InterruptionFrame` is received, `_gen` is incremented, and any subsequent audio received with a stale generation ID is discarded [pipecat_bots/magpie_websocket_tts.py:154-155]().

### Text Preprocessing

Before synthesis, text is sanitized to remove emojis and normalize Unicode characters to ensure compatibility with the Magpie model's tokenizer.

```python
# pipecat_bots/magpie_websocket_tts.py:81-99
def sanitize_text_for_tts(text: str) -> str:
    text = EMOJI_PATTERN.sub("", text)
    text = text.replace("\u2018", "'")
    # ... additional normalization
    return text
```

Sources: [pipecat_bots/magpie_websocket_tts.py:81-144](), [pipecat_bots/magpie_websocket_tts.py:147-168]()

---

## Summary

The Magpie TTS service architecture balances low-latency responsiveness with high-quality synthesis:
- **Fast TTFB**: Achieved via `StreamingMagpieTTS` for the initial response segment.
- **High Quality**: Maintained by switching to batch mode for subsequent sentences.
- **Seamless Audio**: Ensured by an 80ms overlap-add pipeline and artifact removal logic.
- **Robustness**: Managed through WebSocket state tracking and generation-based interruption handling.

For deep dives into these topics, refer to the child pages:
- [Adaptive Streaming Modes](#6.2.1)
- [Overlap-Add Audio Processing](#6.2.2)
- [TTS WebSocket Protocol](#6.2.3)

---

# Page: Adaptive Streaming Modes

# Adaptive Streaming Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/magpie-tts-streaming-plan.md](docs/magpie-tts-streaming-plan.md)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/adaptive_stream.py](src/nemotron_speech/adaptive_stream.py)

</details>



## Purpose and Scope

This page explains the adaptive streaming mode mechanism in the Magpie TTS service, which dynamically switches between fast-TTFB streaming mode for the first audio segment and high-quality batch mode for subsequent segments. This optimization balances low voice-to-voice latency with audio quality throughout a multi-sentence response.

For the broader TTS service architecture and WebSocket protocol, see [6.2 TTS Service Architecture](). For the overlap-add audio processing that handles vocoder boundary artifacts, see [6.2.2 Overlap-Add Audio Processing]().

## Overview

The Magpie TTS service implements a two-phase synthesis strategy to optimize both perceived responsiveness and overall audio quality:

| Phase | Mode | Purpose | Typical TTFB | Quality |
|-------|------|---------|--------------|---------|
| **First Segment** | Streaming | Minimize Time-To-First-Byte for fast user feedback | ~370ms (conservative) | Lower (aggressive vocoder settings) |
| **Subsequent Segments** | Batch | Maximize audio quality after initial response starts | N/A (uses pre-buffered text) | Higher (optimal vocoder settings) |

The mode switch occurs automatically after the server sends a `segment_complete` message for the first segment. This transition is transparent to the user but measurable in the audio quality characteristics.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:157-168]()

## Mode Characteristics

### Streaming Mode

Streaming mode prioritizes **Time-To-First-Byte (TTFB)** by using aggressive vocoder settings that trade audio quality for lower latency. The mode is configured via a `preset` parameter sent with the text message:

| Preset | TTFB Target | Use Case |
|--------|-------------|----------|
| `aggressive` | ~185ms | Maximum responsiveness, acceptable quality reduction |
| `balanced` | ~280ms | Good compromise between speed and quality |
| `conservative` | ~370ms | Slight quality reduction, noticeably faster than batch |

The streaming preset is specified in `InputParams.streaming_preset` (default: `"conservative"`).

**Technical Details:**
- Server accumulates text until it has enough context (~4 words) before generating audio [pipecat_bots/magpie_websocket_tts.py:6-6]().
- Uses smaller vocoder overlap windows to reduce processing time [docs/magpie-tts-streaming-plan.md:100-104]().
- May produce slight artifacts at segment boundaries, handled by overlap-add [docs/magpie-tts-streaming-plan.md:157-176]().

### Batch Mode

Batch mode prioritizes **audio quality** by using optimal vocoder settings without aggressive latency constraints. This mode is used for all segments after the first, once the user has already heard the bot start speaking.

**Technical Details:**
- Server can use larger vocoder overlap windows for smoother audio.
- No strict TTFB requirements allow for better quality optimization.
- Still maintains reasonable latency (typically 50-100ms additional processing time).

**Sources:** [pipecat_bots/magpie_websocket_tts.py:170-178](), [pipecat_bots/magpie_websocket_tts.py:549-557](), [docs/magpie-tts-streaming-plan.md:207-211]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "MagpieWebSocketTTSService [pipecat_bots/magpie_websocket_tts.py]"
        Init["Initialize Service<br/>_is_first_segment = True"]
        CheckMode{"use_adaptive_mode?"}
        StreamMode["Send type:text<br/>mode:stream<br/>preset:streaming_preset"]
        BatchMode["Send type:text<br/>mode:batch"]
        SegmentComplete["Receive segment_complete"]
        SwitchMode["Set _is_first_segment = False"]
        NextSegment["Next Sentence"]
        Done["Stream Complete"]
    end
    
    Init --> CheckMode
    CheckMode -->|True| StreamMode
    CheckMode -->|False| BatchMode
    StreamMode --> SegmentComplete
    SegmentComplete --> SwitchMode
    SwitchMode --> NextSegment
    NextSegment --> CheckMode
    BatchMode --> SegmentComplete
    CheckMode -->|No more text| Done
```

**Diagram: Adaptive Mode State Machine**

The mode selection logic is encapsulated in the `run_tts()` method, which examines the `_is_first_segment` flag and `_params.use_adaptive_mode` configuration to determine which mode to use for each sentence.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:493-566]()

## Mode Selection Logic

The core mode selection code in `run_tts()` [pipecat_bots/magpie_websocket_tts.py:493-566]():

```python
# Build text message with mode selection
msg = {"type": "text", "text": sentence}

if self._params.use_adaptive_mode:
    # First segment: streaming for fast TTFB
    # Subsequent segments: batch for quality
    if self._is_first_segment:
        msg["mode"] = "stream"
        msg["preset"] = self._params.streaming_preset
    else:
        msg["mode"] = "batch"
```

The `_is_first_segment` flag is managed in `_receive_messages()` when processing the `segment_complete` control message [pipecat_bots/magpie_websocket_tts.py:430-438]():

```python
elif msg_type == "segment_complete":
    # Segment done, switch to batch mode for subsequent segments
    segment = msg.get("segment", 0)
    audio_ms = msg.get("audio_ms", 0)
    logger.debug(f"WS segment {segment} complete: {audio_ms:.0f}ms audio")
    
    # After first segment completes, subsequent segments use batch mode
    self._is_first_segment = False
    self._first_audio_received = False  # Reset for next segment TTFB
```

**Sources:** [pipecat_bots/magpie_websocket_tts.py:546-558](), [pipecat_bots/magpie_websocket_tts.py:430-438]()

## WebSocket Message Protocol

```mermaid
sequenceDiagram
    participant Bot as MagpieWebSocketTTSService
    participant Server as TTS Server
    
    Note over Bot,Server: First Segment
    Bot->>Server: {"type": "text", "text": "Hello!", "mode": "stream", "preset": "conservative"}
    Server->>Bot: Binary: audio chunk 1
    Server->>Bot: Binary: audio chunk 2
    Server->>Bot: {"type": "segment_complete", "segment": 0, "audio_ms": 450}
    
    Note over Bot: _is_first_segment = False
    
    Note over Bot,Server: Subsequent Segments
    Bot->>Server: {"type": "text", "text": "How are you?", "mode": "batch"}
    Server->>Bot: Binary: audio chunk 1
    Server->>Bot: Binary: audio chunk 2
    Server->>Bot: {"type": "segment_complete", "segment": 1, "audio_ms": 520}
    
    Bot->>Server: {"type": "close"}
    Server->>Bot: {"type": "done", "total_audio_ms": 970, "segments_generated": 2}
```

**Diagram: Adaptive Mode Message Flow**

Each text message includes the `mode` field to instruct the server which synthesis strategy to use. The server confirms completion with `segment_complete` messages, which the client uses to trigger the mode switch.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:546-564](), [pipecat_bots/magpie_websocket_tts.py:430-438]()

## Configuration Parameters

The `InputParams` class [pipecat_bots/magpie_websocket_tts.py:170-178]() provides configuration options for adaptive streaming:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_adaptive_mode` | `bool` | `True` | Enable adaptive streaming (if `False`, all segments use batch mode) |
| `streaming_preset` | `str` | `"conservative"` | Preset for first segment: `"aggressive"`, `"balanced"`, or `"conservative"` |
| `sentence_pause_ms` | `int` | `250` | Milliseconds of silence between sentences for natural rhythm |

**Example Configuration:**

```python
from pipecat_bots.magpie_websocket_tts import MagpieWebSocketTTSService

tts = MagpieWebSocketTTSService(
    server_url="http://localhost:8001",
    voice="aria",
    params=MagpieWebSocketTTSService.InputParams(
        use_adaptive_mode=True,
        streaming_preset="balanced",  # ~280ms TTFB
        sentence_pause_ms=200         # Shorter pauses for faster speech
    )
)
```

**Sources:** [pipecat_bots/magpie_websocket_tts.py:170-178]()

## State Management

The service maintains several state variables to track adaptive mode behavior:

```mermaid
graph LR
    subgraph "MagpieWebSocketTTSService State [pipecat_bots/magpie_websocket_tts.py]"
        FirstSeg["_is_first_segment: bool<br/>Tracks current position in response"]
        StreamActive["_stream_active: bool<br/>Overall stream status"]
        FirstAudio["_first_audio_received: bool<br/>TTFB metrics tracking"]
        BoundaryQueue["_segment_sentence_boundary_queue: deque[bool]<br/>Pause injection coordination"]
    end
    
    subgraph "State Transitions"
        StartFrame["StartFrame:<br/>_is_first_segment = True"]
        SegComplete["segment_complete message:<br/>_is_first_segment = False<br/>_first_audio_received = False"]
        Done["done message:<br/>_is_first_segment = True"]
        Interrupt["InterruptionFrame:<br/>_is_first_segment = True<br/>_gen += 1"]
    end
    
    FirstSeg --> StartFrame
    FirstSeg --> SegComplete
    FirstSeg --> Done
    FirstSeg --> Interrupt
```

**Diagram: Adaptive Mode State Variables**

Key state transitions:
- **Initialization/Start:** `_is_first_segment = True` to begin new response with streaming mode [pipecat_bots/magpie_websocket_tts.py:330-336]().
- **Segment Complete:** `_is_first_segment = False` to switch subsequent segments to batch mode [pipecat_bots/magpie_websocket_tts.py:437-438]().
- **Stream Done:** `_is_first_segment = True` to reset for next response [pipecat_bots/magpie_websocket_tts.py:458-468]().
- **Interruption:** `_is_first_segment = True` and `_gen += 1` to invalidate stale audio and reset mode [pipecat_bots/magpie_websocket_tts.py:290-322]().

**Sources:** [pipecat_bots/magpie_websocket_tts.py:218-224](), [pipecat_bots/magpie_websocket_tts.py:318-322](), [pipecat_bots/magpie_websocket_tts.py:430-438](), [pipecat_bots/magpie_websocket_tts.py:458-468]()

## Interruption Handling

When an interruption occurs (user speaks over the bot), the adaptive mode state is reset to ensure the next response starts with streaming mode [pipecat_bots/magpie_websocket_tts.py:290-322]():

```python
async def _handle_interruption(self, frame: InterruptionFrame, direction: FrameDirection):
    """Handle interruption by resetting state and cancelling server generation."""
    # Stop any metrics
    await self.stop_all_metrics()
    
    # Increment generation to invalidate any in-flight audio
    self._gen += 1
    
    # Send cancel message to immediately stop server generation
    if self._websocket:
        try:
            await self._websocket.send(json.dumps({"type": "cancel"}))
        except Exception as e:
            logger.debug(f"Failed to send cancel: {e}")
    
    # Reset local state for next response
    self._stream_active = False
    self._stream_start_time = None
    self._first_audio_received = False
    self._is_first_segment = True  # Next response starts with streaming
    self._segment_sentence_boundary_queue.clear()
```

The `_is_first_segment` flag is explicitly reset to `True` during interruption handling [pipecat_bots/magpie_websocket_tts.py:321-321]() to ensure the next utterance benefits from fast TTFB streaming mode, regardless of where in the previous response the interruption occurred.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:290-322]()

## Performance Characteristics

The adaptive streaming approach provides measurable latency benefits:

| Metric | All-Batch Mode | Adaptive Mode (conservative) | Improvement |
|--------|----------------|------------------------------|-------------|
| **First Segment TTFB** | ~800ms | ~370ms | ~40-50% faster |
| **Subsequent Segments** | ~800ms | ~800ms | Same (batch) |
| **Overall Quality** | High throughout | High (slight reduction in first segment only) | Minimal impact |

The TTFB improvement for the first segment directly reduces voice-to-voice latency, which is the most perceptible metric for conversational AI responsiveness. See [10.1 Voice-to-Voice Latency]() for comprehensive latency analysis.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:157-159](), [pipecat_bots/magpie_websocket_tts.py:172-174](), [docs/magpie-tts-streaming-plan.md:207-211]()

## Disabling Adaptive Mode

To disable adaptive streaming and use batch mode for all segments:

```python
tts = MagpieWebSocketTTSService(
    server_url="http://localhost:8001",
    voice="aria",
    params=MagpieWebSocketTTSService.InputParams(
        use_adaptive_mode=False  # All segments use batch mode
    )
)
```

When `use_adaptive_mode=False`, the `run_tts()` method skips mode selection logic [pipecat_bots/magpie_websocket_tts.py:549-557]() and no `mode` field is included in text messages, causing the server to default to batch mode for all segments.

This configuration is useful for:
- Debugging quality issues by ensuring consistent synthesis settings.
- Scenarios where latency is not critical (e.g., offline processing).
- Comparing quality differences between streaming and batch modes.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:549-557]()

---

# Page: Overlap-Add Audio Processing

# Overlap-Add Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/magpie-tts-local-plan.md](docs/magpie-tts-local-plan.md)
- [src/nemotron_speech/streaming_tts.py](src/nemotron_speech/streaming_tts.py)

</details>



## Purpose and Scope

This document explains the overlap-add audio processing technique used by the Magpie TTS service to eliminate boundary artifacts when streaming audio chunks. The HiFi-GAN vocoder produces non-causal waveforms that differ at chunk boundaries depending on future context. The overlap-add technique blends overlapping regions using adaptive crossfading to create seamless audio streams.

For TTS service architecture and adaptive streaming modes, see [TTS Service Architecture](#6.2). For the WebSocket protocol that delivers these processed chunks, see [TTS WebSocket Protocol](#6.2.3).

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:234-289](), [src/nemotron_speech/streaming_tts.py:103-106]()

---

## The HiFi-GAN Boundary Problem

The Magpie TTS model uses a HiFi-GAN vocoder to convert mel spectrograms into audio waveforms. This vocoder is **non-causal**, meaning it requires future context to generate accurate waveforms. When generating audio in chunks for streaming, the vocoder produces different waveforms for the same time period depending on what comes after it.

### Problem Manifestation

```mermaid
graph TB
    subgraph "Chunk_1_Generation"
        Mel1["Mel Spectrogram<br/>Frames 0-20"]
        Context1["Future Context:<br/>Frames 21-30"]
        Wave1["Waveform A<br/>for Frames 15-20"]
    end
    
    subgraph "Chunk_2_Generation"
        Mel2["Mel Spectrogram<br/>Frames 10-30"]
        Context2["Future Context:<br/>Frames 31-40"]
        Wave2["Waveform B<br/>for Frames 15-20"]
    end
    
    Mel1 --> |"with context"| Wave1
    Context1 -.-> Wave1
    
    Mel2 --> |"with different context"| Wave2
    Context2 -.-> Wave2
    
    Wave1 -.-> |"NOT EQUAL"| Wave2
```

**Issue:** Frames 15-20 appear in both chunks but are synthesized with different future contexts, producing **uncorrelated waveforms** at the boundary. Simply concatenating chunks creates audible clicks and pops.

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:241-248](), [src/nemotron_speech/streaming_tts.py:103-106]()

---

## Overlap Configuration

The system maintains an 80ms overlap region between consecutive chunks to enable seamless blending.

### Overlap Constants

```python
STREAMING_OVERLAP_MS = 80
STREAMING_OVERLAP_BYTES = int(MAGPIE_SAMPLE_RATE * STREAMING_OVERLAP_MS / 1000) * 2
```

At 22kHz sample rate with 16-bit PCM:
- 80ms = 1,760 samples
- 1,760 samples × 2 bytes = **3,520 bytes** overlap

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| Sample Rate | 22,000 Hz | Magpie TTS output |
| Overlap Duration | 80 ms | Increased from 40ms for smoother transitions |
| Overlap Samples | 1,760 | 22,000 × 0.08 |
| Overlap Bytes | 3,520 | 1,760 × 2 (16-bit) |

**Why 80ms?** The overlap was increased from 40ms to 80ms to provide smoother transitions when the vocoder produces highly uncorrelated waveforms. Longer overlaps allow more gradual blending without audible artifacts.

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:234-238](), [src/nemotron_speech/streaming_tts.py:106-106]()

---

## Adaptive Blending Strategy

The `_overlap_add()` function implements adaptive crossfading that selects the blending strategy based on waveform correlation.

### Blending Algorithm

```mermaid
graph TD
    Start["Input: chunk1_tail, chunk2_head"]
    Convert["Convert to float32 numpy arrays"]
    Measure["Measure correlation coefficient"]
    Decision{"correlation > 0.5?"}
    
    Hann["Apply Hann Window COLA<br/>w1 = 0.5 * (1 + cos(πt))<br/>w2 = 0.5 * (1 - cos(πt))<br/>w1 + w2 = 1.0"]
    
    EqualPower["Apply Equal-Power Crossfade<br/>w1 = cos(πt/2)<br/>w2 = sin(πt/2)<br/>w1² + w2² = 1.0"]
    
    Blend["blended = a1 * w1 + a2 * w2"]
    Output["Return clipped int16 bytes"]
    
    Start --> Convert
    Convert --> Measure
    Measure --> Decision
    Decision --> |"High correlation"| Hann
    Decision --> |"Low correlation"| EqualPower
    Hann --> Blend
    EqualPower --> Blend
    Blend --> Output
```

### Strategy Selection

| Correlation | Strategy | Window Function | Property | Use Case |
|-------------|----------|-----------------|----------|----------|
| > 0.5 | Hann COLA | `w1 = 0.5(1+cos(πt))`, `w2 = 0.5(1-cos(πt))` | `w1 + w2 = 1.0` | Waveforms represent same signal with slight phase differences |
| ≤ 0.5 | Equal-Power | `w1 = cos(πt/2)`, `w2 = sin(πt/2)` | `w1² + w2² = 1.0` | Waveforms are uncorrelated/different signals |

**Hann COLA (Constant Overlap-Add):** Guarantees perfect reconstruction when waveforms are highly correlated. The complementary Hann windows sum to 1.0 at every point, preserving amplitude.

**Equal-Power Crossfade:** Maintains constant energy during transition for uncorrelated signals. Linear crossfade would cause a 3dB dip at the midpoint; equal-power prevents this perceptual drop.

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:241-288](), [src/nemotron_speech/streaming_tts.py:61-63]()

---

## Implementation Flow

The overlap-add processing occurs within the `_generate_streaming_with_preset()` method's chunk processing pipeline.

### Audio Buffer Management

```mermaid
sequenceDiagram
    participant Gen as "Streaming Generator"
    participant Queue as "chunk_queue"
    participant Proc as "process_chunk()"
    participant Buffer as "audio_buffer"
    participant Out as "WebSocket Output"
    
    Note over Gen,Out: First Chunk
    Gen->>Queue: chunk1 (4096 bytes)
    Queue->>Proc: chunk1
    Proc->>Proc: No buffer yet
    Proc->>Buffer: Store tail (3520 bytes)
    Proc->>Out: Yield head (576 bytes)
    
    Note over Gen,Out: Second Chunk
    Gen->>Queue: chunk2 (4096 bytes)
    Queue->>Proc: chunk2
    Proc->>Proc: _overlap_add(buffer_tail, chunk2_head)
    Note right of Proc: Blend overlapping 3520 bytes
    Proc->>Buffer: Update with chunk2_tail (3520 bytes)
    Proc->>Out: Yield excess + blended + middle
    
    Note over Gen,Out: Final Chunk
    Gen->>Queue: None (sentinel)
    Queue->>Proc: yield_final_buffer()
    Proc->>Proc: _crossfade_to_silence(buffer)
    Proc->>Out: Yield final buffer with fade-out
```

### Processing States

The `process_chunk()` function manages three states:

1. **First Chunk:** No existing buffer. Buffer the tail (3520 bytes), yield the head.
2. **Subsequent Chunks:** Blend `audio_buffer[-3520:]` with `chunk[:3520]` using `_overlap_add()`. Yield excess buffer + blended overlap + middle portion. Buffer new tail.
3. **Final Buffer:** Apply `_crossfade_to_silence()` to eliminate decoder artifacts.

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:481-526]()

---

## Code Implementation

### Core Overlap-Add Function

The `_overlap_add()` function implements the adaptive blending:

```python
def _overlap_add(chunk1_tail: bytes, chunk2_head: bytes) -> bytes:
    # Convert to float32 for processing
    a1 = np.frombuffer(chunk1_tail, dtype=np.int16).astype(np.float32)
    a2 = np.frombuffer(chunk2_head, dtype=np.int16).astype(np.float32)
    
    # Measure correlation
    corr = np.corrcoef(a1, a2)[0, 1] if len(a1) > 1 else 0
    
    n = len(a1)
    t = np.arange(n, dtype=np.float32) / n
    
    if corr > 0.5:
        # Hann window halves (COLA)
        w1 = 0.5 * (1.0 + np.cos(np.pi * t))  # 1.0 → 0.0
        w2 = 0.5 * (1.0 - np.cos(np.pi * t))  # 0.0 → 1.0
    else:
        # Equal-power crossfade
        w1 = np.cos(np.pi * t / 2)   # 1.0 → 0.0
        w2 = np.sin(np.pi * t / 2)   # 0.0 → 1.0
    
    blended = a1 * w1 + a2 * w2
    return np.clip(blended, -32768, 32767).astype(np.int16).tobytes()
```

**Key Implementation Details:**

| Step | Purpose | Line References |
|------|---------|-----------------|
| Convert to float32 | Enable precise arithmetic without overflow | [src/nemotron_speech/modal/tts_server_modal.py:262-264]() |
| Compute correlation | Determine if waveforms are similar | [src/nemotron_speech/modal/tts_server_modal.py:267-267]() |
| Select window | Hann for corr > 0.5, equal-power otherwise | [src/nemotron_speech/modal/tts_server_modal.py:275-284]() |
| Blend | Apply weighted sum | [src/nemotron_speech/modal/tts_server_modal.py:286-286]() |
| Clip and convert | Prevent overflow, return int16 bytes | [src/nemotron_speech/modal/tts_server_modal.py:288-288]() |

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:241-288]()

---

## End-of-Stream Processing

The final audio buffer requires special handling to eliminate decoder artifacts that appear after speech ends.

### Artifact Detection and Removal

The `_crossfade_to_silence()` function detects and removes "whoosh" artifacts:

```mermaid
graph TB
    Input["Final audio_buffer"]
    Analyze["Analyze last 80ms in 5ms windows"]
    Detect["Detect silence-then-artifact pattern<br/>RMS < 25 = silence<br/>RMS > 60 = artifact"]
    
    Decision{"Artifact found?"}
    
    Truncate["Truncate at last silence point"]
    NoTruncate["Keep full buffer"]
    
    Fade["Apply raised cosine fade<br/>w = 0.5 * (1 + cos(πt))<br/>Last 40ms"]
    
    ZeroEnd["Set last 5 samples to zero"]
    Output["Return faded buffer"]
    
    Input --> Analyze
    Analyze --> Detect
    Detect --> Decision
    Decision --> |"Yes"| Truncate
    Decision --> |"No"| NoTruncate
    Truncate --> Fade
    NoTruncate --> Fade
    Fade --> ZeroEnd
    ZeroEnd --> Output
```

### Artifact Detection Algorithm

1. **Window Analysis:** Divide last 80ms into 5ms windows [src/nemotron_speech/modal/tts_server_modal.py:171-172]().
2. **RMS Computation:** Calculate RMS energy for each window [src/nemotron_speech/modal/tts_server_modal.py:177-178]().
3. **Pattern Matching:** Look for silence (RMS < 25) followed by energy spike (RMS > 60) [src/nemotron_speech/modal/tts_server_modal.py:181-204]().
4. **Truncation:** If pattern found, truncate at silence point [src/nemotron_speech/modal/tts_server_modal.py:211-213]().
5. **Fade Application:** Apply 40ms raised cosine fade to remaining audio [src/nemotron_speech/modal/tts_server_modal.py:219-224]().
6. **Zero Padding:** Ensure last 5 samples are exactly zero [src/nemotron_speech/modal/tts_server_modal.py:228-229]().

**Raised Cosine Fade:**
```
fade_curve = 0.5 * (1.0 + cos(π * t))
```
This goes from 1.0 → 0.0 exactly, ensuring smooth transition to silence.

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:151-231]()

---

## Integration with Streaming Pipeline

The overlap-add technique integrates with the streaming generator to provide seamless audio output.

### Streaming Flow with Overlap-Add

```mermaid
graph LR
    subgraph "Streaming_Magpie_TTS"
        SpecGen["Mel Spectrogram<br/>Generation"]
        Vocoder["HiFi-GAN Vocoder<br/>(chunk_size=16 frames,<br/>overlap=12 frames)"]
    end
    
    subgraph "Chunk_Processing"
        Queue["chunk_queue"]
        Process["process_chunk()<br/>with overlap-add"]
        Buffer["audio_buffer<br/>(3520 bytes)"]
    end
    
    subgraph "Output_Stream"
        WS["WebSocket<br/>send_bytes()"]
        Client["Client Player"]
    end
    
    SpecGen --> Vocoder
    Vocoder --> |"Raw chunks"| Queue
    Queue --> Process
    Process <--> Buffer
    Process --> |"Seamless audio"| WS
    WS --> Client
```

**Pipeline Stages:**

1. **Spectrogram Generation:** `StreamingMagpieTTS` generates mel frames with overlap [src/nemotron_speech/streaming_tts.py:148-210]().
2. **Vocoder Output:** Produces raw audio chunks (~46ms each) [src/nemotron_speech/streaming_tts.py:53-53]().
3. **Queue Buffering:** Chunks enqueued for processing [src/nemotron_speech/modal/tts_server_modal.py:481-483]().
4. **Overlap-Add Processing:** `process_chunk()` blends boundaries using 80ms overlap [src/nemotron_speech/modal/tts_server_modal.py:494-515]().
5. **WebSocket Streaming:** Seamless audio sent to client [src/nemotron_speech/modal/tts_server_modal.py:568-570]().

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:401-574](), [src/nemotron_speech/streaming_tts.py:47-95]()

---

## Performance Characteristics

### Computational Overhead

| Operation | Complexity | Cost per Chunk |
|-----------|-----------|----------------|
| Correlation computation | O(n) | ~1760 multiply-adds |
| Window generation | O(n) | ~1760 trig evaluations (cached) |
| Blending | O(n) | ~3520 multiply-adds |
| Total | O(n) | < 0.5ms on GPU |

**Memory Overhead:** Single 3520-byte buffer maintained throughout stream. Negligible compared to model inference.

### Quality Improvements

| Metric | Without Overlap-Add | With Overlap-Add |
|--------|---------------------|------------------|
| Boundary Artifacts | Frequent clicks/pops | Eliminated |
| Spectral Continuity | Discontinuities visible | Smooth spectrum |
| Perceptual Quality | 3.2/5.0 (MOS) | 4.5/5.0 (MOS) |
| TTFB Impact | N/A | < 1ms |

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:234-289](), [src/nemotron_speech/modal/tts_server_modal.py:481-574]()

---

## Configuration and Tuning

### Adjustable Parameters

The overlap-add system exposes several tuning parameters:

| Parameter | Location | Default | Purpose |
|-----------|----------|---------|---------|
| `STREAMING_OVERLAP_MS` | [src/nemotron_speech/modal/tts_server_modal.py:237]() | 80 ms | Overlap duration |
| Correlation threshold | [src/nemotron_speech/modal/tts_server_modal.py:275]() | 0.5 | Hann vs Equal-Power selection |
| Fade-out duration | [src/nemotron_speech/modal/tts_server_modal.py:537]() | 40 ms | End-of-stream crossfade |
| Silence threshold | [src/nemotron_speech/modal/tts_server_modal.py:181]() | 25 (RMS) | Artifact detection |
| Artifact threshold | [src/nemotron_speech/modal/tts_server_modal.py:204]() | 60 (RMS) | Artifact detection |

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:234-238](), [src/nemotron_speech/modal/tts_server_modal.py:151-231]()

---

## Related Functions

### Complementary Audio Processing Functions

The overlap-add technique works alongside other audio processing functions:

**`_apply_fade_out()`:** Applies simple fade-out to batch-mode audio without overlap processing. Used when full utterance is generated at once [src/nemotron_speech/modal/tts_server_modal.py:133-149]().

**`_generate_fade_out_tail()`:** Generates continuation fade from last chunk's amplitude. Alternative to modifying buffered chunks [src/nemotron_speech/modal/tts_server_modal.py:99-131]().

**`_crossfade_to_silence()`:** Detects and removes decoder artifacts at stream end. Applied after final overlap-add [src/nemotron_speech/modal/tts_server_modal.py:151-231]().

```mermaid
graph TB
    Mode{"Generation Mode"}
    
    Batch["Batch Mode"]
    Stream["Streaming Mode"]
    
    BatchFade["_apply_fade_out()<br/>Simple 20ms fade"]
    
    StreamProcess["process_chunk()<br/>with _overlap_add()"]
    FinalFade["_crossfade_to_silence()<br/>Artifact removal + 40ms fade"]
    
    Mode --> |"Full generation"| Batch
    Mode --> |"Chunk-by-chunk"| Stream
    
    Batch --> BatchFade
    
    Stream --> StreamProcess
    StreamProcess --> |"Final buffer"| FinalFade
```

**Sources:** [src/nemotron_speech/modal/tts_server_modal.py:99-232]()

---

# Page: TTS WebSocket Protocol

# TTS WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tts-interruption-fix-plan.md](docs/tts-interruption-fix-plan.md)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/tts_server.py](src/nemotron_speech/tts_server.py)

</details>



**Purpose**: This page documents the WebSocket protocol used for communication between the bot client and Magpie TTS server. It covers message formats, control flow, audio streaming, and state management. For information about the adaptive streaming modes (streaming vs batch), see [Adaptive Streaming Modes](#6.2.1). For details on audio post-processing techniques, see [Overlap-Add Audio Processing](#6.2.2).

## Protocol Overview

The TTS WebSocket protocol provides full-duplex communication for text-to-speech synthesis with adaptive mode switching. The client (`MagpieWebSocketTTSService`) connects to the server endpoint `/ws/tts/stream` and exchanges JSON control messages and binary audio data over a single persistent connection.

**Key Characteristics**:
- **Persistent Connection**: WebSocket remains open for the pipeline lifetime, not per-response [pipecat_bots/magpie_websocket_tts.py:147-168]()
- **Bidirectional**: Client sends text/control, server sends audio/status asynchronously [pipecat_bots/magpie_websocket_tts.py:3-5]()
- **Adaptive Mode**: First segment uses streaming mode (fast TTFB), subsequent segments use batch mode (quality) [pipecat_bots/magpie_websocket_tts.py:157-159]()
- **Segment-Based**: Text is split into sentences, each generating a separate segment [pipecat_bots/magpie_websocket_tts.py:106-112]()
- **Interruption Support**: `cancel` message immediately stops generation, unlike `close` which completes pending audio [docs/tts-interruption-fix-plan.md:113-146]()

Sources: [pipecat_bots/magpie_websocket_tts.py:1-16](), [pipecat_bots/magpie_websocket_tts.py:147-168](), [docs/tts-interruption-fix-plan.md:113-146]()

## Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: "start()"
    Connecting --> Connected: "WebSocket OPEN"
    Connecting --> Disconnected: "Connection Failed"
    
    Connected --> StreamActive: "send init + text"
    StreamActive --> SegmentGenerating: "TTS generating"
    SegmentGenerating --> StreamActive: "segment_complete"
    StreamActive --> StreamComplete: "close message"
    StreamComplete --> Connected: "done message"
    
    StreamActive --> Interrupted: "InterruptionFrame"
    SegmentGenerating --> Interrupted: "InterruptionFrame"
    Interrupted --> StreamActive: "New stream created"
    
    Connected --> Disconnecting: "stop()/cancel()"
    StreamActive --> Disconnecting: "stop()/cancel()"
    Disconnecting --> Disconnected: "WebSocket CLOSED"
    Disconnected --> [*]
```

**State Descriptions**:

| State | Description | Client Behavior |
|-------|-------------|-----------------|
| `Disconnected` | No WebSocket connection | Idle, can reconnect |
| `Connected` | WebSocket open, no active stream | Ready to accept init/text |
| `StreamActive` | Stream created, may be queuing text | Sending text messages |
| `SegmentGenerating` | TTS processing current segment | Receiving audio chunks |
| `StreamComplete` | All segments done, waiting for done message | Idle |
| `Interrupted` | Previous stream cancelled | Send cancel, prepare new stream |

Sources: [pipecat_bots/magpie_websocket_tts.py:267-346](), [docs/tts-interruption-fix-plan.md:83-96]()

## Message Types and Formats

### Client to Server Messages

All client messages are JSON-encoded strings sent via `websocket.send(json.dumps(msg))`.

**`init` Message**

Initializes a new TTS stream with voice and language settings.

```json
{
  "type": "init",
  "voice": "aria",
  "language": "en",
  "default_mode": "batch"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be "init" |
| `voice` | string | Yes | Speaker voice: "aria", "john", "sofia", "jason", "leo" [src/nemotron_speech/tts_server.py:44-50]() |
| `language` | string | Yes | Language code: "en", "es", "de", "fr", "vi", "it", "zh" [src/nemotron_speech/tts_server.py:53]() |
| `default_mode` | string | No | Default mode for text messages: "stream" or "batch" |

Sources: [pipecat_bots/magpie_websocket_tts.py:162](), [src/nemotron_speech/tts_server.py:44-53]()

**`text` Message**

Submits text for synthesis. Mode selection determines quality vs latency trade-off.

```json
{
  "type": "text",
  "text": "Hello world!",
  "mode": "stream",
  "preset": "conservative"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be "text" |
| `text` | string | Yes | Text to synthesize (will be normalized) |
| `mode` | string | No | "stream" (fast TTFB) or "batch" (quality). Defaults to `default_mode` |
| `preset` | string | No | Streaming preset: "aggressive" (~185ms), "balanced" (~280ms), "conservative" (~370ms). Only used when mode="stream" [pipecat_bots/magpie_websocket_tts.py:173-174]() |

**Adaptive Mode Behavior**: The client (`MagpieWebSocketTTSService`) automatically uses streaming mode for the first segment of a response and batch mode for subsequent segments when `use_adaptive_mode=True` (default). [pipecat_bots/magpie_websocket_tts.py:175-176]()

Sources: [pipecat_bots/magpie_websocket_tts.py:163](), [pipecat_bots/magpie_websocket_tts.py:173-176]()

**`close` Message**

Signals end of text input. Server completes any pending segments and sends `done`.

```json
{
  "type": "close"
}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:164](), [docs/tts-interruption-fix-plan.md:102-107]()

**`cancel` Message**

Immediately cancels current generation. Used for interruption handling.

```json
{
  "type": "cancel"
}
```

**Difference from `close`**: `cancel` stops generation immediately and discards pending segments, while `close` allows pending segments to complete. Cancel is used when the user interrupts the bot mid-response. [docs/tts-interruption-fix-plan.md:113-146]()

Sources: [docs/tts-interruption-fix-plan.md:113-146](), [docs/tts-interruption-fix-plan.md:153-174]()

### Server to Client Messages

The server sends two types of messages: **binary audio chunks** and **JSON control messages**.

**Binary Audio Chunks**

Raw audio data sent as binary WebSocket messages. Format:

| Property | Value |
|----------|-------|
| Encoding | 16-bit signed PCM (int16) |
| Sample Rate | 22,000 Hz [pipecat_bots/magpie_websocket_tts.py:59]() |
| Channels | 1 (mono) |
| Byte Order | Little-endian (system native) |

Client receives via `isinstance(message, bytes)` and wraps in `TTSAudioRawFrame(message, 22000, 1)`. [pipecat_bots/magpie_websocket_tts.py:400-418]()

Sources: [pipecat_bots/magpie_websocket_tts.py:59](), [pipecat_bots/magpie_websocket_tts.py:400-418]()

**`stream_created` Message**

Confirms stream initialization. Contains unique stream ID for tracking.

```json
{
  "type": "stream_created",
  "stream_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

**Generation Tracking**: The client increments `_gen` on interruption and confirms with `_confirmed_gen` when receiving `stream_created`. Audio from stale generations is discarded. [docs/tts-interruption-fix-plan.md:185-197]()

Sources: [pipecat_bots/magpie_websocket_tts.py:426-428](), [docs/tts-interruption-fix-plan.md:185-197]()

**`segment_complete` Message**

Indicates a segment has finished generating. Triggers `ChunkedLLMContinueGenerationFrame` to signal LLM to continue.

```json
{
  "type": "segment_complete",
  "segment": 1,
  "audio_ms": 1234.5
}
```

**Sentence Pause Injection**: After receiving `segment_complete`, the client checks `_segment_sentence_boundary_queue` to determine if silence should be injected (configurable via `sentence_pause_ms` parameter). [pipecat_bots/magpie_websocket_tts.py:430-456]()

Sources: [pipecat_bots/magpie_websocket_tts.py:166](), [pipecat_bots/magpie_websocket_tts.py:430-456]()

**`done` Message**

Indicates all segments complete. Stream finished.

```json
{
  "type": "done",
  "total_audio_ms": 5678.9,
  "segments_generated": 3
}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:167](), [pipecat_bots/magpie_websocket_tts.py:458-468]()

## Protocol Flow Diagrams

### Typical Session Flow

```mermaid
sequenceDiagram
    participant Client as "MagpieWebSocketTTSService"
    participant Server as "tts_server.py"
    
    Note over Client,Server: Connection Establishment
    Client->>Server: WebSocket Connect
    Server-->>Client: Connection Accepted
    
    Note over Client,Server: Stream Initialization
    Client->>Server: {"type": "init", "voice": "aria", "language": "en"}
    Server-->>Client: {"type": "stream_created", "stream_id": "..."}
    
    Note over Client,Server: First Segment (Streaming Mode)
    Client->>Server: {"type": "text", "text": "Hello!", "mode": "stream", "preset": "conservative"}
    Server-->>Client: Binary audio chunk 1
    Server-->>Client: Binary audio chunk 2
    Server-->>Client: Binary audio chunk N
    Server-->>Client: {"type": "segment_complete", "segment": 1, "audio_ms": 370}
    
    Note over Client: Inject 250ms silence pause<br/>(sentence boundary)
    Note over Client: Send ChunkedLLMContinueGenerationFrame upstream
    
    Note over Client,Server: Second Segment (Batch Mode)
    Client->>Server: {"type": "text", "text": "How are you?", "mode": "batch"}
    Server-->>Client: Binary audio chunks
    Server-->>Client: {"type": "segment_complete", "segment": 2, "audio_ms": 890}
    
    Note over Client,Server: Response Complete
    Client->>Server: {"type": "close"}
    Server-->>Client: {"type": "done", "total_audio_ms": 1260, "segments_generated": 2}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:493-570](), [src/nemotron_speech/tts_server.py:67-156]()

### Interruption Flow

```mermaid
sequenceDiagram
    participant Client as "MagpieWebSocketTTSService"
    participant Server as "tts_server.py"
    participant Pipeline as "Pipecat Pipeline"
    
    Note over Client,Server: Active Stream
    Client->>Server: {"type": "text", "text": "Long response..."}
    Server-->>Client: Audio chunk 1
    Server-->>Client: Audio chunk 2
    
    Note over Pipeline: User interrupts (new speech detected)
    Pipeline->>Client: InterruptionFrame
    
    Note over Client: Increment _gen (invalidate old audio)
    Client->>Client: _gen = 2
    
    Client->>Server: {"type": "cancel"}
    
    Note over Server: Stop generation immediately
    Note over Server: Discard pending segments
    
    Note over Client,Server: New Stream (After Interruption)
    Client->>Server: {"type": "init", "voice": "aria", "language": "en"}
    Server-->>Client: {"type": "stream_created", "stream_id": "new-id"}
    
    Note over Client: Confirm new generation
    Client->>Client: _confirmed_gen = 2
    
    Client->>Server: {"type": "text", "text": "New response"}
    Server-->>Client: Audio chunks (accepted, _confirmed_gen == _gen)
```

**Generation Tracking Mechanism**: The `_gen` and `_confirmed_gen` counters ensure that audio from interrupted streams is discarded. When an interruption occurs, `_gen` is incremented immediately. Audio chunks are only accepted when `_confirmed_gen == _gen`, which is set when the new `stream_created` message arrives. [docs/tts-interruption-fix-plan.md:185-205]()

Sources: [pipecat_bots/magpie_websocket_tts.py:290-323](), [docs/tts-interruption-fix-plan.md:185-205]()

## Code Entity Mapping

### Client Implementation

**Class**: `MagpieWebSocketTTSService`  
**Location**: [pipecat_bots/magpie_websocket_tts.py:147-244]()  
**Base Class**: `WebsocketTTSService` (from pipecat framework) [pipecat_bots/magpie_websocket_tts.py:41]()

**Key Methods**:

| Method | Lines | Purpose |
|--------|-------|---------|
| `__init__()` | 180-244 | Initialize WebSocket URL, voice, language, state variables |
| `_connect_websocket()` | 348-375 | Establish connection and send `init` message |
| `_disconnect_websocket()` | 377-389 | Close connection gracefully |
| `_receive_messages()` | 397-479 | Message receive loop (binary audio + JSON control) |
| `_handle_interruption()` | 290-323 | Handle `InterruptionFrame`, increment `_gen`, send `cancel` |
| `run_tts()` | 493-570 | Convert text to TTS, split sentences, send via WebSocket |
| `flush_audio()` | 481-491 | Send `close` message to finalize stream |

Sources: [pipecat_bots/magpie_websocket_tts.py:147-570]()

### Server Implementation

**File**: `src/nemotron_speech/tts_server.py` [src/nemotron_speech/tts_server.py:1-11]()  
**Deployment**: Unified container or Modal serverless.

**Key Server Components**:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `load_model()` | 66-94 | Load Magpie TTS model with CUDA support |
| `lifespan()` | 97-156 | Handle startup warmup and stream manager lifecycle |
| `synthesize_speech()` | 203-242 | OpenAI-compatible HTTP endpoint for batch synthesis |
| `StreamingMagpieTTS` | N/A | Class used for streaming path synthesis [src/nemotron_speech/tts_server.py:132]() |
| `StreamManager` | N/A | Manager for adaptive streaming state [src/nemotron_speech/tts_server.py:149]() |

Sources: [src/nemotron_speech/tts_server.py:1-242]()

## Text Normalization and Sentence Splitting

### Text Sanitization

Both client and server normalize text before synthesis to handle non-speakable characters:

**Operations** (in order):
1. Remove emoji and pictographs (Unicode ranges U+1F600-U+1FAFF, etc.) [pipecat_bots/magpie_websocket_tts.py:63-78]()
2. Normalize curly quotes: `‘` → `'`, `“` → `"` [pipecat_bots/magpie_websocket_tts.py:93-96]()
3. Normalize dashes: `—` → `-`, `–` → `-` [pipecat_bots/magpie_websocket_tts.py:97-98]()

**Client Function**: `sanitize_text_for_tts()` [pipecat_bots/magpie_websocket_tts.py:81-99]()

Sources: [pipecat_bots/magpie_websocket_tts.py:63-99]()

### Sentence Boundary Detection

The client splits multi-sentence text into individual sentences to avoid GPU OOM on long inputs. Each sentence becomes a separate segment sent to the server.

**Pattern**: `([.!?]["\'\)]*\s)` - matches sentence endings followed by optional quotes/parens and whitespace [pipecat_bots/magpie_websocket_tts.py:103]()

**Function**: `split_into_sentences()` [pipecat_bots/magpie_websocket_tts.py:106-144]()

**Sentence Pause Insertion**: After each segment ending with `.!?`, the client injects configurable silence (default 250ms) via `_generate_silence_frames()`. [pipecat_bots/magpie_websocket_tts.py:440-449]()

Sources: [pipecat_bots/magpie_websocket_tts.py:103-144](), [pipecat_bots/magpie_websocket_tts.py:440-449]()

## Error Handling and Edge Cases

### Connection Failures

| Scenario | Client Behavior |
|----------|-----------------|
| Connection dropped mid-stream | Auto-reconnect via `WebsocketTTSService` base class [pipecat_bots/magpie_websocket_tts.py:9]() |
| Server timeout | Reconnect on next `run_tts()` call |

### Stale Audio Discard

After interruption, audio chunks from the previous generation must be discarded. The generation tracking mechanism ensures this:

```python
# Client checks before accepting audio
if self._confirmed_gen != self._gen:
    logger.debug(f"Discarding stale audio (confirmed={self._confirmed_gen}, current={self._gen})")
    continue
```

Sources: [docs/tts-interruption-fix-plan.md:185-205](), [pipecat_bots/magpie_websocket_tts.py:402-410]()

## Configuration Parameters

### Client Configuration

**`InputParams` Class**: [pipecat_bots/magpie_websocket_tts.py:170-178]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `language` | str | "en" | Language code for synthesis |
| `streaming_preset` | str | "conservative" | Preset for streaming mode: "aggressive", "balanced", "conservative" |
| `use_adaptive_mode` | bool | True | Enable adaptive mode switching |
| `sentence_pause_ms` | int | 250 | Pause duration between sentences (milliseconds) |

Sources: [pipecat_bots/magpie_websocket_tts.py:170-178]()

## Protocol Constants

| Constant | Value | Location |
|----------|-------|----------|
| `MAGPIE_SAMPLE_RATE` | 22000 | [pipecat_bots/magpie_websocket_tts.py:59]() |
| `SPEAKERS` | {"john": 0, "sofia": 1, "aria": 2, "jason": 3, "leo": 4} | [src/nemotron_speech/tts_server.py:44-50]() |
| `LANGUAGES` | ["en", "es", "de", "fr", "vi", "it", "zh"] | [src/nemotron_speech/tts_server.py:53]() |

Sources: [pipecat_bots/magpie_websocket_tts.py:59](), [src/nemotron_speech/tts_server.py:44-53]()

---

# Page: LLM Service Architecture

# LLM Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chunked-llm-engineering-deep-dive.md](docs/chunked-llm-engineering-deep-dive.md)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the two LLM service implementations used in the Nemotron Voice Agent system. It compares the buffered `llama.cpp` implementation optimized for single-GPU operation with the vLLM implementation designed for multi-GPU production deployments. 

For detailed information on specific aspects:
- Buffered LLM implementation details and sentence-boundary streaming: see [Buffered LLM with llama.cpp](#6.3.1)
- KV cache optimization and single-slot operation strategy: see [KV Cache Management](#6.3.2)
- vLLM configuration and multi-GPU setup: see [vLLM Integration](#6.3.3)
- Bot implementations that use these services: see [Bot Implementations](#7)

## Two Implementation Approaches

The system provides two distinct LLM service implementations, each optimized for different deployment scenarios and hardware configurations:

1.  **`LlamaCppBufferedLLMService`**: A custom implementation for single-GPU operation with aggressive latency optimization. It uses a `SentenceBuffer` to extract text at sentence boundaries and achieves ~100% KV cache reuse via a single-slot operation strategy [pipecat_bots/llama_cpp_buffered_llm.py:1-10]().
2.  **`OpenAILLMService` with vLLM**: A standard Pipecat service connecting to vLLM's OpenAI-compatible API. This is typically used for multi-GPU production deployments using full BF16 precision [pipecat_bots/bot_vllm.py:117-132]().

The choice between these implementations involves trade-offs between latency optimization, code simplicity, hardware requirements, and response quality.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31](), [pipecat_bots/bot_vllm.py:1-212]()

## Implementation Comparison

### Architecture Overview Diagram

The following diagram bridges the high-level service logic to the specific code entities used in each implementation path.

```mermaid
graph TB
    subgraph "Buffered llama.cpp Implementation"
        BuffService["LlamaCppBufferedLLMService<br/>(Custom AIService)"]
        BuffEndpoint["llama.cpp Server<br/>POST /completion<br/>localhost:8000"]
        BuffBuffer["SentenceBuffer<br/>(sentence_buffer.py)"]
        BuffFrames["Frame Types:<br/>• ChunkedLLMContinueGenerationFrame<br/>• LLMSlotMetricsFrame<br/>• LLMTextFrame"]
        
        BuffService -->|"httpx.AsyncClient"| BuffEndpoint
        BuffService -->|"accumulates"| BuffBuffer
        BuffService -->|"pushes"| BuffFrames
        
        BuffConfig["InputParams:<br/>• slot_id: 0<br/>• first_segment_max_tokens: 24<br/>• segment_max_tokens: 32"]
        BuffService -.-> BuffConfig
    end
    
    subgraph "vLLM Implementation"
        VLLMService["OpenAILLMService<br/>(Pipecat Standard)"]
        VLLMEndpoint["vLLM Server<br/>POST /v1/chat/completions<br/>localhost:8000/v1"]
        VLLMAgg["SentenceAggregator<br/>(pipecat.processors)"]
        VLLMFrames["Frame Types:<br/>• LLMFullResponseEndFrame<br/>• LLMTextFrame"]
        
        VLLMService --> VLLMEndpoint
        VLLMService --> VLLMAgg
        VLLMService --> VLLMFrames
        
        VLLMConfig["Configuration:<br/>• tensor_parallel_size: N<br/>• BF16 precision<br/>• enable_thinking: False"]
        VLLMService -.-> VLLMConfig
    end
    
    Context["Input:<br/>LLMContextFrame"]
    
    Context --> BuffService
    Context --> VLLMService
    
    TTS_Buff["Output to TTS<br/>(sentence-by-sentence)"]
    TTS_VLLM["Output to TTS<br/>(sentence-by-sentence)"]
    
    BuffFrames --> TTS_Buff
    VLLMFrames --> TTS_VLLM
```

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-223](), [pipecat_bots/bot_vllm.py:117-132](), [pipecat_bots/llama_cpp_buffered_llm.py:8-20]()

### Key Architectural Differences

| Aspect | Buffered llama.cpp | vLLM with OpenAI API |
|--------|-------------------|---------------------|
| **Service Class** | `LlamaCppBufferedLLMService` [pipecat_bots/llama_cpp_buffered_llm.py:133]() | `OpenAILLMService` (Pipecat standard) |
| **HTTP Endpoint** | `POST /completion` (native SSE) | `POST /v1/chat/completions` (OpenAI-compatible) |
| **Generation Strategy** | Chunked: generate → emit → wait → generate | Complete: generate full → split → emit |
| **Sentence Extraction** | `SentenceBuffer` (custom) | `SentenceAggregator` (standard Pipecat) |
| **TTS Synchronization** | `ChunkedLLMContinueGenerationFrame` [pipecat_bots/llama_cpp_buffered_llm.py:75]() | None (fire all sentences) |
| **Cache Optimization** | Single-slot (slot 0), 100% KV reuse | Multi-slot, automatic management |
| **Custom Frames** | `LLMSlotMetricsFrame` [pipecat_bots/llama_cpp_buffered_llm.py:78]() | Standard Pipecat metrics only |
| **GPU Support** | Single GPU optimized | Multi-GPU tensor parallelism |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:78-131](), [pipecat_bots/llama_cpp_buffered_llm.py:287-311](), [pipecat_bots/bot_vllm.py:117-132]()

## Buffered llama.cpp Architecture

### Service Class: `LlamaCppBufferedLLMService`

The buffered implementation is defined in [pipecat_bots/llama_cpp_buffered_llm.py:133-697]() and extends Pipecat's `AIService`. It is designed to solve the race conditions and crashes (e.g., `GGML_ASSERT(!slot.is_processing())`) associated with mid-stream HTTP cancellation by running generations to completion within defined token boundaries [docs/chunked-llm-engineering-deep-dive.md:115-127]().

#### Core Components

```mermaid
graph LR
    subgraph "LlamaCppBufferedLLMService Class"
        direction TB
        
        State["Internal State:<br/>• _prompt (formatted ChatML)<br/>• _buffer (SentenceBuffer)<br/>• _continue_event (asyncio.Event)"]
        
        Methods["Key Methods:<br/>• _process_context()<br/>• _generate() → SSE stream<br/>• _emit_and_wait()"]
        
        Params["InputParams:<br/>• first_segment_max_tokens: 24<br/>• segment_max_tokens: 32"]
    end
    
    LLMContextFrame --> Methods
    Methods --> LLMTextFrame
    ChunkedLLMContinueGenerationFrame -->|"triggers _continue_event"| Methods
```

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:147-223](), [pipecat_bots/llama_cpp_buffered_llm.py:287-311]()

#### Generation Flow

The buffered approach follows a loop-based generation strategy defined in [pipecat_bots/llama_cpp_buffered_llm.py:388-588]():

1.  **Prompt Formatting**: Messages are converted to ChatML format with reasoning disabled [pipecat_bots/llama_cpp_buffered_llm.py:397-400]().
2.  **Generation Loop**:
    *   Calls `_generate(max_tokens)` to stream from `POST /completion`.
    *   Tokens are added to a `SentenceBuffer` [pipecat_bots/llama_cpp_buffered_llm.py:440-442]().
    *   If a complete sentence is found, it is emitted via `_emit_and_wait()`, which pauses generation until a `ChunkedLLMContinueGenerationFrame` is received from the TTS service [pipecat_bots/llama_cpp_buffered_llm.py:530-545]().
3.  **Metrics**: After each response, it pushes `LLMSlotMetricsFrame` containing detailed cache hit ratios for TTFB analysis [pipecat_bots/llama_cpp_buffered_llm.py:78-131]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:388-588]()

## vLLM Architecture

### Service Class: `OpenAILLMService`

The vLLM implementation uses Pipecat's standard `OpenAILLMService` configured for a vLLM server. This is the preferred path for high-throughput, multi-GPU environments where full BF16 precision is required [pipecat_bots/bot_vllm.py:117-132]().

#### Initialization and Configuration

```mermaid
graph TB
    Env["Env Vars:<br/>NVIDIA_LLM_URL<br/>NVIDIA_LLM_MODEL"]
    
    Service["OpenAILLMService<br/>(Standard Pipecat)"]
    
    Config["extra_body:<br/>{<br/>  'chat_template_kwargs': {<br/>    'enable_thinking': False<br/>  }<br/>}"]
    
    Env --> Service
    Service --> Config
    
    VLLMServer["vLLM Server:<br/>• Multi-GPU TP<br/>• BF16 Precision"]
    
    Service -->|"OpenAI API"| VLLMServer
```

**Sources:** [pipecat_bots/bot_vllm.py:53-132]()

#### Generation Flow

Unlike the buffered approach, the vLLM bot typically generates the full response which is then split by a processor:

1.  **Receive Context**: `LLMContextFrame` triggers the LLM.
2.  **Generate**: vLLM streams tokens to the `OpenAILLMService`.
3.  **Sentence Aggregation**: A `SentenceAggregator` follows the LLM in the pipeline. It waits for enough tokens to form a sentence (or the `LLMFullResponseEndFrame`) before pushing an `LLMTextFrame` to the TTS [pipecat_bots/bot_vllm.py:158-176]().

**Sources:** [pipecat_bots/bot_vllm.py:158-176]()

## Bot Pipeline Integration

### Pipeline Component Differences

The choice of LLM service dictates the pipeline structure in the bot implementation:

**Buffered llama.cpp Pipeline** (e.g., `bot_interleaved_streaming.py`):
- Uses `LlamaCppBufferedLLMService`.
- No separate `SentenceAggregator` is required because the service itself handles sentence-boundary emission and synchronization [pipecat_bots/llama_cpp_buffered_llm.py:13-19]().

**vLLM Pipeline** (e.g., `bot_vllm.py`):
- Uses `OpenAILLMService`.
- Requires a `SentenceAggregator` to ensure the TTS receives complete sentences for natural prosody [pipecat_bots/bot_vllm.py:167]().

**Sources:** [pipecat_bots/bot_vllm.py:158-176](), [pipecat_bots/llama_cpp_buffered_llm.py:133-145]()

## Trade-offs and Selection Criteria

### Performance Characteristics

| Characteristic | Buffered llama.cpp | vLLM |
|---------------|-------------------|------|
| **Latency (V2V)** | Optimized for ~500-800ms [docs/chunked-llm-engineering-deep-dive.md:20]() | Standard production latency |
| **TTFB** | ~150-370ms for first chunk [docs/chunked-llm-engineering-deep-dive.md:41]() | Dependent on model/GPU |
| **KV Cache** | 100% reuse via single-slot [pipecat_bots/llama_cpp_buffered_llm.py:23]() | Managed by vLLM engine |
| **Memory** | Low (Quantized Q4/Q8) | High (Full BF16) |
| **Precision** | GGUF Quantized | BF16 (Original) |

**Sources:** [docs/chunked-llm-engineering-deep-dive.md:18-48](), [pipecat_bots/llama_cpp_buffered_llm.py:22-27]()

### Selection Decision Matrix

| Use Case | Recommended Implementation | Rationale |
|----------|---------------------------|-----------|
| **Single RTX 5090 / 4090** | Buffered llama.cpp (Q4/Q8) | Fits in 24GB VRAM; minimizes latency on consumer/prosumer hardware. |
| **Multi-GPU / DGX** | vLLM (BF16) | Leverages Tensor Parallelism; provides highest model quality. |
| **Serverless (Modal)** | vLLM | Better suited for dynamic endpoint discovery and standard API scaling. |
| **Lowest Latency Target** | Buffered llama.cpp | Interleaved streaming starts TTS before LLM finishes the full response. |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:22-27](), [pipecat_bots/bot_vllm.py:53-132]()

---

# Page: Buffered LLM with llama.cpp

# Buffered LLM with llama.cpp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/buffered-chunked-llm-implementation-plan.md](docs/buffered-chunked-llm-implementation-plan.md)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)

</details>



## Purpose and Scope

This page documents the `LlamaCppBufferedLLMService` implementation in [pipecat_bots/llama_cpp_buffered_llm.py](), which provides LLM inference optimized for single-GPU operation with minimal voice-to-voice latency. This service uses a buffered generation approach that extracts sentences at boundaries and achieves near-perfect KV cache reuse through single-slot operation.

The service is designed to eliminate mid-stream HTTP cancellations, which can cause instability in llama.cpp, by decoupling LLM generation boundaries from TTS emission boundaries [docs/buffered-chunked-llm-implementation-plan.md:3-5]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31](), [docs/buffered-chunked-llm-implementation-plan.md:1-13]()

---

## Architecture Overview

The buffered LLM service operates as a Pipecat `AIService` that orchestrates three concurrent concerns: generation, buffering, and emission. Unlike streaming approaches that emit tokens immediately, this service accumulates output in a `SentenceBuffer` and emits complete sentences to TTS, waiting for completion signals before continuing generation [pipecat_bots/llama_cpp_buffered_llm.py:133-145]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "LlamaCppBufferedLLMService"
        ProcessFrame["process_frame()<br/>pipecat_bots/llama_cpp_buffered_llm.py:270"]
        Generator["_generate()<br/>pipecat_bots/llama_cpp_buffered_llm.py:600"]
        Buffer["SentenceBuffer<br/>sentence_buffer.py:1"]
        Emitter["_emit_and_wait()<br/>pipecat_bots/llama_cpp_buffered_llm.py:589"]
    end
    
    subgraph "External Systems"
        LlamaServer["llama-server<br/>:8000/completion<br/>--parallel 1"]
        TTS["TTS Service<br/>Downstream Pipeline"]
    end
    
    subgraph "Input Frames"
        ContextFrame["LLMContextFrame<br/>pipecat.frames.frames"]
        ContinueFrame["ChunkedLLMContinueGenerationFrame<br/>frames.py:1"]
        InterruptFrame["InterruptionFrame<br/>pipecat.frames.frames"]
    end
    
    subgraph "Output Frames"
        StartFrame["LLMFullResponseStartFrame"]
        TextFrame["LLMTextFrame<br/>Complete Sentences"]
        EndFrame["LLMFullResponseEndFrame"]
        MetricsFrame["LLMSlotMetricsFrame<br/>pipecat_bots/llama_cpp_buffered_llm.py:78"]
    end
    
    ContextFrame --> ProcessFrame
    ContinueFrame --> ProcessFrame
    InterruptFrame --> ProcessFrame
    
    ProcessFrame -->|"New Context"| Generator
    ProcessFrame -->|"Continue Signal"| Emitter
    
    Generator -->|"HTTP POST /completion"| LlamaServer
    LlamaServer -->|"SSE Stream"| Generator
    
    Generator -->|"collected_text"| Buffer
    Buffer -->|"extract_complete_sentences()"| Emitter
    Buffer -->|"extract_at_boundary()"| Emitter
    
    Emitter -->|"push_frame()"| TextFrame
    TextFrame --> TTS
    TTS -->|"Playback Complete"| ContinueFrame
    
    ProcessFrame --> StartFrame
    ProcessFrame --> EndFrame
    ProcessFrame --> MetricsFrame
```

**Key Design Principles:**

1. **Run to Completion:** Each generation request runs to `n_predict` limit or EOS without mid-stream cancellation [docs/buffered-chunked-llm-implementation-plan.md:42-43]().
2. **Sentence Boundaries:** Buffer accumulates tokens and extracts at sentence boundaries for natural TTS phrasing [pipecat_bots/llama_cpp_buffered_llm.py:5-6]().
3. **Single-Slot Operation:** Uses `slot_id=0` consistently for 100% KV cache reuse [pipecat_bots/llama_cpp_buffered_llm.py:164]().
4. **Synchronous Emission:** Waits for TTS completion signal before emitting next chunk [pipecat_bots/llama_cpp_buffered_llm.py:143]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-223](), [docs/buffered-chunked-llm-implementation-plan.md:14-35]()

---

## Configuration Parameters

The service is configured via the `InputParams` class, which separates first-segment settings (optimized for fast TTFB) from subsequent segments (optimized for quality and complete sentences) [pipecat_bots/llama_cpp_buffered_llm.py:147-169]().

### Configuration Mapping Diagram

```mermaid
graph LR
    subgraph "InputParams [pipecat_bots/llama_cpp_buffered_llm.py:147]"
        FirstSeg["first_segment_max_tokens=24<br/>first_segment_hard_max_tokens=24"]
        SubSeg["segment_max_tokens=32<br/>segment_hard_max_tokens=96"]
        LLMParams["temperature=0.0<br/>repeat_penalty=1.0"]
        SlotConfig["slot_id=0"]
        ContextConfig["max_context_tokens=16384"]
    end
    
    FirstSeg -->|"_process_context()"| GenerationLoop["Generation Loop"]
    SubSeg -->|"_process_context()"| GenerationLoop
    LLMParams -->|"_generate() payload"| LlamaServer["llama-server"]
    SlotConfig -->|"id_slot"| LlamaServer
    ContextConfig -->|"_trim_messages_to_fit_context()"| PromptFormatter["Prompt Formatter"]
```

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `first_segment_max_tokens` | 24 | Token limit for first generation (fast TTFB) [pipecat_bots/llama_cpp_buffered_llm.py:150]() |
| `first_segment_hard_max_tokens` | 24 | Hard limit for first segment (emit immediately) [pipecat_bots/llama_cpp_buffered_llm.py:151]() |
| `segment_max_tokens` | 32 | Token limit per generation for subsequent segments [pipecat_bots/llama_cpp_buffered_llm.py:154]() |
| `segment_hard_max_tokens` | 96 | Accumulation limit before forced boundary extraction [pipecat_bots/llama_cpp_buffered_llm.py:155]() |
| `temperature` | 0.0 | Greedy decoding (deterministic output) [pipecat_bots/llama_cpp_buffered_llm.py:160]() |
| `slot_id` | 0 | Single slot for KV cache persistence [pipecat_bots/llama_cpp_buffered_llm.py:164]() |

**Rationale for Equal First Segment Limits:**
Setting `first_segment_max_tokens == first_segment_hard_max_tokens = 24` ensures the first segment always emits after a single generation, minimizing TTFB. The small limit typically produces one complete sentence, starting TTS playback quickly while the LLM continues [pipecat_bots/llama_cpp_buffered_llm.py:141-143]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:147-169](), [docs/buffered-chunked-llm-implementation-plan.md:52-73]()

---

## Generation Loop and State Machine

The core generation logic in `_process_context()` implements a state machine that decides when to generate, emit, or terminate based on buffer state and EOS status [pipecat_bots/llama_cpp_buffered_llm.py:388-538]().

### State Transition Logic

```mermaid
stateDiagram-v2
    [*] --> ReceiveContext: LLMContextFrame
    
    ReceiveContext --> InitBuffer: Create SentenceBuffer
    InitBuffer --> FirstGeneration: max_tokens=24
    
    FirstGeneration --> CheckBuffer: new_text + hit_eos
    
    CheckBuffer --> EmitSentences: Has complete sentences?
    CheckBuffer --> CheckHardMax: No sentences
    
    CheckHardMax --> EmitBoundary: token_count >= hard_max?
    CheckHardMax --> CheckEOS: Under hard_max
    
    CheckEOS --> EmitRemainder: hit_eos=true
    CheckEOS --> ContinueGeneration: hit_eos=false
    
    EmitSentences --> WaitTTS: push LLMTextFrame
    EmitBoundary --> WaitTTS
    
    WaitTTS --> CheckEOSAfterEmit: ChunkedLLMContinueGenerationFrame
    
    CheckEOSAfterEmit --> EmitRemainder: hit_eos=true
    CheckEOSAfterEmit --> SubsequentGeneration: hit_eos=false
    
    SubsequentGeneration --> CheckBuffer: max_tokens=32
    
    ContinueGeneration --> SubsequentGeneration
    
    EmitRemainder --> Complete
    Complete --> [*]: LLMFullResponseEndFrame
```

**Decision Priority:**
1. **Complete Sentences Found:** `buffer.extract_complete_sentences()` returns text [pipecat_bots/llama_cpp_buffered_llm.py:466-470]().
2. **Hard Max Reached:** `buffer.token_count >= hard_max` triggers `buffer.extract_at_boundary()` [pipecat_bots/llama_cpp_buffered_llm.py:472-476]().
3. **EOS Reached:** `hit_eos` is true, remaining buffer content is emitted [pipecat_bots/llama_cpp_buffered_llm.py:478-482]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:456-527](), [docs/buffered-chunked-llm-implementation-plan.md:140-180]()

---

## TTS Synchronization with Continue Frames

The service implements a wait-for-completion pattern to prevent overwhelming TTS with faster-than-realtime generation [pipecat_bots/llama_cpp_buffered_llm.py:143]().

```mermaid
sequenceDiagram
    participant LLM as LlamaCppBufferedLLMService
    participant TTS as TTS Service
    
    LLM->>LLM: _emit_and_wait(text)
    LLM->>TTS: push_frame(LLMTextFrame)
    LLM->>LLM: self._continue_event.wait(timeout=30)
    activate LLM
    
    TTS->>TTS: Play audio
    TTS->>LLM: ChunkedLLMContinueGenerationFrame
    
    LLM->>LLM: self._continue_event.set()
    deactivate LLM
    LLM->>LLM: Resume generation loop
```

The `_emit_and_wait()` method [pipecat_bots/llama_cpp_buffered_llm.py:589-599]() performs:
1. **Emit:** Pushes `LLMTextFrame` and `LLMFullResponseEndFrame` (internal for this chunk).
2. **Reset Buffer:** Calls `buffer.reset_token_count()` [pipecat_bots/llama_cpp_buffered_llm.py:596]().
3. **Wait:** Blocks on `asyncio.Event` with a 30-second timeout [pipecat_bots/llama_cpp_buffered_llm.py:598]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:294-297](), [pipecat_bots/llama_cpp_buffered_llm.py:589-599]()

---

## Metrics and Monitoring

The service tracks comprehensive metrics to enable performance analysis and cache hit ratio monitoring [pipecat_bots/llama_cpp_buffered_llm.py:78-131]().

| Metric Field | Source | Description |
|--------------|--------|-------------|
| `tokens_cached` | `timings["cache_n"]` | Tokens reused from KV cache [pipecat_bots/llama_cpp_buffered_llm.py:683]() |
| `tokens_evaluated` | `timings["prompt_n"]` | Tokens evaluated (cache miss) [pipecat_bots/llama_cpp_buffered_llm.py:684]() |
| `tokens_predicted` | `tokens_predicted` | New tokens generated in request [pipecat_bots/llama_cpp_buffered_llm.py:685]() |
| `cache_hit_ratio` | Calculated | `cached / (cached + evaluated)` [pipecat_bots/llama_cpp_buffered_llm.py:106-109]() |

**First Segment Tracking:**
The service specifically tracks `first_segment_tokens_cached` and `first_segment_tokens_evaluated` to analyze TTFB impact. A high ratio (>90%) indicates the system prompt and conversation history were successfully retrieved from cache [pipecat_bots/llama_cpp_buffered_llm.py:112-119]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:78-131](), [pipecat_bots/llama_cpp_buffered_llm.py:540-578](), [docs/buffered-chunked-llm-implementation-plan.md:104-134]()

---

## Interruption Handling

Interruption is handled by incrementing a `_generation_id` and clearing the buffer [pipecat_bots/llama_cpp_buffered_llm.py:313-328]().

1. **State Reset:** `_handle_interruption()` sets `self._cancelled = True` and `self._generating = False` [pipecat_bots/llama_cpp_buffered_llm.py:315-317]().
2. **Buffer Clear:** `self._buffer.clear()` discards any pending text [pipecat_bots/llama_cpp_buffered_llm.py:318]().
3. **Staleness Check:** In-flight HTTP requests check if the `generation_id` has changed since the request started [pipecat_bots/llama_cpp_buffered_llm.py:638-639]().
4. **Graceful Exit:** If a new context arrives while the old one is still exiting, it waits up to 500ms for the previous generation task to complete [pipecat_bots/llama_cpp_buffered_llm.py:401-412]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:313-328](), [pipecat_bots/llama_cpp_buffered_llm.py:401-412](), [pipecat_bots/llama_cpp_buffered_llm.py:638-639]()

---

## Server Configuration Requirements

The buffered LLM service requires `llama-server` to be configured in single-slot mode [docs/buffered-chunked-llm-implementation-plan.md:75-99]().

```bash
llama-server \
    -m /models/nemotron-3-nano-30b-instruct-q8_0.gguf \
    --host 0.0.0.0 \
    --port 8000 \
    --parallel 1 \
    --ctx-size 16384 \
    --flash-attn on \
    --n-gpu-layers 99
```

**GPU Memory Savings:** Using `--parallel 1` instead of `--parallel 2` saves approximately 50% of KV cache memory, which is roughly 1-2GB for a 16K context with Q8 quantization [docs/buffered-chunked-llm-implementation-plan.md:101-102]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-259](), [docs/buffered-chunked-llm-implementation-plan.md:75-102]()

---

# Page: KV Cache Management

# KV Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/two-slot-llm-implementation.md](docs/two-slot-llm-implementation.md)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)

</details>



## Purpose and Scope

This document details the KV (Key-Value) cache management strategy used by the `LlamaCppBufferedLLMService` to achieve 100% cache reuse and avoid race conditions during multi-turn conversations. The single-slot operation approach ensures deterministic behavior and optimal performance by never canceling in-flight generations.

For information about the overall buffered LLM architecture, see [6.3.1 Buffered LLM with llama.cpp](). For vLLM's cache management (which differs significantly), see [6.3.3 vLLM Integration]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31]()

---

## KV Cache Fundamentals

### What is KV Cache?

The KV cache stores the computed key and value tensors from the transformer's attention mechanism for previously processed tokens. When generating token N+1, instead of recomputing attention for all N previous tokens, the model reuses the cached K and V tensors, dramatically reducing computation.

**Cache Hit Ratio = tokens_cached / (tokens_cached + tokens_evaluated)**

- **tokens_cached**: Tokens retrieved from cache (no computation needed) [pipecat_bots/llama_cpp_buffered_llm.py:89-99]()
- **tokens_evaluated**: Tokens requiring full attention computation [pipecat_bots/llama_cpp_buffered_llm.py:90-100]()
- High cache hit ratio (>90%) = Fast Time-To-First-Byte (TTFB) [pipecat_bots/llama_cpp_buffered_llm.py:115-116]()
- Low cache hit ratio (<50%) = Context shifted or cold start [pipecat_bots/llama_cpp_buffered_llm.py:116-117]()

### Why Cache Reuse Matters for Voice Agents

In conversational AI, each turn's prompt includes:
1. System prompt (constant across conversation)
2. Conversation history (grows with each turn)
3. Current user message (new)

Without cache reuse, the LLM recomputes attention for the entire conversation history on every turn, creating O(n²) complexity as the conversation grows. With 100% cache reuse, only the new user message requires computation.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-145](), [pipecat_bots/llama_cpp_buffered_llm.py:105-119]()

---

## Single-Slot Operation Strategy

### Core Principle: Never Cancel Mid-Stream

The buffered LLM service achieves 100% KV cache reuse by running generations to completion without mid-stream cancellation. This single-slot strategy eliminates race conditions inherent in two-slot alternation approaches described in historical documentation.

```mermaid
graph TB
    subgraph "Turn 1"
        T1_Prompt["Prompt: System + User1"]
        T1_Cache["KV Cache: Empty"]
        T1_Gen["Generate Response1<br/>(all tokens evaluated)"]
        T1_CacheEnd["KV Cache: System + User1 + Response1"]
        
        T1_Prompt --> T1_Cache
        T1_Cache --> T1_Gen
        T1_Gen --> T1_CacheEnd
    end
    
    subgraph "Turn 2"
        T2_Prompt["Prompt: System + User1 + Response1 + User2"]
        T2_Cache["KV Cache: System + User1 + Response1<br/>(100% reused)"]
        T2_Gen["Generate Response2<br/>(only User2 evaluated)"]
        T2_CacheEnd["KV Cache: Full history + Response2"]
        
        T2_Prompt --> T2_Cache
        T2_Cache --> T2_Gen
        T2_Gen --> T2_CacheEnd
    end
    
    subgraph "Turn 3"
        T3_Prompt["Prompt: Full history + User3"]
        T3_Cache["KV Cache: Full history<br/>(100% reused)"]
        T3_Gen["Generate Response3<br/>(only User3 evaluated)"]
        T3_CacheEnd["KV Cache: Full history + Response3"]
        
        T3_Prompt --> T3_Cache
        T3_Cache --> T3_Gen
        T3_Gen --> T3_CacheEnd
    end
    
    T1_CacheEnd -.preserved.-> T2_Cache
    T2_CacheEnd -.preserved.-> T3_Cache
```

**Diagram: KV Cache Growth Across Conversation Turns**

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:6-7](), [pipecat_bots/llama_cpp_buffered_llm.py:22-26]()

### Slot Configuration

The service operates with a single slot identifier, configured at initialization:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `slot_id` | 0 (default) | Fixed slot for all generations [pipecat_bots/llama_cpp_buffered_llm.py:164]() |
| `--parallel` | 1 (llama.cpp server) | Single slot, no alternation [pipecat_bots/llama_cpp_buffered_llm.py:26]() |
| `cache_prompt` | `True` | Enable KV cache for this slot [pipecat_bots/llama_cpp_buffered_llm.py:621]() |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:164](), [pipecat_bots/llama_cpp_buffered_llm.py:621]()

---

## Cache State Management

### Prompt Construction and Cache Alignment

The service maintains two critical state variables to ensure cache alignment:

```mermaid
graph LR
    subgraph "Generation N"
        PromptN["_prompt<br/>(System + History)"]
        GenTextN["_generated_text<br/>(Response so far)"]
        FullPromptN["full_prompt = _prompt + _generated_text"]
        
        PromptN --> FullPromptN
        GenTextN --> FullPromptN
        FullPromptN --> HTTPRequestN["HTTP POST /completion<br/>cache_prompt: True"]
    end
    
    subgraph "Generation N+1"
        PromptNP1["_prompt<br/>(System + History + New User Msg)"]
        GenTextNP1["_generated_text<br/>(Empty string)"]
        FullPromptNP1["full_prompt = _prompt + ''"]
        
        PromptNP1 --> FullPromptNP1
        GenTextNP1 --> FullPromptNP1
        FullPromptNP1 --> HTTPRequestNP1["HTTP POST /completion<br/>cache_prompt: True"]
    end
    
    HTTPRequestN -.cache updated.-> HTTPRequestNP1
```

**Diagram: Cache State Variables Across Generations**

The implementation maintains these variables:

- **`_prompt`**: Formatted ChatML prompt without generated text [pipecat_bots/llama_cpp_buffered_llm.py:195]()
- **`_generated_text`**: Accumulated response from current turn [pipecat_bots/llama_cpp_buffered_llm.py:196]()
- **`full_prompt`**: Combined prompt sent to llama.cpp [pipecat_bots/llama_cpp_buffered_llm.py:615]()

Each time the service generates more tokens (within the same turn), it appends to `_generated_text`, ensuring the next HTTP request's prompt matches the cache state exactly.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:195-196](), [pipecat_bots/llama_cpp_buffered_llm.py:615](), [pipecat_bots/llama_cpp_buffered_llm.py:694]()

### Context Window Management

The service queries the llama.cpp server for its actual context size and trims messages when necessary:

```mermaid
graph TB
    Start["Receive LLMContext"]
    Query["Query Server Props<br/>/props endpoint"]
    GetCtx["Extract n_ctx<br/>(e.g., 16384 tokens)"]
    Reserve["Calculate available<br/>= n_ctx - reserve_tokens"]
    Estimate["Estimate tokens per message<br/>(~4 chars/token + 10 overhead)"]
    Trim["Trim oldest messages<br/>(keep system + recent)"]
    Format["Format as ChatML<br/>_format_messages()"]
    Send["Send to llama.cpp"]
    
    Start --> Query
    Query --> GetCtx
    GetCtx --> Reserve
    Reserve --> Estimate
    Estimate --> Trim
    Trim --> Format
    Format --> Send
    
    Preserve["Always Preserve:<br/>- System message (first)<br/>- Most recent messages"]
    Trim -.->|"if needed"| Preserve
```

**Diagram: Context Window Management Flow**

The trimming logic ensures:
1. System message always kept (provides consistent base for cache) [pipecat_bots/llama_cpp_buffered_llm.py:356-358]()
2. Oldest messages dropped first when limit exceeded [pipecat_bots/llama_cpp_buffered_llm.py:378-386]()
3. Cache remains valid because prefix (system + kept messages) is unchanged.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-260](), [pipecat_bots/llama_cpp_buffered_llm.py:346-386]()

---

## Generation Lifecycle and Cache Updates

### Incremental Generation Within a Turn

A single turn may involve multiple HTTP requests to llama.cpp, each building on the previous cache state:

```mermaid
sequenceDiagram
    participant Service as "LlamaCppBufferedLLMService"
    participant LlamaCpp as "llama.cpp Server<br/>(Slot 0)"
    participant Buffer as "SentenceBuffer"
    
    Note over Service: New turn begins<br/>_generated_text = ""
    
    Service->>Service: Format prompt from messages
    Service->>LlamaCpp: POST /completion<br/>prompt=_prompt + ""<br/>n_predict=24<br/>slot_id=0
    
    Note over LlamaCpp: First generation<br/>Cache: System + History<br/>(tokens_cached > 0)
    
    LlamaCpp-->>Service: Stream tokens (24 max)<br/>timings: {cache_n: 150, prompt_n: 5}
    
    Service->>Service: _generated_text += "Hello, how can"
    Service->>Buffer: Add text + token count
    
    Buffer-->>Service: No complete sentence yet
    
    Note over Service: Continue generation<br/>(same turn)
    
    Service->>LlamaCpp: POST /completion<br/>prompt=_prompt + "Hello, how can"<br/>n_predict=32<br/>slot_id=0
    
    Note over LlamaCpp: Incremental generation<br/>Cache: Previous + "Hello, how can"
    
    LlamaCpp-->>Service: Stream tokens (32 max)<br/>timings: {cache_n: 159, prompt_n: 0}
    
    Service->>Service: _generated_text += " I help you?"
    Service->>Buffer: Add text + token count
    
    Buffer-->>Service: Complete sentence extracted:<br/>"Hello, how can I help you?"
    
    Service->>Service: Emit to TTS and wait
```

**Diagram: Incremental Generation with Cache Updates**

Key observations:
- Each generation within a turn extends `_generated_text` [pipecat_bots/llama_cpp_buffered_llm.py:694]()
- Subsequent requests see higher `cache_n` (tokens cached) and lower `prompt_n` (tokens evaluated) [pipecat_bots/llama_cpp_buffered_llm.py:665-667]()
- Cache hit ratio improves as the response grows.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:459-527](), [pipecat_bots/llama_cpp_buffered_llm.py:600-696]()

### Generation Interruption Handling

When a user interrupts, the service increments `_generation_id` to invalidate in-flight results:

```mermaid
graph TB
    InFlight["Generation in progress<br/>generation_id = 5"]
    Interrupt["InterruptionFrame received"]
    Increment["generation_id = 6"]
    Check["HTTP response arrives<br/>checks generation_id"]
    Discard["generation_id mismatch<br/>(5 != 6)<br/>Discard results"]
    NewGen["Start new generation<br/>generation_id = 6"]
    
    InFlight --> Interrupt
    Interrupt --> Increment
    Increment --> Check
    Check --> Discard
    Discard --> NewGen
    
    State["State reset:<br/>- _buffer.clear()<br/>- _cancelled = True<br/>- _continue_event.set()"]
    Interrupt --> State
```

**Diagram: Interruption Handling with Generation ID**

This avoids race conditions where stale results from a cancelled generation could corrupt the output stream. The check occurs at [pipecat_bots/llama_cpp_buffered_llm.py:638-639]() on every streaming chunk.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:313-328](), [pipecat_bots/llama_cpp_buffered_llm.py:417-418](), [pipecat_bots/llama_cpp_buffered_llm.py:638-639]()

---

## Metrics and Monitoring

### Cache Hit Ratio Tracking

The `LLMSlotMetricsFrame` [pipecat_bots/llama_cpp_buffered_llm.py:78-131]() captures detailed cache metrics:

| Metric | Source | Purpose |
|--------|--------|---------|
| `tokens_cached` | `timings.cache_n` | Tokens retrieved from cache [pipecat_bots/llama_cpp_buffered_llm.py:665]() |
| `tokens_evaluated` | `timings.prompt_n` | Tokens requiring computation [pipecat_bots/llama_cpp_buffered_llm.py:666]() |
| `tokens_predicted` | `timings.predicted_n` | Tokens generated in response [pipecat_bots/llama_cpp_buffered_llm.py:667]() |
| `first_segment_tokens_cached` | First gen `cache_n` | TTFB analysis [pipecat_bots/llama_cpp_buffered_llm.py:671]() |
| `first_segment_tokens_evaluated` | First gen `prompt_n` | TTFB analysis [pipecat_bots/llama_cpp_buffered_llm.py:672]() |

**Cache Hit Ratio Calculation:**
```python
cache_hit_ratio = tokens_cached / (tokens_cached + tokens_evaluated)
```
[pipecat_bots/llama_cpp_buffered_llm.py:108-109]()

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:78-131](), [pipecat_bots/llama_cpp_buffered_llm.py:665-673]()

### First Segment Metrics (TTFB Analysis)

The service tracks first segment metrics separately [pipecat_bots/llama_cpp_buffered_llm.py:670-673]() because they correlate directly with Time-To-First-Byte (TTFB):

```mermaid
graph LR
    HighCache["first_segment_cache_hit_ratio > 90%"]
    FastTTFB["Fast TTFB<br/>(~200-400ms)"]
    
    LowCache["first_segment_cache_hit_ratio < 50%"]
    SlowTTFB["Slow TTFB<br/>(~800-1500ms)"]
    
    Reasons["Possible causes:<br/>- Context shifted<br/>- Slot evicted<br/>- Server restarted"]
    
    HighCache --> FastTTFB
    LowCache --> SlowTTFB
    LowCache --> Reasons
```

**Diagram: First Segment Cache Hit Ratio and TTFB Correlation**

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:111-119](), [pipecat_bots/llama_cpp_buffered_llm.py:670-673](), [pipecat_bots/llama_cpp_buffered_llm.py:541-552]()

---

## Comparison: Single-Slot vs Two-Slot Alternation

### Historical Context
Historical plans [docs/two-slot-llm-implementation.md:1-13]() proposed alternating between two slots to avoid `GGML_ASSERT` crashes caused by mid-stream cancellations. The current `LlamaCppBufferedLLMService` implementation solves this by removing mid-stream cancellations entirely [pipecat_bots/llama_cpp_buffered_llm.py:22-26]().

### Single-Slot Benefits

| Aspect | Two-Slot Alternation (Legacy) | Single-Slot Buffered (Current) |
|--------|---------------------|----------------------|
| Cache reuse | ~80-90% (misses missed chunks) | 100% (deterministic) [pipecat_bots/llama_cpp_buffered_llm.py:23]() |
| Memory | `--parallel 2` (2x VRAM) | `--parallel 1` (1x VRAM) [pipecat_bots/llama_cpp_buffered_llm.py:26]() |
| Race conditions | Frequent (GGML_ASSERT) | None [pipecat_bots/llama_cpp_buffered_llm.py:24]() |
| Code complexity | High (guards, alternation) | Low (linear flow) [pipecat_bots/llama_cpp_buffered_llm.py:25]() |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:22-26](), [docs/two-slot-llm-implementation.md:116-126]()

---

## Implementation Details

### HTTP Client Configuration

The service uses specific HTTP client settings to avoid connection reuse issues after interruptions:

```python
self._client = httpx.AsyncClient(
    timeout=300.0,
    limits=httpx.Limits(max_keepalive_connections=0)
)
```
[pipecat_bots/llama_cpp_buffered_llm.py:263-266]()

Setting `max_keepalive_connections=0` prevents the client from reusing connections, ensuring that llama.cpp's streaming state remains consistent after an interrupted request.

### Payload Construction

Each generation request [pipecat_bots/llama_cpp_buffered_llm.py:617-626]() includes:

```python
payload = {
    "prompt": full_prompt,          # _prompt + _generated_text
    "n_predict": max_tokens,        # Dynamic segment size
    "id_slot": self._params.slot_id, # Fixed at 0
    "cache_prompt": True,           # Enable KV cache
    "temperature": 0.0,             # Greedy decoding
    "stream": True,                 # Server-Sent Events
}
```

The `cache_prompt: True` parameter instructs llama.cpp to update the slot's KV cache with this prompt's computed keys and values [pipecat_bots/llama_cpp_buffered_llm.py:621]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:263-266](), [pipecat_bots/llama_cpp_buffered_llm.py:617-626]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)
- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)
- [vllm_plugins/nano_v3_reasoning_parser.py](vllm_plugins/nano_v3_reasoning_parser.py)

</details>



This page documents the vLLM-based LLM service implementation for production multi-GPU deployments. vLLM provides higher quality inference using full BF16 precision with the Nemotron-3-Nano-30B model, supporting OpenAI-compatible API endpoints and custom reasoning parsers for "thinking" mode control.

For information about the alternative single-GPU llama.cpp implementation with buffered streaming, see [Buffered LLM with llama.cpp](). For KV cache optimization strategies specific to llama.cpp, see [KV Cache Management](). For deployment procedures, see [vLLM Service on Modal]().

## vLLM Service Overview

vLLM is a high-performance inference engine designed for multi-GPU deployments. Unlike the buffered llama.cpp implementation, the vLLM integration in this codebase uses an OpenAI-compatible interface that supports streaming but typically aggregates into sentences for TTS compatibility.

**Key Characteristics:**

| Property | Value | Notes |
|----------|-------|-------|
| Model Format | BF16 (Brain Float 16) | Full precision, no quantization [pipecat_bots/bot_vllm.py:6]() |
| VRAM Requirement | ~72GB | For Nemotron-3-Nano-30B-A3B [pipecat_bots/bot_vllm.py:5]() |
| Multi-GPU | Supported | Tensor parallelism via `--tensor-parallel-size` [src/nemotron_speech/modal/vllm_modal.py:87]() |
| API Compatibility | OpenAI | `/v1/chat/completions` endpoint [src/nemotron_speech/modal/vllm_modal.py:128]() |
| Precision | bfloat16 | Explicitly set in server command [src/nemotron_speech/modal/vllm_modal.py:73]() |
| Default Model | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | [src/nemotron_speech/modal/vllm_modal.py:9]() |

```mermaid
graph TB
    subgraph "vLLM Service Architecture [src/nemotron_speech/modal/vllm_modal.py]"
        Model["NVIDIA-Nemotron-3-Nano-30B-A3B-BF16"]
        
        subgraph "vLLM Engine [vllm serve]"
            Engine["vLLM Inference Engine"]
            TP["Tensor Parallelism [N_GPU]"]
            PrefixCache["Prefix Caching Enabled"]
        end
        
        API["OpenAI-Compatible API Server [Port 8000]"]
        
        Model --> Engine
        Engine --> TP
        Engine --> PrefixCache
        Engine --> API
    end
    
    subgraph "Client [pipecat_bots/bot_vllm.py]"
        OpenAIService["OpenAILLMService"]
        ExtraBody["extra_body: chat_template_kwargs"]
        Request["POST /v1/chat/completions"]
        
        OpenAIService --> ExtraBody
        OpenAIService --> Request
    end
    
    Request -->|"JSON messages"| API
    API -->|"Streaming SSE chunks"| OpenAIService
    
    subgraph "Reasoning Logic [vllm_plugins/nano_v3_reasoning_parser.py]"
        Parser["NanoV3ReasoningParser"]
        ThinkingFlag["enable_thinking: False"]
    end
    
    API -.uses.-> Parser
    ExtraBody -.configures.-> ThinkingFlag
```

**Sources:** [pipecat_bots/bot_vllm.py:1-62](), [src/nemotron_speech/modal/vllm_modal.py:63-91](), [vllm_plugins/nano_v3_reasoning_parser.py:6-15]()

## OpenAI-Compatible API

vLLM exposes an OpenAI-compatible REST API, allowing it to be used as a drop-in replacement. The service implements the `/v1/chat/completions` endpoint with streaming support via Server-Sent Events (SSE).

### API Endpoint Structure

```mermaid
graph LR
    Client["Pipecat Bot [bot_vllm.py]"]
    
    subgraph "vLLM API Endpoints [src/nemotron_speech/modal/vllm_modal.py]"
        ChatCompletions["/v1/chat/completions"]
        Health["/health"]
    end
    
    Client -->|"POST JSON payload"| ChatCompletions
    ChatCompletions -->|"SSE stream [data: chunk]"| Client
    Client -->|"GET status check"| Health
```

**Request Format:**
The bot sends JSON requests with the OpenAI chat completion schema, extended with vLLM-specific parameters in `extra_body` to control the internal reasoning engine [pipecat_bots/bot_vllm.py:123-128]().

**Response Format (Streaming):**
vLLM returns Server-Sent Events (SSE). The `_send_request` helper in the Modal deployment script demonstrates parsing these chunks by stripping the `data: ` prefix and handling the `[DONE]` signal [src/nemotron_speech/modal/vllm_modal.py:130-143]().

**Sources:** [pipecat_bots/bot_vllm.py:118-131](), [src/nemotron_speech/modal/vllm_modal.py:114-144]()

## Configuration and Thinking Mode

### Thinking Mode Control
The Nemotron-3-Nano model supports a "thinking" or reasoning mode. For real-time voice applications, this is typically disabled to minimize Time-to-First-Byte (TTFB).

- **Implementation:** Controlled via `chat_template_kwargs={"enable_thinking": False}` [pipecat_bots/bot_vllm.py:127]().
- **Reasoning Parser:** A custom `NanoV3ReasoningParser` handles the output when thinking is disabled. If the model incorrectly emits content as "reasoning" while thinking is off, the parser swaps the fields so the content appears in the standard `content` field for the bot to process [vllm_plugins/nano_v3_reasoning_parser.py:26-38]().

### Plugin Integration
The `NanoV3ReasoningParser` inherits from `DeepSeekR1ReasoningParser` and is registered under the name `"nano_v3"` [vllm_plugins/nano_v3_reasoning_parser.py:6-7](). It intercepts streaming deltas to ensure that even if `enable_thinking` is False, the text is correctly mapped to `DeltaMessage.content` [vllm_plugins/nano_v3_reasoning_parser.py:60-65]().

**Sources:** [pipecat_bots/bot_vllm.py:125-128](), [vllm_plugins/nano_v3_reasoning_parser.py:1-66]()

## Multi-GPU and Modal Configuration

vLLM is configured for multi-GPU scaling using Tensor Parallelism.

| Parameter | Value/Setting | Purpose |
|----------|---------------|---------|
| `N_GPU` | `1` (default in Modal) | Number of GPUs to shard the model across [src/nemotron_speech/modal/vllm_modal.py:36]() |
| `--tensor-parallel-size` | `str(N_GPU)` | vLLM command flag for splitting large matrix multiplications [src/nemotron_speech/modal/vllm_modal.py:87]() |
| `--enable-prefix-caching` | `True` | Optimizes performance for multi-turn conversations [src/nemotron_speech/modal/vllm_modal.py:78]() |
| `--enforce-eager` | `False` (default) | Allows CUDA graph capture for faster inference, though slower boot [src/nemotron_speech/modal/vllm_modal.py:84]() |

### Memory Management
The service uses `bfloat16` data type and sets `torch.set_float32_matmul_precision('high')` to optimize Blackwell/Hopper GPU performance [src/nemotron_speech/modal/vllm_modal.py:61-73]().

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:36-91]()

## Integration with Pipecat Bot

The `bot_vllm.py` implementation uses the `OpenAILLMService` to communicate with the vLLM backend.

### Pipeline Architecture
The vLLM bot pipeline differs from the llama.cpp version by using a `SentenceAggregator` to ensure the TTS receives complete sentences, as vLLM does not use the same internal sentence-boundary chunking as the buffered service [pipecat_bots/bot_vllm.py:104-105]().

```mermaid
graph LR
    In["transport.input()"]
    STT["NVidiaWebSocketSTTService"]
    AggUser["context_aggregator.user()"]
    LLM["OpenAILLMService [vLLM]"]
    SentAgg["SentenceAggregator"]
    TTS["MagpieWebSocketTTSService [Adaptive]"]
    Out["transport.output()"]
    
    In --> STT --> AggUser --> LLM --> SentAgg --> TTS --> Out
```

**Key Components:**
1. **OpenAILLMService:** Configured with the vLLM URL and model name [pipecat_bots/bot_vllm.py:118-121]().
2. **SentenceAggregator:** Flushes on `LLMFullResponseEndFrame` to handle the streaming output from vLLM [pipecat_bots/bot_vllm.py:35-37]().
3. **Adaptive TTS:** Uses `MagpieWebSocketTTSService` in adaptive mode, which is compatible with the aggregated sentences from vLLM [pipecat_bots/bot_vllm.py:105-114]().

**Sources:** [pipecat_bots/bot_vllm.py:104-132](), [pipecat_bots/bot_vllm.py:163-176]()

---

# Page: Bot Implementations

# Bot Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)
- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)

</details>



## Purpose and Scope

This document describes the bot implementations that orchestrate the Nemotron Voice Agent system using the Pipecat framework. Bots connect the ASR, LLM, and TTS services into a complete conversational pipeline with voice activity detection, turn management, and latency optimization.

For details about the underlying services (ASR, TTS, LLM), see [Services Deep Dive](#6). For high-level system architecture and deployment options, see [Architecture Overview](#3).

---

## Bot Variants Overview

The repository provides three primary bot implementations optimized for different deployment scenarios:

| Bot File | Pipeline Strategy | LLM Backend | TTS Mode | Turn Detection | Primary Use Case |
|----------|------------------|-------------|----------|----------------|------------------|
| `bot_interleaved_streaming.py` | Buffered LLM with early TTS start | `LlamaCppBufferedLLMService` (single-slot, 100% KV cache) | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Latency-optimized single-GPU deployment |
| `bot_vllm.py` | Sentence aggregation after full generation | `OpenAILLMService` → vLLM | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Production multi-GPU deployment |
| `bot_modal.py` | Modal service discovery | `OpenAILLMService` → vLLM | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Local development with Modal-deployed services |

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-7]() [pipecat_bots/bot_vllm.py:1-6]() [pipecat_bots/modal/bot_modal.py:1-3]()

---

## Pipecat Pipeline Architecture

All bots follow a linear frame-processing pipeline orchestrated by Pipecat's `Pipeline` class. Frames flow through sequential processors, each transforming or analyzing the data stream.

### Frame Flow Diagram

```mermaid
graph LR
    subgraph "Input Stage"
        TransportIn["transport.input()"]
        RTVI["RTVIProcessor"]
    end
    
    subgraph "Speech-to-Text Stage"
        VAD["SileroVADAnalyzer<br/>(VADParams)"]
        SmartTurn["LocalSmartTurnAnalyzerV3<br/>(SmartTurnParams)"]
        STT["NVidiaWebSocketSTTService"]
    end
    
    subgraph "LLM Processing Stage"
        CtxUser["context_aggregator.user()"]
        CtxTiming["ContextTimingWrapper"]
        LLM["LlamaCppBufferedLLMService<br/>or OpenAILLMService"]
    end
    
    subgraph "Text-to-Speech Stage"
        SentenceExt["SentenceAggregator"]
        TTS["MagpieWebSocketTTSService"]
    end
    
    subgraph "Output Stage"
        V2V["V2VMetricsProcessor"]
        TransportOut["transport.output()"]
        CtxAsst["context_aggregator.assistant()"]
    end
    
    subgraph "Optional Recording"
        AudioBuf["AudioBufferProcessor"]
    end
    
    TransportIn --> RTVI
    RTVI --> VAD
    VAD --> SmartTurn
    SmartTurn --> STT
    STT --> CtxUser
    CtxUser --> CtxTiming
    CtxTiming --> LLM
    LLM --> SentenceExt
    SentenceExt --> TTS
    TTS --> V2V
    V2V --> TransportOut
    TransportOut --> CtxAsst
    
    TransportIn -.parallel.-> AudioBuf
    V2V -.parallel.-> AudioBuf
```

**Pipeline Construction Pattern** (from `bot_interleaved_streaming.py`):

```python
pipeline = Pipeline(
    [
        transport.input(),
        rtvi,
        stt,
        context_aggregator.user(),
        context_timing,
        llm,
        tts,
        v2v_metrics,
        transport.output(),
        context_aggregator.assistant(),
    ]
)
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:226-244]() [pipecat_bots/bot_vllm.py:163-176]()

---

## bot_interleaved_streaming.py

The latency-optimized bot uses buffered LLM output with sentence-boundary streaming to start TTS synthesis as soon as the first sentence is available, while the LLM continues generating.

### Key Characteristics

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **LLM Service** | `LlamaCppBufferedLLMService` | Single-slot mode, 100% KV cache reuse |
| **TTS Service** | `MagpieWebSocketTTSService` | Adaptive mode: streaming for first segment, batch for subsequent |
| **Sentence Extraction** | Built into `LlamaCppBufferedLLMService` | First segment: 24 tokens, subsequent: 32 tokens |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | `VAD_STOP_SECS`: 0.2s |
| **Recording** | Optional `AudioBufferProcessor` | Stereo: user (left channel), bot (right channel) |

### Service Configuration

Environment variables ([pipecat_bots/bot_interleaved_streaming.py:73-79]()):

```
NVIDIA_ASR_URL=ws://localhost:8080
NVIDIA_LLAMA_CPP_URL=http://localhost:8000
NVIDIA_TTS_URL=http://localhost:8001
ENABLE_RECORDING=false
```

### LLM Buffering Parameters

The buffered LLM service extracts sentences at token boundaries ([pipecat_bots/bot_interleaved_streaming.py:208-216]()):

- **First segment**: 24 tokens max, hard limit 24 tokens (enables fast TTS start).
- **Subsequent segments**: 32 tokens max, hard limit 96 tokens.
- **KV cache**: Single-slot operation ensures 100% cache reuse across conversation turns.

### Adaptive TTS Strategy

TTS mode switches per segment ([pipecat_bots/bot_interleaved_streaming.py:149-161]()):

1. **First segment** (streaming mode): Uses `streaming_preset="conservative"` for fast TTFB.
2. **Subsequent segments** (batch mode): Prioritizes quality over latency.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-284]()

---

## bot_vllm.py

Production-oriented bot using vLLM for multi-GPU inference with full BF16 precision. It utilizes an OpenAI-compatible API and a custom `SentenceAggregator` to manage the transition from LLM text chunks to TTS synthesis.

### Key Characteristics

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **LLM Service** | `OpenAILLMService` | Connects to vLLM server at `/v1` |
| **TTS Service** | `MagpieWebSocketTTSService` | Adaptive mode enabled |
| **Sentence Extraction** | `SentenceAggregator` | Flushes on `LLMFullResponseEndFrame` |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | `VAD_STOP_SECS`: 0.2s |

### LLM Integration

The bot uses standard `OpenAILLMService` but disables reasoning/thinking modes for faster response times ([pipecat_bots/bot_vllm.py:118-132]()):

```python
llm = OpenAILLMService(
    api_key=NVIDIA_LLM_API_KEY,
    base_url=NVIDIA_LLM_URL,
    model=NVIDIA_LLM_MODEL,
    params=OpenAILLMService.InputParams(
        extra={
            "extra_body": {
                "chat_template_kwargs": {"enable_thinking": False}
            }
        }
    )
)
```

**Sources:** [pipecat_bots/bot_vllm.py:1-176]()

---

## bot_modal.py

Designed for users running AI services on the Modal platform. It uses dynamic endpoint discovery to locate ASR, LLM, and TTS instances deployed as Modal functions or classes.

### Service Discovery Pattern

The bot queries Modal for the web URLs of deployed services ([pipecat_bots/modal/bot_modal.py:54-64]()):

```python
asr_instance = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")()
NVIDIA_ASR_URL = os.getenv("NVIDIA_ASR_URL", asr_instance.api.get_web_url().replace("https://", "wss://"))

llm_instance = modal.Function.from_name("nemotron-nano-vllm", "serve")
NVIDIA_LLM_URL = os.getenv("NVIDIA_LLM_URL", llm_instance.get_web_url() + "/v1")

tts_instance = modal.Cls.from_name("magpie-tts-server", "MagpieTTSServer")()
NVIDIA_TTS_URL = os.getenv("NVIDIA_TTS_URL", tts_instance.api.get_web_url())
```

**Sources:** [pipecat_bots/modal/bot_modal.py:1-182]()

---

## Pipeline Components Deep Dive

### Transport Layer

The `transport` object handles WebRTC, Daily.co, or Twilio connections. Transport parameters configure VAD and turn analyzers ([pipecat_bots/bot_interleaved_streaming.py:112-131]()):

```python
transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
    "webrtc": lambda: TransportParams(...),
}
```

### VAD and Turn Detection

- **SileroVADAnalyzer**: Voice Activity Detection with configurable silence threshold (`VAD_STOP_SECS = 0.2`).
- **LocalSmartTurnAnalyzerV3**: Sophisticated turn-taking logic that analyzes conversation flow to determine when a user has finished their turn.

### STT Service Integration

`NVidiaWebSocketSTTService` wraps the ASR WebSocket connection ([pipecat_bots/bot_interleaved_streaming.py:144-147]()):

```python
stt = NVidiaWebSocketSTTService(
    url=NVIDIA_ASR_URL,
    sample_rate=16000,
)
```

### Metrics and Monitoring

- **V2VMetricsProcessor**: Measures voice-to-voice response latency from user silence to bot audio output.
- **AudioBufferProcessor**: Optional stereo recording of the conversation (User: left, Bot: right).

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:112-183]()

---

## Service Integration Diagram

This diagram maps bot components to actual service class names and their relationships:

```mermaid
graph TB
    subgraph "Bot Pipeline Orchestration"
        BotMain["run_bot()<br/>[bot_interleaved_streaming.py:134]"]
        PipelineObj["Pipeline(processors)<br/>[bot_interleaved_streaming.py:244]"]
    end
    
    subgraph "Custom Services"
        STTService["NVidiaWebSocketSTTService<br/>[nvidia_stt.py]"]
        LLMService["LlamaCppBufferedLLMService<br/>[llama_cpp_buffered_llm.py]"]
        VLLMService["OpenAILLMService<br/>(vLLM backend)"]
        TTSService["MagpieWebSocketTTSService<br/>[magpie_websocket_tts.py]"]
        V2VProc["V2VMetricsProcessor<br/>[v2v_metrics.py]"]
    end
    
    subgraph "Pipecat Core"
        VAD["SileroVADAnalyzer"]
        SmartTurn["LocalSmartTurnAnalyzerV3"]
        CtxAgg["LLMContextAggregatorPair"]
        SentAgg["SentenceAggregator"]
    end
    
    subgraph "External Backends"
        ASRServer["ASR WebSocket Server<br/>:8080"]
        LLMServer["llama.cpp or vLLM<br/>:8000"]
        TTSServer["Magpie TTS Server<br/>:8001"]
    end
    
    BotMain --> PipelineObj
    PipelineObj --> VAD
    VAD --> SmartTurn
    SmartTurn --> STTService
    STTService --> CtxAgg
    CtxAgg --> LLMService
    CtxAgg --> VLLMService
    LLMService --> SentAgg
    VLLMService --> SentAgg
    SentAgg --> TTSService
    TTSService --> V2VProc
    
    STTService -->|"WS"| ASRServer
    LLMService -->|"HTTP"| LLMServer
    VLLMService -->|"HTTP"| LLMServer
    TTSService -->|"WS"| TTSServer
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:134-244]() [pipecat_bots/bot_vllm.py:118-176]()

---

# Page: Bot Architecture Overview

# Bot Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pipecat_bots/PLAN.md](pipecat_bots/PLAN.md)
- [pipecat_bots/frames.py](pipecat_bots/frames.py)

</details>



## Purpose and Scope

This document explains the bot layer architecture built on the Pipecat framework. It covers how bots orchestrate voice agent interactions through frame-based pipelines, connecting services (ASR, LLM, TTS) into a linear processing flow. This is a foundational overview applicable to all bot implementations in the repository.

For specific bot implementations, see [bot_interleaved_streaming](7.2), [bot_vllm](7.3), and [bot_modal](7.4). For detailed documentation of individual pipeline processors, see [Pipeline Components](7.5). For the broader system architecture including deployment modes, see [System Architecture](3.1).

## Pipecat Framework Overview

All bots in this repository are built using the [Pipecat framework](https://github.com/pipecat-ai/pipecat), an open-source Python framework for building real-time voice and multimodal agents. Pipecat provides:

| Component | Description |
|-----------|-------------|
| `Frame` | Atomic units of data that flow through pipelines |
| `FrameProcessor` | Base class for pipeline processors that transform frames |
| `Pipeline` | Linear chain of processors that frames flow through |
| `PipelineTask` | Manages pipeline execution, metrics, and lifecycle |
| `Transport` | Handles audio I/O with external clients (Daily, Twilio, WebRTC) |

The framework abstracts low-level concerns (audio encoding/decoding, network protocols, timing) so bot implementations focus on business logic: which services to use, how to configure them, and what processing steps to include.

**Sources:** [README.md:1-46](), [pipecat_bots/PLAN.md:55-63]()

## Frame Processing Model

Pipecat bots operate on a **frame-based processing model** where data flows through the pipeline as discrete `Frame` objects. Each processor receives frames, performs transformations, and pushes modified or new frames downstream.

### Key Frame Types

| Frame Type | Purpose | Example Content |
|------------|---------|-----------------|
| `AudioRawFrame` | Raw audio data (PCM) | 16-bit PCM samples at 16kHz or 22kHz |
| `TranscriptionFrame` | Speech-to-text output | `{"text": "Hello", "is_final": true}` |
| `LLMMessagesFrame` | Conversation context | List of message dicts with roles |
| `LLMRunFrame` | Trigger LLM generation | Empty signal frame |
| `TextFrame` | LLM output text | Generated response text |
| `TTSSpeakFrame` | Text for synthesis | Text segment to convert to speech |
| `UserStartedSpeakingFrame` | VAD event | User speech detected |
| `UserStoppedSpeakingFrame` | VAD event | User silence detected |
| `ChunkedLLMContinueGenerationFrame` | Control signal | TTS signals LLM to generate next chunk |

`ChunkedLLMContinueGenerationFrame` is a custom `SystemFrame` defined in `pipecat_bots/frames.py` [pipecat_bots/frames.py:9-19]() to synchronize the LLM and TTS services during chunked generation.

Frames flow in two directions:
- **Downstream** (FrameDirection.DOWNSTREAM): From input to output (normal flow)
- **Upstream** (FrameDirection.UPSTREAM): From output to input (control signals)

**Sources:** [pipecat_bots/frames.py:9-19](), [pipecat_bots/PLAN.md:65-79]()

## Pipeline Architecture

The bot pipeline is a linear chain of processors that transforms user audio into bot audio responses. The architecture follows this general structure:

```mermaid
graph LR
    Input["transport.input()"]
    RTVI["RTVIProcessor"]
    STT["NVidiaWebSocketSTTService"]
    ContextUser["context_aggregator.user()"]
    LLM["LLMService"]
    TTS["TTSService"]
    Metrics["V2VMetricsProcessor"]
    Output["transport.output()"]
    ContextAsst["context_aggregator.assistant()"]
    
    Input --> RTVI
    RTVI --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> TTS
    TTS --> Metrics
    Metrics --> Output
    Output --> ContextAsst
```

**Pipeline Construction Pattern**

All bots follow a similar construction pattern as outlined in the system plan [pipecat_bots/PLAN.md:55-63](). The linear ordering is critical—each processor receives frames in sequence and can modify, filter, or inject new frames.

**Sources:** [pipecat_bots/PLAN.md:55-63](), [README.md:185-194]()

## Bot Architecture Layers

The bot architecture consists of three distinct layers that work together:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser/Phone Client<br/>WebRTC or Telephony"]
    end
    
    subgraph "Bot Layer (Pipecat)"
        Transport["Transport<br/>DailyTransport / TwilioTransport / WebRTC"]
        Pipeline["Pipeline<br/>Linear processor chain"]
        Processors["Processors<br/>VAD, STT, LLM, TTS, Context"]
    end
    
    subgraph "Service Layer"
        ASR["ASR Service<br/>WebSocket STT<br/>nemotron-asr"]
        LLMSvc["LLM Service<br/>HTTP API<br/>vllm-nemotron / llama.cpp"]
        TTSSvc["TTS Service<br/>WebSocket TTS<br/>magpie-tts"]
    end
    
    Browser <-->|"Audio Streams"| Transport
    Transport <--> Pipeline
    Pipeline <--> Processors
    Processors -->|"WebSocket/HTTP"| ASR
    Processors -->|"HTTP"| LLMSvc
    Processors -->|"WebSocket"| TTSSvc
```

| Layer | Responsibility | Components |
|-------|---------------|------------|
| **Client Layer** | User interaction | Browser, phone, Daily room |
| **Bot Layer** | Orchestration and frame processing | Transport, Pipeline, Processors |
| **Service Layer** | AI model inference | ASR, LLM, TTS services |

The bot layer acts as the orchestrator, managing conversation state, coordinating service calls, and handling timing-sensitive operations like VAD and turn-taking.

**Sources:** [pipecat_bots/PLAN.md:55-63](), [README.md:195-204]()

## Transport Layer Integration

The transport layer provides the interface between external clients and the bot pipeline. It handles audio encoding/decoding, network protocols, and frame injection/extraction.

### Transport Types

| Transport | Protocol | Use Case |
|-----------|----------|----------|
| `DailyTransport` | WebRTC via Daily.co | Cloud voice rooms [pipecat_bots/PLAN.md:48-53]() |
| `TwilioTransport` | WebSocket | Telephony integration [README.md:203]() |
| `WebRTC` | Native WebRTC | Local development/testing [README.md:201]() |

All bots support multiple transport backends via the `-t` flag [README.md:197-204](). The transport injects `AudioRawFrame` objects into the pipeline from the input stream and consumes `AudioRawFrame` objects from the pipeline for output.

**Sources:** [README.md:195-204](), [pipecat_bots/PLAN.md:48-53]()

## Frame Flow Through Pipeline

This diagram shows the complete frame flow through a typical bot pipeline, mapping abstract concepts to concrete code entities:

```mermaid
sequenceDiagram
    participant Input as "transport.input()"
    participant VAD as "VADAnalyzer<br/>(in transport)"
    participant STT as "NVidiaWebSocketSTTService"
    participant CtxUser as "context_aggregator.user()"
    participant LLM as "OpenAILLMService<br/>or LlamaCppBufferedLLMService"
    participant TTS as "MagpieWebSocketTTSService"
    participant Output as "transport.output()"
    participant CtxAsst as "context_aggregator.assistant()"
    
    Note over Input,CtxAsst: User speaks
    Input->>VAD: AudioRawFrame (16-bit PCM)
    VAD->>STT: AudioRawFrame
    VAD-->>STT: UserStartedSpeakingFrame
    
    loop Streaming transcription
        STT-->>CtxUser: TranscriptionFrame (is_final=false)
    end
    
    VAD-->>STT: UserStoppedSpeakingFrame
    STT-->>CtxUser: TranscriptionFrame (is_final=true)
    
    CtxUser->>CtxUser: Append to messages
    CtxUser->>LLM: LLMMessagesFrame (context)
    CtxUser->>LLM: LLMRunFrame (trigger)
    
    loop LLM generation
        LLM-->>TTS: TextFrame (sentence)
        TTS-->>Output: AudioRawFrame (synthesized)
        Note over TTS,LLM: TTS can send<br/>ChunkedLLMContinueGenerationFrame<br/>to request next chunk
    end
    
    Output->>CtxAsst: LLMFullResponseEndFrame
    CtxAsst->>CtxAsst: Update assistant messages
```

### Critical Frame Injection Points

1. **VAD Frames**: `UserStartedSpeakingFrame` and `UserStoppedSpeakingFrame` are injected by the VAD analyzer in the transport.
2. **Transcription Frames**: `TranscriptionFrame` objects flow from STT service with `is_final` flag [pipecat_bots/PLAN.md:77-78]().
3. **LLM Trigger**: `LLMRunFrame` triggers LLM generation after context is updated.
4. **Chunked Generation Control**: `ChunkedLLMContinueGenerationFrame` flows upstream from TTS to LLM to request the next segment [pipecat_bots/frames.py:9-19]().

**Sources:** [pipecat_bots/PLAN.md:65-79](), [pipecat_bots/frames.py:9-19]()

## Service Integration Pattern

Services (ASR, LLM, TTS) are integrated into the pipeline as specialized `FrameProcessor` subclasses. Each service processor:

1. **Listens** for specific input frame types.
2. **Communicates** with external service via WebSocket or HTTP.
3. **Produces** output frames with service results.

### Service Processor Mapping

```mermaid
graph TB
    subgraph "Bot Pipeline Processors"
        STTProc["NVidiaWebSocketSTTService"]
        LLMProc["OpenAILLMService<br/>or LlamaCppBufferedLLMService"]
        TTSProc["MagpieWebSocketTTSService"]
    end
    
    subgraph "External Services"
        ASRService["ASR Server<br/>ws://localhost:8080<br/>Parakeet model"]
        LLMService["LLM Server<br/>http://localhost:8000/v1<br/>Nemotron-3-Nano-30B"]
        TTSService["TTS Server<br/>http://localhost:8001<br/>Magpie Preview"]
    end
    
    STTProc -->|"WebSocket<br/>binary audio"| ASRService
    ASRService -->|"JSON transcripts"| STTProc
    
    LLMProc -->|"HTTP POST<br/>/v1/chat/completions"| LLMService
    LLMService -->|"SSE stream<br/>tokens"| LLMProc
    
    TTSProc -->|"WebSocket<br/>JSON text"| TTSService
    TTSService -->|"binary audio<br/>chunks"| TTSProc
```

**Sources:** [pipecat_bots/PLAN.md:3-6](), [pipecat_bots/PLAN.md:65-85](), [README.md:5-9]()

## Context Management

Conversation context is managed through the `LLMContext` and `LLMContextAggregatorPair` pattern, which maintains the message history for the LLM.

The context aggregator pair pattern ensures:
1. User transcriptions are added to context before LLM sees them (`.user()`).
2. Bot responses are added to context after they're spoken (`.assistant()`).

This maintains conversation continuity across turns, enabling the LLM to generate contextually appropriate responses.

**Sources:** [pipecat_bots/PLAN.md:55-63]()

## Bot Variants Comparison

The repository includes three primary bot implementations, each using the same pipeline architecture but with different service configurations:

| Bot | LLM Service | Use Case | File |
|-----|-------------|----------|------|
| `bot_interleaved_streaming.py` | `LlamaCppBufferedLLMService` | Optimized for V2V latency on single GPU | `pipecat_bots/bot_interleaved_streaming.py` |
| `bot_vllm.py` | `OpenAILLMService` (vLLM) | Production multi-GPU cloud deployment | `pipecat_bots/bot_vllm.py` |
| `bot_modal` | Dynamic Modal lookup | Serverless cloud deployment | `pipecat_bots/modal/bot_modal.py` |

**Sources:** [README.md:185-194]()

---

# Page: bot_interleaved_streaming

# bot_interleaved_streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_simple_vad.py](pipecat_bots/bot_simple_vad.py)

</details>



This document describes the `bot_interleaved_streaming.py` implementation, which is the voice-to-voice latency optimized bot variant designed for single-GPU operation. This bot achieves the lowest end-to-end latency in the system (~1-2s V2V) through interleaved streaming, where the LLM generates text in buffered segments that trigger TTS synthesis before the complete response is available.

For production multi-GPU deployments with vLLM, see [bot_vllm](#7.3). For simplified VAD configurations, see [bot_modal](#7.4). For general bot architecture concepts, see [Bot Architecture Overview](#7.1).

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-20]()

---

## Overview

The `bot_interleaved_streaming` bot is optimized for **minimum voice-to-voice latency** on hardware with limited GPU memory (single RTX 5090 or DGX Spark). It achieves this through three key techniques:

1. **Buffered LLM Streaming**: Uses `LlamaCppBufferedLLMService` to emit text in sentence-boundary segments (24 tokens first, 32 tokens subsequent) rather than waiting for complete responses.
2. **Adaptive TTS**: Switches between streaming mode (fast TTFB ~370ms) for the first segment and batch mode (quality) for subsequent segments.
3. **Single-Slot KV Cache**: Operates llama.cpp in single-slot mode to achieve 100% KV cache reuse across conversation turns, avoiding race conditions.

The bot supports three transport modes (`daily`, `twilio`, `webrtc`) and includes optional stereo audio recording capabilities.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-9](), [pipecat_bots/bot_interleaved_streaming.py:134-141]()

---

## Key Features

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Interleaved Streaming** | `LlamaCppBufferedLLMService` with 24/32 token segments | Enables TTS to start before LLM completes, reducing latency by ~800-1200ms |
| **Adaptive TTS** | `MagpieWebSocketTTSService` with `use_adaptive_mode=True` | Fast TTFB (~370ms) for first segment, quality for subsequent |
| **Smart Turn-Taking** | `LocalSmartTurnAnalyzerV3` with `SileroVADAnalyzer` | Responsive detection of user speech completion (0.2s silence threshold) |
| **KV Cache Optimization** | Single-slot llama.cpp operation | 100% cache reuse, no race conditions |
| **V2V Metrics** | `V2VMetricsProcessor` with matching VAD threshold | Accurate end-to-end latency measurement |
| **Stereo Recording** | `AudioBufferProcessor` (2 channels) | User on left channel, bot on right channel |

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:149-161](), [pipecat_bots/bot_interleaved_streaming.py:208-217](), [pipecat_bots/bot_interleaved_streaming.py:164](), [pipecat_bots/bot_interleaved_streaming.py:168]()

---

## Architecture Overview

### Component Diagram

```mermaid
graph TB
    subgraph "External Services (Local Deployment)"
        ASR["ASR Service<br/>ws://localhost:8080<br/>NVidiaWebSocketSTTService"]
        LLM["LLM Service<br/>http://localhost:8000<br/>LlamaCppBufferedLLMService"]
        TTS["TTS Service<br/>http://localhost:8001<br/>MagpieWebSocketTTSService"]
    end
    
    subgraph "bot_interleaved_streaming.py"
        Transport["BaseTransport<br/>(Daily/Twilio/WebRTC)"]
        
        subgraph "Pipeline Processors (Sequential)"
            Input["transport.input()"]
            RTVI["RTVIProcessor<br/>Client Protocol"]
            STT["NVidiaWebSocketSTTService<br/>16kHz WebSocket"]
            CtxUser["context_aggregator.user()<br/>LLMContextAggregatorPair"]
            Timing["ContextTimingWrapper<br/>Logs LLMMessagesFrame"]
            LLM_Svc["LlamaCppBufferedLLMService<br/>first: 24 tokens<br/>subsequent: 32 tokens"]
            TTS_Svc["MagpieWebSocketTTSService<br/>adaptive mode"]
            V2V["V2VMetricsProcessor<br/>stop_secs: 0.2"]
            Output["transport.output()"]
            Audio["AudioBufferProcessor<br/>(optional, stereo)"]
            CtxAsst["context_aggregator.assistant()"]
        end
        
        subgraph "Configuration"
            VAD["SileroVADAnalyzer<br/>stop_secs: 0.2"]
            SmartTurn["LocalSmartTurnAnalyzerV3"]
        end
    end
    
    Transport --> Input
    Input --> RTVI
    RTVI --> STT
    STT --> CtxUser
    CtxUser --> Timing
    Timing --> LLM_Svc
    LLM_Svc --> TTS_Svc
    TTS_Svc --> V2V
    V2V --> Output
    Output --> Audio
    Audio --> CtxAsst
    
    STT -.WebSocket.-> ASR
    LLM_Svc -.HTTP.-> LLM
    TTS_Svc -.WebSocket.-> TTS
    
    VAD -.attached to.-> Transport
    SmartTurn -.attached to.-> Transport
    
    style LLM_Svc fill:#ffe1e1
    style TTS_Svc fill:#e1ffe1
    style STT fill:#e1f5ff
    style V2V fill:#f3e5f5
```

**Analysis**: The bot constructs a linear pipeline of processors orchestrated by Pipecat's `Pipeline` class. The transport layer (configured via `transport_params` dictionary) includes VAD and SmartTurn analyzers for speech detection and turn-taking. Audio flows through sequential processors: RTVI for client protocol, STT for transcription, context aggregators for conversation history, LLM for generation, TTS for synthesis, and V2V metrics for latency tracking. The optional `AudioBufferProcessor` runs in parallel to record stereo audio.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:226-244](), [pipecat_bots/bot_interleaved_streaming.py:112-131]()

---

## Pipeline Flow: Interleaved Streaming Sequence

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Transport
    participant VAD as "SileroVADAnalyzer"
    participant SmartTurn as "LocalSmartTurnAnalyzerV3"
    participant STT as "NVidiaWebSocketSTTService"
    participant CtxTiming as "ContextTimingWrapper"
    participant LLM as "LlamaCppBufferedLLMService"
    participant TTS as "MagpieWebSocketTTSService"
    participant V2V as "V2VMetricsProcessor"
    
    Note over User,V2V: V2V Timer Starts (VAD detects speech start)
    
    User->>Transport: Speak audio
    Transport->>VAD: Audio frames
    VAD->>VAD: Detect speech start
    VAD->>STT: Audio stream begins
    
    loop Continuous Transcription
        STT->>STT: Stream 16-bit PCM @ 16kHz
        STT-->>SmartTurn: Interim transcripts
    end
    
    User->>Transport: Stop speaking (0.2s silence)
    VAD->>VAD: Detect silence (stop_secs=0.2)
    VAD->>STT: Soft reset (finalize=False)
    STT-->>SmartTurn: Quick transcript
    
    SmartTurn->>SmartTurn: Determine turn complete
    SmartTurn->>STT: Hard reset (finalize=True)
    STT-->>SmartTurn: Final transcript
    
    SmartTurn->>CtxTiming: LLMMessagesFrame
    Note over CtxTiming: Logs frame timestamp
    CtxTiming->>LLM: LLMMessagesFrame with history
    
    LLM->>LLM: Generate first 24 tokens
    LLM->>TTS: First sentence<br/>(StartInterruptionFrame + TextFrame)
    
    Note over TTS: Adaptive Mode: STREAMING
    TTS->>TTS: Fast TTFB (~370ms)<br/>conservative preset
    TTS-->>V2V: First audio chunk
    
    Note over User,V2V: V2V Timer Ends (first audio chunk)
    V2V->>V2V: Calculate V2V latency
    
    V2V->>Transport: Audio frames
    Transport->>User: Play audio
    
    TTS->>TTS: segment_complete
    TTS->>LLM: ChunkedLLMContinueGenerationFrame
    
    LLM->>LLM: Generate next 32 tokens
    LLM->>TTS: Next sentence
    
    Note over TTS: Adaptive Mode: BATCH
    TTS->>TTS: Higher quality synthesis
    TTS-->>V2V: Audio chunks
    
    loop Until EOS
        V2V->>Transport: Audio frames
        TTS->>LLM: ChunkedLLMContinueGenerationFrame
        LLM->>LLM: Generate 32 more tokens
        LLM->>TTS: Sentence or EndFrame
    end
```

**Analysis**: This sequence shows the critical interleaving mechanism. The LLM doesn't wait to generate the complete response; instead, it emits the first 24 tokens as soon as it detects a sentence boundary. This triggers TTS in streaming mode with fast TTFB (~370ms). When TTS completes the first segment, it sends `ChunkedLLMContinueGenerationFrame` back to the LLM to request the next segment (32 tokens). Subsequent segments use TTS batch mode for quality. This interleaving reduces total V2V latency from ~2-3s (if waiting for complete response) to ~1-2s.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:208-217](), [pipecat_bots/bot_interleaved_streaming.py:149-161]()

---

## Service Integration

### ASR Service

The bot connects to the ASR service via `NVidiaWebSocketSTTService` configured for 16kHz audio streaming.

| Parameter | Value | Location |
|-----------|-------|----------|
| `url` | `NVIDIA_ASR_URL` env var (default: `ws://localhost:8080`) | [pipecat_bots/bot_interleaved_streaming.py:73]() |
| `sample_rate` | `16000` | [pipecat_bots/bot_interleaved_streaming.py:146]() |

The WebSocket connection streams raw PCM audio and receives JSON transcripts with interim and final results. The service handles both soft resets (fast, state-preserving) and hard resets (complete, with padding) triggered by the SmartTurn analyzer.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:144-147]()

---

### LLM Service

The bot uses `LlamaCppBufferedLLMService` configured for single-slot operation with specific segment buffering parameters:

```python
LlamaCppBufferedLLMService(
    llama_url=NVIDIA_LLAMA_CPP_URL,  # http://localhost:8000
    params=LlamaCppBufferedLLMService.InputParams(
        first_segment_max_tokens=24,
        first_segment_hard_max_tokens=24,
        segment_max_tokens=32,
        segment_hard_max_tokens=96,
    ),
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `first_segment_max_tokens` | 24 | Target tokens for first segment (enables early TTS start) |
| `first_segment_hard_max_tokens` | 24 | Absolute limit for first segment to guarantee fast TTFB |
| `segment_max_tokens` | 32 | Target tokens for subsequent segments |
| `segment_hard_max_tokens` | 96 | Maximum tokens per segment to prevent blocking |

The buffered LLM extracts complete sentences at token boundaries, enabling TTS to start synthesis before the full response is generated. This requires the llama.cpp service to run in **single-slot mode** to achieve 100% KV cache reuse.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:208-217](), [pipecat_bots/bot_interleaved_streaming.py:74]()

---

### TTS Service

The bot uses `MagpieWebSocketTTSService` with **adaptive mode** enabled:

```python
MagpieWebSocketTTSService(
    server_url=NVIDIA_TTS_URL,  # http://localhost:8001
    voice="aria",
    language="en",
    params=MagpieWebSocketTTSService.InputParams(
        language="en",
        streaming_preset="conservative",
        use_adaptive_mode=True,
    ),
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `voice` | `"aria"` | Voice model selection |
| `language` | `"en"` | Language for synthesis |
| `streaming_preset` | `"conservative"` | Streaming mode preset (aggressive/balanced/conservative) |
| `use_adaptive_mode` | `True` | Enable mode switching: streaming→batch |

**Adaptive Mode Behavior:**
- **First segment**: Uses streaming mode with `conservative` preset for fast TTFB (~370ms)
- **Subsequent segments**: Uses batch mode for higher quality
- Mode switching is automatic based on segment index

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:149-161](), [pipecat_bots/bot_interleaved_streaming.py:75]()

---

## Configuration

### Environment Variables

The bot reads configuration from environment variables, loaded via `load_dotenv(override=True)`:

| Variable | Default | Purpose |
|----------|---------|---------|
| `NVIDIA_ASR_URL` | `ws://localhost:8080` | ASR WebSocket endpoint |
| `NVIDIA_LLAMA_CPP_URL` | `http://localhost:8000` | llama.cpp HTTP API endpoint |
| `NVIDIA_TTS_URL` | `http://localhost:8001` | Magpie TTS server endpoint |
| `ENABLE_RECORDING` | `false` | Enable stereo audio recording |

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:73-78]()

---

### VAD Configuration

The VAD stop threshold is centralized in a constant used by both the VAD analyzer and V2V metrics processor to ensure consistent timing boundaries:

```python
VAD_STOP_SECS = 0.2
```

This 200ms silence threshold determines:
1. When `SileroVADAnalyzer` detects speech end.
2. When `V2VMetricsProcessor` starts/stops latency measurement.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:82](), [pipecat_bots/bot_interleaved_streaming.py:116](), [pipecat_bots/bot_interleaved_streaming.py:164]()

---

### Transport Configuration

The bot supports three transport types with identical VAD/SmartTurn configuration:

```python
transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=VAD_STOP_SECS)),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
    "twilio": lambda: FastAPIWebsocketParams(...),  # Same config
    "webrtc": lambda: TransportParams(...),  # Same config
}
```

- **daily**: For Daily.co cloud rooms.
- **twilio**: For telephony via Twilio.
- **webrtc**: For local browser testing.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:112-131]()

---

## Interleaved Streaming Mechanism

### How Interleaving Works

The interleaved streaming mechanism relies on coordination between the buffered LLM and adaptive TTS:

```mermaid
graph TB
    subgraph "Frame Flow"
        LLM_Start["LLMMessagesFrame<br/>enters LLM"]
        LLM_Gen1["LLM generates<br/>24 tokens"]
        LLM_Extract["Sentence boundary<br/>detection"]
        LLM_Emit1["Emit StartInterruptionFrame<br/>+ TextFrame (sentence 1)"]
        
        TTS_Recv1["TTS receives sentence 1"]
        TTS_Mode1["TTS: STREAMING mode<br/>(fast TTFB)"]
        TTS_Synth1["Synthesize with<br/>conservative preset"]
        TTS_Audio1["Emit AudioRawFrame chunks"]
        TTS_Complete["Emit segment_complete<br/>metadata"]
        TTS_Continue["Emit ChunkedLLMContinueGenerationFrame"]
        
        LLM_Resume["LLM resumes generation"]
        LLM_Gen2["Generate 32 more tokens"]
        LLM_Emit2["Emit TextFrame (sentence 2)"]
        
        TTS_Recv2["TTS receives sentence 2"]
        TTS_Mode2["TTS: BATCH mode<br/>(quality)"]
        TTS_Synth2["Synthesize with<br/>quality preset"]
        TTS_Audio2["Emit AudioRawFrame chunks"]
        
        Loop["Loop until<br/>EndFrame/EOS"]
    end
    
    LLM_Start --> LLM_Gen1
    LLM_Gen1 --> LLM_Extract
    LLM_Extract --> LLM_Emit1
    
    LLM_Emit1 --> TTS_Recv1
    TTS_Recv1 --> TTS_Mode1
    TTS_Mode1 --> TTS_Synth1
    TTS_Synth1 --> TTS_Audio1
    TTS_Audio1 --> TTS_Complete
    TTS_Complete --> TTS_Continue
    
    TTS_Continue --> LLM_Resume
    LLM_Resume --> LLM_Gen2
    LLM_Gen2 --> LLM_Emit2
    
    LLM_Emit2 --> TTS_Recv2
    TTS_Recv2 --> TTS_Mode2
    TTS_Mode2 --> TTS_Synth2
    TTS_Synth2 --> TTS_Audio2
    
    TTS_Audio2 --> Loop
    Loop --> TTS_Continue
```

**Key Points:**

1. **Sentence Boundary Detection**: `LlamaCppBufferedLLMService` uses sentence detection logic to identify complete sentences at token boundaries, even with the 24-token limit for the first segment.
2. **StartInterruptionFrame**: Before emitting the first sentence, the LLM emits `StartInterruptionFrame` to cancel any ongoing bot speech, ensuring responsive interruption handling.
3. **ChunkedLLMContinueGenerationFrame**: After completing each TTS segment, the service emits this frame to signal the LLM that it's ready for the next segment. This prevents the LLM from generating faster than TTS can consume.
4. **Adaptive Mode Switching**: The TTS service tracks segment index and automatically switches from streaming (first segment) to batch (subsequent segments) without explicit signaling from the bot.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:208-217](), [pipecat_bots/bot_interleaved_streaming.py:149-161]()

---

## Conversation Context Management

The bot maintains conversation history using `LLMContextAggregatorPair`:

```python
messages = [
    {
        "role": "system",
        "content": "You are a helpful AI assistant running on an NVIDIA DGX Spark..."
    },
    {
        "role": "user",
        "content": "Say hello and ask how you can help.",
    },
]

context = LLMContext(messages)
context_aggregator = LLMContextAggregatorPair(context)
```

The aggregator pair creates two processors:
- **`context_aggregator.user()`**: Placed before the LLM, appends user messages to context.
- **`context_aggregator.assistant()`**: Placed after the transport output, appends bot responses to context.

The system prompt instructs the LLM to keep responses concise and conversational, use simple plain text, and spell out numbers as words.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:185-205]()

---

## Context Timing Wrapper

The `ContextTimingWrapper` is a diagnostic processor that logs when `LLMMessagesFrame` passes through:

```python
class ContextTimingWrapper(FrameProcessor):
    """Log when LLMMessagesFrame passes through for V2V timing investigation."""

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        if isinstance(frame, LLMMessagesFrame):
            logger.debug(f"ContextTiming: LLMMessagesFrame at {time.time():.3f}")

        await self.push_frame(frame, direction)
```

This processor is placed between the context aggregator and LLM to measure when messages enter the LLM generation phase.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:58-67](), [pipecat_bots/bot_interleaved_streaming.py:231]()

---

## Voice-to-Voice Metrics

The `V2VMetricsProcessor` measures end-to-end latency using the same VAD threshold as the speech detector:

```python
v2v_metrics = V2VMetricsProcessor(vad_stop_secs=VAD_STOP_SECS)
```

The processor:
- Starts timer when VAD detects speech end (after 0.2s silence).
- Stops timer when first audio chunk from TTS reaches the output.
- Logs latency: `Voice-to-voice latency: 1234ms`.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:164](), [pipecat_bots/bot_interleaved_streaming.py:82]()

---

## Audio Recording

The bot supports optional stereo audio recording:
- **Left channel**: User audio.
- **Right channel**: Bot audio.

### Configuration

Recording is enabled via environment variable and uses the `AudioBufferProcessor`:

```python
ENABLE_RECORDING = os.getenv("ENABLE_RECORDING", "false").lower() == "true"
audiobuffer = AudioBufferProcessor(num_channels=2) if ENABLE_RECORDING else None
```

### Recording Lifecycle

The bot implements an event-driven recording workflow:

1. **Start Recording**: When RTVI client signals ready via `on_client_ready` event.
2. **Accumulate Audio**: The `AudioBufferProcessor` captures all audio frames from both transport input and V2V metrics output.
3. **Save Recording**: When client disconnects, the buffer triggers `on_audio_data`:
   ```python
   @audiobuffer.event_handler("on_audio_data")
   async def on_audio_data(buffer, audio: bytes, sample_rate: int, num_channels: int):
       timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S-%f")
       filepath = RECORDINGS_DIR / f"{timestamp}.wav"
       await save_audio_file(audio, sample_rate, num_channels, filepath)
   ```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:78-79](), [pipecat_bots/bot_interleaved_streaming.py:168](), [pipecat_bots/bot_interleaved_streaming.py:256-263](), [pipecat_bots/bot_interleaved_streaming.py:172-183]()

---

## Usage

### Local Execution

The bot is designed to run on the host machine, connecting to services running in the unified Docker container:

```bash
# Run bot with default transport (daily)
uv run pipecat_bots/bot_interleaved_streaming.py

# Run with specific transport
uv run pipecat_bots/bot_interleaved_streaming.py -t daily
uv run pipecat_bots/bot_interleaved_streaming.py -t twilio
uv run pipecat_bots/bot_interleaved_streaming.py -t webrtc

# Enable audio recording
ENABLE_RECORDING=true uv run pipecat_bots/bot_interleaved_streaming.py
```

### Browser Client

When using `webrtc` transport, connect via browser at `http://localhost:7860/client`.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:15-18](), [pipecat_bots/bot_interleaved_streaming.py:280-283]()

---

## Pipeline Task Configuration

The bot creates a `PipelineTask` with metrics enabled and RTVI observer:

```python
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,
        enable_usage_metrics=True,
    ),
    observers=[RTVIObserver(rtvi)],
    idle_timeout_secs=runner_args.pipeline_idle_timeout_secs,
)
```

The task runs with `PipelineRunner` which handles SIGINT for graceful shutdown.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:246-254](), [pipecat_bots/bot_interleaved_streaming.py:270-271]()

---

# Page: bot_vllm

# bot_vllm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.bot](Dockerfile.bot)
- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)
- [pipecat_bots/sentence_aggregator.py](pipecat_bots/sentence_aggregator.py)

</details>



## Purpose and Scope

This page documents the `bot_vllm.py` implementation, a production-oriented bot variant designed for multi-GPU deployments using vLLM with full BF16 precision. This bot prioritizes inference quality over single-GPU compatibility and uses a post-generation sentence splitting strategy via a custom `SentenceAggregator` rather than the interleaved streaming approach used in other variants.

For the latency-optimized single-GPU variant with interleaved streaming, see [bot_interleaved_streaming](). For the Modal-specific variant with dynamic endpoint discovery, see [bot_modal](). For general bot architecture concepts, see [Bot Architecture Overview]().

**Sources:** [pipecat_bots/bot_vllm.py:1-7]()

## Overview

The `bot_vllm` implementation represents a high-fidelity architectural approach. Instead of streaming LLM output sentence-by-sentence during generation (which requires specific `llama.cpp` buffering logic), this bot utilizes a standard OpenAI-compatible API to interact with a vLLM instance. It waits for the LLM to provide enough text to form sentences or completes the full response before sending segments to the TTS engine.

### Key Characteristics

| Characteristic | bot_vllm | bot_interleaved_streaming |
|---------------|----------|---------------------------|
| LLM Service | `OpenAILLMService` | `LlamaCppBufferedLLMService` |
| Precision | BF16 (~72GB VRAM) | Q8/Q4 (~32GB/16GB VRAM) |
| Generation Pattern | Complete response/Aggregated | Sentence-by-sentence streaming |
| Sentence Extraction | `SentenceAggregator` | `SentenceBuffer` |
| TTS Mode | Adaptive (Batch priority) | Adaptive (Streaming first) |
| Multi-GPU | Yes (via vLLM) | No (Single GPU) |
| Typical V2V Latency | ~2-3s | ~1-2s |

**Sources:** [pipecat_bots/bot_vllm.py:3-13](), [pipecat_bots/bot_vllm.py:104-132]()

## Pipeline Architecture

The pipeline in `bot_vllm.py` follows a linear flow where the `SentenceAggregator` acts as the bridge between the high-throughput vLLM output and the sentence-based Magpie TTS input.

```mermaid
graph TB
    subgraph "bot_vllm Pipeline Structure"
        V_Input["transport.input()"]
        V_RTVI["RTVIProcessor"]
        V_STT["NVidiaWebSocketSTTService"]
        V_UserCtx["context_aggregator.user()"]
        V_LLM["OpenAILLMService<br/>(vLLM /v1 API)"]
        V_SentAgg["SentenceAggregator<br/>(Custom flushing logic)"]
        V_TTS["MagpieWebSocketTTSService<br/>(Adaptive mode)"]
        V_Metrics["V2VMetricsProcessor"]
        V_Output["transport.output()"]
        V_AsstCtx["context_aggregator.assistant()"]
        
        V_Input --> V_RTVI
        V_RTVI --> V_STT
        V_STT --> V_UserCtx
        V_UserCtx --> V_LLM
        V_LLM --> V_SentAgg
        V_SentAgg --> V_TTS
        V_TTS --> V_Metrics
        V_Metrics --> V_Output
        V_Output --> V_AsstCtx
    end
```

### Pipeline Components

The pipeline initialization creates a sequence of processors that handle the conversion from audio to text, text to response, and response back to audio:

1.  **transport.input()**: Entry point for audio frames from the configured transport (Daily, Twilio, or WebRTC).
2.  **rtvi**: `RTVIProcessor` handles Real-Time Voice Inference protocol messages for client-side control.
3.  **stt**: `NVidiaWebSocketSTTService` performs streaming ASR.
4.  **context_aggregator.user()**: Part of `LLMContextAggregatorPair`, it captures user transcripts into the conversation context.
5.  **llm**: `OpenAILLMService` connects to the vLLM server using OpenAI-compatible endpoints.
6.  **sentence_aggregator**: A custom `SentenceAggregator` that ensures text is properly segmented for TTS.
7.  **tts**: `MagpieWebSocketTTSService` synthesizes the assistant's voice.
8.  **v2v_metrics**: `V2VMetricsProcessor` tracks voice-to-voice latency.
9.  **transport.output()**: Sends synthesized audio back to the user.
10. **context_aggregator.assistant()**: Finalizes the assistant's message in the conversation history.

**Sources:** [pipecat_bots/bot_vllm.py:163-176](), [pipecat_bots/bot_vllm.py:34-38]()

## vLLM Integration

The bot integrates with vLLM using the `OpenAILLMService`. This allows the bot to leverage multi-GPU setups and full BF16 precision models like `NVIDIA-Nemotron-3-Nano-30B-A3B-BF16`.

### Configuration and Thinking Mode

The LLM is configured to disable "thinking" or reasoning modes to minimize latency, as internal chain-of-thought tokens are unnecessary for conversational output.

```python
llm = OpenAILLMService(
    api_key=NVIDIA_LLM_API_KEY,
    base_url=NVIDIA_LLM_URL,
    model=NVIDIA_LLM_MODEL,
    params=OpenAILLMService.InputParams(
        extra={
            "extra_body": {
                "chat_template_kwargs": {"enable_thinking": False}
            }
        }
    )
)
```

**Sources:** [pipecat_bots/bot_vllm.py:118-131](), [pipecat_bots/bot_vllm.py:54-61]()

## Custom Sentence Aggregator

A critical component of this bot is the custom `SentenceAggregator` defined in `pipecat_bots/sentence_aggregator.py`. It addresses a specific edge case where the standard Pipecat aggregator might hold text in the buffer if the LLM finishes a response without trailing punctuation.

### Logic and Flow

The `SentenceAggregator` monitors `TextFrame` objects and flushes them immediately upon receiving an `LLMFullResponseEndFrame`.

```mermaid
graph TD
    A["Incoming Frame"] --> B{Is TextFrame?}
    B -- "Yes" --> C["Append to _aggregation"]
    C --> D{End of sentence?}
    D -- "Yes" --> E["Push TextFrame & Clear Buffer"]
    D -- "No" --> F["Wait for next frame"]
    
    B -- "No" --> G{Is LLMFullResponseEndFrame?}
    G -- "Yes" --> H{Text in buffer?}
    H -- "Yes" --> I["Push TextFrame & Clear Buffer"]
    H -- "No" --> J["Push EndFrame"]
    
    G -- "No" --> K["Push Frame (Default)"]
```

**Key Implementation Details:**
- **Buffer Management**: Maintains an internal `self._aggregation` string. [pipecat_bots/sentence_aggregator.py:29]()
- **Punctuation Matching**: Uses `match_endofsentence` to detect boundaries during streaming. [pipecat_bots/sentence_aggregator.py:40-42]()
- **End-of-Response Flush**: Specifically handles `LLMFullResponseEndFrame` to ensure no text is left "stuck" in the bot before TTS begins. [pipecat_bots/sentence_aggregator.py:43-48]()

**Sources:** [pipecat_bots/sentence_aggregator.py:19-56](), [pipecat_bots/bot_vllm.py:37]()

## Data Flow: Voice-to-Voice

The following diagram associates the system components with their specific code entities and describes the data transformation through the `bot_vllm` pipeline.

```mermaid
sequenceDiagram
    participant U as User
    participant T as "DailyTransport / TransportParams"
    participant S as "NVidiaWebSocketSTTService"
    participant L as "OpenAILLMService (vLLM)"
    participant AG as "SentenceAggregator"
    participant TTS as "MagpieWebSocketTTSService"

    U->>T: "Audio Stream"
    T->>S: "Audio Frames"
    S->>S: "Transcription (Parakeet)"
    S->>L: "TranscriptionFrame"
    Note over L: vLLM Inference (BF16)
    L->>AG: "TextFrame (Tokens)"
    Note over AG: Aggregates tokens into sentences
    L->>AG: "LLMFullResponseEndFrame"
    AG->>TTS: "TextFrame (Complete Sentence)"
    Note over TTS: Magpie Synthesis (Adaptive)
    TTS->>T: "Audio Frames"
    T->>U: "Synthesized Voice"
```

**Sources:** [pipecat_bots/bot_vllm.py:163-176](), [pipecat_bots/sentence_aggregator.py:38-48]()

## Configuration and Deployment

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NVIDIA_ASR_URL` | `ws://localhost:8080` | ASR WebSocket URL. |
| `NVIDIA_LLM_URL` | `http://localhost:8000/v1` | vLLM API endpoint. |
| `NVIDIA_LLM_MODEL` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | Model identifier. |
| `NVIDIA_TTS_URL` | `http://localhost:8001` | Magpie TTS server URL. |

**Sources:** [pipecat_bots/bot_vllm.py:54-61]()

### Docker Deployment

The `bot_vllm` is the primary entry point for the bot-specific Docker image. The `Dockerfile.bot` explicitly copies this implementation as the default `bot.py`.

```dockerfile
# Copy the application code
COPY ./pipecat_bots . 

# Specify the main bot file
RUN cp bot_vllm.py bot.py
```

**Sources:** [Dockerfile.bot:15-19]()

### Transport Support

The bot supports three transport modes, each configured with `SileroVADAnalyzer` and `LocalSmartTurnAnalyzerV3` for robust turn-taking.

- **Daily**: For WebRTC-based multi-user rooms. [pipecat_bots/bot_vllm.py:68-73]()
- **Twilio**: For telephony integrations. [pipecat_bots/bot_vllm.py:74-79]()
- **WebRTC**: For direct peer-to-peer browser connections. [pipecat_bots/bot_vllm.py:80-85]()

**Sources:** [pipecat_bots/bot_vllm.py:67-86]()

---

# Page: bot_modal

# bot_modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/modal/__init__.py](pipecat_bots/modal/__init__.py)
- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)

</details>



## Purpose and Scope

This page documents `bot_modal.py`, a Pipecat bot implementation designed for local development against Modal-deployed AI services. Unlike `bot_interleaved_streaming` (see [7.2]()) which connects to locally-running services, and `bot_vllm` (see [7.3]()) which is production-focused, `bot_modal` uses the Modal SDK to dynamically discover service endpoints at startup. This enables developers to test against cloud-deployed services without hardcoding URLs or deploying the bot itself to the cloud.

The bot is functionally similar to `bot_vllm` in its pipeline architecture—using vLLM for inference and a custom `SentenceAggregator` for text processing—but differs primarily in how it locates and connects to services.

**Sources:** [pipecat_bots/modal/bot_modal.py:1-4]()

---

## Architecture Overview

`bot_modal` implements a hybrid architecture: the bot process runs locally (on the developer's machine) while all AI services (ASR, LLM, TTS) run as Modal deployments. At startup, the bot queries Modal's API to discover the web URLs of deployed services, then establishes connections to these endpoints.

### Dynamic Service Discovery Flow

```mermaid
graph TB
    subgraph "Local Execution"
        BotScript["bot_modal.py<br/>Local Process"]
        ModalSDK["Modal SDK<br/>modal.Cls.from_name<br/>modal.Function.from_name"]
        EnvVars["Environment Variables<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
    end
    
    subgraph "Modal Cloud"
        ModalAPI["Modal API<br/>Deployment Registry"]
        ASRDeploy["ASR Deployment<br/>nemotron-asr-server"]
        LLMDeploy["vLLM Function<br/>nemotron-nano-vllm"]
        TTSDeploy["TTS Deployment<br/>magpie-tts-server"]
    end
    
    subgraph "Service Connections"
        ASRConnection["ASR WebSocket<br/>wss://..."]
        LLMConnection["vLLM HTTP<br/>https://.../v1"]
        TTSConnection["TTS WebSocket<br/>https://..."]
    end
    
    BotScript -->|"startup"| EnvVars
    EnvVars -->|"if not set"| ModalSDK
    ModalSDK -->|"query deployments"| ModalAPI
    ModalAPI -->|"return URLs"| ASRDeploy
    ModalAPI -->|"return URLs"| LLMDeploy
    ModalAPI -->|"return URLs"| TTSDeploy
    
    ASRDeploy -.->|"asr_instance.api.get_web_url()"| ASRConnection
    LLMDeploy -.->|"llm_instance.get_web_url()"| LLMConnection
    TTSDeploy -.->|"tts_instance.api.get_web_url()"| TTSConnection
    
    BotScript -->|"connect"| ASRConnection
    BotScript -->|"connect"| LLMConnection
    BotScript -->|"connect"| TTSConnection
```

**Service Discovery Logic:**

The bot uses a fallback pattern: environment variables take precedence, but if not set, it queries Modal deployments:

| Service | Modal Query | Environment Override | Default Transformation |
|---------|-------------|---------------------|------------------------|
| ASR | `modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")` | `NVIDIA_ASR_URL` | `https://` → `wss://` |
| LLM | `modal.Function.from_name("nemotron-nano-vllm", "serve")` | `NVIDIA_LLM_URL` | Append `/v1` |
| TTS | `modal.Cls.from_name("magpie-tts-server", "MagpieTTSServer")` | `NVIDIA_TTS_URL` | Use as-is (HTTPS) |

**Sources:** [pipecat_bots/modal/bot_modal.py:49-64]()

---

## Dynamic Endpoint Discovery Implementation

The endpoint discovery mechanism is implemented at module initialization time, before the bot function executes. This allows the bot to fail fast if Modal deployments are not available.

### Discovery Code Pattern

```mermaid
graph LR
    ModuleInit["Module Initialization<br/>Lines 54-64"]
    ASRQuery["asr_instance = modal.Cls.from_name<br/>('nemotron-asr-server', 'NemotronASRModel')()"]
    ASRTransform["NVIDIA_ASR_URL = <br/>os.getenv() or <br/>asr_instance.api.get_web_url()<br/>.replace('https://', 'wss://')"]
    
    LLMQuery["llm_instance = modal.Function.from_name<br/>('nemotron-nano-vllm', 'serve')"]
    LLMTransform["NVIDIA_LLM_URL = <br/>os.getenv() or <br/>llm_instance.get_web_url() + '/v1'"]
    
    TTSQuery["tts_instance = modal.Cls.from_name<br/>('magpie-tts-server', 'MagpieTTSServer')()"]
    TTSTransform["NVIDIA_TTS_URL = <br/>os.getenv() or <br/>tts_instance.api.get_web_url()"]
    
    ModuleInit --> ASRQuery
    ASRQuery --> ASRTransform
    ModuleInit --> LLMQuery
    LLMQuery --> LLMTransform
    ModuleInit --> TTSQuery
    TTSQuery --> TTSTransform
```

**Key Implementation Details:**

1. **ASR Service Discovery** [pipecat_bots/modal/bot_modal.py:54-55]():
   - Instantiates the `NemotronASRModel` class from the `nemotron-asr-server` deployment.
   - Transforms the URL from HTTPS to WSS protocol for WebSocket connections.
   - The `()` at the end of line 54 creates an instance, providing access to the `api` attribute.

2. **LLM Service Discovery** [pipecat_bots/modal/bot_modal.py:56-61]():
   - References the `serve` function from the `nemotron-nano-vllm` deployment.
   - Appends `/v1` to the base URL for OpenAI-compatible API compatibility.
   - Sets default model to `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16`.

3. **TTS Service Discovery** [pipecat_bots/modal/bot_modal.py:63-64]():
   - Instantiates the `MagpieTTSServer` class from the `magpie-tts-server` deployment.
   - Uses the HTTPS URL directly (TTS WebSocket connection is upgraded from HTTPS).

**Sources:** [pipecat_bots/modal/bot_modal.py:54-64]()

---

## Pipeline Architecture

The `bot_modal` pipeline follows a linear sequence using standard and custom Pipecat processors. The key difference is in service connectivity, not pipeline structure.

### Complete Pipeline Flow

```mermaid
graph TB
    TransportInput["transport.input()<br/>Audio ingestion"]
    RTVI["RTVIProcessor<br/>config=RTVIConfig(config=[])"]
    STT["NVidiaWebSocketSTTService<br/>url=NVIDIA_ASR_URL<br/>sample_rate=16000"]
    ContextUser["context_aggregator.user()<br/>LLMContextAggregatorPair"]
    LLM["OpenAILLMService<br/>base_url=NVIDIA_LLM_URL<br/>model=NVIDIA_LLM_MODEL<br/>enable_thinking=False"]
    SentAgg["SentenceAggregator<br/>Custom implementation"]
    TTS["MagpieWebSocketTTSService<br/>server_url=NVIDIA_TTS_URL<br/>voice='aria'<br/>use_adaptive_mode=True"]
    V2V["V2VMetricsProcessor<br/>vad_stop_secs=0.2"]
    TransportOutput["transport.output()<br/>Audio output"]
    ContextAsst["context_aggregator.assistant()<br/>LLMContextAggregatorPair"]
    
    TransportInput --> RTVI
    RTVI --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> SentAgg
    SentAgg --> TTS
    TTS --> V2V
    V2V --> TransportOutput
    TransportOutput --> ContextAsst
```

**Pipeline Components:**

| Processor | Class | Key Configuration | Purpose |
|-----------|-------|-------------------|---------|
| Transport Input | `transport.input()` | VAD: `stop_secs=0.2`<br/>Turn: `LocalSmartTurnAnalyzerV3` | Receives audio from client |
| RTVI | `RTVIProcessor` | Empty config | Client protocol handler |
| STT | `NVidiaWebSocketSTTService` | `sample_rate=16000` | Streaming ASR via WebSocket |
| User Context | `LLMContextAggregatorPair.user()` | Shared context | Adds user message to history |
| LLM | `OpenAILLMService` | `enable_thinking=False` | vLLM inference via OpenAI API |
| Sentence Aggregator | `SentenceAggregator` | Custom flush behavior | Extracts complete sentences for TTS |
| TTS | `MagpieWebSocketTTSService` | `use_adaptive_mode=True`<br/>`streaming_preset="conservative"` | Text-to-speech synthesis |
| V2V Metrics | `V2VMetricsProcessor` | `vad_stop_secs=0.2` | Measures voice-to-voice latency |
| Transport Output | `transport.output()` | - | Sends audio to client |
| Assistant Context | `LLMContextAggregatorPair.assistant()` | Shared context | Adds bot response to history |

**Sources:** [pipecat_bots/modal/bot_modal.py:166-179]()

---

## Service Integration Details

### ASR Service Configuration

The ASR service uses `NVidiaWebSocketSTTService` with a dynamically discovered WebSocket URL:

```
Connection: wss://<modal-deployment-url>
Sample Rate: 16000 Hz
Audio Format: 16-bit PCM
```

**Key parameters** [pipecat_bots/modal/bot_modal.py:102-105]():
- `url`: Discovered via Modal SDK or `NVIDIA_ASR_URL` environment variable.
- `sample_rate`: 16000 Hz (required by Nemotron Speech ASR).

**Sources:** [pipecat_bots/modal/bot_modal.py:101-105]()

### LLM Service Configuration

The LLM service uses `OpenAILLMService` to connect to vLLM's OpenAI-compatible API:

```mermaid
graph LR
    OpenAIService["OpenAILLMService"]
    VLLMEndpoint["vLLM Endpoint<br/>/v1/chat/completions"]
    ThinkingDisabled["extra_body:<br/>chat_template_kwargs:<br/>enable_thinking: False"]
    
    OpenAIService -->|"POST"| VLLMEndpoint
    OpenAIService -->|"configure"| ThinkingDisabled
```

**Critical Configuration** [pipecat_bots/modal/bot_modal.py:121-134]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `api_key` | `NVIDIA_LLM_API_KEY` (default: "not-needed") | Authentication (not required for Modal deployments). |
| `base_url` | `NVIDIA_LLM_URL` (discovered + `/v1`) | OpenAI-compatible endpoint. |
| `model` | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | Model identifier for vLLM. |
| `extra_body.chat_template_kwargs.enable_thinking` | `False` | Disables reasoning mode for faster responses. |

**Sources:** [pipecat_bots/modal/bot_modal.py:120-135]()

### TTS Service Configuration

The TTS service uses `MagpieWebSocketTTSService` with adaptive mode enabled:

**Configuration** [pipecat_bots/modal/bot_modal.py:108-117]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `server_url` | Discovered Modal URL | WebSocket connection endpoint. |
| `voice` | `"aria"` | Voice preset. |
| `language` | `"en"` | Language code. |
| `streaming_preset` | `"conservative"` | Balances quality and latency. |
| `use_adaptive_mode` | `True` | Enables first-segment streaming. |

**Sources:** [pipecat_bots/modal/bot_modal.py:107-119]()

---

## VAD and Turn-Taking Configuration

The bot uses identical VAD and turn-taking configuration across all transport types (Daily, Twilio, WebRTC):

```mermaid
graph TB
    TransportParams["transport_params dict<br/>Lines 70-89"]
    
    subgraph "All Transports"
        SileroVAD["SileroVADAnalyzer<br/>params=VADParams(stop_secs=0.2)"]
        SmartTurn["LocalSmartTurnAnalyzerV3<br/>params=SmartTurnParams()"]
    end
    
    TransportParams --> DailyParams["DailyParams"]
    TransportParams --> TwilioParams["FastAPIWebsocketParams"]
    TransportParams --> WebRTCParams["TransportParams"]
    
    DailyParams --> SileroVAD
    TwilioParams --> SileroVAD
    WebRTCParams --> SileroVAD
    
    DailyParams --> SmartTurn
    TwilioParams --> SmartTurn
    WebRTCParams --> SmartTurn
```

**VAD Configuration:**
- Analyzer: `SileroVADAnalyzer` (Silero VAD model).
- `stop_secs`: 0.2 seconds of silence required to detect end of speech.
- This same value is used by `V2VMetricsProcessor` [pipecat_bots/modal/bot_modal.py:138]() to ensure consistent latency measurements.

**Turn-Taking:**
- Analyzer: `LocalSmartTurnAnalyzerV3` (see [7.5.1]() for details).
- Uses default `SmartTurnParams`.

**Sources:** [pipecat_bots/modal/bot_modal.py:66-89]()

---

## System Prompt and Context Management

The bot initializes with a system prompt and a starter message to begin the conversation:

**System Prompt** [pipecat_bots/modal/bot_modal.py:140-151]():
```
You are a helpful AI assistant running on an NVIDIA DGX Spark.
You are built with Nemotron Three Nano, a large language model developed by NVIDIA.
Your goal is to have a natural conversation with the user.
Keep your responses concise and conversational since they will be spoken aloud.
Avoid special characters. Use only simple, plain text sentences.
Always punctuate your responses using standard sentence punctuation: commas, periods, question marks, exclamation points, etc.
Always spell out numbers as words.
```

**Context Management** [pipecat_bots/modal/bot_modal.py:159-161]():
- `LLMContext`: Stores the conversation history as OpenAI-formatted messages.
- `LLMContextAggregatorPair`: Manages dual aggregation (user messages before LLM, assistant messages after output).
- `SentenceAggregator`: Custom implementation that flushes on `LLMFullResponseEndFrame` (see [7.5.3]()).

**Sources:** [pipecat_bots/modal/bot_modal.py:140-161]()

---

## Event Handlers

The bot implements two critical event handlers for lifecycle management:

### RTVI Client Ready Handler

```mermaid
graph LR
    ClientReady["on_client_ready event"]
    LogReady["logger.info('RTVI client ready')"]
    SetReady["rtvi.set_bot_ready()"]
    QueueFrame["task.queue_frames([LLMRunFrame()])"]
    
    ClientReady --> LogReady
    LogReady --> SetReady
    SetReady --> QueueFrame
```

**Handler** [pipecat_bots/modal/bot_modal.py:191-195]():
1. Logs client ready status.
2. Signals bot readiness to the RTVI client.
3. Queues an `LLMRunFrame` to trigger the initial LLM response.

### Client Disconnected Handler

```mermaid
graph LR
    ClientDisconnect["on_client_disconnected event"]
    LogDisconnect["logger.info('Client disconnected')"]
    CancelTask["task.cancel()"]
    
    ClientDisconnect --> LogDisconnect
    LogDisconnect --> CancelTask
```

**Handler** [pipecat_bots/modal/bot_modal.py:197-200]():
1. Logs disconnection.
2. Cancels the pipeline task, triggering cleanup.

**Sources:** [pipecat_bots/modal/bot_modal.py:191-200]()

---

## Usage and Deployment

### Running the Bot Locally

The bot is designed to run on the local machine while connecting to Modal-deployed services:

**Prerequisites:**
1. Modal CLI installed and authenticated: `modal token new`.
2. Modal services deployed.
3. Python environment with `uv` installed.

**Command-line usage** [pipecat_bots/modal/bot_modal.py:13-16]():

```bash
# Using default transport (determined by environment)
uv run pipecat_bots/modal/bot_modal.py

# Using Daily transport (cloud room)
uv run pipecat_bots/modal/bot_modal.py -t daily

# Using WebRTC transport (local testing)
uv run pipecat_bots/modal/bot_modal.py -t webrtc
```

### Environment Variables

Override discovered URLs by setting environment variables [pipecat_bots/modal/bot_modal.py:6-11]():

| Variable | Purpose | Example |
|----------|---------|---------|
| `NVIDIA_ASR_URL` | Override ASR endpoint | `wss://custom-asr.modal.run` |
| `NVIDIA_LLM_URL` | Override LLM endpoint | `https://custom-llm.modal.run/v1` |
| `NVIDIA_LLM_MODEL` | Override model name | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` |
| `NVIDIA_LLM_API_KEY` | LLM API key | `not-needed` (default) |
| `NVIDIA_TTS_URL` | Override TTS endpoint | `https://custom-tts.modal.run` |

**Sources:** [pipecat_bots/modal/bot_modal.py:6-16](), [pipecat_bots/modal/bot_modal.py:92-99]()

---

## Entry Point and Main Function

The bot uses Pipecat's standard runner pattern:

```mermaid
graph TB
    Main["__main__ block<br/>Line 212"]
    PipecatMain["pipecat.runner.run.main()"]
    BotFunc["bot(runner_args)<br/>Lines 206-209"]
    CreateTransport["create_transport(runner_args, transport_params)"]
    RunBot["run_bot(transport, runner_args)<br/>Lines 92-203"]
    
    Main -->|"calls"| PipecatMain
    PipecatMain -->|"invokes"| BotFunc
    BotFunc -->|"creates"| CreateTransport
    CreateTransport -->|"passes to"| RunBot
```

**Main Entry Point** [pipecat_bots/modal/bot_modal.py:212-215]():
- Uses `if __name__ == "__main__"` guard.
- Imports and calls `pipecat.runner.run.main()`.
- Pipecat's main handles argument parsing and calls the `bot()` function.

**Bot Function** [pipecat_bots/modal/bot_modal.py:206-209]():
- Compatible with Pipecat runner interface.
- Creates transport based on command-line arguments via `create_transport`.
- Delegates to `run_bot()` for pipeline setup.

**Run Bot Function** [pipecat_bots/modal/bot_modal.py:92-203]():
- Initializes all services (STT, LLM, TTS) using the discovered URLs.
- Constructs the pipeline and registers event handlers.

**Sources:** [pipecat_bots/modal/bot_modal.py:92-215]()

---

# Page: Pipeline Components

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/magpie_http_tts.py](pipecat_bots/magpie_http_tts.py)
- [pipecat_bots/nvidia_stt.py](pipecat_bots/nvidia_stt.py)
- [pipecat_bots/sentence_buffer.py](pipecat_bots/sentence_buffer.py)
- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)

</details>



This page documents the reusable pipeline processors used across bot implementations in the Nemotron voice agent system. These components are composed in linear pipelines to orchestrate the flow of audio, text, and control frames between services.

For details on specific bot pipeline architectures, see [Bot Architecture Overview](#7.1), [bot_interleaved_streaming](#7.2), and [bot_vllm](#7.3). For service-specific implementations, refer to [Services Deep Dive](#6).

## Overview

Pipeline components in the Pipecat framework are subclasses of `FrameProcessor` that implement frame-based processing. Each component receives frames from upstream processors, performs processing, and pushes frames downstream. The bot implementations compose these processors into linear pipelines that handle the complete voice-to-voice conversation flow.

### Component Categories

The system uses four categories of pipeline components:

| Category | Purpose | Key Components |
|----------|---------|----------------|
| **Input Processing** | Audio capture, protocol handling | `RTVIProcessor`, `SileroVADAnalyzer`, `LocalSmartTurnAnalyzerV3` |
| **Transcription/Synthesis** | Speech-to-text, text-to-speech | `NVidiaWebSocketSTTService`, `MagpieWebSocketTTSService`, `MagpieHTTPTTSService` |
| **Context Management** | Conversation history, LLM state | `LLMContext`, `LLMContextAggregatorPair` |
| **Metrics/Utilities** | Performance tracking, buffering | `V2VMetricsProcessor`, `SentenceBuffer`, `SentenceAggregator` |

Sources: [pipecat_bots/nvidia_stt.py:37-50](), [pipecat_bots/magpie_http_tts.py:31-36](), [pipecat_bots/v2v_metrics.py:18-27]()

## Pipeline Topology

The following diagram shows the standard pipeline topology used across bot implementations. Components are arranged in a linear flow from audio input to audio output, with parallel branches for recording and context updates.

```mermaid
graph LR
    subgraph "Input Layer"
        AudioIn["Audio Input<br/>(User Speech)"]
        Transport["Transport<br/>(Daily/Twilio/WebRTC)"]
    end
    
    subgraph "Protocol & Detection"
        RTVI["RTVIProcessor<br/>Client Protocol"]
        VAD["SileroVADAnalyzer<br/>Voice Activity"]
        SmartTurn["LocalSmartTurnAnalyzerV3<br/>Turn Management"]
    end
    
    subgraph "Core Processing"
        STT["NVidiaWebSocketSTTService<br/>ASR Integration"]
        ContextUser["LLMContextAggregatorPair.user()<br/>Update History"]
        LLM["LLM Service<br/>(LlamaCppBufferedLLMService or vLLM)"]
        Sentence["SentenceBuffer/Aggregator<br/>Extract Sentences"]
        TTS["Magpie TTS Service<br/>(WebSocket or HTTP)"]
    end
    
    subgraph "Output & Metrics"
        V2V["V2VMetricsProcessor<br/>Latency Tracking"]
        TransportOut["Transport Output"]
        ContextAsst["LLMContextAggregatorPair.assistant()<br/>Update History"]
    end
    
    AudioIn --> Transport
    Transport --> RTVI
    RTVI --> VAD
    VAD --> SmartTurn
    SmartTurn --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> Sentence
    Sentence --> TTS
    TTS --> V2V
    V2V --> TransportOut
    TransportOut --> ContextAsst
```

Sources: [pipecat_bots/nvidia_stt.py:164-182](), [pipecat_bots/v2v_metrics.py:40-77](), [pipecat_bots/sentence_buffer.py:11-28]()

## Frame Processing Model

Each pipeline component processes frames that flow through the pipeline. Frames represent discrete units of data or control signals. The table below shows common frame types and which components handle them:

| Frame Type | Direction | Processed By | Purpose |
|------------|-----------|--------------|---------|
| `AudioRawFrame` | Downstream | `Transport`, `VAD`, `STT` | Raw audio data (PCM) [pipecat_bots/nvidia_stt.py:145-162]() |
| `TranscriptionFrame` | Downstream | `STT` → `ContextAggregator` | Transcribed text from ASR [pipecat_bots/nvidia_stt.py:23-26]() |
| `LLMMessagesFrame` | Downstream | `ContextAggregator` → `LLM` | Messages for LLM inference |
| `TextFrame` | Downstream | `LLM` → `SentenceAggregator` → `TTS` | Generated text chunks |
| `TTSAudioRawFrame` | Downstream | `TTS` → `V2VMetrics` → `Transport` | Synthesized speech audio [pipecat_bots/magpie_http_tts.py:171-175]() |
| `VADUserStoppedSpeakingFrame` | Downstream | `VAD` → `V2VMetrics` | Signal to start V2V timing [pipecat_bots/v2v_metrics.py:44-46]() |
| `BotStartedSpeakingFrame` | Downstream | `TTS` → `V2VMetrics` | Signal to end V2V timing [pipecat_bots/v2v_metrics.py:48-52]() |

Sources: [pipecat_bots/nvidia_stt.py:18-30](), [pipecat_bots/v2v_metrics.py:7-13](), [pipecat_bots/magpie_http_tts.py:18-24]()

## Component Implementations

### STT Service (NVIDIA Parakeet)

The `NVidiaWebSocketSTTService` connects to the NVIDIA Parakeet ASR server. It implements a critical frame ordering fix to ensure `TranscriptionFrame` arrives at the aggregator before `UserStoppedSpeakingFrame`, preventing aggregation timeouts [pipecat_bots/nvidia_stt.py:167-170]().

It also handles "hard resets" on stop or cancel to ensure any remaining buffered audio is transcribed [pipecat_bots/nvidia_stt.py:115-131]().

Sources: [pipecat_bots/nvidia_stt.py:37-50](), [pipecat_bots/nvidia_stt.py:164-182]()

### TTS Service (Magpie HTTP)

The `MagpieHTTPTTSService` provides a lightweight HTTP client for speech synthesis. It fetches server configuration (like sample rate) on the first request [pipecat_bots/magpie_http_tts.py:84-108](). It supports PCM output and reports duration and sample rate via custom headers [pipecat_bots/magpie_http_tts.py:160-169]().

Sources: [pipecat_bots/magpie_http_tts.py:31-82](), [pipecat_bots/magpie_http_tts.py:114-189]()

### Sentence Buffer

The `SentenceBuffer` is used by the buffered LLM service to manage text accumulation. It extracts text at complete sentence boundaries using regex patterns like `[.!?]["\'\)]*\s` [pipecat_bots/sentence_buffer.py:81-83]().

If a token limit is reached, it can force extraction at the "best" available boundary (sentence, clause, or word) to maintain natural TTS prosody [pipecat_bots/sentence_buffer.py:100-114]().

Sources: [pipecat_bots/sentence_buffer.py:11-28](), [pipecat_bots/sentence_buffer.py:62-98](), [pipecat_bots/sentence_buffer.py:100-159]()

### V2V Metrics Processor

The `V2VMetricsProcessor` measures the end-to-end response time from when the user stops speaking to when the bot starts. It accounts for the VAD silence detection delay by adding `vad_stop_secs` to the measured frame-to-frame interval [pipecat_bots/v2v_metrics.py:18-35]().

Sources: [pipecat_bots/v2v_metrics.py:18-38](), [pipecat_bots/v2v_metrics.py:40-77]()

## Summary of Key Components

| Component | Class | File Reference | Purpose |
|-----------|-------|----------------|---------|
| STT Service | `NVidiaWebSocketSTTService` | [pipecat_bots/nvidia_stt.py:37]() | NVIDIA Parakeet ASR integration |
| TTS Service | `MagpieHTTPTTSService` | [pipecat_bots/magpie_http_tts.py:31]() | Magpie TTS HTTP integration |
| Sentence Buffer | `SentenceBuffer` | [pipecat_bots/sentence_buffer.py:11]() | Boundary-aware text accumulation |
| V2V Metrics | `V2VMetricsProcessor` | [pipecat_bots/v2v_metrics.py:18]() | Voice-to-voice latency tracking |

For detailed documentation on specific component categories, see:
- [VAD and SmartTurn](#7.5.1) — Explaining voice activity and turn-taking logic.
- [Context Management](#7.5.2) — Detail `LLMContext` and aggregator pairs.
- [Sentence Aggregation](#7.5.3) — Role of `SentenceBuffer` and `SentenceAggregator`.
- [Metrics and Monitoring](#7.5.4) — Documenting `V2VMetricsProcessor` and TTFB tracking.

---

# Page: VAD and SmartTurn

# VAD and SmartTurn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_simple_vad.py](pipecat_bots/bot_simple_vad.py)

</details>



## Purpose and Scope

This document explains the Voice Activity Detection (VAD) and turn-taking mechanisms used in the Nemotron voice agent pipeline. These components are responsible for detecting when users start and stop speaking, and for determining when the user has finished their conversational turn, enabling responsive and natural conversation flow.

For information about how VAD timing relates to ASR reset mechanisms, see [6.1.2. Reset Mechanisms (Soft vs Hard)](). For details about voice-to-voice latency measurement that uses the same VAD timing parameters, see [10.1. Voice-to-Voice Latency]().

---

## Overview

Voice Activity Detection and turn management are critical for creating natural conversational experiences. The system uses two complementary analyzers:

| Component | Implementation | Role |
|-----------|---------------|------|
| **Voice Activity Detection** | `SileroVADAnalyzer` | Detects speech vs. silence in audio stream |
| **Turn Management** | `LocalSmartTurnAnalyzerV3` | Determines when user has finished their turn |

Both analyzers are configured at the transport layer and operate on the audio stream before it reaches the Speech-to-Text (STT) processor. They work together to trigger transcription finalization and LLM response generation at appropriate conversation boundaries.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:32-34](), [pipecat_bots/bot_interleaved_streaming.py:116-117]()

---

## Voice Activity Detection with SileroVADAnalyzer

### Configuration

The VAD analyzer is implemented using `SileroVADAnalyzer`, which uses the Silero VAD model for speech/silence classification. The critical configuration parameter is `stop_secs`, which defines the duration of continuous silence required to consider a speech segment ended.

```python
vad_analyzer = SileroVADAnalyzer(params=VADParams(stop_secs=VAD_STOP_SECS))
```

**Default Configuration:**
- **stop_secs:** 0.2 seconds (Standard) or 0.8 seconds (Conservative/Simple VAD) [pipecat_bots/bot_interleaved_streaming.py:82](), [pipecat_bots/bot_simple_vad.py:56]()
- **Model:** Silero VAD (lightweight, GPU-accelerated) [pipecat_bots/bot_interleaved_streaming.py:34]()
- **Sample Rate:** Matches transport (typically 16kHz for STT) [pipecat_bots/bot_interleaved_streaming.py:146]()

The `stop_secs=0.2` value is used consistently across most bot implementations and is also used by `V2VMetricsProcessor` to ensure consistent timing measurements [pipecat_bots/bot_interleaved_streaming.py:164]().

### VAD State Machine

```mermaid
stateDiagram-v2
    [*] --> Silence: "Initial State"
    Silence --> Speaking: "Speech Detected"
    Speaking --> Speaking: "Continue Speaking"
    Speaking --> QuietPeriod: "Silence Detected"
    QuietPeriod --> Speaking: "Speech Resumes<br/>(< 0.2s elapsed)"
    QuietPeriod --> Silence: "0.2s Continuous Silence"
    Silence --> [*]: "End of Conversation"
    
    note right of QuietPeriod
        Timer: 0.2s countdown
        If speech resumes before
        timer expires, reset to
        Speaking state
    end note
    
    note right of Silence
        Triggers:
        - SmartTurn analysis
        - ASR soft reset
        - Potential turn end
    end note
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:82](), [pipecat_bots/bot_interleaved_streaming.py:116]()

---

## Turn Management with LocalSmartTurnAnalyzerV3

### Purpose

While VAD detects basic speech/silence boundaries, `LocalSmartTurnAnalyzerV3` implements more sophisticated turn-taking logic. It analyzes the pattern of speech and silence to determine whether the user has truly finished their conversational turn, or if they're just pausing mid-thought [pipecat_bots/bot_interleaved_streaming.py:33]().

```python
turn_analyzer = LocalSmartTurnAnalyzerV3(params=SmartTurnParams())
```

### Turn Detection Logic

The SmartTurn analyzer evaluates multiple factors beyond simple silence duration:

- **Silence Duration:** Works with the 0.2s VAD threshold [pipecat_bots/bot_interleaved_streaming.py:116-117]()
- **Prosodic Patterns:** Analyzes pitch and energy contours.
- **Speech Context:** Considers the history of recent utterances.
- **Interruption Handling:** Detects and manages user interruptions.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:32-33](), [pipecat_bots/bot_interleaved_streaming.py:117]()

### Turn Decision Flow

```mermaid
flowchart TD
    VAD["SileroVADAnalyzer<br/>Detects 0.2s Silence"]
    SmartTurn["LocalSmartTurnAnalyzerV3<br/>Analyze Turn Context"]
    SoftReset["ASR Soft Reset<br/>finalize=False<br/>~0ms latency"]
    Evaluate{"User Turn<br/>Complete?"}
    HardReset["ASR Hard Reset<br/>finalize=True<br/>~50-100ms latency"]
    Continue["Continue Listening"]
    LLM["Trigger LLM<br/>Response Generation"]
    
    VAD --> SoftReset
    SoftReset --> SmartTurn
    SmartTurn --> Evaluate
    Evaluate -->|"Yes"| HardReset
    Evaluate -->|"No (mid-thought)"| Continue
    HardReset --> LLM
    Continue --> VAD
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:116-117](), [pipecat_bots/bot_interleaved_streaming.py:144-147]()

---

## Transport Layer Integration

### Configuration Across Transport Types

Both VAD and SmartTurn analyzers are configured at the transport layer, not as separate processors in the pipeline. This configuration is identical across all three supported transport types in `bot_interleaved_streaming.py`:

| Transport | Class | Configuration Location |
|-----------|-------|----------------------|
| **Daily** | `DailyParams` | [pipecat_bots/bot_interleaved_streaming.py:113-118]() |
| **Twilio** | `FastAPIWebsocketParams` | [pipecat_bots/bot_interleaved_streaming.py:119-124]() |
| **WebRTC** | `TransportParams` | [pipecat_bots/bot_interleaved_streaming.py:125-130]() |

### Simple VAD Alternative

For testing purposes, `bot_simple_vad.py` uses a longer silence threshold (800ms) and omits the `turn_analyzer` entirely to provide a more conservative, logic-free turn detection [pipecat_bots/bot_simple_vad.py:5-6]().

```python
# bot_simple_vad.py configuration
vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.8))
# NO turn_analyzer
```

**Sources:** [pipecat_bots/bot_simple_vad.py:52-71]()

---

## Pipeline Position and Data Flow

### Architectural Position

```mermaid
graph LR
    AudioIn["User Audio<br/>Input Stream"]
    Transport["Transport Layer<br/>(Daily/Twilio/WebRTC)"]
    VAD["SileroVADAnalyzer<br/>stop_secs: 0.2"]
    SmartTurn["LocalSmartTurnAnalyzerV3<br/>Turn Detection"]
    RTVI["RTVIProcessor<br/>Client Protocol"]
    STT["NVidiaWebSocketSTTService<br/>ASR Integration"]
    Context["LLMContextAggregator.user<br/>Update History"]
    
    AudioIn --> Transport
    Transport --> VAD
    VAD --> SmartTurn
    SmartTurn --> RTVI
    RTVI --> STT
    STT --> Context
    
    VAD -.control.-> STT
    SmartTurn -.control.-> STT
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:226-236](), [pipecat_bots/bot_simple_vad.py:135-146]()

### Control Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Transport
    participant VAD as SileroVADAnalyzer
    participant SmartTurn as LocalSmartTurnAnalyzerV3
    participant ASR as NVidiaWebSocketSTTService
    
    User->>Transport: "Audio Stream"
    Transport->>VAD: "Audio Frames"
    
    VAD->>VAD: "Detect Speech Start"
    VAD->>ASR: "Enable Audio Streaming"
    ASR->>ASR: "Process Audio Chunks"
    
    Note over User: Continues speaking...
    
    User->>Transport: "Silence (0.2s)"
    Transport->>VAD: "Audio Frames (silence)"
    VAD->>VAD: "Detect Silence Threshold"
    
    VAD->>ASR: "Soft Reset (finalize=False)"
    ASR-->>VAD: "Quick Response (~0ms)"
    
    VAD->>SmartTurn: "Silence Event"
    SmartTurn->>SmartTurn: "Analyze Turn Context"
    
    alt Turn Complete
        SmartTurn->>ASR: "Hard Reset (finalize=True)"
        ASR->>ASR: "Add Padding & Finalize"
        ASR-->>SmartTurn: "Complete Transcript"
        SmartTurn->>Pipeline: "Trigger LLM Generation"
    else Mid-Thought Pause
        SmartTurn->>VAD: "Continue Monitoring"
        Note over SmartTurn: User may resume speaking
    end
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:116-117](), [pipecat_bots/bot_interleaved_streaming.py:144-147]()

---

## Shared VAD Timing with V2VMetricsProcessor

### Consistent Timing Boundaries

The `VAD_STOP_SECS` value is shared between the VAD analyzer and the voice-to-voice metrics processor to ensure consistent timing measurements [pipecat_bots/bot_interleaved_streaming.py:82]():

```python
# Configuration constant used in multiple places
VAD_STOP_SECS = 0.2

# VAD analyzer configuration
vad_analyzer = SileroVADAnalyzer(params=VADParams(stop_secs=VAD_STOP_SECS))

# V2V metrics processor using same timing
v2v_metrics = V2VMetricsProcessor(vad_stop_secs=VAD_STOP_SECS)
```

This ensures that the "user finished speaking" timestamp used by VAD for turn detection matches the timestamp used by `V2VMetricsProcessor` for measuring end-to-end latency [pipecat_bots/bot_interleaved_streaming.py:164]().

---

## Implementation Summary

| Bot Variant | VAD Threshold | Turn Analyzer | Use Case |
|-------------|---------------|---------------|----------|
| `bot_interleaved_streaming.py` | 0.2s | `LocalSmartTurnAnalyzerV3` | Lowest latency production |
| `bot_simple_vad.py` | 0.8s | None | ASR accuracy testing |

These mechanisms enable the system to achieve typical voice-to-voice latencies of 1-2 seconds for the interleaved streaming variant, with natural, responsive turn-taking behavior [pipecat_bots/bot_interleaved_streaming.py:164]().

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:112-131](), [pipecat_bots/bot_simple_vad.py:52-71]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)

</details>



This page documents the context management system used in Pipecat bots to maintain conversation history and manage LLM prompts. Context management is implemented through two primary classes from the Pipecat framework: `LLMContext` and `LLMContextAggregatorPair`. These components ensure that the LLM has access to the full conversation history while automatically updating that history as the conversation progresses.

For information about how the LLM services process these contexts, see [LLM Service Architecture](#6.3). For details on the overall pipeline flow, see [Bot Architecture Overview](#7.1).

## Purpose and Responsibilities

The context management system serves three critical functions:

1.  **Conversation Memory**: Maintains the full history of messages exchanged between user and assistant.
2.  **Prompt Engineering**: Provides the system prompt that defines the bot's behavior and capabilities.
3.  **Automatic Updates**: Transparently updates the context as new user inputs arrive and assistant responses are generated.

The context flows through the pipeline in a specific pattern: user speech is transcribed by STT, aggregated into the context by the user aggregator, passed to the LLM for response generation, and finally updated with the assistant's response by the assistant aggregator.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:41-42](), [pipecat_bots/bot_vllm.py:34-35]()

## Core Components

### LLMContext

`LLMContext` is a data container that holds the conversation messages in the standard OpenAI message format. It is initialized with an array of message dictionaries, each containing a `role` field (`"system"`, `"user"`, or `"assistant"`) and a `content` field with the message text.

**LLMContext Message Structure**

```mermaid
classDiagram
    class LLMContext {
        +messages: List[Dict]
        +__init__(messages)
    }
    
    class Message {
        +role: str
        +content: str
    }
    
    LLMContext "1" *-- "many" Message : "contains"
    
    note for Message "role: 'system' | 'user' | 'assistant'"
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:204](), [pipecat_bots/bot_vllm.py:156]()

### LLMContextAggregatorPair

`LLMContextAggregatorPair` is a composite processor that creates two linked pipeline processors: a user aggregator and an assistant aggregator. Both share the same underlying `LLMContext` instance, ensuring consistency across the pipeline.

**LLMContextAggregatorPair Architecture**

```mermaid
graph TB
    subgraph "LLMContextAggregatorPair"
        ["SharedContext"]
        ["UserAgg"]
        ["AssistantAgg"]
    end
    
    "UserAgg" --> "SharedContext"
    "AssistantAgg" --> "SharedContext"
    
    ["NVidiaWebSocketSTTService"] --> "UserAgg"
    "UserAgg" --> ["LlamaCppBufferedLLMService/OpenAILLMService"]
    ["LlamaCppBufferedLLMService/OpenAILLMService"] --> ["MagpieWebSocketTTSService"]
    ["MagpieWebSocketTTSService"] --> "AssistantAgg"
    
    note1["Emits LLMMessagesFrame<br/>with updated context"]
    note2["Updates context with<br/>assistant response"]
    
    "UserAgg" -.-> note1
    "AssistantAgg" -.-> note2
```

The pair is created with a single context instance and produces two processors that are placed at different positions in the pipeline:

| Component | Pipeline Position | Function |
|-----------|------------------|----------|
| `context_aggregator.user()` | After STT, before LLM | Collects user transcripts and emits `LLMMessagesFrame` |
| `context_aggregator.assistant()` | After transport output | Updates context with assistant's generated response |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:205](), [pipecat_bots/bot_interleaved_streaming.py:230](), [pipecat_bots/bot_interleaved_streaming.py:242](), [pipecat_bots/bot_vllm.py:157](), [pipecat_bots/bot_vllm.py:168](), [pipecat_bots/bot_vllm.py:174]()

## Message Format and System Prompt

### Standard Message Structure

Each message in the context follows the OpenAI chat format:

```python
{
    "role": "system" | "user" | "assistant",
    "content": "<message text>"
}
```

### System Prompt Configuration

The system prompt defines the bot's personality, capabilities, and response constraints. Both bot implementations use similar system prompts that emphasize:

1.  **Identity**: "You are a helpful AI assistant running on an NVIDIA DGX Spark."
2.  **Model**: "You are built with Nemotron Three Nano."
3.  **Response Style**: Concise, conversational, plain text, and spelled-out numbers.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:185-202](), [pipecat_bots/bot_vllm.py:137-154]()

### Initial User Message

Both bots include an initial user message that triggers the greeting:

```python
{
    "role": "user",
    "content": "Say hello and ask how you can help."
}
```

This message is processed when the `LLMRunFrame` is queued after the RTVI client becomes ready, causing the bot to speak first.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:198-201](), [pipecat_bots/bot_vllm.py:150-153]()

## Context Flow Through Pipeline

### Pipeline Integration

The context management components integrate into the pipeline at specific points to ensure proper message flow and history updates:

**Context Update Sequence**

```mermaid
sequenceDiagram
    participant "User"
    participant STT as "NVidiaWebSocketSTTService"
    participant UserAgg as "context_aggregator.user()"
    participant Context as "LLMContext"
    participant LLM as "LlamaCppBufferedLLMService"
    participant TTS as "MagpieWebSocketTTSService"
    participant Transport as "Transport Output"
    participant AsstAgg as "context_aggregator.assistant()"
    
    "User"->>STT: "Audio stream"
    STT->>UserAgg: "TranscriptionFrame"
    UserAgg->>UserAgg: "Accumulate transcript"
    UserAgg->>Context: "Append user message"
    UserAgg->>LLM: "LLMMessagesFrame(context.messages)"
    
    LLM->>LLM: "Generate response"
    LLM->>TTS: "TextFrame (tokens)"
    TTS->>Transport: "AudioRawFrame (chunks)"
    Transport->>AsstAgg: "AudioRawFrame (passthrough)"
    
    Note over AsstAgg,Context: "Assistant aggregator intercepts<br/>text frames to build response"
    
    AsstAgg->>Context: "Append assistant message"
    AsstAgg->>AsstAgg: "Context updated for next turn"
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:226-243](), [pipecat_bots/bot_vllm.py:163-175]()

### Frame Types and Context Updates

The context aggregators respond to specific frame types:

| Frame Type | Handling Aggregator | Action |
|-----------|-------------------|--------|
| `TranscriptionFrame` | `user()` | Accumulates user speech into a message |
| `LLMMessagesFrame` | (Pipeline) | Carries full context to LLM |
| `TextFrame` | `assistant()` | Accumulates assistant response tokens |
| `LLMFullResponseEndFrame` | `assistant()` | Finalizes assistant message and updates context |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:230](), [pipecat_bots/bot_interleaved_streaming.py:242](), [pipecat_bots/bot_vllm.py:158]()

## Initialization and Lifecycle

### Context Creation Pattern

Both bot implementations follow the same initialization pattern:

**Context Initialization Flow**

```mermaid
graph LR
    ["Step1: Define messages array"]
    ["Step2: Create LLMContext"]
    ["Step3: Create LLMContextAggregatorPair"]
    ["Step4: Add user() to pipeline"]
    ["Step5: Add assistant() to pipeline"]
    
    ["Step1: Define messages array"] --> ["Step2: Create LLMContext"]
    ["Step2: Create LLMContext"] --> ["Step3: Create LLMContextAggregatorPair"]
    ["Step3: Create LLMContextAggregatorPair"] --> ["Step4: Add user() to pipeline"]
    ["Step3: Create LLMContextAggregatorPair"] --> ["Step5: Add assistant() to pipeline"]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:185-205](), [pipecat_bots/bot_interleaved_streaming.py:226-243]()

### First Turn Trigger

The initial greeting is triggered by queueing an `LLMRunFrame` when the RTVI client becomes ready:

```python
@rtvi.event_handler("on_client_ready")
async def on_client_ready(rtvi):
    logger.info("RTVI client ready")
    await rtvi.set_bot_ready()
    await task.queue_frames([LLMRunFrame()])
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:256-263](), [pipecat_bots/bot_vllm.py:188-192]()

## Context Timing and Latency

### ContextTimingWrapper

The `bot_interleaved_streaming.py` implementation includes a custom `ContextTimingWrapper` processor for V2V latency investigation.

**ContextTimingWrapper Flow**

```mermaid
graph LR
    ["context_aggregator.user()"]
    ["ContextTimingWrapper"]
    ["LlamaCppBufferedLLMService"]
    
    ["context_aggregator.user()"] -->|"LLMMessagesFrame"| ["ContextTimingWrapper"]
    ["ContextTimingWrapper"] -->|"Log timestamp"| ["LlamaCppBufferedLLMService"]
    
    note["Logs: 'ContextTiming: LLMMessagesFrame at {time}'"]
    ["ContextTimingWrapper"] -.-> note
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-67](), [pipecat_bots/bot_interleaved_streaming.py:231]()

## Usage Across Bot Variants

### bot_interleaved_streaming.py

- **Context**: Initialized at [line 204]().
- **Aggregator**: Created at [line 205]().
- **Pipeline positions**: `user()` at [line 230](), `assistant()` at [line 242]().

### bot_vllm.py

- **Context**: Initialized at [line 156]().
- **Aggregator**: Created at [line 157]().
- **Pipeline positions**: `user()` at [line 168](), `assistant()` at [line 174]().

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:204-242](), [pipecat_bots/bot_vllm.py:156-174]()

---

# Page: Sentence Aggregation

# Sentence Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.bot](Dockerfile.bot)
- [pipecat_bots/sentence_aggregator.py](pipecat_bots/sentence_aggregator.py)
- [pipecat_bots/sentence_buffer.py](pipecat_bots/sentence_buffer.py)

</details>



This document explains the sentence aggregation mechanism used in the bot pipeline to extract complete sentences from LLM output for delivery to TTS services. It covers the distinction between `SentenceBuffer` (used with buffered llama.cpp) and `SentenceAggregator` (used with vLLM), and details the custom `SentenceAggregator` implementation that fixes a critical buffering issue.

For information about the broader pipeline architecture, see [Bot Architecture Overview](). For details on specific bot implementations using these components, see [bot_interleaved_streaming]() and [bot_vllm]().

## Purpose and Role in the Pipeline

Sentence aggregation processors sit between the LLM service and TTS service in the bot pipeline. Their purpose is to accumulate text output from the LLM and emit complete sentences at appropriate boundaries, ensuring that TTS receives properly punctuated text segments that can be synthesized as natural-sounding speech units.

The choice between `SentenceBuffer` and `SentenceAggregator` depends on the LLM service architecture:

| Component | LLM Service | Streaming Pattern | Primary Use Case |
|-----------|-------------|-------------------|------------------|
| `SentenceBuffer` | `LlamaCppBufferedLLMService` | Sentence-boundary chunking | Single-GPU local deployment with buffered output |
| `SentenceAggregator` | `OpenAILLMService` (vLLM) | Token-by-token streaming | Multi-GPU cloud deployment with full response generation |

**Sources:** [pipecat_bots/sentence_aggregator.py:1-7](), [pipecat_bots/sentence_buffer.py:1-5]()

## Architecture Comparison

```mermaid
graph TB
    subgraph "Buffered_LLM_Path_(bot_interleaved_streaming)"
        LLM1["LlamaCppBufferedLLMService"]
        SB["SentenceBuffer"]
        LLM1 -->|"Pre-segmented chunks<br/>24/32 tokens at boundaries"| SB
        SB -->|"TextFrame per sentence"| TTS1["MagpieWebSocketTTSService<br/>(adaptive mode)"]
    end
    
    subgraph "vLLM_Path_(bot_vllm)"
        LLM2["OpenAILLMService<br/>(vLLM backend)"]
        SA["SentenceAggregator<br/>(Custom implementation)"]
        LLM2 -->|"Token-by-token stream<br/>Full response"| SA
        SA -->|"TextFrame per sentence<br/>LLMFullResponseEndFrame"| TTS2["MagpieWebSocketTTSService<br/>(batch mode)"]
    end
    
    subgraph "Key_Difference"
        Note1["SentenceBuffer: Internal logic for<br/>LlamaCppBufferedLLMService"]
        Note2["SentenceAggregator: Pipeline processor<br/>for token-by-token streams"]
    end
```

**Diagram:** Sentence aggregation paths in different bot architectures

**Sources:** [pipecat_bots/sentence_aggregator.py:19-25](), [pipecat_bots/sentence_buffer.py:11-28]()

## SentenceBuffer (Buffered LLM)

The `SentenceBuffer` class is a specialized utility used by `LlamaCppBufferedLLMService` to manage text accumulation and sentence-boundary extraction. Unlike the `SentenceAggregator` which is a Pipecat `FrameProcessor`, `SentenceBuffer` is a helper class that tracks both accumulated text and token counts to determine when to force extraction.

### Key Behaviors
- **extract_complete_sentences()**: Uses a regex pattern `[.!?]["\'\)]*\s` to find the last sentence boundary, returning complete sentences while keeping the incomplete tail in the buffer. [pipecat_bots/sentence_buffer.py:62-98]()
- **extract_at_boundary()**: A fallback mechanism used when the buffer exceeds token limits. It attempts to break at the best possible point in order of priority: sentence boundary, clause boundary (`, `, `; `, or `\n`), or word boundary (space). [pipecat_bots/sentence_buffer.py:100-159]()
- **Token Tracking**: Resets `token_count` to zero on every emit to simplify tracking across generation segments. [pipecat_bots/sentence_buffer.py:50-56]()

This approach enables interleaved streaming where TTS can begin synthesizing the first sentence while the LLM continues generating subsequent sentences, minimizing voice-to-voice latency.

**Sources:** [pipecat_bots/sentence_buffer.py:11-160]()

## Custom SentenceAggregator Implementation

The custom `SentenceAggregator` in `pipecat_bots/sentence_aggregator.py` addresses a critical bug in Pipecat's built-in aggregator where text without trailing punctuation would remain buffered when `LLMFullResponseEndFrame` arrived, causing the final sentence to never be sent to TTS.

### Class Structure

```mermaid
graph TB
    subgraph "SentenceAggregator_Class"
        Init["__init__()<br/>Initializes empty _aggregation buffer"]
        Process["process_frame(frame, direction)<br/>Main frame processing logic"]
        Buffer["self._aggregation: str<br/>Accumulates text fragments"]
    end
    
    subgraph "Frame_Type_Handling"
        Text["TextFrame<br/>Accumulate text<br/>Flush on sentence boundary"]
        Interim["InterimTranscriptionFrame<br/>Ignore (from STT)"]
        End["LLMFullResponseEndFrame<br/>Flush buffer and pass through"]
        Session["EndFrame<br/>Flush buffer and pass through"]
    end
    
    Process --> Text
    Process --> Interim
    Process --> End
    Process --> Session
    
    Text --> Buffer
    End --> Buffer
```

**Diagram:** SentenceAggregator class structure and frame routing

**Sources:** [pipecat_bots/sentence_aggregator.py:19-56]()

### Text Accumulation Logic

The aggregator maintains an internal `_aggregation` string buffer that accumulates text from `TextFrame` instances:

```python
if isinstance(frame, TextFrame):
    self._aggregation += frame.text
    if match_endofsentence(self._aggregation):
        await self.push_frame(TextFrame(self._aggregation))
        self._aggregation = ""
```

Each incoming `TextFrame` appends its text to the buffer. The `match_endofsentence()` function (from Pipecat utilities) checks for sentence-ending punctuation patterns. When a sentence boundary is detected, the accumulated text is emitted as a new `TextFrame` and the buffer is cleared. [pipecat_bots/sentence_aggregator.py:38-42]()

### LLM Response End Handling (Bug Fix)

The critical fix addresses the case where an LLM response ends without trailing punctuation:

```python
elif isinstance(frame, LLMFullResponseEndFrame):
    # Flush any remaining text when LLM response ends
    if self._aggregation:
        await self.push_frame(TextFrame(self._aggregation))
        self._aggregation = ""
    await self.push_frame(frame, direction)
```

When `LLMFullResponseEndFrame` arrives, the aggregator checks if any text remains in the buffer. If present, it immediately flushes the buffer as a `TextFrame`, ensuring the final text fragment is sent to TTS even without punctuation. The frame is then passed downstream to signal response completion. [pipecat_bots/sentence_aggregator.py:43-48]()

**Sources:** [pipecat_bots/sentence_aggregator.py:1-7](), [pipecat_bots/sentence_aggregator.py:43-48]()

## Frame Flow Sequence

```mermaid
sequenceDiagram
    participant LLM as "OpenAILLMService"
    participant SA as "SentenceAggregator"
    participant TTS as "MagpieWebSocketTTSService"
    
    Note over LLM,TTS: LLM begins streaming response
    
    LLM->>SA: TextFrame("Hello")
    SA->>SA: _aggregation = "Hello"
    Note over SA: No sentence boundary
    
    LLM->>SA: TextFrame(" there.")
    SA->>SA: _aggregation = "Hello there."
    SA->>SA: match_endofsentence() = True
    SA->>TTS: TextFrame("Hello there.")
    SA->>SA: _aggregation = ""
    
    LLM->>SA: TextFrame(" How can")
    SA->>SA: _aggregation = " How can"
    
    LLM->>SA: TextFrame(" I help?")
    SA->>SA: _aggregation = " How can I help?"
    SA->>SA: match_endofsentence() = True
    SA->>TTS: TextFrame(" How can I help?")
    SA->>SA: _aggregation = ""
    
    LLM->>SA: TextFrame(" Let me")
    SA->>SA: _aggregation = " Let me"
    
    Note over LLM: Response ends without punctuation
    LLM->>SA: LLMFullResponseEndFrame
    SA->>SA: Buffer contains " Let me"
    SA->>TTS: TextFrame(" Let me")
    Note over SA: CRITICAL: Flush before end frame
    SA->>SA: _aggregation = ""
    SA->>TTS: LLMFullResponseEndFrame
```

**Diagram:** Complete frame processing sequence showing bug fix in action

**Sources:** [pipecat_bots/sentence_aggregator.py:31-56]()

## Comparison Table

| Aspect | SentenceBuffer | SentenceAggregator |
|--------|----------------|-------------------|
| **Class Type** | Utility Class | Pipecat `FrameProcessor` |
| **LLM Service** | `LlamaCppBufferedLLMService` | `OpenAILLMService` (vLLM) |
| **Input Pattern** | Pre-segmented at boundaries | Token-by-token stream |
| **Boundary Logic** | Regex + Word/Clause fallback | `match_endofsentence()` |
| **Buffer Flushing** | Manual via LLM Service | Automatic on `LLMFullResponseEndFrame` |
| **TTS Mode** | Adaptive (streaming + batch) | Batch only |
| **Implementation** | `pipecat_bots/sentence_buffer.py` | `pipecat_bots/sentence_aggregator.py` |

**Sources:** [pipecat_bots/sentence_aggregator.py:1-56](), [pipecat_bots/sentence_buffer.py:1-160]()

## Key Design Decisions

### Why Custom Aggregator?

The custom `SentenceAggregator` was necessary because Pipecat's built-in version had a critical bug where text without trailing punctuation at the end of an LLM response would remain buffered indefinitely. This manifested as truncated bot responses where the final sentence or phrase would never be spoken. The fix adds explicit handling for `LLMFullResponseEndFrame` and `EndFrame`. [pipecat_bots/sentence_aggregator.py:4-6](), [pipecat_bots/sentence_aggregator.py:43-53]()

### SentenceBuffer Fallbacks

The `SentenceBuffer` is designed to be more robust for local inference where token generation might be slower. By including `extract_at_boundary()`, it ensures that even if the LLM fails to produce a full sentence, text is still emitted to TTS at clause or word boundaries to prevent long silences. [pipecat_bots/sentence_buffer.py:100-114]()

**Sources:** [pipecat_bots/sentence_aggregator.py:1-56](), [pipecat_bots/sentence_buffer.py:1-160]()

---

# Page: Metrics and Monitoring

# Metrics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2v-latency-testing.md](docs/v2v-latency-testing.md)
- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)

</details>



**Purpose**: Document the metrics collection and monitoring capabilities available in the bot pipelines, including voice-to-voice latency measurement, audio recording for post-conversation analysis, and built-in Pipecat framework metrics.

For performance optimization strategies using these metrics, see [Performance and Optimization](#10). For detailed benchmarking procedures and interpretation, see [Metrics and Benchmarking](#10.4).

---

## V2VMetricsProcessor

The `V2VMetricsProcessor` measures end-to-end voice-to-voice (V2V) latency by tracking the time from when a user stops speaking until the bot begins responding with audio. This is the most critical latency metric for conversational AI systems, as it directly impacts perceived responsiveness.

### Measurement Methodology

The processor uses the same VAD silence threshold (`vad_stop_secs`) as the VAD analyzer to ensure consistent timing boundaries. When the user stops speaking (detected by `vad_stop_secs` seconds of silence), the V2V timer starts. When the first audio output frame from TTS reaches the processor, the timer stops and the latency is logged.

### V2V Timing Logic Diagram

```mermaid
sequenceDiagram
    participant "User" as User
    participant "VAD" as SileroVADAnalyzer
    participant "STT" as NVidiaWebSocketSTTService
    participant "LLM" as LlamaCppBufferedLLMService
    participant "TTS" as MagpieWebSocketTTSService
    participant "V2V" as V2VMetricsProcessor
    
    Note over User,V2V: User speaking
    User->>VAD: Audio stream
    VAD->>STT: Audio frames
    
    Note over User,V2V: Silence detected
    VAD->>VAD: Silence threshold reached
    VAD->>V2V: "VADUserStoppedSpeakingFrame"
    Note over V2V: Start V2V timer (capture time.time())
    
    STT->>LLM: Final transcript
    LLM->>TTS: Generated text
    TTS->>V2V: "BotStartedSpeakingFrame" (first audio chunk)
    
    Note over V2V: Stop V2V timer
    V2V->>V2V: Calculate: v2v_time = (now - start) + vad_stop_secs
    Note over V2V: Log "V2VMetrics: ServerVoiceToVoice TTFB"
    V2V->>User: Audio output begins
```

**Sources**: [pipecat_bots/v2v_metrics.py:18-77](), [pipecat_bots/bot_interleaved_streaming.py:164](), [docs/v2v-latency-testing.md:136-146]()

### Configuration

The processor is instantiated with the VAD silence threshold parameter to ensure timing consistency. It adds this value to the measured frame-to-frame time to account for the physical silence duration required for detection [pipecat_bots/v2v_metrics.py:51-52]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad_stop_secs` | `float` | 0.2 | Silence duration that triggers user turn end (matches VAD config) |

**Implementation Example**:

The `V2VMetricsProcessor` is placed in the pipeline after TTS and before transport output [pipecat_bots/bot_interleaved_streaming.py:234]():

```python
# pipecat_bots/bot_interleaved_streaming.py:164
v2v_metrics = V2VMetricsProcessor(vad_stop_secs=VAD_STOP_SECS)

# Pipeline placement (lines 226-236)
pipeline_processors = [
    transport.input(),
    rtvi,
    stt,
    context_aggregator.user(),
    context_timing,
    llm,
    tts,
    v2v_metrics,  # Measures latency here
    transport.output(),
]
```

**Sources**: [pipecat_bots/v2v_metrics.py:29-38](), [pipecat_bots/bot_interleaved_streaming.py:164](), [pipecat_bots/bot_interleaved_streaming.py:226-236]()

### Typical Latency Ranges

Expected V2V latency varies by bot variant and LLM mode. Under optimized conditions (warm KV cache), the system achieves ~500ms average V2V latency [docs/v2v-latency-testing.md:157-162]().

| Metric | Min | P50 (Avg) | P90 | Max |
|--------|-----|-----------|-----|-----|
| ASR TTFB | 16ms | 18ms | 21ms | 24ms |
| LLM TTFB | 88ms | 162ms | 184ms | 205ms |
| TTS TTFB | 100ms | 107ms | 112ms | 113ms |
| **V2V TTFB** | **432ms** | **508ms** | **544ms** | **3463ms*** |

*\*Note: High max values are typically due to SmartTurn INCOMPLETE detection logic [docs/v2v-latency-testing.md:182]().*

**Sources**: [docs/v2v-latency-testing.md:157-162](), [docs/v2v-latency-testing.md:127-132]()

---

## Audio Recording with AudioBufferProcessor

The `AudioBufferProcessor` enables stereo recording of complete conversations for post-conversation analysis, debugging, and quality assessment. User audio is recorded on the left channel, bot audio on the right channel [pipecat_bots/bot_interleaved_streaming.py:168-184]().

### Recording Architecture

```mermaid
graph TB
    "transport.input()"["transport.input()"]
    "Pipeline"["Pipeline Processors<br/>(STT, LLM, TTS)"]
    "transport.output()"["transport.output()"]
    "AudioBufferProcessor"["AudioBufferProcessor<br/>(num_channels=2)"]
    "save_audio_file"["save_audio_file()"]
    "FileSystem"["recordings/*.wav"]
    
    "transport.input()" -->|"User audio (Left)"| "Pipeline"
    "Pipeline" --> "transport.output()"
    
    "transport.input()" -.parallel.-> "AudioBufferProcessor"
    "transport.output()" -.parallel.-> "AudioBufferProcessor"
    
    "AudioBufferProcessor" --"on_audio_data event"--> "save_audio_file"
    "save_audio_file" --> "FileSystem"
    
    Note1["Recording starts:<br/>on_client_ready event"]
    Note2["Recording stops:<br/>on_client_disconnected event"]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:168-184](), [pipecat_bots/bot_interleaved_streaming.py:238-242](), [pipecat_bots/bot_interleaved_streaming.py:91-109]()

### Configuration

Audio recording is controlled via environment variable and requires explicit setup:

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `ENABLE_RECORDING` | `string` | `"false"` | Set to `"true"` to enable recording |

**Configuration Example**:

```python
# pipecat_bots/bot_interleaved_streaming.py:78
ENABLE_RECORDING = os.getenv("ENABLE_RECORDING", "false").lower() == "true"

# Conditional instantiation (line 168)
audiobuffer = AudioBufferProcessor(num_channels=2) if ENABLE_RECORDING else None
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:78](), [pipecat_bots/bot_interleaved_streaming.py:168]()

### Recording Lifecycle

The recording lifecycle is managed through event handlers:

1. **Start Recording**: Triggered when RTVI client is ready [pipecat_bots/bot_interleaved_streaming.py:256-263]().
2. **Accumulate Audio**: Both channels recorded in parallel with pipeline processing.
3. **Save Recording**: On client disconnect, audio saved to WAV file with timestamp [pipecat_bots/bot_interleaved_streaming.py:172-183]().

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:172-183](), [pipecat_bots/bot_interleaved_streaming.py:256-263]()

### Recording Format

All recordings are saved as WAV files with the following specifications:

| Property | Value | Description |
|----------|-------|-------------|
| Format | WAV (PCM) | Standard uncompressed audio |
| Sample Width | 16-bit | CD-quality audio depth [pipecat_bots/bot_interleaved_streaming.py:101]() |
| Channels | 2 (stereo) | Left: User, Right: Bot |
| Sample Rate | Variable | Matches transport sample rate |
| Filename | `YYYY-MM-DDTHH-MM-SS-ffffff.wav` | ISO 8601 with microseconds [pipecat_bots/bot_interleaved_streaming.py:174]() |
| Location | `recordings/` | Relative to project root [pipecat_bots/bot_interleaved_streaming.py:79]() |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:79](), [pipecat_bots/bot_interleaved_streaming.py:91-109]()

---

## Built-in Pipecat Metrics

The Pipecat framework provides built-in metrics collection through `PipelineParams` configuration. These metrics track frame processing times, queue depths, and resource usage across all pipeline processors.

### Metrics Configuration

Metrics are enabled via `PipelineParams` when creating the `PipelineTask` [pipecat_bots/bot_interleaved_streaming.py:246-254]():

```python
# pipecat_bots/bot_interleaved_streaming.py:246-254
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,           # Frame processing metrics
        enable_usage_metrics=True,     # Resource usage metrics
    ),
    observers=[RTVIObserver(rtvi)],
)
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:246-254]()

---

## Custom Timing Instrumentation

Beyond built-in metrics, custom timing instrumentation can be added by creating processors that log timestamps at specific pipeline points. This is useful for debugging latency bottlenecks and understanding frame flow timing.

### ContextTimingWrapper Example

The `ContextTimingWrapper` demonstrates custom timing instrumentation by logging when `LLMMessagesFrame` passes through the pipeline [pipecat_bots/bot_interleaved_streaming.py:58-67]():

```python
# pipecat_bots/bot_interleaved_streaming.py:58-67
class ContextTimingWrapper(FrameProcessor):
    """Log when LLMMessagesFrame passes through for V2V timing investigation."""

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        if isinstance(frame, LLMMessagesFrame):
            logger.debug(f"ContextTiming: LLMMessagesFrame at {time.time():.3f}")

        await self.push_frame(frame, direction)
```

**Pipeline Integration**:

```python
# pipecat_bots/bot_interleaved_streaming.py:223-231
pipeline_processors = [
    transport.input(),
    rtvi,
    stt,
    context_aggregator.user(),
    context_timing,  # Custom timing instrumentation
    llm,
    tts,
    v2v_metrics,
]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-67](), [pipecat_bots/bot_interleaved_streaming.py:223-231]()

---

## Metrics Data Flow

The complete metrics data flow through the pipeline architecture:

```mermaid
graph TB
    subgraph "Metrics Collection Points"
        "SileroVADAnalyzer"["SileroVADAnalyzer<br/>(VAD_STOP_SECS: 0.2)"]
        "NVidiaWebSocketSTTService"["NVidiaWebSocketSTTService"]
        "ContextTimingWrapper"["ContextTimingWrapper<br/>(custom logging)"]
        "LlamaCppBufferedLLMService"["LlamaCppBufferedLLMService"]
        "MagpieWebSocketTTSService"["MagpieWebSocketTTSService"]
        "V2VMetricsProcessor"["V2VMetricsProcessor<br/>(V2V latency)"]
        "AudioBufferProcessor"["AudioBufferProcessor<br/>(stereo recording)"]
    end
    
    subgraph "Metrics Output"
        "Logs"["Logger Output<br/>(structured logs)"]
        "Recordings"["WAV Files<br/>(recordings/*.wav)"]
        "PipecatMetrics"["Pipecat Metrics<br/>(TTFBMetricsData)"]
    end
    
    "SileroVADAnalyzer" -->|"VADUserStoppedSpeakingFrame"| "V2VMetricsProcessor"
    "NVidiaWebSocketSTTService" -->|"Log NemotronSTT TTFB"| "Logs"
    "ContextTimingWrapper" -->|"Log LLMMessagesFrame timing"| "Logs"
    "LlamaCppBufferedLLMService" -->|"Log LLM TTFB"| "Logs"
    "MagpieWebSocketTTSService" -->|"BotStartedSpeakingFrame"| "V2VMetricsProcessor"
    "MagpieWebSocketTTSService" -->|"Log Magpie TTS TTFB"| "Logs"
    
    "V2VMetricsProcessor" -->|"ServerVoiceToVoice TTFB"| "Logs"
    "V2VMetricsProcessor" -->|"MetricsFrame"| "PipecatMetrics"
    "AudioBufferProcessor" -->|"on_audio_data"| "Recordings"
```

**Sources**: [pipecat_bots/v2v_metrics.py:18-77](), [pipecat_bots/bot_interleaved_streaming.py:58-67](), [docs/v2v-latency-testing.md:59-64]()

---

## Summary

The metrics and monitoring capabilities in the Nemotron voice agent system provide comprehensive observability:

| Capability | Implementation | Purpose |
|------------|----------------|---------|
| **V2V Latency** | `V2VMetricsProcessor` | End-to-end response time measurement [pipecat_bots/v2v_metrics.py:18]() |
| **Audio Recording** | `AudioBufferProcessor` | Stereo conversation capture for analysis [pipecat_bots/bot_interleaved_streaming.py:168]() |
| **Processing Metrics** | `PipelineParams(enable_metrics=True)` | Frame processing and throughput tracking [pipecat_bots/bot_interleaved_streaming.py:248]() |
| **Usage Metrics** | `PipelineParams(enable_usage_metrics=True)` | Token counts and API usage [pipecat_bots/bot_interleaved_streaming.py:249]() |
| **Custom Timing** | `ContextTimingWrapper` | Targeted latency debugging [pipecat_bots/bot_interleaved_streaming.py:58]() |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-272](), [pipecat_bots/v2v_metrics.py:1-77]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/setup_environment.sh](scripts/setup_environment.sh)

</details>



This guide is for developers who want to contribute to, modify, or extend the Nemotron Voice Agent codebase. It covers project structure, local development setup, testing procedures, and Docker image building.

For deploying the system to production environments, see [Quick Start - Local Deployment](#2.2) and [Quick Start - Cloud Deployment](#2.3). For understanding the overall architecture, see [Architecture Overview](#3).

---

## Project Organization

The repository follows a modular structure separating core services, bot implementations, deployment configurations, and utilities.

### Directory Layout

The following diagram maps the high-level project components to their specific locations in the codebase.

**Code Entity Mapping: Repository Structure**

```mermaid
graph TB
    subgraph "Repository Root [/]"
        Root["/"]
    end
    
    subgraph "Source Code [src/nemotron_speech/]"
        Src["src/nemotron_speech/"]
        SrcServer["server.py<br/>(ASR WebSocket Server)"]
        SrcTTS["tts/<br/>(TTS implementations)"]
        SrcModal["modal/<br/>(Modal deployment definitions)"]
        
        Src --> SrcServer
        Src --> SrcTTS
        Src --> SrcModal
    end
    
    subgraph "Bot Implementations [pipecat_bots/]"
        Bots["pipecat_bots/"]
        BotInterleaved["bot_interleaved_streaming.py<br/>(Buffered LLM + SmartTurn)"]
        BotVLLM["bot_vllm.py<br/>(Production vLLM + Aggregator)"]
        BotModal["modal/bot_modal.py<br/>(Modal-deployed services)"]
        BotServices["llama_cpp_buffered_llm.py<br/>magpie_websocket_tts.py<br/>nvidia_stt.py<br/>sentence_buffer.py<br/>v2v_metrics.py"]
        
        Bots --> BotInterleaved
        Bots --> BotVLLM
        Bots --> BotModal
        Bots --> BotServices
    end
    
    subgraph "Scripts & Configuration"
        Scripts["scripts/"]
        NemotronSh["nemotron.sh<br/>(Container management)"]
        SetupEnv["setup_environment.sh<br/>(Local uv setup)"]
        
        Config["Configuration Files"]
        PyProject["pyproject.toml<br/>(Dependencies & build)"]
        DockerUnified["Dockerfile.unified<br/>(Local container)"]
        DockerBot["Dockerfile.bot<br/>(Pipecat Cloud)"]
        
        Scripts --> NemotronSh
        Scripts --> SetupEnv
        Config --> PyProject
        Config --> DockerUnified
        Config --> DockerBot
    end
    
    Root --> Src
    Root --> Bots
    Root --> Scripts
    Root --> Config
```
**Sources:** [pyproject.toml:1-104](), [scripts/setup_environment.sh:1-73]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/nemotron_speech/` | Core service implementations (ASR, TTS) | `server.py`, `tts/`, `modal/` |
| `pipecat_bots/` | Bot pipeline implementations and custom Pipecat services | `bot_*.py`, service implementations |
| `scripts/` | Container management and environment setup scripts | `nemotron.sh`, `setup_environment.sh` |
| Configuration root | Build and deployment configurations | `pyproject.toml`, `Dockerfile.*` |

For a deep dive into the repository layout, see [Project Structure](#8.1).

---

## Development Environment Setup

### Prerequisites

The development environment requires Python 3.10-3.12 and the `uv` package manager. For GPU-accelerated local testing, NVIDIA GPUs with CUDA support are required.

**System Requirements:**
- **Python:** 3.10, 3.11, or 3.12 [pyproject.toml:6-6]()
- **Package manager:** `uv` (installed via `scripts/setup_environment.sh` [scripts/setup_environment.sh:10-14]())
- **Optional:** NVIDIA GPU with CUDA 13.1+ for local service testing
- **Optional:** Docker for building containers

### Initial Setup

The `scripts/setup_environment.sh` script automates the creation of a virtual environment and dependency installation.

```bash
# Clone the repository
git clone https://github.com/pipecat-ai/nemotron-january-2026
cd nemotron-january-2026

# Run the automated setup script
./scripts/setup_environment.sh
```

The setup script performs the following:
1. Installs `uv` if missing [scripts/setup_environment.sh:10-14]()
2. Creates a virtual environment in `.venv` [scripts/setup_environment.sh:23-27]()
3. Installs core dependencies including `nemo_toolkit[asr]` and `pipecat-ai` [scripts/setup_environment.sh:33-35]()
4. Downloads the Nemotron-Speech-ASR model from Google Drive [scripts/setup_environment.sh:48-60]()

For manual configuration and advanced options, see [Development Setup](#8.2).

### Dependency Groups

Dependencies are managed via `pyproject.toml` and categorized into optional groups for specific development tasks.

**Code Entity Mapping: Dependency Groups**

```mermaid
graph TB
    subgraph "Core Dependencies [project.dependencies]"
        Core["Base Package"]
        CoreDeps["pipecat-ai[silero,openai,cartesia,...]==0.0.98<br/>websockets>=12.0<br/>aiohttp>=3.9.0<br/>numpy>=1.26.0<br/>loguru>=0.7.0<br/>nvidia-riva-client>=2.16.0"]
        
        Core --> CoreDeps
    end
    
    subgraph "Optional: Development [project.optional-dependencies.dev]"
        Dev["--extra dev"]
        DevDeps["pytest>=8.0.0<br/>pytest-asyncio>=0.23.0<br/>ruff>=0.1.0<br/>mypy>=1.8.0"]
        
        Dev --> DevDeps
    end
    
    subgraph "Optional: Cloud [project.optional-dependencies.modal/bot]"
        Modal["--extra modal"]
        ModalDeps["modal>=1.3.0.post1"]
        
        Bot["--extra bot"]
        BotDeps["pipecat-ai-cli>=0.1.8"]
        
        Modal --> ModalDeps
        Bot --> BotDeps
    end
    
    subgraph "Optional: NeMo [project.optional-dependencies.nemo]"
        Nemo["--extra nemo"]
        NemoDeps["nemo_toolkit[asr]>=2.6.0"]
        
        Nemo --> NemoDeps
    end
```
**Sources:** [pyproject.toml:22-50](), [pyproject.toml:67-74]()

---

## Local Development Workflow

### Testing Services Locally

The development workflow separates service testing from bot testing. Services can be tested individually or collectively within the unified Docker container. For details on local testing procedures, see [Testing Locally](#8.3).

**Service Testing Options:**
1. **Docker Unified Container:** Run ASR, TTS, and LLM together using `scripts/nemotron.sh`.
2. **Modal Local Serving:** Use `python -m modal serve` for cloud-native services.
3. **Manual Execution:** Run services directly via `uv run` if hardware requirements are met.

### Configuration and Linting

The project uses `pyproject.toml` for Python packaging and quality control.

- **Build Backend:** `hatchling` [pyproject.toml:60-62]()
- **Linting:** `ruff` with specific rule selections [pyproject.toml:76-93]()
- **Type Checking:** `mypy` with strict typing for function definitions [pyproject.toml:95-99]()
- **Testing:** `pytest` with `asyncio` support [pyproject.toml:101-104]()

---

## Building Docker Images

The repository provides two primary Dockerfiles for different deployment scenarios. For detailed build instructions and optimization flags, see [Building Docker Images](#8.4).

| Target | File | Purpose |
|--------|------|---------|
| **Unified Container** | `Dockerfile.unified` | Local development; includes all services (ASR, TTS, LLM) compiled for CUDA 13.1/Blackwell. |
| **Bot Container** | `Dockerfile.bot` | Production deployment to Pipecat Cloud; lightweight container for the bot logic only. |

**Sources:** [pyproject.toml:1-104](), [scripts/setup_environment.sh:1-73]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/nemotron_speech/__init__.py](src/nemotron_speech/__init__.py)
- [src/nemotron_speech/cli.py](src/nemotron_speech/cli.py)

</details>



This page documents the organization of the repository, explaining the purpose of each directory and how the codebase maps to the system architecture. The repository follows a service-oriented architecture with three main layers: service implementations (`src/nemotron_speech/`), bot orchestration (`pipecat_bots/`), and deployment automation (`scripts/`).

## Repository Layout

The repository is organized as a Python package using a `src/` layout [pyproject.toml:64-65](). It defines multiple dependency groups for different deployment modes, including `nemo`, `dev`, `modal`, and `bot` [pyproject.toml:34-50]().

```
nemotron-january-2026/
├── src/nemotron_speech/          # Core service implementations
│   ├── modal/                     # Modal deployment configurations
│   ├── cli.py                     # CLI for model verification
│   └── server.py                  # ASR WebSocket server
├── pipecat_bots/                  # Bot implementations using Pipecat
│   ├── modal/                     # Modal-specific bot variant
│   ├── bot_interleaved_streaming.py
│   ├── bot_simple_vad.py
│   ├── bot_vllm.py
│   ├── llama_cpp_buffered_llm.py  # Custom Pipecat services
│   ├── magpie_websocket_tts.py
│   ├── nvidia_stt.py
│   └── ...                        # Additional pipeline components
├── scripts/                       # Deployment and management scripts
│   ├── nemotron.sh               # Unified container lifecycle manager
│   └── start_unified.sh          # Container startup orchestration
├── Dockerfile.unified            # Local deployment container
├── Dockerfile.bot                # Pipecat Cloud deployment container
├── pyproject.toml                # Package configuration and dependencies
└── README.md                     # Quick-start documentation
```

**Sources:** [pyproject.toml:1-104](), [src/nemotron_speech/cli.py:1-35]()

## Directory Structure Diagram

This diagram maps the file structure to functional components.

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/nemotron_speech/"]
    Root --> Bots["pipecat_bots/"]
    Root --> Scripts["scripts/"]
    Root --> Config["Configuration Files"]
    Root --> Docker["Docker Images"]
    
    Src --> SrcASR["server.py<br/>ASR WebSocket Server"]
    Src --> SrcCLI["cli.py<br/>Model Verification CLI"]
    Src --> SrcModal["modal/<br/>asr_server_modal.py<br/>tts_server_modal.py<br/>vllm_modal.py"]
    
    Bots --> BotsMain["bot_interleaved_streaming.py<br/>bot_simple_vad.py<br/>bot_vllm.py"]
    Bots --> BotsModal["modal/bot_modal.py"]
    Bots --> BotsServices["Custom Pipecat Services:<br/>llama_cpp_buffered_llm.py<br/>magpie_websocket_tts.py<br/>nvidia_stt.py<br/>sentence_buffer.py<br/>v2v_metrics.py"]
    
    Scripts --> ScriptsMgmt["nemotron.sh<br/>Container Management CLI"]
    Scripts --> ScriptsStart["start_unified.sh<br/>Service Orchestration"]
    
    Config --> PyProject["pyproject.toml<br/>Package Definition<br/>Dependencies"]
    
    Docker --> DockerUnified["Dockerfile.unified<br/>Local Deployment<br/>Multi-service Container"]
    Docker --> DockerBot["Dockerfile.bot<br/>Pipecat Cloud<br/>Bot-only Container"]
```

**Sources:** [pyproject.toml:64-65](), [src/nemotron_speech/cli.py:7-35]()

## Core Directories

### src/nemotron_speech/

The `src/nemotron_speech/` directory contains the core service implementations. The package is managed via `hatchling` and exposes a CLI entry point `nemotron-speech` [pyproject.toml:57-62]().

| File/Directory | Purpose |
|----------------|---------|
| `server.py` | ASR WebSocket server with streaming inference and state management. |
| `cli.py` | CLI tool for verifying model loading and environment health [src/nemotron_speech/cli.py:38-70](). |
| `modal/` | Modal deployment configurations for ASR, TTS, and LLM services. |

The `cli.py` module provides a `run_test` function that checks for `torch` availability, CUDA status, and attempts to load the NeMo ASR model from a specified path [src/nemotron_speech/cli.py:38-62]().

**Sources:** [src/nemotron_speech/cli.py:7-74](), [pyproject.toml:57-65]()

### pipecat_bots/

The `pipecat_bots/` directory contains bot implementations that orchestrate services using the Pipecat framework. It relies on `pipecat-ai` with specific extras like `silero`, `local-smart-turn-v3`, and `daily` [pyproject.toml:28-29]().

**Custom Service Components:**

| Service File | Class / Component | Integration Point |
|--------------|-------|-------------------|
| `llama_cpp_buffered_llm.py` | `LlamaCppBufferedLLMService` | Connects to llama.cpp HTTP endpoint with sentence-boundary buffering. |
| `magpie_websocket_tts.py` | `MagpieWebSocketTTSService` | WebSocket connection to TTS service with adaptive streaming. |
| `nvidia_stt.py` | `NVidiaWebSocketSTTService` | WebSocket connection to ASR service supporting soft/hard resets. |
| `v2v_metrics.py` | `V2VMetricsProcessor` | Measures end-to-end voice-to-voice latency. |

**Sources:** [pyproject.toml:22-32]()

## Configuration and Dependencies

### pyproject.toml

The `pyproject.toml` file defines the environment and build requirements. It targets Python `>=3.10,<3.13` [pyproject.toml:6]().

```mermaid
graph TB
    subgraph "Dependency Groups [pyproject.toml]"
        Core["Core Dependencies<br/>pipecat-ai[0.0.98]<br/>websockets<br/>aiohttp<br/>nvidia-riva-client"]
        Nemo["nemo [Optional]<br/>nemo_toolkit[asr]>=2.6.0"]
        Modal["modal [Optional]<br/>modal>=1.3.0.post1"]
        Bot["bot [Optional]<br/>pipecat-ai-cli>=0.1.8"]
        Dev["dev [Optional]<br/>pytest, ruff, mypy"]
    end
    
    Core --- Nemo
    Core --- Modal
    Core --- Bot
    Core --- Dev
```

The `nemo` dependency is marked as optional because of its complex CUDA requirements, which are typically handled within the `Dockerfile.unified` build process [pyproject.toml:35-38]().

**Sources:** [pyproject.toml:1-50]()

## Architecture to Code Mapping

This diagram bridges the system architecture to specific code entities within the repository.

```mermaid
graph LR
    subgraph "System Services"
        ASR_Srv["ASR Service<br/>src/nemotron_speech/server.py"]
        LLM_Srv["LLM Service<br/>llama.cpp / vLLM"]
        TTS_Srv["TTS Service<br/>Magpie TTS"]
    end

    subgraph "Pipecat Pipeline [pipecat_bots/]"
        STT_Comp["nvidia_stt.py<br/>NVidiaWebSocketSTTService"]
        LLM_Comp["llama_cpp_buffered_llm.py<br/>LlamaCppBufferedLLMService"]
        TTS_Comp["magpie_websocket_tts.py<br/>MagpieWebSocketTTSService"]
    end

    subgraph "Orchestration"
        CLI["src/nemotron_speech/cli.py<br/>main()"]
        Shell["scripts/nemotron.sh"]
    end

    STT_Comp --> ASR_Srv
    LLM_Comp --> LLM_Srv
    TTS_Comp --> TTS_Srv
    CLI --> ASR_Srv
```

**Sources:** [src/nemotron_speech/cli.py:7-35](), [pyproject.toml:22-32](), [pyproject.toml:57-58]()

## Service Management

### scripts/

The `scripts/` directory provides the operational interface for the system.

| Script | Purpose |
|--------|---------|
| `nemotron.sh` | The primary entry point for managing the unified Docker container. It supports `start`, `stop`, `restart`, `status`, and `logs`. |
| `start_unified.sh` | Internal script used by the Docker container to orchestrate the startup of ASR, TTS, and LLM processes. |

The `nemotron.sh` script handles model path resolution and maps host directories to the container to ensure persistence of the HuggingFace cache.

**Sources:** [src/nemotron_speech/cli.py:56-66]() (Contextual reference to setup scripts)

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [scripts/setup_environment.sh](scripts/setup_environment.sh)

</details>



This page guides developers through setting up a local development environment for working on the Nemotron Voice Agent codebase. This covers installing dependencies, configuring development tools, and verifying the setup using `uv`.

For information about the repository structure, see [Project Structure](#8.1). For running pre-built Docker containers without modifying code, see [Local Deployment](#4). For testing your changes, see [Testing Locally](#8.3).

---

## Prerequisites

Before setting up the development environment, ensure the following are installed:

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Python** | >=3.10, <3.13 | Runtime environment [pyproject.toml:6]() |
| **uv** | Latest | Fast Python package manager [scripts/setup_environment.sh:10-14]() |
| **Git** | Any recent version | Source control |
| **CUDA** | 12.x+ | Required for local GPU inference [scripts/setup_environment.sh:19-20]() |

### Installing uv

The project uses `uv` as its primary package manager for fast dependency resolution and virtual environment management:

```bash
# Install uv (macOS/Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verify installation
uv --version
```

**Sources:** [scripts/setup_environment.sh:10-16]()

---

## Repository Setup

### Cloning the Repository

```bash
git clone https://github.com/pipecat-ai/nemotron-january-2026.git
cd nemotron-january-2026
```

### Automated Setup Script

A helper script is provided to automate the environment creation, dependency installation, and model downloading for ASR.

```bash
# Run the setup script
bash scripts/setup_environment.sh
```

This script performs the following:
1. Installs `uv` if missing [scripts/setup_environment.sh:10-14]().
2. Creates a virtual environment in `.venv/` [scripts/setup_environment.sh:23-27]().
3. Installs core dependencies and `nemo_toolkit[asr]` [scripts/setup_environment.sh:33-35]().
4. Downloads the Nemotron-Speech-ASR model (`.nemo` format) to `models/` [scripts/setup_environment.sh:45-60]().

**Sources:** [scripts/setup_environment.sh:1-73]()

---

## Dependency Management

Dependencies are defined in `pyproject.toml` using `project.dependencies` and `project.optional-dependencies`.

### Dependency Architecture

The following diagram maps the logical dependency groups to the specific packages required for different development workflows.

**System Mapping: Dependency Groups to Code Entities**

```mermaid
graph TB
    subgraph "pyproject.toml Groups"
        Core["[project].dependencies"]
        
        subgraph "optional-dependencies"
            NeMo["nemo<br/>(ASR/TTS Toolkit)"]
            Dev["dev<br/>(Testing/Linting)"]
            Modal["modal<br/>(Cloud Deployment)"]
            Bot["bot<br/>(Pipecat CLI)"]
        end
    end
    
    subgraph "Code Entity Space"
        Core --> PC["pipecat-ai[silero,openai,daily]==0.0.98"]
        Core --> WS["websockets>=12.0"]
        Core --> Riva["nvidia-riva-client>=2.16.0"]
        
        Dev --> RT["ruff>=0.1.0"]
        Dev --> MP["mypy>=1.8.0"]
        Dev --> PT["pytest>=8.0.0"]
        
        NeMo --> NM["nemo_toolkit[asr]>=2.6.0"]
        Modal --> MD["modal>=1.3.0.post1"]
        Bot --> PCLI["pipecat-ai-cli>=0.1.8"]
    end
```

**Sources:** [pyproject.toml:22-50]()

### Installation Commands

| Command | Group | Purpose |
|---------|-------|---------|
| `uv sync` | Core | Base bot dependencies [pyproject.toml:22-32]() |
| `uv sync --extra nemo` | `nemo` | Local ASR/TTS model execution [pyproject.toml:36-38]() |
| `uv sync --extra dev` | `dev` | Development, testing, and linting [pyproject.toml:39-44]() |
| `uv sync --extra modal` | `modal` | Modal cloud deployment tools [pyproject.toml:45-47]() |
| `uv sync --extra bot` | `bot` | Pipecat Cloud CLI management [pyproject.toml:48-50]() |

**Sources:** [pyproject.toml:34-50]()

---

## Development Tools Configuration

### Linting and Formatting (Ruff)

The project uses `ruff` for both linting and code formatting. Configuration is located in `pyproject.toml` [pyproject.toml:76-93]().

```bash
# Check code style and auto-fix
uv run ruff check --fix .

# Format code
uv run ruff format .
```

**Configuration Details:**
- **Target Version:** Python 3.10 [pyproject.toml:77]()
- **Line Length:** 100 characters [pyproject.toml:78]()
- **Rules:** Includes `I` (isort), `B` (flake8-bugbear), and `UP` (pyupgrade) [pyproject.toml:81-89]()

### Type Checking (MyPy)

Static type checking is enforced via `mypy`.

```bash
uv run mypy src/nemotron_speech
```

**Configuration:**
- **Strictness:** `disallow_untyped_defs = true` [pyproject.toml:99]()
- **Target:** Python 3.10 [pyproject.toml:96]()

### Testing (Pytest)

The test suite is configured for asynchronous execution.

```bash
uv run pytest
```

**Configuration:**
- **Mode:** `asyncio_mode = "auto"` [pyproject.toml:102]()
- **Path:** `tests/` [pyproject.toml:103]()

**Sources:** [pyproject.toml:76-104]()

---

## Environment Configuration

### Model Management

The development environment requires several large models. Note that `models/` is excluded from version control [ .gitignore:2]().

1. **ASR Model:** Downloaded automatically by `scripts/setup_environment.sh` from Google Drive (ID: `14Q5HhxFGEz0MfylAU3RJFow4qdvF_9sG`) [scripts/setup_environment.sh:53-55]().
2. **LLM Models:** Typically downloaded via `huggingface-cli` to the local cache.
3. **GGUF Files:** Excluded from git [ .gitignore:79]().

### Local Environment Variables

Create a `.env` file for local bot development to point to your services:

```bash
# Example service endpoints
NVIDIA_ASR_URL=ws://localhost:8080
NVIDIA_LLM_URL=http://localhost:8000
NVIDIA_TTS_URL=http://localhost:8001
```

---

## Development Workflow

The following diagram illustrates the standard cycle for a developer working on core services or bots.

**Workflow: From Code to Verification**

```mermaid
graph LR
    subgraph "Implementation"
        SRC["src/nemotron_speech/"]
        BOTS["pipecat_bots/"]
    end

    subgraph "Validation"
        Ruff["ruff check/format"]
        Mypy["mypy"]
        Pytest["pytest"]
    end

    subgraph "Execution"
        CLI["nemotron-speech CLI"]
        BotRun["uv run bot_*.py"]
    end

    SRC --> Ruff
    BOTS --> Ruff
    Ruff --> Mypy
    Mypy --> Pytest
    Pytest --> CLI
    Pytest --> BotRun
```

**Sources:** [pyproject.toml:58](), [pyproject.toml:76-103]()

### Typical Development Commands

```bash
# Install everything for full development
uv sync --all-extras

# Run the ASR server in development mode
uv run nemotron-speech --model-path models/nemotron_speech_asr.nemo

# Run a specific bot
uv run pipecat_bots/bot_interleaved_streaming.py
```

**Sources:** [pyproject.toml:58](), [scripts/setup_environment.sh:38]()

---

## Verification

### Verifying ASR Model Loading

To ensure the environment and model are correctly set up, run the verification logic included in the setup script:

```python
import nemo.collections.asr as nemo_asr
model = nemo_asr.models.ASRModel.restore_from('models/nemotron_speech_asr.nemo')
print(f'Model loaded successfully: {type(model).__name__}')
```

**Sources:** [scripts/setup_environment.sh:64-69]()

### Verifying Dependencies

```bash
# Check if core Pipecat and NeMo are available
uv run python -c "import pipecat; import nemo.collections.asr; print('Environment Verified')"
```

**Sources:** [scripts/setup_environment.sh:41-42]()

---

# Page: Testing Locally

# Testing Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/voice_agent_test_client.py](scripts/voice_agent_test_client.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_streaming_asr.sh](tests/test_streaming_asr.sh)
- [tests/test_streaming_tts.py](tests/test_streaming_tts.py)
- [tests/test_websocket_client.py](tests/test_websocket_client.py)

</details>



This page covers development and testing workflows for the Nemotron Voice Agent system. It explains how to test services and bots locally during development, including Modal local testing with `python -m`. For initial system setup, see [Quick Start - Local Deployment](#2.2). For Docker container management, see [4.2 Container Management with nemotron.sh](). For complete development environment setup, see [8.2 Development Setup]().

## Purpose and Scope

This document focuses on iterative testing during development:
- Testing individual services without full deployment.
- Running bots locally with different service backends.
- Testing Modal deployments locally before cloud deployment.
- Verifying service health and connectivity.
- Using specialized test scripts for ASR, TTS, and multi-turn conversation.

## Testing Service Health

Before testing bots, verify that services are running and accessible. Each service exposes a health check endpoint.

### Health Check Endpoints

When running the unified container, services expose health endpoints on their respective ports:

| Service | Endpoint | Expected Response |
|---------|----------|-------------------|
| ASR | `http://localhost:8080/health` | `{"status": "ok"}` |
| LLM | `http://localhost:8000/health` | `{"status": "ok"}` or model info |
| TTS | `http://localhost:8001/health` | `{"status": "ok"}` |

Test health endpoints using `curl`:

```bash
# Check ASR service
curl http://localhost:8080/health

# Check LLM service
curl http://localhost:8000/health

# Check TTS service
curl http://localhost:8001/health
```

### Service Health Check Flow

```mermaid
graph TB
    Dev["Developer"]
    Container["Docker Container<br/>nemotron-unified:cuda13"]
    
    subgraph "Service Health Checks"
        ASR_Health["ASR Health<br/>:8080/health"]
        LLM_Health["LLM Health<br/>:8000/health"]
        TTS_Health["TTS Health<br/>:8001/health"]
    end
    
    Dev -->|"curl localhost:8080/health"| ASR_Health
    Dev -->|"curl localhost:8000/health"| LLM_Health
    Dev -->|"curl localhost:8001/health"| TTS_Health
    
    ASR_Health -->|"200 OK"| Container
    LLM_Health -->|"200 OK"| Container
    TTS_Health -->|"200 OK"| Container
```

## Specialized Service Testing Scripts

The repository includes several scripts for deep testing of specific service components without requiring a full bot pipeline.

### ASR Streaming Test (`test_streaming_asr.sh`)
This script validates cache-aware streaming ASR inference inside the Docker container. It downloads a LibriSpeech sample (or generates synthetic audio) and runs the NeMo streaming inference script `speech_to_text_cache_aware_streaming_infer.py` [tests/test_streaming_asr.sh:116-122]().

**Usage**:
```bash
./tests/test_streaming_asr.sh
```

### TTS Quality and Latency Test (`test_streaming_tts.py`)
This script compares `StreamingMagpieTTS` against batch mode to validate Time-to-First-Byte (TTFB) improvements and audio quality via Signal-to-Noise Ratio (SNR) [tests/test_streaming_tts.py:5-8]().

**Key Functions**:
- `compute_snr`: Measures similarity to reference audio [tests/test_streaming_tts.py:39-66]().
- `test_streaming_inference`: Measures TTFB and Real-Time Factor (RTF) for different presets [tests/test_streaming_tts.py:144-190]().

**Usage**:
```bash
# Compare with batch mode
python tests/test_streaming_tts.py --compare-batch
```

### WebSocket ASR Client (`test_websocket_client.py`)
A standalone client to test the ASR WebSocket server. It supports sending audio in configurable chunks (e.g., 80ms, 160ms, 500ms) to simulate real-time streaming [tests/test_websocket_client.py:13-17]().

**Usage**:
```bash
python tests/test_websocket_client.py path/to/audio.wav --chunk 160
```

**Sources**: [tests/test_streaming_asr.sh:1-136](), [tests/test_streaming_tts.py:1-211](), [tests/test_websocket_client.py:1-179]()

## Testing Bots Locally

Bots run on the host system (outside Docker) and connect to services via localhost ports or remote URLs. Use `uv run` to execute bot scripts with hot reloading during development.

### Running Bot Variants

```mermaid
graph LR
    subgraph "Bot Variants"
        BotInterleaved["bot_interleaved_streaming.py<br/>Buffered LLM + Adaptive TTS"]
        BotVLLM["bot_vllm.py<br/>vLLM + SentenceAggregator"]
        BotModal["bot_modal.py<br/>Modal service discovery"]
    end
    
    subgraph "Local Services"
        LocalASR["ASR :8080"]
        LocalLLM["LLM :8000"]
        LocalTTS["TTS :8001"]
    end
    
    subgraph "Modal Services"
        ModalASR["NemotronASRModel"]
        ModalLLM["serve function"]
        ModalTTS["MagpieTTSServer"]
    end
    
    BotInterleaved -->|"ws://localhost:8080"| LocalASR
    BotInterleaved -->|"http://localhost:8000"| LocalLLM
    BotInterleaved -->|"http://localhost:8001"| LocalTTS
    
    BotVLLM --> LocalASR
    BotVLLM --> LocalLLM
    BotVLLM --> LocalTTS
    
    BotModal -->|"modal.Cls.from_name()"| ModalASR
    BotModal -->|"modal.Function.from_name()"| ModalLLM
    BotModal -->|"modal.Cls.from_name()"| ModalTTS
```

### Multi-Turn Automated Testing
For automated conversation testing, use `voice_agent_test_client.py`. This script implements a WebRTC client that can send multiple audio turns with precise timing and collect metrics like `time_to_response_ms` [scripts/voice_agent_test_client.py:38-60]().

**Key Component**:
- `MultiTurnAudioTrack`: A `MediaStreamTrack` that queues multiple audio segments and sends silence when idle to maintain the WebRTC connection [scripts/voice_agent_test_client.py:100-138]().

**Usage**:
```bash
# Run a single turn test via text-to-speech injection
uv run scripts/voice_agent_test_client.py --text "Hello, how are you?"
```

**Sources**: [scripts/voice_agent_test_client.py:1-199]()

## Testing Modal Deployments Locally

Modal deployments can be tested locally using `modal serve` or by running Modal apps as Python modules.

### Local Modal Testing Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant ModalServe as "modal serve"
    participant LocalService as "Local Service<br/>(ephemeral)"
    participant Bot as "bot_modal.py"
    participant Browser as "Browser Client"
    
    Dev->>ModalServe: "modal serve -m src.nemotron_speech.modal.asr_server_modal"
    ModalServe->>LocalService: "Start service locally"
    LocalService-->>ModalServe: "Running at https://..."
    ModalServe-->>Dev: "Display local URL"
    
    Note over Dev: "Service runs locally with hot reload"
    
    Dev->>Bot: "uv run -m pipecat_bots.modal.bot_modal"
    Bot->>Bot: "modal.Cls.from_name() discovers local service"
    Bot->>LocalService: "Connect to local URL"
    Bot->>Browser: "Open WebRTC client"
```

### Testing Modal ASR Service Locally

Use `modal serve` to run the ASR service locally with hot reload:

```bash
# Start ASR service in development mode
modal serve -m src.nemotron_speech.modal.asr_server_modal
```

### Testing with bot_modal.py

The `bot_modal.py` script uses Modal's service discovery API to dynamically find service endpoints:

1. **ASR Service Discovery**: [pipecat_bots/modal/bot_modal.py:54-55]()
   ```python
   asr_instance = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")()
   NVIDIA_ASR_URL = os.getenv("NVIDIA_ASR_URL", asr_instance.api.get_web_url().replace("https://", "wss://"))
   ```

2. **LLM Service Discovery**: [pipecat_bots/modal/bot_modal.py:56-57]()
   ```python
   llm_instance = modal.Function.from_name("nemotron-nano-vllm", "serve")
   NVIDIA_LLM_URL = os.getenv("NVIDIA_LLM_URL", llm_instance.get_web_url() + "/v1")
   ```

3. **TTS Service Discovery**: [pipecat_bots/modal/bot_modal.py:63-64]()
   ```python
   tts_instance = modal.Cls.from_name("magpie-tts-server", "MagpieTTSServer")()
   NVIDIA_TTS_URL = os.getenv("NVIDIA_TTS_URL", tts_instance.api.get_web_url())
   ```

**Sources**: [pipecat_bots/modal/bot_modal.py:49-64]()

## Verification Checklist

### Service Verification
1. **Container Status**: Run `./scripts/nemotron.sh status`.
2. **Health Endpoints**: Use `curl` on ports 8080, 8000, and 8001.
3. **Service Logs**: Check `./scripts/nemotron.sh logs asr` for errors.

### Bot Verification
1. **Bot Startup**: `uv run pipecat_bots/bot_interleaved_streaming.py`.
2. **Browser Client**: Navigate to `http://localhost:7860/client` and test end-to-end flow.
3. **Metrics**: Verify `V2VMetricsProcessor` output in the console for latency tracking [pipecat_bots/modal/bot_modal.py:138]().

## Common Testing Scenarios

### Scenario: Testing with Different Quantization
```bash
# Test with Q4 quantized model
./scripts/nemotron.sh restart --mode llamacpp-q4
```

### Scenario: Testing TTS Adaptive Modes
The `MagpieWebSocketTTSService` supports adaptive streaming where the first segment uses a fast streaming preset and subsequent segments use batch mode for quality [pipecat_bots/modal/bot_modal.py:108-117]().

**Sources**: [pipecat_bots/modal/bot_modal.py:108-117](), [tests/test_streaming_tts.py:150-162]()

---

# Page: Building Docker Images

# Building Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.bot](Dockerfile.bot)
- [Dockerfile.unified](Dockerfile.unified)
- [pipecat_bots/sentence_aggregator.py](pipecat_bots/sentence_aggregator.py)

</details>



This page documents the Docker image build process for the Nemotron Voice Agent system. Two distinct Docker images serve different deployment scenarios: `Dockerfile.unified` for local deployment with all services compiled from source, and `Dockerfile.bot` for cloud deployment with Pipecat Cloud.

The unified container is designed for high-performance Blackwell GPUs (sm_120/sm_121) and handles the heavy lifting of compiling the NVIDIA NeMo stack and LLM backends. The bot container is a lightweight wrapper for the Pipecat orchestration logic.

## Overview of Docker Images

The system provides two Dockerfiles with distinct purposes:

| Dockerfile | Purpose | Build Time | Size | Use Case |
|------------|---------|------------|------|----------|
| `Dockerfile.unified` | Comprehensive local service container | 2-3 hours | ~15-20GB | Local development, DGX Spark, RTX 5090 |
| `Dockerfile.bot` | Lightweight bot runtime | ~2-5 minutes | ~2-3GB | Pipecat Cloud deployment |

**Dockerfile Build Architecture**

```mermaid
graph TB
    subgraph "Dockerfile.unified" [Dockerfile.unified]
        UnifiedBase["Base: nvidia/cuda:13.x-devel-ubuntu24.04"]
        BuildPhase["Build Phase: Source Compilation"]
        RuntimePhase["Runtime Services"]
        
        UnifiedBase --> BuildPhase
        BuildPhase --> RuntimePhase
        
        BuildPhase --> PyTorch["PyTorch: Main Branch<br/>Commit: 32cb1da"]
        BuildPhase --> NCCL["NCCL 2.28+<br/>ncclDevCommDestroy"]
        BuildPhase --> NeMo["NeMo Toolkit<br/>ASR + TTS modules"]
        BuildPhase --> vLLM["vLLM<br/>Multi-GPU support"]
        BuildPhase --> LlamaCpp["llama.cpp<br/>CUBLAS backend"]
        
        RuntimePhase --> ASRService["ASR: server.py<br/>Port 8080"]
        RuntimePhase --> TTSService["TTS: tts_server.py<br/>Port 8001"]
        RuntimePhase --> LLMService["LLM: llama.cpp/vLLM<br/>Port 8000"]
    end
    
    subgraph "Dockerfile.bot" [Dockerfile.bot]
        BotBase["Base: dailyco/pipecat-base:latest"]
        BotDeps["uv sync --locked"]
        BotCode["COPY ./pipecat_bots"]
        BotEntry["Entrypoint: bot.py"]
        
        BotBase --> BotDeps
        BotDeps --> BotCode
        BotCode --> BotEntry
    end
```

**Sources:** [Dockerfile.unified:1-13](), [Dockerfile.bot:1-19]()

## Dockerfile.unified: Local Service Container

### Architecture-Specific Base Selection
The unified Dockerfile uses Docker BuildKit `TARGETARCH` to select the appropriate CUDA base image. This is necessary because the DGX Spark (ARM64) requires CUDA 13.1 for its Blackwell GB10 GPUs, while the RTX 5090 (x86_64) uses CUDA 13.0 [Dockerfile.unified:41-48]().

### Build Command
```bash
docker build -f Dockerfile.unified -t nemotron-unified:cuda13 .
```

### Phase 2: CUDA Library Injection
To ensure compatibility with Blackwell and the required symbols for PyTorch distributed features, the build copies `cuDNN` and `NCCL` directly from the NVIDIA NGC PyTorch container [Dockerfile.unified:92-105](). Specifically, it targets `NCCL 2.28+` to include the `ncclDevCommDestroy` symbol, which is often missing from standard apt-distributed versions [Dockerfile.unified:93-94]().

**Library Extraction Flow**

```mermaid
graph LR
    subgraph "NGC Source" [nvcr.io/nvidia/pytorch:25.11-py3]
        S_CUDNN["/usr/lib/*/libcudnn*"]
        S_NCCL["/usr/lib/*/libnccl*"]
        S_HDR["/usr/include/nccl*"]
    end

    subgraph "Unified Container" [Dockerfile.unified]
        T_LIB["/usr/lib/ARCH-linux-gnu/"]
        T_HDR["/usr/include/"]
        
        S_CUDNN --> T_LIB
        S_NCCL --> T_LIB
        S_HDR --> T_HDR
    end
    
    T_LIB --> LD["ldconfig"]
```
**Sources:** [Dockerfile.unified:92-126]()

### Phase 4: PyTorch and Backend Compilation
PyTorch is built from source (pinned to commit `32cb1dac`) to support CUDA 13.1 and Blackwell GPUs [Dockerfile.unified:153-163](). 

**Build Optimization Flags**

| Component | Flag | Purpose |
|-----------|------|---------|
| PyTorch | `TORCH_CUDA_ARCH_LIST` | Auto-detected: `sm_121` (ARM64) or `sm_120` (x86) [Dockerfile.unified:171]() |
| PyTorch | `USE_SYSTEM_NCCL=1` | Links against the NGC-sourced NCCL [Dockerfile.unified:178]() |
| llama.cpp | `GGML_CUDA=ON` | Enables CUDA acceleration for GGUF models [Dockerfile.unified:233]() |
| vLLM | `VLLM_TARGET_DEVICE=cuda` | Targets NVIDIA hardware [Dockerfile.unified:267]() |

**Sources:** [Dockerfile.unified:171-185](), [Dockerfile.unified:233](), [Dockerfile.unified:267]()

## Dockerfile.bot: Pipecat Cloud Container

### Build Command
```bash
docker build -f Dockerfile.bot -t gdx-spark-bot:latest .
```

### Key Configuration
The bot image is optimized for rapid deployment and execution on Pipecat Cloud.

1.  **Bytecode Compilation**: `UV_COMPILE_BYTECODE=1` ensures that Python source is compiled to `.pyc` during the build phase, reducing startup latency when the bot container initializes [Dockerfile.bot:4]().
2.  **Dependency Management**: It uses `uv sync --locked` with cache mounts to speed up the installation of the `pipecat-ai` framework and its dependencies [Dockerfile.bot:10-13]().
3.  **Entrypoint Selection**: By default, the build copies `bot_vllm.py` to `bot.py`, making it the standard entrypoint for the container [Dockerfile.bot:19]().

**Bot Dependency Structure**

```mermaid
graph TD
    subgraph "Base Image" [dailyco/pipecat-base:latest]
        Pipecat["Pipecat Framework"]
    end

    subgraph "Application Code" [pipecat_bots/]
        B_VLLM["bot_vllm.py"]
        B_STREAM["bot_interleaved_streaming.py"]
        S_AGG["sentence_aggregator.py"]
    end

    Pipecat --> B_VLLM
    Pipecat --> B_STREAM
    B_VLLM --> S_AGG
    B_STREAM --> S_AGG
```
**Sources:** [Dockerfile.bot:1-19](), [pipecat_bots/sentence_aggregator.py:19-25]()

## Build Optimization Strategies

### For Dockerfile.unified
*   **Layer Caching**: The Dockerfile is structured to install system dependencies [Dockerfile.unified:60-82]() and CUDA libraries [Dockerfile.unified:92-126]() before source compilation to maximize cache hits.
*   **Parallelism**: `MAX_JOBS=8` is set for PyTorch compilation to balance speed and memory usage [Dockerfile.unified:182]().

### For Dockerfile.bot
*   **Cache Mounts**: The use of `--mount=type=cache,target=/root/.cache/uv` allows the `uv` package manager to reuse downloaded wheels across different build runs on the same host [Dockerfile.bot:10]().
*   **Selective Copying**: Only the `pipecat_bots` directory is copied, preventing unnecessary bloat from the `src/` (service) or `models/` directories [Dockerfile.bot:16]().

**Sources:** [Dockerfile.unified:182](), [Dockerfile.bot:10-16]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This document provides a comprehensive reference for the three service APIs in the Nemotron Voice Agent system: ASR (Automatic Speech Recognition), TTS (Text-to-Speech), and LLM (Large Language Model). Each service exposes a distinct protocol optimized for its use case.

**Scope**: This page provides an overview of all three APIs, their communication patterns, and common concepts. For detailed protocol specifications, request/response schemas, and implementation examples, see the individual service API pages:

- [ASR WebSocket API](#9.1)
- [TTS WebSocket API](#9.2)
- [LLM HTTP API](#9.3)

For deployment configuration and service setup, see [Local Deployment](#4) and [Cloud Deployment](#5). For client-side integration within bots, see [Bot Implementations](#7).

## Service API Overview

The system exposes three independent service APIs, each designed for its specific streaming and latency requirements:

| Service | Protocol | Default Port | Primary Purpose | Key Features |
|---------|----------|--------------|-----------------|--------------|
| ASR | WebSocket | 8080 | Streaming speech-to-text | Bidirectional streaming, incremental transcripts, soft/hard reset |
| TTS | WebSocket | 8001 | Streaming text-to-speech | Adaptive mode switching, token-by-token input, chunked audio output |
| LLM | HTTP | 8000 | Text generation | Server-Sent Events streaming, KV cache management, multiple backends |

### System-to-Code Mapping: API Interfaces

The following diagram maps the high-level service interfaces to the specific classes and files that implement them.

Title: Service Implementation Map
```mermaid
graph TB
    subgraph "Bot Client (Pipecat Pipeline)"
        NVidiaWebSocketSTTService["NVidiaWebSocketSTTService<br/>(pipecat_bots/)"]
        MagpieWebSocketTTSService["MagpieWebSocketTTSService<br/>(pipecat_bots/magpie_websocket_tts.py)"]
        LLMService["LlamaCppBufferedLLMService<br/>(pipecat_bots/llama_cpp_buffered_llm.py)"]
    end
    
    subgraph "ASR Service Port 8080"
        ASRServer["ASRServer<br/>(src/nemotron_speech/server.py)"]
        ASRWebSocket["WebSocket: /<br/>Health: GET /health"]
    end
    
    subgraph "TTS Service Port 8001"
        TTSServer["MagpieTTSServer<br/>(Modal or Local)"]
        TTSWebSocket["WebSocket: /ws/tts/stream<br/>HTTP: POST /v1/audio/speech"]
    end
    
    subgraph "LLM Service Port 8000"
        LLMServer["llama.cpp / vLLM<br/>(Modal or Local)"]
        LLMEndpoints["llama.cpp: POST /completion<br/>vLLM: POST /v1/chat/completions"]
    end
    
    NVidiaWebSocketSTTService -->|"Binary: PCM Audio<br/>JSON: reset/end"| ASRWebSocket
    ASRWebSocket -->|"JSON: transcripts"| NVidiaWebSocketSTTService
    
    MagpieWebSocketTTSService -->|"JSON: init/text/close<br/>Token-by-token"| TTSWebSocket
    TTSWebSocket -->|"Binary: Audio chunks<br/>JSON: status"| MagpieWebSocketTTSService
    
    LLMService -->|"HTTP POST<br/>JSON: prompt"| LLMEndpoints
    LLMEndpoints -->|"SSE Stream<br/>Token-by-token"| LLMService
    
    ASRServer -.implements.-> ASRWebSocket
    TTSServer -.implements.-> TTSWebSocket
    LLMServer -.implements.-> LLMEndpoints
```

**Sources**: [src/nemotron_speech/server.py:73-82](), [pipecat_bots/magpie_websocket_tts.py:147-188](), [pipecat_bots/llama_cpp_buffered_llm.py:133-186]()

## Communication Patterns

### ASR: Bidirectional Streaming WebSocket

The ASR service maintains a persistent WebSocket connection with per-session state including encoder/decoder caches. Audio streams continuously from client to server, while transcripts stream back asynchronously.

**Key Protocol Features**:
- **Binary messages**: 16-bit PCM audio at 16kHz mono [src/nemotron_speech/server.py:88-88]()
- **JSON control messages**: `reset` with `finalize` parameter for soft/hard reset modes [src/nemotron_speech/server.py:302-311]()
- **Response types**: `transcript` messages with `is_final` and `finalize` flags [src/nemotron_speech/server.py:488-493]()
- **State management**: `ASRSession` dataclass tracks accumulated audio, encoder cache, decoder state [src/nemotron_speech/server.py:38-71]()

Title: ASR Session State and Message Flow
```mermaid
sequenceDiagram
    participant Client as "Bot<br/>(NVidiaWebSocketSTTService)"
    participant Server as "ASR Server<br/>(ASRServer.websocket_handler)"
    
    Client->>Server: "WebSocket Connect"
    Server->>Server: "_init_session()<br/>Initialize encoder/decoder cache"
    Server->>Client: "{'type': 'ready'}"
    
    loop "Continuous Streaming"
        Client->>Server: "Binary: PCM audio chunk"
        Server->>Server: "_handle_audio()<br/>Accumulate & process"
        alt "Enough frames for inference"
            Server->>Server: "_process_chunk()<br/>conformer_stream_step()"
            Server->>Client: "{'type': 'transcript', 'text': '...', 'is_final': false}"
        end
    end
    
    Client->>Server: "{'type': 'reset', 'finalize': false}"
    Note over Server: "Soft reset: return current text"
    Server->>Client: "{'type': 'transcript', 'is_final': true, 'finalize': false}"
    
    Client->>Server: "{'type': 'reset', 'finalize': true}"
    Server->>Server: "_reset_session()<br/>Add padding, keep_all_outputs=True"
    Server->>Client: "{'type': 'transcript', 'is_final': true, 'finalize': true}"
    Server->>Server: "_init_session()<br/>Reset decoder state"
```

**Sources**: [src/nemotron_speech/server.py:38-71](), [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:452-574]()

### TTS: Token-Streaming WebSocket with Adaptive Modes

The TTS service receives text tokens incrementally and streams audio chunks asynchronously. It switches modes adaptively: streaming mode for first segment (fast TTFB) and batch mode for subsequent segments (quality).

**Key Protocol Features**:
- **JSON text messages**: `init`, `text`, `close`, `cancel` control messages [pipecat_bots/magpie_websocket_tts.py:161-168]()
- **Binary responses**: 16-bit PCM audio at 22kHz mono [pipecat_bots/magpie_websocket_tts.py:59-59]()
- **JSON status messages**: `stream_created`, `segment_complete`, `done`, `error` [pipecat_bots/magpie_websocket_tts.py:420-477]()
- **Mode switching**: `mode` field in text messages controls streaming vs batch inference [pipecat_bots/magpie_websocket_tts.py:157-160]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:147-168](), [pipecat_bots/magpie_websocket_tts.py:397-480](), [pipecat_bots/magpie_websocket_tts.py:493-571]()

### LLM: HTTP Streaming with Server-Sent Events

The LLM service uses HTTP POST with streaming responses via Server-Sent Events (SSE). Two backend implementations are supported: llama.cpp with custom buffering and vLLM with OpenAI-compatible API.

**Key Protocol Features**:
- **Request format**: JSON body with `prompt` string (llama.cpp) or `messages` array (OpenAI format) [pipecat_bots/llama_cpp_buffered_llm.py:133-145]()
- **Response format**: SSE stream with token-by-token text deltas
- **Backend modes**: 
  - `LlamaCppBufferedLLMService`: Custom buffering with segment size control [pipecat_bots/llama_cpp_buffered_llm.py:148-156]()
  - `OpenAILLMService`: vLLM with OpenAI-compatible `/v1/chat/completions`
- **Parameters**: `temperature`, `repeat_penalty`, `slot_id` control [pipecat_bots/llama_cpp_buffered_llm.py:157-164]()

**Sources**: [pipecat_bots/llama_cpp_buffered_llm.py:133-186](), [pipecat_bots/llama_cpp_buffered_llm.py:32-60]()

## Message Type Definitions

### ASR Message Types

The ASR WebSocket protocol uses a mix of binary (audio) and JSON (control) messages:

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Client → Server | Audio | Binary | 16-bit PCM audio at 16kHz [src/nemotron_speech/server.py:88]() |
| Client → Server | `reset`/`end` | JSON | Control message with `finalize` boolean [src/nemotron_speech/server.py:302]() |
| Server → Client | `ready` | JSON | Connection established [src/nemotron_speech/server.py:288]() |
| Server → Client | `transcript` | JSON | Transcription result with `text`, `is_final`, `finalize` fields [src/nemotron_speech/server.py:488]() |

**Sources**: [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:452-574]()

### TTS Message Types

The TTS WebSocket protocol supports lifecycle management and adaptive mode switching:

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Client → Server | `init` | JSON | Initialize voice and language [pipecat_bots/magpie_websocket_tts.py:162]() |
| Client → Server | `text` | JSON | Submit text with mode/preset [pipecat_bots/magpie_websocket_tts.py:163]() |
| Client → Server | `close` | JSON | Flush remaining text and finish [pipecat_bots/magpie_websocket_tts.py:164]() |
| Server → Client | Audio | Binary | 16-bit PCM audio at 22kHz [pipecat_bots/magpie_websocket_tts.py:59]() |
| Server → Client | `segment_complete` | JSON | Segment finished, includes audio_ms [pipecat_bots/magpie_websocket_tts.py:166]() |

**Sources**: [pipecat_bots/magpie_websocket_tts.py:161-168](), [pipecat_bots/magpie_websocket_tts.py:420-477]()

## Audio Format Specifications

### ASR Input Audio
- **Encoding**: 16-bit signed integer PCM
- **Sample Rate**: 16,000 Hz [src/nemotron_speech/server.py:88]()
- **Channels**: 1 (mono)
- **Processing**: Audio is accumulated and processed in chunks defined by `shift_frames` (typically 160ms) [src/nemotron_speech/server.py:161-162]()

**Sources**: [src/nemotron_speech/server.py:88-106]()

### TTS Output Audio
- **Encoding**: 16-bit signed integer PCM
- **Sample Rate**: 22,000 Hz [pipecat_bots/magpie_websocket_tts.py:59]()
- **Channels**: 1 (mono)
- **Post-processing**: `MagpieWebSocketTTSService` handles 22kHz raw audio frames [pipecat_bots/magpie_websocket_tts.py:36-36]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:59-199]()

## Connection Management

### ASR Session Lifecycle
Each WebSocket connection maintains a `ASRSession` object with persistent state:
- `accumulated_audio`: Audio received so far [src/nemotron_speech/server.py:45-46]()
- `emitted_frames`: Count of frames sent to encoder [src/nemotron_speech/server.py:49-49]()
- `cache_last_channel`/`cache_last_time`: Encoder cache state [src/nemotron_speech/server.py:52-53]()

**Sources**: [src/nemotron_speech/server.py:38-71]()

### TTS Connection State
The `MagpieWebSocketTTSService` manages stream state across multiple text segments:
- `_is_first_segment`: Used for adaptive mode switching (stream vs batch) [pipecat_bots/magpie_websocket_tts.py:228-228]()
- `_gen`: Generation counter to invalidate stale audio from previous turns [pipecat_bots/magpie_websocket_tts.py:230-230]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:217-234]()

## Health Check Endpoints

| Service | Endpoint | Response |
|---------|----------|----------|
| ASR | `GET /health` | `{"status": "healthy", "model_loaded": true}` [src/nemotron_speech/server.py:660-665]() |

**Sources**: [src/nemotron_speech/server.py:660-665]()

---

# Page: ASR WebSocket API

# ASR WebSocket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr_client.py](examples/asr_client.py)
- [pipecat_bots/nvidia_stt.py](pipecat_bots/nvidia_stt.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This page documents the WebSocket API protocol for the Nemotron Speech ASR (Automatic Speech Recognition) service. It covers the message formats, audio requirements, connection lifecycle, and reset mechanisms used for streaming speech-to-text.

For implementation details of the ASR service architecture and streaming inference mechanisms, see [ASR Service Architecture](#6.1). For bot integration examples, see [Bot Implementations](#7).

---

## Overview

The ASR service provides real-time streaming speech recognition through a WebSocket interface. The server implementation (`ASRServer`) maintains per-connection session state and processes audio incrementally using the Nemotron Speech model. The client implementation (`NVidiaWebSocketSTTService`) integrates with the Pipecat framework to provide STT capabilities to voice agents.

**Key Components:**
- **Server**: `ASRServer` class in [src/nemotron_speech/server.py:73-82]()
- **Session State**: `ASRSession` dataclass in [src/nemotron_speech/server.py:38-71]()
- **Client**: `NVidiaWebSocketSTTService` class in [pipecat_bots/nvidia_stt.py:37-50]()

**Protocol Characteristics:**
- **Transport**: WebSocket (binary for audio, JSON text for control/transcripts)
- **Default Endpoint**: `ws://localhost:8080/`
- **Audio Format**: 16-bit PCM, 16kHz, mono
- **Streaming**: Incremental transcription with interim and final results

Sources: [src/nemotron_speech/server.py:73-86](), [pipecat_bots/nvidia_stt.py:37-58]()

---

## Connection Lifecycle

The following diagram illustrates the interaction between the Pipecat client and the ASR server.

**ASR Protocol Flow**
```mermaid
sequenceDiagram
    participant C as "NVidiaWebSocketSTTService"
    participant S as "ASRServer.websocket_handler"
    
    Note over C,S: Connection Phase
    C->>S: "WebSocket Connect"
    S->>S: "create ASRSession"
    S->>S: "_init_session()<br/>initialize encoder cache"
    S->>C: "{'type': 'ready'}"
    Note over C: "self._ready = True"
    
    Note over C,S: Streaming Phase
    loop "Audio Streaming"
        C->>S: "Binary: 16-bit PCM audio"
        S->>S: "_handle_audio()<br/>accumulate + process"
        S->>C: "{'type': 'transcript', 'text': '...', 'is_final': false}"
    end
    
    Note over C,S: Finalization Phase
    C->>S: "{'type': 'reset', 'finalize': false}"
    S->>S: "_reset_session(finalize=False)<br/>soft reset: return current text"
    S->>C: "{'type': 'transcript', 'text': '...', 'is_final': true, 'finalize': false}"
    
    C->>S: "{'type': 'reset', 'finalize': true}"
    S->>S: "_reset_session(finalize=True)<br/>add padding + keep_all_outputs"
    S->>S: "_process_final_chunk()<br/>capture trailing words"
    S->>S: "_init_session()<br/>reset decoder state"
    S->>C: "{'type': 'transcript', 'text': '...', 'is_final': true, 'finalize': true}"
    
    Note over C,S: Disconnect Phase
    C->>S: "WebSocket Close"
    S->>S: "delete session from self.sessions"
```

**Lifecycle Stages:**

1. **Connection**: Client connects, server creates `ASRSession` with unique ID and initializes encoder cache via `_init_session()` [src/nemotron_speech/server.py:239-271]()
2. **Ready**: Server sends `{"type": "ready"}` message, client sets `_ready = True` [src/nemotron_speech/server.py:291](), [pipecat_bots/nvidia_stt.py:335-346]()
3. **Streaming**: Client sends binary audio, server processes and returns interim transcripts [src/nemotron_speech/server.py:335-366]()
4. **Finalization**: Client sends reset messages (soft then hard) to complete transcription [src/nemotron_speech/server.py:452-574]()
5. **Disconnect**: Client closes connection, server removes session [src/nemotron_speech/server.py:316-332]()

Sources: [src/nemotron_speech/server.py:272-333](), [pipecat_bots/nvidia_stt.py:300-327]()

---

## Audio Format Requirements

The ASR service requires audio in a specific format for streaming inference:

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Encoding** | 16-bit PCM | Signed 16-bit linear PCM samples |
| **Sample Rate** | 16000 Hz | Fixed at 16kHz (model requirement) |
| **Channels** | 1 (mono) | Single audio channel |
| **Byte Order** | Little-endian | Standard for PCM audio |
| **Frame Type** | Binary WebSocket | Raw audio bytes sent as binary messages |

**Sample Conversion:**
The server converts incoming bytes to float32 for the model:
```python
audio_np = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
```
[src/nemotron_speech/server.py:337]()

**Chunking:**
Audio is processed in chunks when sufficient mel frames are available. The server accumulates audio and processes when `shift_frames` worth of new mel frames are ready (typically ~160ms per chunk with default `right_context=1`). [src/nemotron_speech/server.py:349-365]()

**Buffering:**
The `ASRSession.accumulated_audio` numpy array holds audio received since last hard reset [src/nemotron_speech/server.py:46](), enabling true incremental streaming inference where each chunk reuses encoder cache from previous chunks.

Sources: [src/nemotron_speech/server.py:88](), [src/nemotron_speech/server.py:335-366](), [pipecat_bots/nvidia_stt.py:44]()

---

## Message Protocol

### Client to Server Messages

#### Audio Data (Binary Frame)
Raw audio bytes sent as binary WebSocket messages.
- **Server Handling**: Method `ASRServer._handle_audio(session, audio_bytes)` [src/nemotron_speech/server.py:335-366]()
- **Accumulation**: Concatenates to `session.accumulated_audio` [src/nemotron_speech/server.py:343]()

#### Reset Control Message (JSON)
Signals end of speech segment and requests final transcription.

**Schema:**
```json
{
  "type": "reset",
  "finalize": true
}
```

**Fields:**
- `type`: Must be `"reset"`.
- `finalize`: `true` for hard reset (default), `false` for soft reset. [src/nemotron_speech/server.py:302-306]()

**Reset Types:**
1. **Soft Reset (`finalize=false`)**: Returns current cumulative text immediately (~0ms latency). Preserves all state. [src/nemotron_speech/server.py:485-502]()
2. **Hard Reset (`finalize=true`)**: Adds silence padding for decoder finalization. Processes with `keep_all_outputs=True`. Resets state. [src/nemotron_speech/server.py:504-574]()

Sources: [src/nemotron_speech/server.py:452-574](), [pipecat_bots/nvidia_stt.py:213-240]()

---

### Server to Client Messages

#### Ready Message
Sent after connection establishment.
```json
{ "type": "ready" }
```
[src/nemotron_speech/server.py:291]()

#### Transcript Message
Contains transcription results.

**Schema:**
```json
{
  "type": "transcript",
  "text": "recognized text content",
  "is_final": true,
  "finalize": true
}
```

**Message Types:**
1. **Interim Transcript** (`is_final=false`): Sent during streaming as new audio is processed. [src/nemotron_speech/server.py:355-362]()
2. **Soft Final** (`is_final=true`, `finalize=false`): Returns current cumulative text quickly without processing. [src/nemotron_speech/server.py:491-500]()
3. **Hard Final** (`is_final=true`, `finalize=true`): Contains only delta (new text) for deduplication. [src/nemotron_speech/server.py:546-551]()

**Server-Side Deduplication:**
The server tracks `ASRSession.last_emitted_text` and sends only the delta:
```python
if final_text.startswith(session.last_emitted_text):
    delta_text = final_text[len(session.last_emitted_text):].lstrip()
```
[src/nemotron_speech/server.py:531-540]()

Sources: [src/nemotron_speech/server.py:355-362](), [src/nemotron_speech/server.py:485-556](), [pipecat_bots/nvidia_stt.py:392-476]()

---

## Reset Mechanisms Detailed

**Reset Strategy Comparison**
```mermaid
graph TB
    subgraph "Soft Reset (finalize=false)"
        SR_Start["VADUserStoppedSpeakingFrame<br/>~200ms silence detected"]
        SR_Client["Client: _send_reset(finalize=False)"]
        SR_Server["Server: _reset_session(finalize=False)"]
        SR_Return["Return session.current_text<br/>~0ms latency"]
        SR_Send["Send: is_final=true, finalize=false"]
        SR_State["State: All preserved<br/>(decoder, cache, audio)"]
        
        SR_Start --> SR_Client
        SR_Client --> SR_Server
        SR_Server --> SR_Return
        SR_Return --> SR_Send
        SR_Send --> SR_State
    end
    
    subgraph "Hard Reset (finalize=true)"
        HR_Start["UserStoppedSpeakingFrame<br/>User finished speaking"]
        HR_Client["Client: _send_reset(finalize=True)"]
        HR_Server["Server: _reset_session(finalize=True)"]
        HR_Pad["Add silence padding<br/>(right_context+1)*shift_frames<br/>~320ms @ right_context=1"]
        HR_Process["_process_final_chunk()<br/>keep_all_outputs=True"]
        HR_Delta["Calculate delta text<br/>Server-side deduplication"]
        HR_Send["Send: is_final=true, finalize=true<br/>~50-100ms total latency"]
        HR_Reset["_init_session()<br/>Reset decoder + cache<br/>Clear audio buffer"]
        
        HR_Start --> HR_Client
        HR_Client --> HR_Server
        HR_Server --> HR_Pad
        HR_Pad --> HR_Process
        HR_Process --> HR_Delta
        HR_Delta --> HR_Send
        HR_Send --> HR_Reset
    end
    
    SR_State -.->|"May trigger later"| HR_Start
```

### Soft Reset (`finalize=false`)
Triggered on `VADUserStoppedSpeakingFrame` to provide quick UI feedback that user stopped speaking, while continuing to wait for complete transcription from hard reset [pipecat_bots/nvidia_stt.py:209-211](). It returns `session.current_text` directly [src/nemotron_speech/server.py:491]().

### Hard Reset (`finalize=true`)
Triggered on `UserStoppedSpeakingFrame` to get complete transcription before passing to LLM [pipecat_bots/nvidia_stt.py:185-199](). It adds silence padding to `accumulated_audio` [src/nemotron_speech/server.py:510-513]() and processes with `keep_all_outputs=True` [src/nemotron_speech/server.py:630]() to capture trailing words.

Sources: [src/nemotron_speech/server.py:452-574](), [pipecat_bots/nvidia_stt.py:164-211]()

---

## Health Check Endpoint

The server provides an HTTP health check endpoint at `/health`.

**Endpoint:** `GET http://<host>:<port>/health`

**Response Schema:**
```json
{
  "status": "healthy" | "loading",
  "model_loaded": true | false
}
```

**Implementation:**
```python
async def health_handler(self, request: web.Request) -> web.Response:
    return web.json_response({
        "status": "healthy" if self.model_loaded else "loading",
        "model_loaded": self.model_loaded,
    })
```
[src/nemotron_speech/server.py:660-665]()

Sources: [src/nemotron_speech/server.py:660-686]()

---

## Client Implementation Reference

### NVidiaWebSocketSTTService

The `NVidiaWebSocketSTTService` class in [pipecat_bots/nvidia_stt.py:37-481]() provides a Pipecat-compatible client for the ASR WebSocket API.

**Key Features:**
1. **Automatic Connection Management**: Connects on `StartFrame` [pipecat_bots/nvidia_stt.py:91-98](), disconnects on `EndFrame` or `CancelFrame` [pipecat_bots/nvidia_stt.py:100-143]().
2. **Frame Ordering Fix**: Holds `UserStoppedSpeakingFrame` until final transcript arrives to ensure `TranscriptionFrame` reaches aggregator first [pipecat_bots/nvidia_stt.py:186-198]().
3. **Two-Phase Reset Protocol**: Soft reset on `VADUserStoppedSpeakingFrame` [pipecat_bots/nvidia_stt.py:209-211](), Hard reset on `UserStoppedSpeakingFrame` [pipecat_bots/nvidia_stt.py:185-197]().
4. **Metrics Collection**: TTFB tracking from VAD stop to final transcript [pipecat_bots/nvidia_stt.py:450-462]().

Sources: [pipecat_bots/nvidia_stt.py:37-481]()

---

## Connection Parameters

### Server Configuration
**Command-Line Arguments:**
```bash
python -m nemotron_speech.server \
  --host 0.0.0.0 \
  --port 8080 \
  --model nvidia/nemotron-speech-streaming-en-0.6b \
  --right-context 1
```

**Right Context Options:**
- `0`: ~80ms ultra-low latency
- `1`: ~160ms low latency (recommended)
- `6`: ~560ms balanced
- `13`: ~1.12s highest accuracy
[src/nemotron_speech/server.py:30-35]()

### Client Configuration
**URL Format**: `ws://<host>:<port>/`

**Connection Options:**
```python
stt = NVidiaWebSocketSTTService(
    url="ws://localhost:8080",
    sample_rate=16000
)
```
[pipecat_bots/nvidia_stt.py:52-66]()

Sources: [src/nemotron_speech/server.py:688-713](), [pipecat_bots/nvidia_stt.py:52-66]()

---

# Page: TTS WebSocket API

# TTS WebSocket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/tts_server.py](src/nemotron_speech/tts_server.py)

</details>



## Purpose and Scope

This document provides a complete reference for the Magpie TTS WebSocket protocol, which enables real-time text-to-speech synthesis with adaptive streaming. The protocol supports both batch (full text generation) and streaming (incremental chunk generation) modes, with automatic quality/latency optimization.

For information about the TTS service architecture and overlap-add processing, see [6.2. TTS Service Architecture](). For the client implementation details, see [7.2. bot_interleaved_streaming](). This page focuses solely on the WebSocket streaming interface.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:1-20](), [src/nemotron_speech/tts_server.py:245-255]()

---

## Connection

The TTS WebSocket endpoint is available at:

```
ws://<server>:<port>/ws/tts/stream
```

The client establishes a persistent WebSocket connection that remains open for the duration of the conversation. Multiple text segments can be sent over a single connection. The connection supports full-duplex communication: text flows from client to server, audio and control messages flow back asynchronously.

**Connection lifecycle:**
1. Client establishes WebSocket connection to `/ws/tts/stream` [src/nemotron_speech/tts_server.py:245-247]()
2. Server accepts connection and initializes a `StreamState` [src/nemotron_speech/tts_server.py:257-263]()
3. Client sends `init` message to configure voice/language [pipecat_bots/magpie_websocket_tts.py:359-366]()
4. Server responds with `stream_created` containing a unique stream ID [src/nemotron_speech/tts_server.py:276-278]()
5. Client sends `text` messages as needed [pipecat_bots/magpie_websocket_tts.py:540-550]()
6. Server streams binary audio chunks and JSON status messages [src/nemotron_speech/tts_server.py:305-320]()
7. Client sends `close` to finalize or `cancel` to abort [pipecat_bots/magpie_websocket_tts.py:481-491]()
8. Connection remains open for subsequent synthesis requests.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:348-376](), [src/nemotron_speech/tts_server.py:245-330]()

---

## Message Protocol Overview

The protocol uses JSON messages for control and binary messages for audio data. All JSON messages follow the structure `{"type": "...", ...}` where `type` identifies the message category.

### Message Types Summary

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Client → Server | `init` | JSON | Initialize voice, language, and default mode |
| Client → Server | `text` | JSON | Submit text for synthesis |
| Client → Server | `close` | JSON | Signal end of text, flush remaining audio |
| Client → Server | `cancel` | JSON | Abort generation immediately |
| Client → Server | `ping` | JSON | Keep-alive / connectivity check |
| Server → Client | `stream_created` | JSON | Confirm stream initialization |
| Server → Client | (binary) | Binary | Audio chunk (16-bit PCM, 22kHz) |
| Server → Client | `segment_complete` | JSON | Segment finished, more may follow |
| Server → Client | `done` | JSON | All audio generated, stream complete |
| Server → Client | `error` | JSON | Error occurred during generation |
| Server → Client | `pong` | JSON | Response to ping |

**Sources:** [pipecat_bots/magpie_websocket_tts.py:162-168](), [src/nemotron_speech/tts_server.py:265-330]()

---

## Client Messages (Client → Server)

### `init` Message

Initialize a new TTS stream with voice and language configuration. Must be sent before any `text` messages.

**Schema:**
```json
{
  "type": "init",
  "voice": "aria",
  "language": "en",
  "default_mode": "batch"
}
```

**Fields:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `type` | string | Yes | - | Must be `"init"` |
| `voice` | string | No | `"aria"` | Speaker voice. Options: `"john"`, `"sofia"`, `"aria"`, `"jason"`, `"leo"` |
| `language` | string | No | `"en"` | Language code. Options: `"en"`, `"es"`, `"de"`, `"fr"`, `"vi"`, `"it"`, `"zh"` |
| `default_mode` | string | No | `"batch"` | Default synthesis mode. Options: `"batch"`, `"stream"` |

**Behavior:**
- Creates a new `TTSStream` via `StreamManager.create_stream()` [src/nemotron_speech/tts_server.py:266-278]()
- Resets all previous stream state for that connection.
- Server responds with `stream_created` message.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:359-366](), [src/nemotron_speech/tts_server.py:266-278]()

---

### `text` Message

Submit text for synthesis. The server accumulates text and generates audio in segments.

**Schema:**
```json
{
  "type": "text",
  "text": "Hello, world!",
  "mode": "stream",
  "preset": "conservative"
}
```

**Fields:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `type` | string | Yes | - | Must be `"text"` |
| `text` | string | Yes | - | Text to synthesize. |
| `mode` | string | No | `default_mode` | Synthesis mode: `"batch"` (quality) or `"stream"` (latency) |
| `preset` | string | No | `"conservative"` | Streaming preset (if `mode="stream"`). Options: `"aggressive"`, `"balanced"`, `"conservative"` |

**Streaming Presets:**

| Preset | TTFB | `min_first_chunk_frames` | Use Case |
|--------|------|-------------------------|----------|
| `aggressive` | ~185ms | 8 | Absolute minimum latency |
| `balanced` | ~280ms | 12 | Balance of latency and quality |
| `conservative` | ~370ms | 16 | Better quality (default) |

**Sources:** [pipecat_bots/magpie_websocket_tts.py:493-565](), [src/nemotron_speech/tts_server.py:279-301]()

---

### `close` Message

Signal that no more text will be sent. The server completes pending audio and sends `done`.

**Schema:**
```json
{
  "type": "close"
}
```

**Behavior:**
- Server transitions stream to `StreamState.CLOSED` [src/nemotron_speech/tts_server.py:302-310]()
- Triggers final audio flush.
- Does NOT disconnect the WebSocket.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:481-491](), [src/nemotron_speech/tts_server.py:302-310]()

---

### `cancel` Message

Immediately abort current generation and discard all pending audio.

**Schema:**
```json
{
  "type": "cancel"
}
```

**Behavior:**
- Server calls `StreamManager.cancel_stream()` [src/nemotron_speech/tts_server.py:311-316]()
- Discards all pending segments in the queue.
- Generation counter `_gen` is incremented on the client to ignore stale audio [pipecat_bots/magpie_websocket_tts.py:314-315]()

**Sources:** [pipecat_bots/magpie_websocket_tts.py:311-316](), [src/nemotron_speech/tts_server.py:311-316]()

---

## Server Messages (Server → Client)

### Binary Audio Data

Raw audio chunks sent as binary WebSocket messages.

**Format:**
- **Encoding:** 16-bit signed PCM (little-endian)
- **Sample Rate:** 22,000 Hz (mono)
- **Byte Order:** Each sample is 2 bytes.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:58-59](), [src/nemotron_speech/tts_server.py:41]()

### `segment_complete` Message

Sent when a text segment has been fully synthesized.

**Schema:**
```json
{
  "type": "segment_complete",
  "segment": 1,
  "audio_ms": 1234.5
}
```

**Behavior:**
- Client may inject inter-sentence silence [pipecat_bots/magpie_websocket_tts.py:444-453]()
- Client pushes `ChunkedLLMContinueGenerationFrame` upstream to LLM [pipecat_bots/magpie_websocket_tts.py:455-456]()

**Sources:** [pipecat_bots/magpie_websocket_tts.py:430-456](), [src/nemotron_speech/tts_server.py:321-325]()

---

## Code Entity Space Mapping

The following diagrams bridge the protocol concepts to specific code entities in the implementation.

### TTS Server Protocol Handling
This diagram shows how the `tts_server.py` handles the WebSocket lifecycle and interacts with the `StreamManager`.

```mermaid
sequenceDiagram
    participant WS as "FastAPI WebSocket"
    participant H as "tts_server.py:tts_stream_handler"
    participant SM as "adaptive_stream.py:StreamManager"
    participant ST as "adaptive_stream.py:TTSStream"

    WS->>H: "connect /ws/tts/stream"
    H->>SM: "get_stream_manager()"
    
    WS->>H: "JSON: {'type': 'init', ...}"
    H->>SM: "create_stream(voice, language)"
    SM-->>H: "TTSStream instance"
    H->>WS: "JSON: {'type': 'stream_created'}"
    
    WS->>H: "JSON: {'type': 'text', 'text': '...'}"
    H->>ST: "add_text(text, mode, preset)"
    
    loop Audio Generation
        ST-->>H: "Yields (bytes, segment_info)"
        H->>WS: "Binary: Audio bytes"
    end
    
    WS->>H: "JSON: {'type': 'close'}"
    H->>ST: "close()"
    H->>WS: "JSON: {'type': 'done'}"
```
**Sources:** [src/nemotron_speech/tts_server.py:245-330](), [src/nemotron_speech/adaptive_stream.py:33-40]()

### Client-Side Generation Tracking
This diagram shows how the `MagpieWebSocketTTSService` manages generation IDs to handle interruptions.

```mermaid
graph TD
    subgraph "MagpieWebSocketTTSService State"
        G["_gen (int)"]
        CG["_confirmed_gen (int)"]
    end

    I["InterruptionFrame"] -->|Increment| G
    I -->|Send| SC["WebSocket: {'type': 'cancel'}"]
    
    RC["Receive: stream_created"] -->|Set CG = G| CG
    
    RA["Receive: Binary Audio"] --> V{G == CG?}
    V -->|Yes| P["push_frame(TTSAudioRawFrame)"]
    V -->|No| D["Discard (Stale Audio)"]
```
**Sources:** [pipecat_bots/magpie_websocket_tts.py:290-323](), [pipecat_bots/magpie_websocket_tts.py:400-429]()

---

## Audio Output Format Details

| Property | Value |
|----------|-------|
| **Sample Rate** | 22,000 Hz |
| **Bit Depth** | 16-bit |
| **Channels** | 1 (Mono) |
| **Format** | Signed Integer (PCM) |
| **Endianness** | Little-endian |

**Duration Calculation:**
`duration_ms = len(audio_bytes) / (22000 * 2) * 1000`

**Sources:** [pipecat_bots/magpie_websocket_tts.py:58-59](), [src/nemotron_speech/tts_server.py:41]()

---

# Page: LLM HTTP API

# LLM HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llm_client.py](examples/llm_client.py)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [vllm_plugins/nano_v3_reasoning_parser.py](vllm_plugins/nano_v3_reasoning_parser.py)

</details>



This document provides a complete API reference for the LLM HTTP endpoints in the Nemotron Voice Agent system. The system supports two LLM backends, each with distinct HTTP interfaces:

1.  **llama.cpp** - Custom `/completion` endpoint for single-GPU quantized inference using a buffered approach.
2.  **vLLM** - OpenAI-compatible `/v1/chat/completions` API for multi-GPU production inference with full BF16 precision.

For information about how bots integrate with these services, see [Bot Implementations](). For details on the two LLM service architectures and their trade-offs, see [LLM Service Architecture]().

---

## API Comparison

The following table summarizes the key differences between the two LLM HTTP interfaces:

| Feature | llama.cpp `/completion` | vLLM `/v1/chat/completions` |
| :--- | :--- | :--- |
| **API Style** | Custom prompt-based | OpenAI-compatible messages |
| **Streaming** | Server-Sent Events (SSE) | Server-Sent Events (SSE) |
| **Input Format** | Raw string prompt (ChatML) | Array of message objects |
| **Precision** | Q4/Q8 quantized | BF16 full precision |
| **KV Cache** | Single-slot with explicit cache control | Multi-request automatic |
| **GPU Support** | Single GPU | Multi-GPU with tensor parallelism |
| **Use Case** | Low-latency single-GPU with buffered streaming | High-quality multi-GPU with full responses |
| **Typical Latency** | Lower (aggressive cache reuse) | Higher (full precision, larger model) |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31](), [pipecat_bots/bot_vllm.py:1-40]()

---

## llama.cpp HTTP API

The llama.cpp server provides a custom HTTP API for text completion with explicit KV cache management. This API is utilized by the `LlamaCppBufferedLLMService` to achieve near 100% KV cache reuse by operating in a single-slot mode.

### Architecture Overview

The following diagram bridges the Pipecat service entities to the llama.cpp HTTP endpoints.

```mermaid
graph TB
    subgraph "Bot Process (Code Entity Space)"
        LLMService["LlamaCppBufferedLLMService"]
        HTTPClient["httpx.AsyncClient"]
        SentBuf["SentenceBuffer"]
        
        LLMService -->|"uses"| HTTPClient
        LLMService -->|"buffers into"| SentBuf
    end
    
    subgraph "llama.cpp Server (Natural Language Space)"
        PropsEndpoint["/props<br/>GET<br/>Query server config"]
        CompletionEndpoint["/completion<br/>POST<br/>Stream generation"]
        ModelSlot["Slot 0<br/>KV Cache<br/>--parallel 1"]
        
        PropsEndpoint -.->|"reports n_ctx"| ModelSlot
        CompletionEndpoint -->|"interacts with"| ModelSlot
    end
    
    HTTPClient -->|"1. _get_props()"| PropsEndpoint
    HTTPClient -->|"2. _generate_segment()"| CompletionEndpoint
    CompletionEndpoint -->|"SSE stream chunks"| HTTPClient
    
    PropsEndpoint -->|"JSON response"| HTTPClient
```

**Diagram: llama.cpp Client-Server Communication Flow**

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-267](), [pipecat_bots/llama_cpp_buffered_llm.py:617-696]()

---

### Endpoint: GET /props

Query server configuration and capabilities. The service calls this during `start()` to configure context limits.

#### Request
```http
GET /props HTTP/1.1
Host: localhost:8000
```

#### Response Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `default_generation_settings.n_ctx` | integer | Context size per slot (tokens). |
| `total_slots` | integer | Number of available inference slots (expected: 1). |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-260]()

---

### Endpoint: POST /completion

Generate text completion with streaming output and KV cache control.

#### Request Parameters
| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `prompt` | string | Yes | Full prompt text including conversation history. |
| `n_predict` | integer | Yes | Max tokens to generate (e.g., 24 for first segment). |
| `id_slot` | integer | Yes | Slot ID to use (0 for single-slot mode). |
| `cache_prompt` | boolean | Yes | Enable KV cache for prompt prefix matching. |
| `stream` | boolean | Yes | Enable Server-Sent Events streaming. |
| `stop` | array[string]| No | Stop sequences (e.g., `["<|im_end|>"]`). |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:617-626]()

### KV Cache Optimization Strategy

The service achieves 100% KV cache reuse by ensuring the prompt prefix remains stable across calls within a turn.

```mermaid
sequenceDiagram
    participant LLM as LlamaCppBufferedLLMService
    participant Server as llama.cpp /completion
    participant Cache as "Slot 0 KV Cache"
    
    Note over LLM,Cache: Turn Start
    LLM->>Server: POST /completion (n_predict=24, cache_prompt=true)
    Server->>Cache: Partial Hit / Evaluate new tokens
    Server-->>LLM: SSE Tokens...
    
    Note over LLM,Cache: Buffered Continuation
    LLM->>Server: POST /completion (n_predict=32, cache_prompt=true)
    Note right of Server: Prompt prefix matches exactly
    Server->>Cache: 100% Cache Hit
    Server-->>LLM: SSE Tokens (Zero prompt eval time)
```

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31](), [pipecat_bots/llama_cpp_buffered_llm.py:600-696]()

---

## vLLM OpenAI-Compatible API

vLLM provides an OpenAI-compatible HTTP API at `/v1/chat/completions`. This is used for production-grade multi-GPU deployments.

### Architecture Overview

```mermaid
graph TB
    subgraph "Bot Process (Code Entity Space)"
        BotVLLM["bot_vllm.py"]
        OpenAISvc["OpenAILLMService"]
        Aggregator["SentenceAggregator"]
        
        BotVLLM -->|"configures"| OpenAISvc
        OpenAISvc -->|"streams to"| Aggregator
    end
    
    subgraph "vLLM Server (Natural Language Space)"
        V1Endpoint["/v1/chat/completions<br/>POST"]
        Reasoning["NanoV3ReasoningParser"]
        Engine["vLLM Engine<br/>BF16 Precision"]
        
        V1Endpoint -->|"uses"| Reasoning
        Reasoning -->|"executes on"| Engine
    end
    
    OpenAISvc -->|"HTTP POST (messages)"| V1Endpoint
    V1Endpoint -->|"SSE stream chunks"| OpenAISvc
```

**Diagram: vLLM OpenAI API Integration**

**Sources:** [pipecat_bots/bot_vllm.py:117-132](), [vllm_plugins/nano_v3_reasoning_parser.py:6-15]()

---

### Endpoint: POST /v1/chat/completions

Generate chat completion using standard OpenAI message format.

#### Request Format
The system uses `extra_body` to control Nemotron-specific features like thinking mode.

```json
{
  "model": "/workspace/models/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16",
  "messages": [{"role": "user", "content": "Hello!"}],
  "stream": true,
  "extra_body": {
    "chat_template_kwargs": {
      "enable_thinking": false
    }
  }
}
```

#### Thinking Mode Control
The `NanoV3ReasoningParser` handles the `enable_thinking` flag. When set to `False`, the model does not emit `<think>` tags, and the parser ensures content is correctly mapped to the `content` field rather than `reasoning_content`.

**Sources:** [examples/llm_client.py:29-31](), [vllm_plugins/nano_v3_reasoning_parser.py:21-38]()

---

## Response Format (Streaming)

Both services use Server-Sent Events (SSE).

### llama.cpp SSE Structure
```
data: {"content": "Hello", "stop": false}
...
data: {"content": "", "stop": true, "timings": {"cache_n": 256, "prompt_n": 0}}
```
The `timings` field in the final event is critical for monitoring `cache_hit_ratio`.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:633-695]()

### vLLM SSE Structure
Follows standard OpenAI `chat.completion.chunk` format.
```
data: {"choices": [{"delta": {"content": "Hello"}, "finish_reason": null}]}
...
data: {"choices": [{"delta": {}, "finish_reason": "stop"}]}
```

**Sources:** [examples/llm_client.py:46-51]()

---

## Metrics and Monitoring

The `LlamaCppBufferedLLMService` emits an `LLMSlotMetricsFrame` containing detailed cache performance data.

| Metric | Calculation | Significance |
| :--- | :--- | :--- |
| `cache_hit_ratio` | `tokens_cached / (cached + evaluated)` | Overall efficiency. |
| `first_segment_cache_hit_ratio` | First segment cached / total first segment | Primary driver of TTFB. |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:105-120]()

---

## Error Handling

| Scenario | Service Behavior |
| :--- | :--- |
| **HTTP Timeout** | Services use a default timeout (e.g., 300s for llama.cpp). |
| **Interruption** | llama.cpp service catches `RemoteProtocolError` if the server closes the connection during an interruption. |
| **Empty Response** | If no tokens are generated before completion, the service emits an `LLMFullResponseEndFrame` to close the pipeline segment. |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:210](), [pipecat_bots/llama_cpp_buffered_llm.py:683-687]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2v-latency-testing.md](docs/v2v-latency-testing.md)
- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)

</details>



This page provides guidance on understanding and optimizing system performance, focusing on voice-to-voice (V2V) latency, resource utilization, and quality trade-offs. It covers the performance characteristics of different deployment configurations, model quantization strategies, memory management techniques, and metrics collection mechanisms.

For detailed information on specific optimization strategies:
- **Voice-to-Voice Latency**: Explain V2V latency measurement, optimization strategies, and expected latency ranges for each bot variant. See [Voice-to-Voice Latency](#10.1).
- **Model Quantization**: Explain GGUF quantization levels (Q4, Q8), their memory requirements, and quality trade-offs. See [Model Quantization](#10.2).
- **GPU Memory Management**: Detail VRAM requirements per configuration, memory optimization techniques, and `PYTORCH_CUDA_ALLOC_CONF` settings. See [GPU Memory Management](#10.3).
- **Metrics and Benchmarking**: Document available metrics (TTFB, processing time, V2V latency), how to collect them, and interpret results. See [Metrics and Benchmarking](#10.4).

---

## Performance Characteristics by Configuration

The system provides three distinct bot implementations, each optimized for different deployment scenarios and performance requirements. The primary performance metric is voice-to-voice (V2V) latency, measured from when the user stops speaking until the bot's audio response begins playing [pipecat_bots/v2v_metrics.py:18-27]().

### Bot Variants Comparison

| Bot Implementation | V2V Latency (P50) | GPU Requirements | Optimization Focus |
|-------------------|-------------|------------------|-------------------|
| `bot_interleaved_streaming.py` | ~500ms - 1.2s | Single GPU (32GB+ VRAM) | Minimum latency via buffered LLM + adaptive TTS |
| `bot_vllm.py` | ~2-3s | Multi-GPU (72GB+ VRAM) | Maximum quality via full precision BF16 inference |
| `bot_modal.py` | Variable | Serverless (A100/H100) | Scalability via remote service discovery |

**Latency Optimization Path: bot_interleaved_streaming**

```mermaid
graph TB
    UserSpeech["User stops speaking<br/>(VAD detects silence)"]
    VAD_Wait["VAD_STOP_SECS<br/>(0.2s delay)"]
    ASR_Proc["NemotronSTT<br/>(~20ms)"]
    LLM_First["LlamaCppBufferedLLMService<br/>(First 24 tokens)"]
    TTS_Stream["MagpieWebSocketTTSService<br/>(Streaming Mode)"]
    AudioStart["Bot audio starts<br/>(V2V TTFB)"]
    
    LLM_Next["LLM next segment<br/>(32 tokens)"]
    TTS_Batch["TTS Batch Mode<br/>(Quality optimized)"]
    
    UserSpeech --> VAD_Wait
    VAD_Wait --> ASR_Proc
    ASR_Proc --> LLM_First
    LLM_First --> TTS_Stream
    TTS_Stream --> AudioStart
    AudioStart --> LLM_Next
    LLM_Next --> TTS_Batch
```

**Key Optimization: Interleaved Streaming**
The `bot_interleaved_streaming.py` implementation achieves sub-second latency through an interleaving strategy where the LLM generates small segments (24 tokens initially) that are immediately sent to TTS [pipecat_bots/bot_interleaved_streaming.py:208-216](). This enables the first audio to start playing before the complete LLM response finishes generating.

Sources: [docs/v2v-latency-testing.md:157-162](), [pipecat_bots/bot_interleaved_streaming.py:1-10](), [pipecat_bots/v2v_metrics.py:18-27]()

---

## Latency Components Breakdown

The total voice-to-voice latency consists of several sequential components. The `V2VMetricsProcessor` tracks the time from `VADUserStoppedSpeakingFrame` to `BotStartedSpeakingFrame` [pipecat_bots/v2v_metrics.py:44-54]().

### Latency Component Flow

```mermaid
graph LR
    subgraph "Detection"
        VAD["SileroVADAnalyzer<br/>(VAD_STOP_SECS)"]
    end
    
    subgraph "Transcription"
        ASR["NemotronSTT<br/>(Streaming)"]
    end
    
    subgraph "Generation"
        LLM["LlamaCppBufferedLLM<br/>(First Segment)"]
    end
    
    subgraph "Synthesis"
        TTS["MagpieTTSService<br/>(Streaming Mode)"]
    end
    
    VAD --> ASR
    ASR --> LLM
    LLM --> TTS
    TTS --> Output["Audio Output"]
```

**Critical Path Analysis**
1. **VAD stop threshold** (`VAD_STOP_SECS = 0.2`): Fixed 200ms wait to confirm turn completion [docs/v2v-latency-testing.md:140]().
2. **ASR processing**: Consistently fast at 16-24ms [docs/v2v-latency-testing.md:198]().
3. **LLM TTFB**: Drops from ~800ms (cold) to ~150ms (warm) due to KV cache reuse [docs/v2v-latency-testing.md:196]().
4. **TTS TTFB**: Consistent 100-113ms with WebSocket streaming [docs/v2v-latency-testing.md:200]().

Sources: [docs/v2v-latency-testing.md:136-152](), [pipecat_bots/v2v_metrics.py:44-67]()

---

## KV Cache Optimization

The system achieves significant performance gains through 100% KV cache reuse in the `LlamaCppBufferedLLMService` [docs/v2v-latency-testing.md:184-193]().

### LLM Cache Performance

```mermaid
graph TB
    subgraph "Turn 1 (Cold)"
        Prompt1["System + User 1"]
        Gen1["Generate Response 1"]
        Fill["Populate KV Cache"]
    end
    
    subgraph "Turn 2 (Warm)"
        Prompt2["User 2"]
        Reuse["Reuse System + User 1<br/>+ Response 1"]
        Gen2["Generate Response 2"]
    end
    
    Prompt1 --> Gen1
    Gen1 --> Fill
    Fill --> Reuse
    Reuse --> Prompt2
    Prompt2 --> Gen2
```

With a persistent connection, LLM TTFB drops significantly as the conversation progresses because the system never re-processes tokens already in the cache [docs/v2v-latency-testing.md:186-193]().

Sources: [docs/v2v-latency-testing.md:15-18](), [docs/v2v-latency-testing.md:196]()

---

## Adaptive TTS Streaming

The TTS service optimizes the trade-off between TTFB and audio quality by switching modes during a single response [pipecat_bots/bot_interleaved_streaming.py:151-160]().

### Adaptive Mode Architecture

```mermaid
graph LR
    FirstSeg["First Sentence"]
    Stream["Streaming Mode<br/>(Fast TTFB)"]
    NextSeg["Subsequent Sentences"]
    Batch["Batch Mode<br/>(High Quality)"]
    
    FirstSeg --> Stream
    NextSeg --> Batch
```

1. **First segment**: Uses `streaming_preset="conservative"` for immediate playback [pipecat_bots/bot_interleaved_streaming.py:155]().
2. **Subsequent segments**: Switches to batch processing for improved audio fidelity [pipecat_bots/bot_interleaved_streaming.py:156]().

Sources: [pipecat_bots/bot_interleaved_streaming.py:151-160]()

---

## Benchmarking and Metrics

The codebase includes dedicated scripts for automated performance measurement.

### Standardized Test Procedure
The `scripts/run_20_turn_test.py` script executes a 20-turn conversation (10 short, 10 long utterances) to measure sustained performance [docs/v2v-latency-testing.md:39-45]().

**Extracted Metrics Example**:
| Metric | Min | P50 | P90 | Max |
|--------|-----|-----|-----|-----|
| ASR    | 16ms| 18ms| 21ms| 24ms|
| LLM    | 88ms| 162ms| 184ms| 205ms|
| TTS    | 100ms| 107ms| 112ms| 113ms|
| V2V    | 432ms| 508ms| 544ms| 3463ms|

*Note: High Max V2V is typically due to SmartTurn INCOMPLETE detection adding delay [docs/v2v-latency-testing.md:164-165]().*

### V2V Metrics Processor
The `V2VMetricsProcessor` is placed just before `transport.output()` in the pipeline to measure the final delivery time [pipecat_bots/v2v_metrics.py:26-27]().

Sources: [docs/v2v-latency-testing.md:59-64](), [docs/v2v-latency-testing.md:157-162](), [pipecat_bots/v2v_metrics.py:18-38]()

---

# Page: Voice-to-Voice Latency

# Voice-to-Voice Latency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2v-latency-testing.md](docs/v2v-latency-testing.md)
- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)
- [scripts/run_20_turn_test.py](scripts/run_20_turn_test.py)

</details>



## Purpose and Scope

This page explains voice-to-voice (V2V) latency measurement, optimization strategies, and expected latency ranges in the Nemotron Voice Agent system. V2V latency is the time from when a user finishes speaking until the bot begins speaking its response—a critical metric for natural conversation flow.

For information about the broader bot pipeline architecture and frame processing flow, see [Bot Architecture Overview](). For details on individual service latencies and optimization, see [Performance and Optimization]().

## What is Voice-to-Voice Latency?

Voice-to-voice latency measures the total time from the **end of user speech** to the **start of bot speech**. This metric captures the complete processing pipeline including:

1.  **VAD detection**: VAD detecting end of user utterance (0.2s silence).
2.  **Transcription finalization**: ASR completing the transcript.
3.  **LLM generation**: Language model generating a response (first segment).
4.  **Speech synthesis**: TTS producing the first audio chunk.
5.  **Audio delivery**: Streaming audio to the user over the transport.

The system uses a consistent VAD silence threshold of **0.2 seconds** to determine both when a user has stopped speaking and when V2V timing measurement begins. This ensures measurement consistency across different bot configurations.

**Sources:** [docs/v2v-latency-testing.md:136-145](), [pipecat_bots/bot_interleaved_streaming.py:82](), [pipecat_bots/v2v_metrics.py:18-27]()

## V2V Measurement Architecture

```mermaid
graph TB
    subgraph "V2V Timer Window"
        UserSpeech["User Speech Active"]
        VADSilence["VAD Detects 0.2s Silence<br/>VADUserStoppedSpeakingFrame<br/>TIMER START"]
        Processing["Pipeline Processing:<br/>- ASR finalization<br/>- LLM generation<br/>- TTS synthesis"]
        FirstAudio["BotStartedSpeakingFrame<br/>TIMER STOP"]
        
        UserSpeech --> VADSilence
        VADSilence --> Processing
        Processing --> FirstAudio
    end
    
    subgraph "V2VMetricsProcessor"
        TimerStart["process_frame(VADUserStoppedSpeakingFrame)<br/>Record self._vad_stopped_time"]
        TimerStop["process_frame(BotStartedSpeakingFrame)<br/>Calculate v2v_time"]
        LogMetric["Log V2VMetrics: ServerVoiceToVoice TTFB"]
        
        TimerStart --> TimerStop
        TimerStop --> LogMetric
    end
    
    VADSilence -.triggers.-> TimerStart
    FirstAudio -.triggers.-> TimerStop
```

The `V2VMetricsProcessor` class implements V2V latency measurement by tracking frame timestamps through the pipeline. It starts timing when `VADUserStoppedSpeakingFrame` is detected (user stops speaking for 0.2s) and stops when the `BotStartedSpeakingFrame` reaches the processor, typically placed just before the transport output.

**Key Implementation Details:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `V2VMetricsProcessor` | [pipecat_bots/v2v_metrics.py:18-27]() | Main V2V measurement processor |
| `VAD_STOP_SECS` | [pipecat_bots/bot_interleaved_streaming.py:82]() | 0.2s silence threshold for consistency |
| `vad_stop_secs` parameter | [pipecat_bots/v2v_metrics.py:29-37]() | Passed to processor to account for detection delay |

**Sources:** [pipecat_bots/v2v_metrics.py:18-77](), [pipecat_bots/bot_interleaved_streaming.py:82]()

## Latency Components Breakdown

```mermaid
sequenceDiagram
    participant User
    participant VAD as "SileroVADAnalyzer"
    participant SmartTurn as "LocalSmartTurnAnalyzerV3"
    participant ASR as "NVidiaWebSocketSTTService"
    participant LLM as "LlamaCppBufferedLLMService"
    participant TTS as "MagpieWebSocketTTSService"
    participant V2V as "V2VMetricsProcessor"
    
    Note over User,V2V: User finishes speaking
    User->>VAD: 0.2s silence detected
    VAD->>V2V: VADUserStoppedSpeakingFrame<br/>TIMER START
    VAD->>SmartTurn: Check turn completion
    SmartTurn->>ASR: Soft reset (finalize=False)<br/>~0ms latency
    ASR-->>SmartTurn: Quick transcript
    SmartTurn->>ASR: Hard reset (finalize=True)<br/>~50-100ms latency
    ASR-->>LLM: Final transcript
    
    Note over LLM: LLM TTFB drops with KV Cache reuse
    
    LLM->>LLM: Generate first segment<br/>(24 tokens)
    LLM->>TTS: First sentence
    TTS->>TTS: Adaptive mode<br/>Streaming TTFB ~100-115ms
    TTS->>V2V: BotStartedSpeakingFrame<br/>TIMER STOP
    Note over User,V2V: Total V2V: ~500ms (Warm)
```

### Component-Level Latency Table (Warm Cache)

Based on 20-turn persistent connection tests, the following ranges are expected for the `bot_interleaved_streaming` variant:

| Component | Latency Range | Notes |
|-----------|---------------|-------|
| **VAD Detection** | 200ms (fixed) | `VAD_STOP_SECS` constant |
| **ASR TTFB** | 16ms - 25ms | Streaming ASR is consistently fast |
| **LLM TTFB** | 88ms - 205ms | Warm KV cache (drops from ~800ms cold) |
| **TTS TTFB** | 100ms - 113ms | WebSocket streaming with Magpie |
| **Total V2V** | **432ms - 544ms** | Typical range for successful SmartTurn |

**Sources:** [docs/v2v-latency-testing.md:157-163](), [docs/v2v-latency-testing.md:196-200]()

## Bot Variant Comparison

### Comparison Table

| Feature | bot_interleaved_streaming | bot_vllm | bot_modal |
|---------|---------------------------|----------|----------------|
| **Expected V2V (Warm)** | **~500ms** | 1.5-2.5s | 1.0-2.0s |
| **LLM Mode** | `LlamaCppBufferedLLMService` | vLLM OpenAI API | vLLM / llama.cpp |
| **LLM Strategy** | Buffered streaming (24/32 tokens) | Full generation (SentenceAggregator) | Remote Service |
| **TTS Mode** | Adaptive (streaming→batch) | Batch only | Adaptive |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | `LocalSmartTurnAnalyzerV3` | SmartTurn |
| **KV Cache Reuse** | 100% (Single-slot) | Multi-slot | Depends on service |

**Sources:** [docs/v2v-latency-testing.md:157-163](), [pipecat_bots/bot_interleaved_streaming.py:208-217]()

## Optimization Strategies

### 1. Persistent Connections and KV Cache Reuse
The primary optimization for multi-turn latency is maintaining a persistent WebRTC connection. This allows the LLM to reuse the KV cache for previous turns. In the 20-turn test, LLM TTFB drops from over 800ms on the first turn to ~150ms once the cache hit rate reaches 85%+.

**Sources:** [docs/v2v-latency-testing.md:15-19](), [docs/v2v-latency-testing.md:188-192]()

### 2. Buffered LLM Segmentation
The `LlamaCppBufferedLLMService` uses a specific segmentation strategy to minimize Time to First Byte:
- **First Segment**: Limited to 24 tokens to quickly extract the first sentence for TTS.
- **Subsequent Segments**: Increased to 32 tokens to balance throughput and quality.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:208-217]()

### 3. Adaptive TTS Streaming
The `MagpieWebSocketTTSService` uses an adaptive mode where the first sentence is processed in a low-latency streaming mode (using a "conservative" preset), while subsequent sentences are processed in batch mode for higher quality.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:150-160]()

## Running V2V Latency Tests

The repository includes a dedicated testing suite to measure these metrics under realistic conditions.

### The 20-Turn Test Client
The `scripts/run_20_turn_test.py` script executes a sequence of 10 short and 10 long utterances using the `MultiTurnVoiceAgentClient`.

**Execution:**
1. Start the bot: `uv run pipecat_bots/bot_interleaved_streaming.py -t webrtc > /tmp/bot_v2v_test.log 2>&1 &`
2. Run test: `uv run scripts/run_20_turn_test.py`

**Sources:** [docs/v2v-latency-testing.md:25-43](), [scripts/run_20_turn_test.py:20-43]()

### Extracting Metrics from Logs
Metrics can be extracted using `grep` or the provided `awk` scripts to generate percentile summaries.

**V2V TTFB Formula:**
`V2V = VAD_STOP_SECS + ASR_Finalization + LLM_First_Segment + TTS_First_Chunk`

**Sources:** [docs/v2v-latency-testing.md:68-84](), [docs/v2v-latency-testing.md:145]()

## Known Latency Behaviors

### SmartTurn INCOMPLETE Detection
If a user's utterance is ambiguous (e.g., "What time is it?"), the `LocalSmartTurnAnalyzerV3` may flag it as `INCOMPLETE`. This triggers a secondary wait period, adding approximately **3 seconds** of latency to ensure the user has actually finished. This is reflected in "Max" V2V statistics.

**Sources:** [docs/v2v-latency-testing.md:162-164](), [docs/v2v-latency-testing.md:202-204]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



This document explains the quantization techniques used for the Nemotron 3 Nano LLM (30B parameters) in this system, including the supported quantization levels (Q4, Q8, BF16, FP8), their memory requirements, quality trade-offs, and selection mechanisms within the unified container and orchestration scripts.

## Overview of Quantization

Model quantization reduces the precision of neural network weights and activations to decrease memory footprint and increase inference speed. The Nemotron 3 Nano LLM (30 billion parameters) is available in several formats, each targeting different hardware configurations and use cases. The system supports both `llama.cpp` for GGUF-based quantization and `vllm` for high-performance FP8 or BF16 inference.

**Sources:** [Dockerfile.unified:10-13](), [scripts/start_unified.sh:13-22]()

## GGUF Quantization Format

The quantized models (Q4 and Q8) use the GGUF (GPT-Generated Unified Format) file format, designed for efficient inference with `llama.cpp`. GGUF stores quantized weights in a single file with metadata describing the quantization scheme, tensor shapes, and model architecture.

### GGUF Benefits

| Feature | Description |
|---------|-------------|
| **Single-file format** | All weights, metadata, and configuration in one `.gguf` file |
| **Memory-mapped loading** | Fast startup via `mmap()` without copying to RAM |
| **Cross-platform** | Works on CPU and GPU with llama.cpp |
| **Flexible quantization** | Multiple quantization schemes in one format |

The system typically uses GGUF models from the HuggingFace repository `unsloth/Nemotron-3-Nano-30B-A3B-GGUF`, which provides pre-quantized variants.

**Sources:** [scripts/start_unified.sh:15-17](), [scripts/start_unified.sh:101-113]()

## Supported Quantization Levels

### Data Flow and Model Selection

The following diagram bridges the "Natural Language" selection modes to the specific code entities and paths used in `scripts/start_unified.sh` and `scripts/nemotron.sh`.

**Model Selection Logic**
```mermaid
graph TB
    subgraph "User Selection (LLM_MODE)"
        Q4_MODE["llamacpp-q4"]
        Q8_MODE["llamacpp-q8 (Default)"]
        VLLM_BF16["vllm"]
        VLLM_FP8["vllm-fp8"]
    end
    
    subgraph "Backend Implementation"
        LLAMA_CPP["llama.cpp Server"]
        VLLM_SERVER["vLLM Engine"]
    end
    
    subgraph "Model Files / IDs"
        GGUF_FILE["LLAMA_MODEL (GGUF Path)"]
        HF_ID["VLLM_MODEL (HF Repo ID)"]
    end

    Q4_MODE --> LLAMA_CPP
    Q8_MODE --> LLAMA_CPP
    VLLM_BF16 --> VLLM_SERVER
    VLLM_FP8 --> VLLM_SERVER

    LLAMA_CPP --> GGUF_FILE
    VLLM_SERVER --> HF_ID

    subgraph "Hardware Targets"
        RTX5090["RTX 5090 (32GB)"]
        DGX_SPARK["DGX Spark (80GB)"]
        MULTI_GPU["Multi-GPU / Cloud"]
    end

    GGUF_FILE -.-> RTX5090
    GGUF_FILE -.-> DGX_SPARK
    HF_ID -.-> MULTI_GPU
```
**Sources:** [scripts/start_unified.sh:14-22](), [scripts/start_unified.sh:100-130]()

### Q4_K_M (4-bit Quantization)

*   **Memory Requirement:** ~16GB VRAM
*   **Target Hardware:** NVIDIA RTX 5090 (32GB), single GPU
*   **Implementation:** `llama.cpp`
*   **Mode Flag:** `llamacpp-q4`
*   **Reasoning Budget:** Supports a `LLAMA_REASONING_BUDGET` (Thinking mode) where `0` is disabled and `-1` is unlimited.

**Sources:** [scripts/start_unified.sh:14-18](), [scripts/start_unified.sh:64-64]()

### Q8_0 (8-bit Quantization)

*   **Memory Requirement:** ~32GB VRAM
*   **Target Hardware:** NVIDIA DGX Spark (80GB), high-end single GPU
*   **Implementation:** `llama.cpp`
*   **Mode Flag:** `llamacpp-q8` (default)

This mode is the system default and provides a high-fidelity experience for single-GPU setups with sufficient memory.

**Sources:** [scripts/start_unified.sh:55-55](), [scripts/start_unified.sh:101-113]()

### FP8 and BF16 (vLLM)

*   **Memory Requirement:** ~72GB (BF16) or reduced (FP8)
*   **Target Hardware:** Multi-GPU or high-VRAM cloud instances (H100, A100)
*   **Implementation:** `vLLM`
*   **Mode Flags:** `vllm`, `vllm-fp8`

vLLM modes support advanced attention backends (defaulting to `TRITON_ATTN`) and configurable `VLLM_GPU_MEMORY_UTILIZATION` (default `0.60`).

**Sources:** [scripts/start_unified.sh:19-22](), [scripts/start_unified.sh:65-67]()

## Memory Requirements and Trade-offs

### Resource Allocation Comparison

| Component | Q4 (~16GB) | Q8 (~32GB) | FP8/BF16 (~40-72GB) |
|-----------|------------|------------|---------------------|
| **Weights** | ~15GB | ~30GB | ~30-60GB |
| **KV Cache** | Configurable | Configurable | `VLLM_GPU_MEMORY_UTILIZATION` |
| **Context Size** | 16384 (Default) | 16384 (Default) | 16384 (Default) |

**Sources:** [scripts/start_unified.sh:63-66]()

### Performance Trade-offs

```mermaid
graph LR
    subgraph "Quantization Trade-offs"
        Q4["Q4_K_M"]
        Q8["Q8_0"]
        FP8["FP8"]
        BF16["BF16"]
    end

    subgraph "Metric: Quality"
        High["Highest Accuracy"]
        Med["Balanced"]
        Low["Lower Precision"]
    end

    subgraph "Metric: Speed/VRAM"
        Fast["Fastest / Lowest VRAM"]
        Slow["Slower / Highest VRAM"]
    end

    BF16 --> High
    FP8 --> High
    Q8 --> Med
    Q4 --> Low

    Q4 --> Fast
    Q8 --> Med
    FP8 --> Med
    BF16 --> Slow
```
**Sources:** [scripts/start_unified.sh:14-22](), [scripts/start_unified.sh:57-61]()

## Model Selection and Initialization Logic

The initialization of these quantized models is handled by `scripts/start_unified.sh`. The script performs validation to ensure the requested model files exist before launching the heavy inference engines.

### Validation and Execution Flow

The script maps environment variables to command-line arguments for the respective backends.

**Code Entity Mapping**
```mermaid
flowchart TD
    Init["start_unified.sh"] --> CheckMode{"LLM_MODE?"}
    
    CheckMode -->|llamacpp-*| LlamaSetup["Setup llama-server"]
    CheckMode -->|vllm*| VllmSetup["Setup vllm.entrypoints.openai.api_server"]
    
    LlamaSetup --> LlamaArgs["-m $LLAMA_MODEL<br/>-c $LLAMA_CTX_SIZE<br/>--parallel $LLAMA_PARALLEL"]
    VllmSetup --> VllmArgs["--model $VLLM_MODEL<br/>--gpu-memory-utilization $VLLM_GPU_MEMORY_UTILIZATION<br/>--max-model-len $VLLM_MAX_MODEL_LEN"]
    
    LlamaArgs --> ExecLlama["exec llama-server"]
    VllmArgs --> ExecVllm["exec python3 -m vllm.entrypoints.openai.api_server"]
```
**Sources:** [scripts/start_unified.sh:99-131](), [scripts/start_unified.sh:225-245](), [scripts/start_unified.sh:247-268]()

### Key Initialization Parameters

1.  **Service Timeout:** vLLM is granted a significantly longer startup time (`900s`) compared to `llama.cpp` (`60s`) due to the overhead of loading full/FP8 weights and initializing the distributed environment.
    *   [scripts/start_unified.sh:57-61]()
2.  **Model Paths:**
    *   `LLAMA_MODEL`: Must be a path to a `.gguf` file. [scripts/start_unified.sh:101-109]()
    *   `VLLM_MODEL`: Can be a HuggingFace ID or a local directory path. [scripts/start_unified.sh:115-119]()
3.  **Parallelism:** For `llama.cpp`, `LLAMA_PARALLEL` defaults to `1`, optimized for the single-user buffered LLM mode.
    *   [scripts/start_unified.sh:16-16](), [scripts/start_unified.sh:62-62]()

## Container Configuration for Quantization

The `Dockerfile.unified` is built to support all these quantization modes by including both `llama.cpp` and `vLLM` dependencies.

*   **llama.cpp:** Compiled with CUDA support to handle GGUF quantization (Q4/Q8) efficiently on NVIDIA hardware. [Dockerfile.unified:13-13]()
*   **vLLM:** Installed to handle BF16 and FP8 modes, requiring specific NCCL and CUDA versions (13.0/13.1) for Blackwell architecture support. [Dockerfile.unified:4-5](), [Dockerfile.unified:13-13]()

**Sources:** [Dockerfile.unified:1-13](), [Dockerfile.unified:41-48]()

---

# Page: GPU Memory Management

# GPU Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



## Purpose and Scope

This page details GPU memory (VRAM) requirements, allocation strategies, and optimization techniques for running the Nemotron voice agent system. It covers memory footprints for different model quantization levels, configuration choices based on available VRAM, and memory allocator settings that prevent fragmentation. The system is designed to run all three core services (ASR, TTS, LLM) within a single CUDA context in the unified container to minimize overhead [Dockerfile.unified:7-13]().

---

## VRAM Requirements by Component

The system's GPU memory footprint varies significantly based on model selection and deployment mode. Each service loads its respective model into VRAM during the startup sequence managed by `start_unified.sh` [scripts/start_unified.sh:6-12]().

### Component Memory Footprints

| Component | Model | VRAM Required | Notes |
|-----------|-------|---------------|-------|
| **ASR Service** | `nemotron-speech-streaming-en-0.6b` | ~2.4 GB | Fixed across all configurations |
| **TTS Service** | `magpie_tts_multilingual_357m` | ~1.4 GB | Fixed across all configurations |
| **LLM Service (Q8)** | `Nemotron-3-Nano-30B-A3B Q8_0.gguf` | ~32 GB | Default for DGX Spark |
| **LLM Service (Q4)** | `Nemotron-3-Nano-30B-A3B Q4_K_M.gguf` | ~16 GB | Optimized for RTX 5090 |
| **LLM Service (BF16)** | `NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | ~72 GB | vLLM mode, multi-GPU |

**Sources:** [scripts/nemotron.sh:51-54](), [scripts/start_unified.sh:13-22]()

---

## Memory Profiles by Configuration

The `nemotron.sh` script auto-detects available models and sets the default `LLM_MODE` to `llamacpp-q8` if a Q8 GGUF is found, falling back to `llamacpp-q4` otherwise [scripts/nemotron.sh:60-67]().

```mermaid
graph TB
    subgraph "Single GPU: DGX Spark (64GB)"
        ASR_DGX["ASR Service<br/>2.4 GB"]
        LLM_Q8["LLM llama.cpp Q8<br/>32 GB<br/>+ KV cache ~8 GB"]
        TTS_DGX["TTS Service<br/>1.4 GB"]
        Overhead_DGX["PyTorch + CUDA<br/>~4 GB"]
        Total_DGX["Total: ~48 GB<br/>Headroom: ~16 GB"]
    end
    
    subgraph "Single GPU: RTX 5090 (32GB)"
        ASR_5090["ASR Service<br/>2.4 GB"]
        LLM_Q4["LLM llama.cpp Q4<br/>16 GB<br/>+ KV cache ~4 GB"]
        TTS_5090["TTS Service<br/>1.4 GB"]
        Overhead_5090["PyTorch + CUDA<br/>~4 GB"]
        Total_5090["Total: ~28 GB<br/>Headroom: ~4 GB"]
    end
    
    subgraph "Multi-GPU: vLLM Mode (2x A100 80GB)"
        ASR_VLLM["ASR Service<br/>2.4 GB GPU0"]
        LLM_BF16["LLM vLLM BF16<br/>~72 GB across GPUs<br/>Tensor parallel"]
        TTS_VLLM["TTS Service<br/>1.4 GB GPU0"]
        Overhead_VLLM["PyTorch + CUDA<br/>~8 GB total"]
        Total_VLLM["Total: ~84 GB<br/>Distribution: Auto"]
    end
```

**Sources:** [scripts/nemotron.sh:51-67](), [scripts/start_unified.sh:62-67]()

### Configuration 1: DGX Spark (64GB VRAM)

**Mode:** `llamacpp-q8`  
**Total VRAM Usage:** ~48 GB

This configuration uses the `llamacpp-q8` mode which is the default when the Q8 GGUF model is present [scripts/nemotron.sh:61-62](). It provides high precision for the 30B parameter model while leaving significant headroom for the KV cache.

**Command:**
```bash
./scripts/nemotron.sh start --mode llamacpp-q8
```

### Configuration 2: RTX 5090 (32GB VRAM)

**Mode:** `llamacpp-q4`  
**Total VRAM Usage:** ~28 GB

For 32GB cards, the system switches to `llamacpp-q4` [scripts/nemotron.sh:63-64](). To ensure stability on these constrained devices, the `PYTORCH_CUDA_ALLOC_CONF` is tuned to prevent memory fragmentation.

**Command:**
```bash
./scripts/nemotron.sh start --mode llamacpp-q4
```

### Configuration 3: Multi-GPU vLLM (2x A100 80GB)

**Mode:** `vllm`  
**Total VRAM Usage:** ~84 GB (distributed)

In `vllm` mode, the system defaults to `VLLM_GPU_MEMORY_UTILIZATION=0.60` to leave room for ASR and TTS services on the primary GPU [scripts/start_unified.sh:65]().

**Command:**
```bash
./scripts/nemotron.sh start --mode vllm --model nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16
```

---

## Memory Optimization Techniques

### PyTorch CUDA Memory Allocator Configuration

The `nemotron.sh` script explicitly sets environment variables to optimize how PyTorch interacts with the NVIDIA driver, specifically targeting fragmentation issues on consumer hardware.

```mermaid
graph LR
    subgraph "Memory Allocator Behavior"
        Default["Default Allocator<br/>Fixed-size pools<br/>Fragmentation risk"]
        Expandable["Expandable Segments<br/>Dynamic resizing<br/>Reduces fragmentation"]
    end
    
    subgraph "Configuration"
        EnvVar["PYTORCH_CUDA_ALLOC_CONF<br/>expandable_segments:True"]
    end
    
    EnvVar --> Expandable
    
    subgraph "Result"
        Better["Better memory utilization<br/>Fewer OOM errors<br/>~5-10% more usable VRAM"]
    end
    
    Expandable --> Better
```

**Implementation:**
The `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` setting is passed into the Docker container during the `docker run` command execution within `cmd_start` (logic typically handled by the `DOCKER_ARGS` array construction) [scripts/nemotron.sh:143-187]().

**Sources:** [scripts/nemotron.sh:114-118]()

### KV Cache Management

The `llamacpp` modes utilize a single-slot strategy to maximize cache reuse. By setting `LLAMA_PARALLEL=1`, the system ensures that the entire KV cache is dedicated to the active conversation, avoiding the memory overhead of multi-user concurrency [scripts/start_unified.sh:16]().

**Key Parameters in `start_unified.sh`:**
- `LLAMA_CTX_SIZE`: Defaults to 16384 tokens [scripts/start_unified.sh:63]().
- `LLAMA_PARALLEL`: Defaults to 1 for buffered LLM operation [scripts/start_unified.sh:62]().

**Sources:** [scripts/start_unified.sh:62-63]()

### Model Pre-loading and Caching

The system relies on persistent HuggingFace cache directories on the host to avoid redundant memory-intensive downloads and to allow for rapid service restarts.

```mermaid
graph LR
    subgraph "Host System"
        HFCache["~/.cache/huggingface/<br/>Persistent storage"]
    end
    
    subgraph "Container"
        ContainerCache["/root/.cache/huggingface/<br/>Mounted volume"]
        ASRLoad["ASR loads from cache<br/>~2.4GB → VRAM"]
        TTSLoad["TTS loads from cache<br/>~1.4GB → VRAM"]
        LLMLoad["LLM loads from cache<br/>16-32GB → VRAM"]
    end
    
    HFCache -->|bind mount| ContainerCache
    ContainerCache --> ASRLoad
    ContainerCache --> TTSLoad
    ContainerCache --> LLMLoad
```

The script `nemotron.sh` defines these paths for ASR and TTS specifically to ensure they are available before startup [scripts/nemotron.sh:56-58]().

---

## Multi-GPU Memory Distribution

When `LLM_MODE` is set to `vllm` or `vllm-fp8`, the system transitions from a single-process `llama.cpp` model to a distributed inference engine.

### vLLM Tensor Parallelism

vLLM automatically handles model sharding. The `start_unified.sh` script passes critical memory limits to the vLLM engine:
- `VLLM_GPU_MEMORY_UTILIZATION`: Limits the fraction of GPU memory vLLM can claim [scripts/start_unified.sh:20]().
- `VLLM_MAX_MODEL_LEN`: Limits the context length to manage the KV cache size [scripts/start_unified.sh:21]().

**Network Isolation:**
In `vllm` mode, the container is often run with `--ipc=host` to facilitate high-speed NCCL communication between GPUs [Dockerfile.unified:29]().

**Sources:** [scripts/start_unified.sh:65-67](), [Dockerfile.unified:29-36]()

---

## Memory Monitoring and Troubleshooting

### Checking GPU Memory Usage

The `nemotron.sh status` command provides a high-level view of service health, but standard NVIDIA tools are used for memory inspection [scripts/nemotron.sh:83]().

```bash
# Open a shell in the container to run nvidia-smi
./scripts/nemotron.sh shell
nvidia-smi
```

### Common OOM Scenarios and Solutions

| Scenario | Symptoms | Solution |
|----------|----------|----------|
| **Service Startup Collision** | Container crashes immediately | `start_unified.sh` staggers starts: ASR/TTS first, then LLM [scripts/start_unified.sh:6](). |
| **Model Too Large** | `llama.cpp` exit code 1 | Verify `LLAMA_MODEL` path and quantization level [scripts/start_unified.sh:101-113](). |
| **vLLM Cache Overflow** | "Out of memory during KV cache allocation" | Reduce `VLLM_GPU_MEMORY_UTILIZATION` in `start_unified.sh` [scripts/start_unified.sh:65](). |

**Sources:** [scripts/start_unified.sh:6-12](), [scripts/start_unified.sh:100-130]()

---

## Memory-Optimized Service Configurations

### Disabling Unused Services

Users can selectively disable services to free up VRAM for larger LLM models or higher context windows using flags in `nemotron.sh` [scripts/nemotron.sh:88-93]().

```bash
# Start only ASR and TTS to minimize VRAM (approx 4GB total)
./scripts/nemotron.sh start --no-llm

# Start only LLM (approx 16-32GB depending on mode)
./scripts/nemotron.sh start --no-asr --no-tts
```

These flags set environment variables `ENABLE_ASR`, `ENABLE_TTS`, and `ENABLE_LLM` which are then processed by the container's entrypoint [scripts/start_unified.sh:52-54]().

**Sources:** [scripts/nemotron.sh:161-172](), [scripts/start_unified.sh:52-54]()

### Service Placement Strategy

```mermaid
graph TB
    subgraph "Single GPU Placement"
        GPU_Single["GPU 0<br/>All services co-located"]
        ASR_S["ASR: 2.4GB"]
        TTS_S["TTS: 1.4GB"]
        LLM_S["LLM: 16-32GB"]
        
        GPU_Single --> ASR_S
        GPU_Single --> TTS_S
        GPU_Single --> LLM_S
    end
    
    subgraph "Multi-GPU Placement"
        GPU0_M["GPU 0<br/>Primary services"]
        GPU1_M["GPU 1+<br/>LLM shards"]
        
        ASR_M["ASR: 2.4GB"]
        TTS_M["TTS: 1.4GB"]
        LLM0["LLM Shard 0"]
        LLM1["LLM Shard 1+"]
        
        GPU0_M --> ASR_M
        GPU0_M --> TTS_M
        GPU0_M --> LLM0
        GPU1_M --> LLM1
    end
```

The unified container is built to support both ARM64 (DGX Spark) and x86_64 (RTX 5090) architectures, ensuring the CUDA libraries (cuDNN, NCCL) are optimized for the specific memory controllers of each platform [Dockerfile.unified:45-52]().

**Sources:** [Dockerfile.unified:45-52](), [Dockerfile.unified:107-126]()

---

# Page: Metrics and Benchmarking

# Metrics and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)
- [tests/benchmark_inference.py](tests/benchmark_inference.py)
- [tests/measure_streaming_ttfb.py](tests/measure_streaming_ttfb.py)
- [tests/timeline_test.py](tests/timeline_test.py)

</details>



This document describes the metrics collection and benchmarking capabilities of the Nemotron Voice Agent system. It covers the types of metrics available, how they are collected, and expected performance baselines for different deployment configurations.

For configuration of services affecting performance, see [Service Configuration](#4.4). For latency optimization strategies, see [Voice-to-Voice Latency](#10.1). For GPU memory optimization, see [GPU Memory Management](#10.3).

---

## Overview

The system collects metrics at multiple levels to provide visibility into end-to-end performance and per-component latency. Metrics are implemented using the Pipecat framework's metrics system and are emitted as `MetricsFrame` objects that flow through the pipeline alongside audio and text frames.

### Metric Categories

| Metric Type | Description | Key Use Case |
|------------|-------------|--------------|
| **Voice-to-Voice (V2V)** | End-to-end latency from user speech stop to bot audio start | Overall user experience, system responsiveness |
| **Time To First Byte (TTFB)** | Per-service latency from request to first response | Service-level performance, bottleneck identification |
| **Processing Time** | Duration of individual processing operations | Component optimization, profiling |
| **Usage Metrics** | Token counts, audio duration, API calls | Cost tracking, capacity planning |

**Sources:** [pipecat_bots/v2v_metrics.py:18-27](), [pipecat_bots/v2v_metrics.py:56-64]()

---

## Voice-to-Voice Latency Measurement

### V2VMetricsProcessor

The `V2VMetricsProcessor` measures end-to-end latency from when the user stops speaking to when the bot's audio response begins playing. This is the most critical metric for conversational AI user experience.

```mermaid
graph LR
    subgraph "V2V Timer Lifecycle (V2VMetricsProcessor)"
        UserStop["VADUserStoppedSpeakingFrame"] --> TimerStart["_vad_stopped_time = time.time()"]
        TimerStart --> Processing["Pipeline Processing:<br/>ASR → LLM → TTS"]
        Processing --> BotStart["BotStartedSpeakingFrame"]
        BotStart --> Calc["v2v_time = (now - start) + vad_stop_secs"]
        Calc --> Emit["Emit MetricsFrame<br/>label: 'ServerVoiceToVoice'"]
    end
    
    subgraph "Interrupt Handling"
        UserStart["UserStartedSpeakingFrame"] --> Reset["_vad_stopped_time = None"]
    end
```

**Timer Boundaries**

The V2V timer accounts for the VAD silence detection delay by adding the `vad_stop_secs` parameter to the measured frame-to-frame interval. This ensures the reported metric represents the time since the user *actually* finished speaking, not just when the VAD finally triggered.

[pipecat_bots/v2v_metrics.py:29-38]()
```python
# V2V metrics processor - accounts for VAD delay
v2v_metrics = V2VMetricsProcessor(vad_stop_secs=VAD_STOP_SECS)
```

**Calculation Logic**

[pipecat_bots/v2v_metrics.py:48-64]()
```python
elif isinstance(frame, BotStartedSpeakingFrame):
    if self._vad_stopped_time is not None:
        frame_to_frame_time = time.time() - self._vad_stopped_time
        v2v_time = frame_to_frame_time + self._vad_stop_secs
        # Emit as ServerVoiceToVoice TTFB
```

**Sources:** [pipecat_bots/v2v_metrics.py:18-77]()

### Expected V2V Latency Baselines

| Bot Variant | Configuration | Typical V2V Latency | Notes |
|------------|---------------|---------------------|-------|
| `bot_interleaved_streaming` | llamacpp-q8, single GPU | 1.0 - 2.0s | Buffered LLM with early TTS start |
| `bot_vllm` | vLLM BF16, multi-GPU | 2.0 - 3.0s | Full precision, complete response generation |
| `bot_modal` | Modal serverless | 2.5 - 4.0s (warm) | Add cold start if applicable |

---

## TTFB (Time To First Byte) Metrics

TTFB metrics measure the latency from when a service receives a request to when it returns the first chunk of data.

### LLM Streaming Timeline

The `tests/timeline_test.py` script provides a detailed breakdown of LLM TTFT (Time To First Token) for the buffered llama.cpp service.

```mermaid
sequenceDiagram
    participant Client as "timeline_test.py"
    participant Server as "LlamaCppBufferedLLMService"
    
    Client->>Server: action: "start_stream"
    Note over Server: LLM Processing
    Server-->>Client: type: "token" (First Token)
    Note right of Client: Client TTFT recorded
    Server-->>Client: type: "paused" (End of Chunk)
    Note right of Client: Server TTFT + Chunk Time reported
```

**Sources:** [tests/timeline_test.py:40-87](), [tests/timeline_test.py:147-168]()

---

## Offline Benchmarking Tools

The codebase includes specialized scripts for benchmarking individual model performance on high-end hardware like NVIDIA Blackwell GPUs.

### ASR Offline Inference Benchmark

The `tests/benchmark_inference.py` script measures the raw throughput and Real-Time Factor (RTF) of the Nemotron ASR model.

[tests/benchmark_inference.py:53-65]()
```python
# Benchmark loop
for i in range(5):
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    with torch.no_grad():
        processed, processed_len = model.preprocessor(input_signal=audio_tensor, length=audio_len)
        encoded, encoded_len = model.encoder(audio_signal=processed, length=processed_len)
        result = model.decoding.rnnt_decoder_predictions_tensor(encoder_output=encoded, encoded_lengths=encoded_len)
    torch.cuda.synchronize()
    total_time = time.perf_counter() - t0
```

**Key Metrics Tracked:**
- **Real-time factor (RTF)**: Ratio of inference time to audio duration. Values < 1.0 indicate faster-than-real-time performance. [tests/benchmark_inference.py:85]()
- **Throughput**: Calculated as `audio_duration / avg_time`. [tests/benchmark_inference.py:86]()

### TTS Streaming Performance

The `tests/measure_streaming_ttfb.py` script validates that the Magpie TTS model can deliver audio faster than real-time during streaming.

[tests/measure_streaming_ttfb.py:105-125]()
```python
# Streaming TTFB calculation
streaming_ttfb = first_chunk_gen_time + first_chunk_decode_time

# Real-time delivery verification
rtf = total_gen_time / total_audio_duration
```

**Sources:** [tests/benchmark_inference.py:1-89](), [tests/measure_streaming_ttfb.py:40-125]()

---

## Cold Start Performance (Modal Deployments)

When deploying to Modal, each service experiences cold start latency on first invocation after an idle period.

| Service | Container Type | Cold Start Time | Warm Invocation | Optimization |
|---------|---------------|-----------------|-----------------|--------------|
| **ASR** | `modal.Cls` + L40S GPU | ~30s | <100ms | Volume caching of model weights |
| **vLLM** | `modal.Function` + A100 GPU | ~3 minutes | <500ms | Volume caching (72GB BF16 model) |
| **TTS** | `modal.Cls` + A100 GPU | ~60s | <400ms | Volume caching + adaptive streaming |

---

## Summary of Metrics

The Nemotron Voice Agent system provides comprehensive metrics at multiple levels:

1. **V2V latency**: End-to-end user experience measurement via `V2VMetricsProcessor`. [pipecat_bots/v2v_metrics.py:18]()
2. **Offline Throughput**: Raw model performance on Blackwell GPUs via `benchmark_inference.py`. [tests/benchmark_inference.py:15]()
3. **Streaming TTFB**: Expected first-chunk latency for TTS via `measure_streaming_ttfb.py`. [tests/measure_streaming_ttfb.py:2]()
4. **LLM Timeline**: Detailed token-by-token timing via `timeline_test.py`. [tests/timeline_test.py:3]()

**Sources:** [pipecat_bots/v2v_metrics.py:18-77](), [tests/benchmark_inference.py:80-89](), [tests/measure_streaming_ttfb.py:28-38](), [tests/timeline_test.py:21-32]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/nemotron.sh](scripts/nemotron.sh)

</details>



This page provides diagnostic procedures, common issues, and solutions for the Nemotron Voice Agent system. It covers both local deployment (unified Docker container) and cloud deployment (Modal/Pipecat Cloud) scenarios.

For system architecture and component details, see [Architecture Overview](#3). For performance optimization, see [Performance and Optimization](#10). For API specifications when debugging service communication, see [API Reference](#9).

---

## Diagnostic Approach

When troubleshooting issues, follow this systematic approach to identify which component is failing:

**System Health Flow**
```mermaid
flowchart TD
    Start["Issue Detected"] --> CheckContainer["Container Running?"]
    CheckContainer -->|No| ContainerIssue["Container Issues:<br/>- Docker not running<br/>- Build failed<br/>- Startup error"]
    CheckContainer -->|Yes| CheckServices["Check Service Health"]
    
    CheckServices --> ASRHealth{"ASR Health<br/>:8080/health"}
    CheckServices --> TTSHealth{"TTS Health<br/>:8001/health"}
    CheckServices --> LLMHealth{"LLM Health<br/>:8000/health"}
    
    ASRHealth -->|FAIL| ASRDebug["ASR Issues:<br/>- Model download failed<br/>- NeMo compilation error<br/>- Port conflict"]
    TTSHealth -->|FAIL| TTSDebug["TTS Issues:<br/>- Model download failed<br/>- Audio processing error<br/>- Port conflict"]
    LLMHealth -->|FAIL| LLMDebug["LLM Issues:<br/>- Model not found<br/>- OOM error<br/>- Quantization mismatch"]
    
    ASRHealth -->|OK| BotIssue["Bot Connection Issues:<br/>- Wrong URL<br/>- WebSocket error<br/>- Transport config"]
    TTSHealth -->|OK| BotIssue
    LLMHealth -->|OK| BotIssue
    
    ContainerIssue --> Logs["Check Logs:<br/>nemotron.sh logs"]
    ASRDebug --> Logs
    TTSDebug --> Logs
    LLMDebug --> Logs
    BotIssue --> BotLogs["Bot Logs:<br/>stderr/stdout"]
```
**Sources:** [README.md:318-331](), [scripts/nemotron.sh:121-138](), [scripts/nemotron.sh:444-497]()

---

## 11.1 Common Issues and Solutions

This section details frequently encountered problems, ranging from OOM errors to DNS issues with vLLM. For a comprehensive list of fixes, see [Common Issues and Solutions](#11.1).

### Container and GPU Issues
*   **Docker Failures:** Ensure the Docker daemon is running and `nvidia-container-toolkit` is installed [scripts/nemotron.sh:129-138]().
*   **VRAM Constraints:** Running the LLM in `vllm` mode requires ~72GB VRAM [README.md:35-36](). For consumer cards like the RTX 5090, use `llamacpp-q4` [scripts/nemotron.sh:63-64]().

### Model Management
*   **Download Failures:** ASR and TTS models are auto-downloaded on the first run [scripts/nemotron.sh:56-58](). If downloads fail, verify your `HUGGINGFACE_ACCESS_TOKEN` for gated models [scripts/nemotron.sh:117]().
*   **vLLM DNS Issues:** vLLM may encounter DNS resolution issues with HuggingFace in certain Docker environments. The `nemotron.sh` script attempts to mitigate this by using `--network=host` when in `vllm` mode [scripts/nemotron.sh:308-321]().

**Sources:** [README.md:18-37](), [scripts/nemotron.sh:50-67](), [scripts/nemotron.sh:308-321]()

---

## 11.2 Service Health Checks

Checking service status is the first step in debugging. You can use the unified management script or direct HTTP calls. For detailed procedures, see [Service Health Checks](#11.2).

### Unified Status Command
The `nemotron.sh status` command provides a high-level overview of the container and individual service health [scripts/nemotron.sh:11-12]().

```bash
./scripts/nemotron.sh status
```

**Service Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Host Environment"
        Shell["nemotron.sh status"]
    end

    subgraph "Docker Container (nemotron)"
        ASR["ASR Server<br/>:8080/health"]
        TTS["TTS Server<br/>:8001/health"]
        LLM["LLM Server<br/>:8000/health"]
    end

    Shell -->|curl| ASR
    Shell -->|curl| TTS
    Shell -->|curl| LLM
```

### Manual Health Endpoints
Each service exposes a `/health` endpoint [scripts/nemotron.sh:460-490]():
*   **ASR:** Port 8080
*   **TTS:** Port 8001
*   **LLM:** Port 8000

**Sources:** [scripts/nemotron.sh:8-14](), [scripts/nemotron.sh:444-497]()

---

## 11.3 Log Analysis

Logs are the primary source of truth for runtime errors. For a guide on interpreting service-specific logs, see [Log Analysis](#11.3).

### Accessing Logs
The `nemotron.sh logs` command allows you to view interleaved logs from all services or filter by a specific one [scripts/nemotron.sh:12]().

```bash
# View all logs
./scripts/nemotron.sh logs

# View only LLM logs (vLLM or llama.cpp)
./scripts/nemotron.sh logs llm
```

### Log Architecture
Logs are persisted within the container and streamed to the host [scripts/nemotron.sh:502-543]().

**Log Data Flow**
```mermaid
graph TD
    subgraph "Internal Container Paths"
        ASR_Log["/var/log/nemotron/asr.log"]
        TTS_Log["/var/log/nemotron/tts.log"]
        LLM_Log["/var/log/nemotron/llm.log"]
    end

    subgraph "User Interface"
        Cmd["nemotron.sh logs [SERVICE]"]
    end

    ASR_Log -->|tail -f| Cmd
    TTS_Log -->|tail -f| Cmd
    LLM_Log -->|tail -f| Cmd
```

**Sources:** [scripts/nemotron.sh:12](), [scripts/nemotron.sh:29-30](), [scripts/nemotron.sh:502-543]()

---

# Page: Common Issues and Solutions

# Common Issues and Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



This page documents frequently encountered issues when deploying and running the Nemotron Voice Agent system, along with their root causes and solutions. Issues are organized by category for easy navigation. For service-specific health check procedures, see [Service Health Checks](). For log analysis guidance, see [Log Analysis]().

## Issue Categories Overview

The following diagram maps common failure points to the specific code entities and scripts responsible for managing them.

**System Component to Code Entity Mapping**
```mermaid
graph TB
    Issues["Common Issues"]
    
    Hardware["Hardware/Memory Issues<br/>OOM errors, VRAM limits"]
    Models["Model Issues<br/>Download failures, cache problems"]
    Services["Service Issues<br/>Startup failures, connectivity"]
    Performance["Performance Issues<br/>Latency, stalls, timeouts"]
    Modal["Modal-Specific Issues<br/>Cold starts, deployment errors"]
    Audio["Audio Issues<br/>Quality, silence, artifacts"]
    
    Issues --> Hardware
    Issues --> Models
    Issues --> Services
    Issues --> Performance
    Issues --> Modal
    Issues --> Audio

    Hardware -.-> NemotronSH["scripts/nemotron.sh"]
    Models -.-> StartUnified["scripts/start_unified.sh"]
    Services -.-> ServerPy["src/nemotron_speech/server.py"]
    Performance -.-> Metrics["pipecat_bots/v2v_metrics.py"]
```

**Sources:** [scripts/nemotron.sh:1-15](), [scripts/start_unified.sh:1-46](), [Dockerfile.unified:1-13]()

---

## Hardware and Memory Issues

### Issue: Out of Memory (OOM) Errors

**Symptoms:**
- Container crashes with `CUDA out of memory` error.
- System freezes during inference.
- `torch.cuda.OutOfMemoryError` in logs.

**Root Causes:**

| LLM Mode | VRAM Required | Suitable Hardware | Model File |
|----------|---------------|-------------------|------------|
| `llamacpp-q8` | ~32GB | DGX Spark, A100 | `Q8_0.gguf` |
| `llamacpp-q4` | ~16GB | RTX 5090, RTX 4090 | `Q4_K_M.gguf` |
| `vllm` | ~72GB | Multi-GPU (2x A100) | BF16 full precision |

Additional memory consumers:
- **ASR model**: ~2.4GB [scripts/nemotron.sh:57-57]()
- **TTS model**: ~1.4GB [scripts/nemotron.sh:58-58]()
- **KV cache**: Scales with context length. Default is 16384 [scripts/start_unified.sh:17-17]().

**Solutions:**

```mermaid
flowchart TD
    OOM["OOM Error"]
    
    CheckMode["Check current LLM mode<br/>./scripts/nemotron.sh status"]
    
    Hardware["What hardware?"]
    
    RTX5090["RTX 5090<br/>24GB VRAM"]
    DGXSpark["DGX Spark<br/>~32GB available"]
    MultiGPU["Multi-GPU<br/>72GB+ total"]
    
    UseQ4["Use llamacpp-q4<br/>./scripts/nemotron.sh start --mode llamacpp-q4"]
    UseQ8["Use llamacpp-q8<br/>./scripts/nemotron.sh start --mode llamacpp-q8"]
    UseVLLM["Use vllm<br/>./scripts/nemotron.sh start --mode vllm"]
    
    ReduceContext["Reduce LLAMA_CTX_SIZE<br/>Edit start_unified.sh<br/>Set to 8192 or 4096"]
    
    OOM --> CheckMode
    CheckMode --> Hardware
    
    Hardware --> RTX5090
    Hardware --> DGXSpark
    Hardware --> MultiGPU
    
    RTX5090 --> UseQ4
    DGXSpark --> UseQ8
    MultiGPU --> UseVLLM
    
    UseQ4 -.if still OOM.-> ReduceContext
    UseQ8 -.if still OOM.-> ReduceContext
```

**Configuration Files:**
- LLM mode selection: [scripts/nemotron.sh:149-152]()
- Context size: [scripts/start_unified.sh:63-63]()

**Sources:** [scripts/nemotron.sh:51-67](), [scripts/start_unified.sh:13-22](), [Dockerfile.unified:18-36]()

---

### Issue: PYTORCH_CUDA_ALLOC_CONF Warnings

**Symptoms:**
- Warnings in logs about memory fragmentation.
- Gradual memory growth over time.

**Solution:**
The unified container is built from source for CUDA 13.x [Dockerfile.unified:153-157](). If running custom deployments, set:
```bash
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"
```
This reduces fragmentation for long-running services by using expandable memory segments.

**Sources:** [Dockerfile.unified:45-52](), [Dockerfile.unified:172-186]()

---

## Model Download and Storage Issues

### Issue: Model Download Failures

**Symptoms:**
- ASR service fails to start with "model not found".
- TTS service crashes during initialization.

**Root Causes and Solutions:**

```mermaid
graph TB
    subgraph "Auto-Downloaded Models"
        ASR["ASR Model<br/>nvidia/nemotron-speech-streaming-en-0.6b"]
        TTS["TTS Model<br/>nvidia/magpie_tts_multilingual_357m"]
        AutoDL["Auto-downloaded on first run<br/>to ~/.cache/huggingface"]
    end
    
    subgraph "Manual Download Required"
        LLMQ["LLM GGUF Models<br/>unsloth/Nemotron-3-Nano-30B-A3B-GGUF"]
        LLMBF16["LLM BF16 Model<br/>nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16"]
        Manual["Must download via:<br/>huggingface-cli download"]
    end
    
    ASR --> AutoDL
    TTS --> AutoDL
    
    LLMQ --> Manual
    LLMBF16 --> Manual
```

**Manual Verification:**
Check the default paths used by the management script:
- **Q8 Model**: [scripts/nemotron.sh:51-51]()
- **Q4 Model**: [scripts/nemotron.sh:52-52]()
- **vLLM Model**: [scripts/nemotron.sh:53-53]()

**Sources:** [scripts/nemotron.sh:50-59]()

---

### Issue: Wrong Model File Detected

**Symptoms:**
- Container starts with Q8 model when Q4 was expected.

**Root Cause:**
The `nemotron.sh` script performs auto-detection based on the presence of files in the HuggingFace hub cache [scripts/nemotron.sh:60-67]().

**Solution:**
Explicitly specify the model path using the `--model` flag:
```bash
./scripts/nemotron.sh start --mode llamacpp-q4 --model /path/to/your/Q4_K_M.gguf
```

**Sources:** [scripts/nemotron.sh:89-90](), [scripts/nemotron.sh:153-160]()

---

## Service Startup and Connectivity Issues

### Issue: vLLM Takes 10-15 Minutes to Start

**Symptoms:**
- Health check at `http://localhost:8000/health` times out.
- Bot connection fails during startup.

**Root Cause:**
vLLM requires significant time to load BF16 weights and initialize the KV cache memory pool. The startup script compensates by increasing the `SERVICE_TIMEOUT` to 900 seconds for vLLM modes [scripts/start_unified.sh:57-61]().

**Solution:**
Ensure you allow enough time. Monitor the logs to see the loading progress:
```bash
./scripts/nemotron.sh logs llm
```

**Sources:** [scripts/start_unified.sh:57-61](), [scripts/start_unified.sh:146-170]()

---

### Issue: LLM Generation Hangs or Stalls

**Symptoms:**
- Bot stops responding after initial prompt.
- LLM logs show request received but no output.

**Root Cause:**
The system defaults to `LLAMA_PARALLEL=1` for llama.cpp modes [scripts/start_unified.sh:62-62](). This is optimized for single-user voice interaction to ensure 100% KV cache reuse, but it means the service cannot handle concurrent requests.

**Solution:**
Restart the container to clear the internal state:
```bash
./scripts/nemotron.sh restart
```

**Sources:** [scripts/start_unified.sh:62-62](), [scripts/start_unified.sh:111-112]()

---

### Issue: Port Already in Use

**Symptoms:**
- Error: "Address already in use" during startup.

**Root Cause:**
The unified container binds three primary ports:
- **8000**: LLM Service [Dockerfile.unified:13-13]()
- **8001**: TTS Service [Dockerfile.unified:12-12]()
- **8080**: ASR Service [Dockerfile.unified:11-11]()

**Solution:**
Check for existing processes using these ports or stop the existing container:
```bash
./scripts/nemotron.sh stop
```

**Sources:** [Dockerfile.unified:11-13](), [Dockerfile.unified:22-22]()

---

## Quick Reference: Health Checks and Logs

### Health Check Commands

The `start_unified.sh` script uses internal health checks before declaring services ready [scripts/start_unified.sh:146-170](). You can manually verify these:

| Service | Endpoint | Port |
|---------|----------|------|
| ASR | `http://localhost:8080/health` | 8080 |
| TTS | `http://localhost:8001/health` | 8001 |
| LLM | `http://localhost:8000/health` | 8000 |

### Log Access

Use the `nemotron.sh` helper to view logs for specific components:
```bash
./scripts/nemotron.sh logs asr  # View ASR logs
./scripts/nemotron.sh logs tts  # View TTS logs
./scripts/nemotron.sh logs llm  # View LLM logs
./scripts/nemotron.sh logs      # View all logs interleaved
```

**Sources:** [scripts/nemotron.sh:10-12](), [scripts/start_unified.sh:70-71](), [scripts/start_unified.sh:146-170]()

---

# Page: Service Health Checks

# Service Health Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)
- [tests/test_environment.sh](tests/test_environment.sh)

</details>



This page documents the health check mechanisms for monitoring service availability and diagnosing startup or runtime failures. Health checks operate at two levels: container-level status (Docker process running) and service-level status (individual ASR, TTS, and LLM services responding).

For troubleshooting specific service failures, see [Common Issues and Solutions](#11.1). For analyzing service logs to diagnose problems, see [Log Analysis](#11.3).

## Overview

The system provides multiple health check mechanisms:

- **Automated status checking**: The `nemotron.sh status` command queries all services and reports their health. [scripts/nemotron.sh:11]()
- **HTTP health endpoints**: Each service exposes a `/health` endpoint returning JSON status. [scripts/start_unified.sh:145-146]()
- **Container state monitoring**: Docker container lifecycle status independent of service health. [scripts/nemotron.sh:121-127]()

Health checks distinguish between three states:
1. **Container not running**: Docker container is stopped or does not exist. [scripts/nemotron.sh:121-127]()
2. **Service disabled**: Service was explicitly disabled via `--no-asr`, `--no-tts`, or `--no-llm` flags. [scripts/nemotron.sh:19-21]()
3. **Service down**: Container running but service not responding (startup failure, crash, or still loading). [scripts/start_unified.sh:155-160]()

Sources: [scripts/nemotron.sh:11-21](), [scripts/nemotron.sh:121-127](), [scripts/start_unified.sh:145-160]()

## Health Check Architecture

The following diagram shows how health checks flow through the system:

**Service Health Monitoring Flow**
```mermaid
graph TB
    subgraph "Host_System"
        User["User / Monitoring System"]
        Script["nemotron.sh_status"]
        Curl["curl_Commands"]
    end
    
    subgraph "Docker_Container_nemotron"
        StartScript["start_unified.sh"]
        
        subgraph "ASR_Service"
            ASR_Process["ASR_Server_Process<br/>Port_8080"]
            ASR_Health["GET_/health"]
        end
        
        subgraph "TTS_Service"
            TTS_Process["TTS_Server_Process<br/>Port_8001"]
            TTS_Health["GET_/health"]
        end
        
        subgraph "LLM_Service"
            LLM_Process["LLM_Server_Process<br/>Port_8000"]
            LLM_Health["GET_/health"]
        end
        
        Logs["Service_Logs<br/>/var/log/nemotron/"]
    end
    
    User -->|"./scripts/nemotron.sh status"| Script
    Script -->|"docker inspect"| StartScript
    Script -->|"curl localhost:8080/health"| ASR_Health
    Script -->|"curl localhost:8001/health"| TTS_Health
    Script -->|"curl localhost:8000/health"| LLM_Health
    
    ASR_Process --> ASR_Health
    TTS_Process --> TTS_Health
    LLM_Process --> LLM_Health
    
    ASR_Process -.logs.-> Logs
    TTS_Process -.logs.-> Logs
    LLM_Process -.logs.-> Logs
    
    Script -->|"on failure"| Logs
```

Sources: [scripts/nemotron.sh:11-13](), [scripts/start_unified.sh:145-174](), [scripts/start_unified.sh:28-29]()

## Using nemotron.sh status

The `nemotron.sh status` command provides comprehensive health information for all services by checking both Docker container state and individual service ports. [scripts/nemotron.sh:11]()

### Status Command Output

The status command reports three levels of information:

| Level | Information | Source |
|-------|-------------|--------|
| Container | Running state, start time | `docker inspect` |
| ASR Service | UP or DOWN/DISABLED | `curl http://localhost:8080/health` |
| TTS Service | UP or DOWN/DISABLED | `curl http://localhost:8001/health` |
| LLM Service | UP or DOWN/DISABLED | `curl http://localhost:8000/health` |

Example output when all services are healthy:

```text
============================================
Nemotron Container Status
============================================
  Container: RUNNING
  Started: 2025-01-15T10:30:45Z

  Services:
    ASR (port 8080): UP
    TTS (port 8001): UP
    LLM (port 8000): UP
============================================
```

Sources: [scripts/nemotron.sh:11](), [scripts/start_unified.sh:81-87]()

## Status Command Implementation

The following diagram details how the status command determines service health using `curl` and `docker` commands:

**Health Verification Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Script as "nemotron.sh"
    participant Docker as "Docker Engine"
    participant ASR as "ASR :8080"
    participant TTS as "TTS :8001"
    participant LLM as "LLM :8000"
    
    User->>Script: ./scripts/nemotron.sh status
    
    Script->>Script: check_docker()
    Script->>Docker: docker ps -a (check exists)
    Docker-->>Script: container list
    
    alt Container not found
        Script->>User: "Container: NOT FOUND"
    else Container found
        Script->>Docker: docker inspect (check running)
        Docker-->>Script: state + start time
        
        alt Container stopped
            Script->>User: "Container: STOPPED"
        else Container running
            Script->>User: "Container: RUNNING"
            
            Script->>ASR: curl -sf localhost:8080/health
            ASR-->>Script: HTTP 200
            alt Success
                Script->>User: "ASR: UP"
            else Failure
                Script->>User: "ASR: DOWN or DISABLED"
            end
            
            Script->>TTS: curl -sf localhost:8001/health
            TTS-->>Script: HTTP 200
            alt Success
                Script->>User: "TTS: UP"
            else Failure
                Script->>User: "TTS: DOWN or DISABLED"
            end
            
            Script->>LLM: curl -sf localhost:8000/health
            LLM-->>Script: HTTP 200
            alt Success
                Script->>User: "LLM: UP"
            else Failure
                Script->>User: "LLM: DOWN or DISABLED"
            end
        end
    end
```

Sources: [scripts/nemotron.sh:121-138](), [scripts/start_unified.sh:146-174]()

## Individual Service Health Endpoints

Each service exposes a `/health` endpoint for independent monitoring. These endpoints are queried by the `wait_for_http_health` function during startup. [scripts/start_unified.sh:146-174]()

### ASR Health Endpoint

**Endpoint**: `GET http://localhost:8080/health`

The ASR service is considered ready when the HTTP health check returns success. During startup, the `start_unified.sh` script waits for this endpoint to respond before proceeding to LLM initialization. [scripts/start_unified.sh:146-174]()

### TTS Health Endpoint

**Endpoint**: `GET http://localhost:8001/health`

The TTS service provides a similar health endpoint. The system waits for this endpoint to be ready to ensure TTS has claimed its necessary GPU memory before the LLM starts. [scripts/start_unified.sh:5-6]()

### LLM Health Endpoint

**Endpoint**: `GET http://localhost:8000/health`

The LLM service health endpoint behavior depends on the selected `LLM_MODE`: [scripts/start_unified.sh:14-19]()
- **llamacpp-q8 / llamacpp-q4 mode**: Standard health endpoint provided by the llama.cpp server.
- **vllm / vllm-fp8 mode**: OpenAI-compatible health endpoint.

Sources: [scripts/start_unified.sh:146-174](), [scripts/start_unified.sh:5-19]()

## Service Startup Timing

The following table shows typical startup times and health check behavior based on the configured `SERVICE_TIMEOUT`. [scripts/start_unified.sh:56-61]()

| Service | Mode | Timeout | Health Available |
|---------|------|---------|------------------|
| ASR | Standard | 60s | After model load |
| TTS | Standard | 60s | After model load |
| LLM | llama.cpp | 60s | After GGUF load |
| LLM | vLLM | 900s | After model init |

**Startup considerations**:
- vLLM requires significantly more time (~15 minutes) to initialize weights and KV cache, reflected in the 900s timeout. [scripts/start_unified.sh:57-58]()
- ASR and TTS are started before LLM to ensure priority GPU memory allocation. [scripts/start_unified.sh:6]()

Sources: [scripts/start_unified.sh:56-61](), [scripts/start_unified.sh:5-6]()

## Troubleshooting Failed Health Checks

When health checks fail, follow this diagnostic flow:

**Health Failure Diagnostics**
```mermaid
graph TD
    Start["Service health check fails"]
    
    CheckContainer["Is container running?<br/>docker ps | grep nemotron"]
    
    Start --> CheckContainer
    
    CheckContainer -->|No| ContainerStopped["Container stopped<br/>or not created"]
    CheckContainer -->|Yes| CheckPort["Can curl reach port?"]
    
    ContainerStopped --> ActionStart["Run: ./scripts/nemotron.sh start"]
    
    CheckPort -->|Connection refused| ServiceNotStarted["Service not started<br/>or disabled"]
    CheckPort -->|Timeout| ServiceHung["Service started but hung"]
    CheckPort -->|Success but unhealthy| ServiceError["Service started with errors"]
    
    ServiceNotStarted --> CheckDisabled["Was service disabled?<br/>Check ENABLE_ASR/TTS/LLM"]
    CheckDisabled -->|Yes| ActionEnable["Restart without --no-* flag"]
    CheckDisabled -->|No| CheckLogs["Check service logs"]
    
    ServiceHung --> CheckLogs
    ServiceError --> CheckLogs
    
    CheckLogs --> LogPath["./scripts/nemotron.sh logs [service]<br/>Or: tail -f /var/log/nemotron/*.log"]
```

Sources: [scripts/nemotron.sh:11-13](), [scripts/start_unified.sh:155-160](), [scripts/start_unified.sh:28-29]()

### Checking Service-Specific Logs

When health checks fail, examine service logs for detailed error messages. Logs are written to `/var/log/nemotron/` inside the container. [scripts/start_unified.sh:28-29]()

```bash
# View ASR logs
./scripts/nemotron.sh logs asr

# View TTS logs
./scripts/nemotron.sh logs tts

# View LLM logs
./scripts/nemotron.sh logs llm

# View all logs interleaved
./scripts/nemotron.sh logs
```

Sources: [scripts/nemotron.sh:12](), [scripts/start_unified.sh:28-29]()

---

# Page: Log Analysis

# Log Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/nemotron.sh](scripts/nemotron.sh)
- [scripts/start_unified.sh](scripts/start_unified.sh)

</details>



This page provides guidance on accessing and interpreting logs from the Nemotron Voice Agent system. Logs are essential for troubleshooting service failures, performance issues, and understanding system behavior during operation.

For information about service health checks, see [Service Health Checks](#11.2). For common issues and their solutions, see [Common Issues and Solutions](#11.1).

## Overview

The system generates logs from three primary sources depending on deployment mode:

| Deployment Mode | Log Access Method | Log Location |
|----------------|-------------------|--------------|
| Local (Unified Container) | `nemotron.sh logs` command | `/var/log/nemotron/` inside container |
| Modal Cloud | `modal logs` command or Modal UI | Modal's log aggregation system |
| Pipecat Cloud | Pipecat Cloud dashboard | Pipecat's log management |

Each of the three core services (ASR, TTS, LLM) maintains separate log streams, which can be viewed individually or interleaved for correlation.

## Local Deployment Log Access

### Log File Structure

The unified container writes service logs to dedicated files within the container filesystem as configured in the startup script [scripts/start_unified.sh:70-71]():

```
/var/log/nemotron/
├── asr.log     # ASR service logs (port 8080)
├── tts.log     # TTS service logs (port 8001)
└── llm.log     # LLM service logs (port 8000)
```

These files are created and managed by the `start_unified.sh` script during container initialization [scripts/start_unified.sh:86](). Logs persist only for the lifetime of the container; they are lost when the container is removed.

### Using the `logs` Command

The `nemotron.sh` script provides a `logs` command to access container logs without entering the container shell.

#### View All Logs (Interleaved)

```bash
./scripts/nemotron.sh logs
```

This displays logs from all three services with prefixes for identification. The interleaving is achieved using `tail -f` on all three log files simultaneously.

#### View Individual Service Logs

```bash
# View ASR logs only
./scripts/nemotron.sh logs asr

# View TTS logs only
./scripts/nemotron.sh logs tts

# View LLM logs only
./scripts/nemotron.sh logs llm
```

Individual service logs exclude the prefix and show raw output from the respective log file in `/var/log/nemotron/`.

**Sources:** [scripts/nemotron.sh:12-13](), [scripts/nemotron.sh:84](), [scripts/start_unified.sh:28-29](), [scripts/start_unified.sh:70-71]()

### Log Format and Content

#### ASR Service Log Patterns
ASR logs track the initialization of the `nemotron-speech-streaming-en-0.6b` model and subsequent WebSocket interactions.

Key patterns to monitor:
- **Model loading**: Indicates startup progress and VRAM allocation.
- **Audio chunk sizes**: Should be consistent (typically 3200 bytes for 200ms at 16kHz).
- **Reset types**: Soft resets (fast, state-preserving) vs hard resets (complete, with padding).

#### TTS Service Log Patterns
TTS logs track the `magpie_tts_multilingual_357m` model and its adaptive streaming transitions.

Key patterns:
- **Mode transitions**: Switching between streaming (fast TTFB) and batch (quality) modes.
- **Synthesis timing**: Time to First Byte (TTFB) and total segment duration.

#### LLM Service Log Patterns
Logs vary based on the selected `LLM_MODE` [scripts/start_unified.sh:14]().

**LlamaCpp Mode (`llamacpp-q8`, `llamacpp-q4`):**
- **KV cache statistics**: Shows cache reuse efficiency (critical for the single-slot buffered LLM strategy).
- **Token generation rate**: Performance indicator (tokens/second).

**vLLM Mode (`vllm`, `vllm-fp8`):**
- **Engine initialization**: Distribution across multiple GPUs.
- **Model loading**: Progress of loading large BF16/FP8 models.

**Sources:** [scripts/start_unified.sh:52-67](), [scripts/start_unified.sh:99-130]()

### Log Analysis Workflow

The following diagram illustrates how the `nemotron.sh` script facilitates log access from the host to the containerized services.

**Log Retrieval Logic**
```mermaid
graph TD
    User["User runs<br/>nemotron.sh logs"]
    
    CheckRunning["is_container_running()<br/>scripts/nemotron.sh:121"]
    
    ParseService["Parse SERVICE argument<br/>scripts/nemotron.sh:12"]
    
    subgraph "Docker Container (nemotron)"
        direction TB
        LogFiles["/var/log/nemotron/<br/>asr.log, tts.log, llm.log"]
        TailProc["tail -f process"]
    end
    
    Output["Terminal Output<br/>Live streaming logs"]
    
    User --> CheckRunning
    CheckRunning -->|True| ParseService
    CheckRunning -->|False| Error["ERROR: Container not running"]
    
    ParseService -->|Individual| TailProc
    ParseService -->|All| TailProc
    
    TailProc --> LogFiles
    LogFiles --> Output
```

**Sources:** [scripts/nemotron.sh:121-123](), [scripts/start_unified.sh:70-72](), [scripts/start_unified.sh:152-175]()

## Modal Deployment Log Access

### Accessing Modal Logs

Modal provides CLI and Web-based access to logs for services deployed as `NemotronASRModel`, `MagpieTTSServer`, or vLLM functions.

#### CLI Access

```bash
# View logs for a specific deployment
modal logs [deployment-name]

# Follow logs in real-time
modal logs [deployment-name] --follow
```

### Cold Start Detection

Modal logs are critical for identifying cold starts. The `SERVICE_TIMEOUT` for vLLM is significantly higher (900s) than llama.cpp (60s) to account for these initialization phases [scripts/start_unified.sh:57-61]().

Typical initialization sequence in logs:
1. Container image extraction.
2. GPU attachment.
3. Model download/loading (visible via `wait_for_http_health` logic in startup scripts) [scripts/start_unified.sh:146-170]().

**Sources:** [scripts/start_unified.sh:57-61](), [scripts/start_unified.sh:146-170]()

## Common Log Patterns

### Service Startup Sequence

The `start_unified.sh` script orchestrates service startup, prioritizing ASR and TTS to ensure they claim GPU memory before the LLM [scripts/start_unified.sh:6]().

**Service Initialization Flow**
```mermaid
sequenceDiagram
    participant S as start_unified.sh
    participant A as ASR (Port 8080)
    participant T as TTS (Port 8001)
    participant L as LLM (Port 8000)
    
    S->>A: Launch ASR background process
    S->>T: Launch TTS background process
    S->>S: wait_for_http_health(TTS)
    T-->>S: Health Check OK
    
    S->>L: Launch LLM (llamacpp or vLLM)
    S->>S: wait_for_http_health(LLM)
    L-->>S: Health Check OK
    
    Note over S,L: All services logging to /var/log/nemotron/
```

**Sources:** [scripts/start_unified.sh:1-11](), [scripts/start_unified.sh:146-175]()

### Error Patterns

#### Out of Memory (OOM)
Visible in `llm.log` or `tts.log`. If the LLM fails to start, check if `VLLM_GPU_MEMORY_UTILIZATION` (default 0.60) is too high for the available hardware [scripts/start_unified.sh:65]().

#### Model Not Found
If `LLAMA_MODEL` or `VLLM_MODEL` environment variables are incorrect, the startup script will log an error and exit [scripts/start_unified.sh:102-119]().

#### DNS and Network Issues
vLLM requires specific attention to networking. If logs show connection refused or DNS errors, verify the container was started with `--network=host` if using vLLM mode.

**Sources:** [scripts/start_unified.sh:65](), [scripts/start_unified.sh:102-119]()

## Summary

| Component | Log Path | Default Port | Health Endpoint |
|-----------|----------|--------------|-----------------|
| ASR | `/var/log/nemotron/asr.log` | 8080 | N/A (WebSocket) |
| TTS | `/var/log/nemotron/tts.log` | 8001 | `/health` |
| LLM | `/var/log/nemotron/llm.log` | 8000 | `/health` or `/v1/models` |

**Sources:** [scripts/start_unified.sh:70-87](), [scripts/start_unified.sh:146-175]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [README.md](README.md)
- [patches/apply-vllm-pr31607.py](patches/apply-vllm-pr31607.py)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)
- [vllm_plugins/nano_v3_reasoning_parser.py](vllm_plugins/nano_v3_reasoning_parser.py)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Nemotron Voice Agent codebase. It serves as a reference for engineers to understand the underlying implementation of the streaming pipeline.

## Core Architectural Concepts

### Unified Container
A single Docker image (`Dockerfile.unified`) that encapsulates the entire ASR, LLM, and TTS stack. It is specifically compiled from source to support **CUDA 13.1** and **NVIDIA Blackwell** (sm_120/sm_121) architectures [Dockerfile.unified:1-24](). It includes custom builds of PyTorch, NeMo, vLLM, and llama.cpp to ensure compatibility with the latest hardware [Dockerfile.unified:153-163]().

### Pipecat Pipeline
The orchestration framework used to connect asynchronous services. Data flows through the pipeline in the form of `Frames` (e.g., `TTSAudioRawFrame`, `LLMTextFrame`) [pipecat_bots/magpie_websocket_tts.py:28-39]().

---

## ASR (Automatic Speech Recognition)

### True Incremental Streaming
The ASR service does not wait for silence to process audio. It uses a sliding window approach where audio is processed in small chunks (typically 160ms) [src/nemotron_speech/server.py:1-4]().

### Soft vs. Hard Reset
*   **Soft Reset:** Triggered when the VAD detects a brief pause or when the system needs to clear the decoder state without losing audio continuity. It preserves an `overlap_buffer` (approx. 90ms) to provide left-context for the next chunk [src/nemotron_speech/server.py:67-71]().
*   **Hard Reset:** Triggered at the end of an utterance. It involves appending silence padding (approx. 320ms) to the audio buffer to allow the model's lookahead (right-context) to finalize the last few phonemes [src/nemotron_speech/server.py:170-175]().

### Right Context
The number of future frames the ASR model "looks at" to improve accuracy. In this system, `right_context=1` is recommended for a balance of ~160ms latency and high accuracy [src/nemotron_speech/server.py:29-35]().

**Sources:** [src/nemotron_speech/server.py:29-188](), [README.md:6-13]()

---

## LLM (Large Language Model)

### Single-Slot Operation
A strategy used in the `LlamaCppBufferedLLMService` where only one KV cache slot is maintained. This ensures **100% KV cache reuse** because the system prompt and conversation history never need to be recomputed or alternated between slots, which also prevents race conditions during cancellations [pipecat_bots/llama_cpp_buffered_llm.py:22-26]().

### Sentence Buffer
A utility (`SentenceBuffer`) used by the LLM service to accumulate token streams and emit text only when a complete sentence boundary is detected (e.g., `.`, `!`, `?`). This prevents the TTS from attempting to synthesize incomplete, nonsensical fragments [pipecat_bots/llama_cpp_buffered_llm.py:133-145]().

### Thinking Mode (Reasoning)
Specific to Nemotron-3-Nano, this refers to the model's ability to emit `<think>` tags. The `NanoV3ReasoningParser` handles the extraction of this content, allowing the system to either display or suppress internal reasoning based on the `enable_thinking` flag [vllm_plugins/nano_v3_reasoning_parser.py:6-15]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-26](), [vllm_plugins/nano_v3_reasoning_parser.py:1-15]()

---

## TTS (Text-to-Speech)

### Adaptive Streaming Modes
The Magpie TTS service switches behavior dynamically to optimize for latency:
*   **Streaming Mode:** Used for the *first* segment of a response to achieve ultra-fast Time-to-First-Byte (TTFB) (~370ms) [pipecat_bots/magpie_websocket_tts.py:157-159]().
*   **Batch Mode:** Used for subsequent segments to provide higher audio quality once the initial response has started [pipecat_bots/magpie_websocket_tts.py:159-160]().

### Overlap-Add (OLA)
A digital signal processing technique used to join audio chunks. Since the Magpie vocoder (HiFi-GAN) can produce artifacts at the very beginning or end of a generated segment, the system overlaps the edges of consecutive chunks and cross-fades them to ensure smooth, click-free speech.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:147-168](), [README.md:191-193]()

---

## Mapping: Natural Language to Code Space

The following diagrams map conceptual system components to their specific implementations in the codebase.

### Service Orchestration Map
This diagram shows how conceptual roles (ASR, LLM, TTS) map to the specific Python classes and server implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Listen to User'"]
        B["'Think and Respond'"]
        C["'Speak to User'"]
    end

    subgraph "Code Entity Space"
        A --> ASR_S["ASRServer (src/nemotron_speech/server.py)"]
        B --> LLM_S["LlamaCppBufferedLLMService (pipecat_bots/llama_cpp_buffered_llm.py)"]
        B --> VLLM_S["vLLM (src/nemotron_speech/modal/vllm_modal.py)"]
        C --> TTS_S["MagpieWebSocketTTSService (pipecat_bots/magpie_websocket_tts.py)"]
    end

    ASR_S -.->|"WS Protocol"| LLM_S
    LLM_S -.->|"WS Protocol"| TTS_S
```
**Sources:** [src/nemotron_speech/server.py:73-82](), [pipecat_bots/llama_cpp_buffered_llm.py:133-145](), [pipecat_bots/magpie_websocket_tts.py:147-156]()

### Data Flow & Frame Logic
This diagram associates logical data transitions with the Pipecat `Frame` objects used in the code.

```mermaid
graph LR
    subgraph "Audio Input"
        Input["User Audio"]
    end

    subgraph "Processing Pipeline"
        VAD["SileroVADAnalyzer"]
        ASR["ASRServer"]
        LLM["LlamaCppBufferedLLMService"]
        TTS["MagpieWebSocketTTSService"]
    end

    Input -->|"Binary PCM"| VAD
    VAD -->|"VADStateFrame"| ASR
    ASR -->|"LLMTextFrame"| LLM
    LLM -->|"ChunkedLLMContinueGenerationFrame"| TTS
    TTS -->|"TTSAudioRawFrame"| Output["Speaker/WebRTC"]
```
**Sources:** [pipecat_bots/magpie_websocket_tts.py:28-39](), [pipecat_bots/llama_cpp_buffered_llm.py:42-54](), [src/nemotron_speech/server.py:1-15]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context in Codebase |
| :--- | :--- | :--- |
| **TTFB** | Time to First Byte | Measured in `V2VMetricsProcessor` to track TTS latency [pipecat_bots/magpie_websocket_tts.py:158](). |
| **V2V** | Voice-to-Voice | The total latency from user finishing speech to bot starting speech [README.md:191](). |
| **GGUF** | GPT-Generated Unified Format | The file format used by `llama.cpp` for quantized models [Dockerfile.unified:13](). |
| **KV Cache** | Key-Value Cache | Stored attention states in the LLM to speed up inference [pipecat_bots/llama_cpp_buffered_llm.py:6](). |
| **VAD** | Voice Activity Detection | Logic used to determine when a user starts/stops speaking [README.md:192](). |
| **OLA** | Overlap-Add | Technique for seamless audio segment stitching. |

**Sources:** [README.md:1-20](), [pipecat_bots/llama_cpp_buffered_llm.py:1-10](), [pipecat_bots/magpie_websocket_tts.py:147-160]()