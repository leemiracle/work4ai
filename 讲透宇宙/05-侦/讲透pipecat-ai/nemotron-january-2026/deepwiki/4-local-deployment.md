<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 4 Local Deployment · fetched 2026-11-25 -->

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

