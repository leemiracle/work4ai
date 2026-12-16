<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 2 Getting Started · fetched 2026-11-25 -->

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

