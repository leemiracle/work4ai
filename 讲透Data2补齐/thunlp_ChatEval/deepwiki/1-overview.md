<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FastChat/LICENSE](FastChat/LICENSE)
- [FastChat/README.md](FastChat/README.md)
- [FastChat/fastchat/__init__.py](FastChat/fastchat/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the FastChat codebase, explaining its architecture, core components, and how they interact. FastChat is an open platform for training, serving, and evaluating large language model (LLM) based chatbots.

For installation instructions, see [Installation](#2.1). For details on the distributed serving architecture, see [Core Architecture](#3). For information about the Chatbot Arena evaluation platform, see [Chatbot Arena & Evaluation](#6).

**Sources:** [FastChat/README.md:1-10]()

## What is FastChat?

FastChat is a comprehensive platform that provides three primary capabilities:

1. **Model Training & Fine-tuning**: Infrastructure for fine-tuning base models (LLaMA, Llama 2) to create chatbots like Vicuna using conversation data from ShareGPT
2. **Distributed Model Serving**: Production-grade serving system with a controller-worker architecture, OpenAI-compatible REST APIs, and web interfaces
3. **Model Evaluation**: Automated (MT-bench) and human-driven (Chatbot Arena) evaluation systems with ELO leaderboards

The platform is released under the Apache License 2.0 and maintained as an open-source project at `https://github.com/lm-sys/FastChat`.

**Sources:** [FastChat/README.md:4-7](), [FastChat/LICENSE:1-201]()

## Core Components

FastChat consists of four major subsystems:

| Component | Purpose | Key Modules | See Also |
|-----------|---------|-------------|----------|
| **Serving Infrastructure** | Distributed system for hosting and serving models | `fastchat.serve.controller`<br>`fastchat.serve.model_worker`<br>`fastchat.serve.vllm_worker`<br>`fastchat.serve.openai_api_server` | [Core Architecture](#3) |
| **Vicuna Models** | Fine-tuned chatbot models based on LLaMA/Llama 2 | Pre-trained weights on Hugging Face<br>7B, 13B, 33B variants<br>4K and 16K context versions | [Vicuna Models](#4.2) |
| **Chatbot Arena** | Anonymous LLM battle platform for human evaluation | `fastchat.serve.gradio_web_server_multi`<br>Battle logging and ELO analysis | [Chatbot Arena](#6.1) |
| **Training Pipeline** | Data cleaning and model fine-tuning infrastructure | `fastchat/train/`<br>`fastchat/data/`<br>ShareGPT data processing | [Training & Fine-tuning](#5) |

**Sources:** [FastChat/README.md:4-31]()

## System Architecture

The following diagram shows the high-level architecture of FastChat's serving infrastructure, mapping system components to their corresponding code modules:

```mermaid
graph TB
    subgraph "Client Interfaces"
        CLI["CLI Interface<br/>fastchat.serve.cli"]
        WebUI["Gradio Web Server<br/>fastchat.serve.gradio_web_server"]
        APIClient["OpenAI SDK / cURL<br/>External Clients"]
    end
    
    subgraph "Serving Layer"
        Controller["Controller<br/>fastchat.serve.controller<br/>DispatchMethod, WorkerInfo"]
        APIServer["OpenAI API Server<br/>fastchat.serve.openai_api_server<br/>/v1/chat/completions<br/>/v1/completions"]
    end
    
    subgraph "Worker Layer"
        ModelWorker["Model Worker<br/>fastchat.serve.model_worker<br/>ModelWorker class"]
        VLLMWorker["vLLM Worker<br/>fastchat.serve.vllm_worker<br/>VLLMWorker class"]
        MultiModelWorker["Multi-Model Worker<br/>fastchat.serve.multi_model_worker<br/>PEFT adapters"]
    end
    
    subgraph "Model Storage"
        HFModels["Hugging Face Models<br/>lmsys/vicuna-*<br/>lmsys/longchat-*<br/>lmsys/fastchat-t5-*"]
    end
    
    CLI --> Controller
    WebUI --> Controller
    APIClient --> APIServer
    APIServer --> Controller
    
    Controller -->|"register_worker()<br/>get_worker_address()"| ModelWorker
    Controller -->|"register_worker()<br/>get_worker_address()"| VLLMWorker
    Controller -->|"register_worker()<br/>get_worker_address()"| MultiModelWorker
    
    ModelWorker --> HFModels
    VLLMWorker --> HFModels
    MultiModelWorker --> HFModels
```

**Architecture Overview:**

- **Controller** ([fastchat/serve/controller.py]()): Central orchestrator that maintains a registry of available workers and routes requests. Implements the `Controller` class with worker registration and dispatch methods.

- **Workers** ([fastchat/serve/model_worker.py](), [fastchat/serve/vllm_worker.py]()): Host and execute models. The `ModelWorker` class provides the standard implementation, while `VLLMWorker` offers optimized serving using the vLLM engine with continuous batching and PagedAttention.

- **OpenAI API Server** ([fastchat/serve/openai_api_server.py]()): Exposes OpenAI-compatible REST endpoints (`/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`) that route to the controller.

- **Web UI** ([fastchat/serve/gradio_web_server.py](), [fastchat/serve/gradio_web_server_multi.py]()): Gradio-based interfaces for interactive chatting and the Chatbot Arena.

**Sources:** [FastChat/README.md:175-223]()

## Repository Structure

The FastChat repository is organized into the following key directories:

```mermaid
graph LR
    Root["FastChat/"]
    
    Root --> FastchatPkg["fastchat/<br/>(Python package)"]
    Root --> Docs["docs/<br/>(Documentation)"]
    Root --> Data["data/<br/>(Sample data)"]
    Root --> Assets["assets/<br/>(Images)"]
    
    FastchatPkg --> Serve["serve/<br/>Serving infrastructure"]
    FastchatPkg --> Train["train/<br/>Training scripts"]
    FastchatPkg --> Model["model/<br/>Model adapters"]
    FastchatPkg --> LLMJudge["llm_judge/<br/>MT-bench evaluation"]
    FastchatPkg --> DataModule["data/<br/>Data cleaning"]
    
    Serve --> Controller["controller.py"]
    Serve --> ModelWorker["model_worker.py"]
    Serve --> VLLMWorker["vllm_worker.py"]
    Serve --> OpenAIAPI["openai_api_server.py"]
    Serve --> GradioWeb["gradio_web_server*.py"]
    
    Train --> TrainMem["train_mem.py<br/>(FSDP training)"]
    Train --> TrainLora["train_lora.py<br/>(LoRA training)"]
    
    Model --> ModelAdapter["model_adapter.py<br/>(Model loading)"]
    Model --> Compression["compression.py<br/>(Quantization)"]
    
    LLMJudge --> GenJudgment["gen_judgment.py"]
    LLMJudge --> ShowResult["show_result.py"]
    
    DataModule --> CleanShareGPT["clean_sharegpt.py"]
```

### Key Module Descriptions

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `fastchat/serve/` | Production serving infrastructure | `controller.py`, `model_worker.py`, `vllm_worker.py`, `openai_api_server.py`, `gradio_web_server.py` |
| `fastchat/train/` | Model fine-tuning scripts | `train_mem.py` (FSDP), `train_lora.py` (LoRA), `train_xformers.py` |
| `fastchat/model/` | Model loading and adaptation | `model_adapter.py`, `compression.py`, `model_registry.py` |
| `fastchat/llm_judge/` | MT-bench evaluation system | `gen_judgment.py`, `gen_model_answer.py`, `show_result.py` |
| `fastchat/data/` | Data cleaning pipelines | `clean_sharegpt.py`, `optional_clean.py`, `split_long_conversation.py` |
| `fastchat/conversation.py` | Conversation templates | Template definitions for different models |
| `docs/` | Additional documentation | Model support, OpenAI API, training guides |

**Sources:** [FastChat/README.md:24-33]()

## Data Flow: From User Request to Model Response

The following diagram illustrates how a user request flows through the FastChat system, using actual class and method names from the codebase:

```mermaid
sequenceDiagram
    participant User
    participant APIServer as "openai_api_server.py<br/>FastAPI app"
    participant Controller as "controller.py<br/>Controller.get_worker_address()"
    participant Worker as "model_worker.py<br/>ModelWorker.generate_stream()"
    participant Model as "Transformers Model<br/>model.generate()"
    
    User->>APIServer: POST /v1/chat/completions
    Note over APIServer: create_chat_completion()
    APIServer->>Controller: HTTP GET /get_worker_address
    Note over Controller: DispatchMethod.LOTTERY or<br/>DispatchMethod.SHORTEST_QUEUE
    Controller->>APIServer: worker_addr
    APIServer->>Worker: HTTP POST /worker_generate_stream
    Note over Worker: Prepare prompt using<br/>Conversation template
    Worker->>Model: model.generate(input_ids)
    Model-->>Worker: generated_tokens (stream)
    Worker-->>APIServer: SSE stream (JSON chunks)
    APIServer-->>User: SSE stream (OpenAI format)
```

**Request Flow Steps:**

1. **Client Request**: User sends a request to the OpenAI-compatible API server at `/v1/chat/completions` or `/v1/completions`
2. **Worker Discovery**: API server queries the controller via `get_worker_address()` to find an available worker
3. **Worker Selection**: Controller uses dispatch method (lottery or shortest queue) to select a worker
4. **Prompt Formatting**: Worker applies the appropriate conversation template from `fastchat.conversation.Conversation`
5. **Model Inference**: Worker invokes the model's `generate()` method
6. **Streaming Response**: Tokens are streamed back through the worker → API server → client

**Sources:** [FastChat/README.md:225-229]()

## Key Features

### Production Serving

- **Distributed Architecture**: Controller manages multiple workers across different machines/GPUs
- **OpenAI Compatibility**: Drop-in replacement for OpenAI API with support for `openai-python` SDK
- **Multiple Serving Backends**: Standard worker, vLLM (high-performance), multi-model (PEFT adapters)
- **Quantization Support**: GPTQ 4-bit and AWQ 4-bit for reduced memory usage

### Model Support

FastChat supports 50+ models including:
- **Vicuna** (7B, 13B, 33B with 4K/16K context)
- **LongChat** (32K context)
- **FastChat-T5** (FLAN-T5 based)
- **LLaMA / Llama 2** (base models)
- And many community models (see [Supported Models List](#4.1))

### Evaluation Systems

- **MT-bench**: Automated multi-turn evaluation using GPT-4 as judge
- **Chatbot Arena**: Anonymous battles between models with human voting
- **ELO Leaderboard**: Statistical ranking based on Bradley-Terry model

**Sources:** [FastChat/README.md:100-104]()

## Version Information

Current FastChat version: `0.2.24` (defined in [fastchat/__init__.py:1]())

**Sources:** [FastChat/fastchat/__init__.py:1]()

## Getting Started

To begin using FastChat:

1. **Installation**: See [Installation](#2.1) for setup instructions
2. **Quick Start - CLI**: See [Quick Start - CLI](#2.2) to run a model via command line
3. **Quick Start - Web UI**: See [Quick Start - Web UI](#2.3) to launch the Gradio interface
4. **API Integration**: See [OpenAI-Compatible API](#8.1) for REST API usage
5. **Training**: See [Training & Fine-tuning](#5) to fine-tune your own models

## Notable Achievements

FastChat powers several influential systems:

- **Chatbot Arena** (`arena.lmsys.org`): Public platform with thousands of daily users comparing LLMs
- **Vicuna Models**: Open-source chatbots with 90% ChatGPT quality (according to GPT-4 evaluation)
- **MT-bench**: Widely-adopted benchmark for multi-turn chatbot evaluation
- **LMMS ELO Leaderboard**: Standard reference for open-source LLM rankings

The project has published research papers on LLM evaluation and serving that have influenced the broader ML community.

**Sources:** [FastChat/README.md:8-20](), [FastChat/README.md:306-319]()

---

