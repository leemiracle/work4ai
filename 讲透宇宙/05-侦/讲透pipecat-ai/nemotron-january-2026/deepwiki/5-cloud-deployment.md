<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 5 Cloud Deployment · fetched 2026-11-25 -->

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

