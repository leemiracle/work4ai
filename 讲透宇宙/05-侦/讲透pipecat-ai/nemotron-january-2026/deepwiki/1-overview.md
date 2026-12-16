<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 1 Overview · fetched 2026-11-25 -->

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

